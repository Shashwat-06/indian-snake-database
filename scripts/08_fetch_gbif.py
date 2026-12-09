"""
Step 8: download where and when each Indian snake has been recorded in India, from GBIF.

GBIF (gbif.org) collects sightings and museum records from hundreds of organisations.
We ask ONLY for records whose licence allows commercial use: CC0 and CC BY 4.0.
(iNaturalist's records are shared under a non-commercial licence, so this filter leaves them out.)

Uses only built-in Python. Run it on a computer with internet:

    python3 scripts/08_fetch_gbif.py snakes.db data/gbif/gbif_india.json

For each Indian snake it:
  1. finds the snake in GBIF's species list (exact name, or the same species under another genus; anything
     unclear is skipped and listed),
  2. reads up to 3,000 records from India with coordinates and no location problems,
  3. counts records per Indian state (from the coordinates, GBIF's GADM field) and per month,
  4. remembers which datasets the records came from (needed for credit).
Takes roughly 10-30 minutes. If it stops, run it again: snakes already done are kept,
and snakes skipped before are tried again.
"""
import json
import re
import sqlite3
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

DB, OUT = Path(sys.argv[1]), Path(sys.argv[2])
API = "https://api.gbif.org/v1"
HEADERS = {"User-Agent": "IndianSnakeDB/0.1 (snake awareness project; python-urllib)"}
LICENCES = ["CC0_1_0", "CC_BY_4_0"]   # commercial use allowed
MAX_RECORDS = 3000                    # per snake; plenty for states and months
PAGE = 300                            # GBIF's largest page size


def make_ssl_context():
    """Trust the same certificates the computer trusts (truststore), else certifi, else Python's default."""
    try:
        import truststore
        return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    except ImportError:
        pass
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return None


SSL_CTX = make_ssl_context()


def get(path, params):
    url = f"{API}/{path}?{urllib.parse.urlencode(params, doseq=True)}"
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as resp:
                return json.load(resp)
        except urllib.error.URLError as e:
            if "CERTIFICATE_VERIFY_FAILED" in str(e):
                sys.exit("Python could not verify GBIF's security certificate. Run:  pip3 install truststore  "
                         "and then run this script again.")
            wait = 5 * (attempt + 1)
            print(f"   network problem ({e}); retrying in {wait}s")
            time.sleep(wait)
    raise SystemExit(f"GBIF did not answer after 5 tries: {url}")


def stem(epithet):
    """Species name without its Latin ending, so 'parallelus'/'parallelum' or 'hodgsonii'/'hodgsoni' compare equal."""
    return re.sub(r"(ii|i|us|um|a|is|e|ae)$", "", epithet.lower())


def same_species_name(a, b):
    """Same epithet (ignoring Latin endings). Used only to accept a genus move, never a different species."""
    return bool(a and b) and stem(a.split()[-1]) == stem(b.split()[-1])


def match(name, synonyms=()):
    """Find the snake in GBIF's species list. Returns (taxonKey, note); taxonKey None means skipped.
    Accepted: an exact match, or GBIF using another genus / spelling ending for the SAME species epithet
    (e.g. Dinodon gammiei = Lycodon gammiei). Never accepted: GBIF merging it into a species with another name."""
    tries = [name] + [s for s in synonyms if same_species_name(s, name) and s != name]
    last = "no match"
    for n in tries:
        m = get("species/match", {"name": n, "class": "Squamata", "strict": "true"})
        if m.get("rank") != "SPECIES" or m.get("matchType") not in ("EXACT", "FUZZY"):
            last = f"no exact match ({m.get('matchType')})"
            continue
        if m.get("matchType") == "FUZZY" and not same_species_name(m.get("canonicalName", ""), name):
            last = f"only a fuzzy match to {m.get('canonicalName')}"
            continue
        via = "" if n == name else f" (found as {n})"
        if m.get("status") == "ACCEPTED":
            return m["usageKey"], "accepted" + via
        if m.get("acceptedUsageKey") and same_species_name(m.get("species", ""), name):
            return m["acceptedUsageKey"], f"same species, GBIF calls it {m.get('species')}" + via
        last = f"GBIF treats it as {m.get('status', '?').lower()} of {m.get('species', '?')}"
    return None, last


def fetch(taxon_key):
    states, months, datasets, n = Counter(), Counter(), Counter(), 0
    offset = 0
    while offset < MAX_RECORDS:
        page = get("occurrence/search", {
            "taxonKey": taxon_key, "country": "IN", "license": LICENCES, "hasCoordinate": "true",
            "hasGeospatialIssue": "false", "occurrenceStatus": "PRESENT", "limit": PAGE, "offset": offset})
        for r in page.get("results", []):
            if r.get("basisOfRecord") == "FOSSIL_SPECIMEN":
                continue
            n += 1
            level1 = ((r.get("gadm") or {}).get("level1") or {}).get("name")
            if level1:
                states[level1] += 1
            if r.get("month"):
                months[int(r["month"])] += 1
            datasets[r.get("datasetKey")] += 1
        if page.get("endOfRecords", True):
            break
        offset += PAGE
        time.sleep(0.3)
    return {"records": n, "states": dict(states), "months": [months.get(m, 0) for m in range(1, 13)],
            "datasets": dict(datasets)}


def main():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    snakes = [r[0] for r in con.execute("SELECT scientific_name FROM species WHERE in_india = 1 ORDER BY scientific_name")]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    data.setdefault("meta", {})
    data.setdefault("species", {})
    data["meta"].update({"source": "GBIF.org occurrence search API", "licences": LICENCES,
                         "filters": "country=IN, hasCoordinate, no geospatial issues, present",
                         "max_records_per_species": MAX_RECORDS,
                         "accessed": time.strftime("%Y-%m-%d")})
    # new snakes, plus snakes skipped last time (their names are tried again with the better matching)
    todo = [s for s in snakes if s not in data["species"] or not data["species"][s].get("gbif_key")]
    print(f"{len(snakes)} Indian snakes, {len(todo)} still to do")
    for i, name in enumerate(todo, 1):
        syns = [r[0] for r in con.execute(
            "SELECT y.name FROM synonyms y JOIN species s ON s.id = y.species_id WHERE s.scientific_name = ?", (name,))]
        key, note = match(name, syns)
        entry = {"gbif_key": key, "match": note}
        if key:
            entry.update(fetch(key))
        data["species"][name] = entry
        print(f"[{i}/{len(todo)}] {name}: {note}" + (f", {entry['records']} records" if key else ""))
        if i % 10 == 0 or i == len(todo):
            OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        time.sleep(0.3)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    done = [v for v in data["species"].values() if v.get("gbif_key")]
    print(f"saved {OUT}: {len(done)} snakes matched, {sum(1 for v in done if v['records'])} with records")


if __name__ == "__main__":
    main()
