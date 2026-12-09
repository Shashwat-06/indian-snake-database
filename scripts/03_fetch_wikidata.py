"""
Step 3: download regional-language names, conservation status and external IDs from Wikidata.

Wikidata is free to reuse with no credit needed (CC0).
Uses only built-in Python, so nothing needs installing. Run it on a computer with internet:

    python3 scripts/03_fetch_wikidata.py snakes.db data/wikidata/wikidata_snakes.json

It looks up every current scientific name and every synonym (Wikidata sometimes uses older names),
about 90 small requests, with pauses so we are polite to Wikidata. Takes roughly 5-10 minutes.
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
from pathlib import Path

DB, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ENDPOINT = "https://query.wikidata.org/sparql"
HEADERS = {
    # Wikidata asks every tool to identify itself
    "User-Agent": "IndianSnakeDB/0.1 (community snake awareness project; python-urllib)",
    "Accept": "application/sparql-results+json",
}
# Indian languages + English. Wikidata uses 'gom' for Konkani.
LANGS = ["en", "hi", "bn", "ta", "te", "mr", "kn", "ml", "gu", "pa", "or", "as", "ur", "ne", "gom", "kok",
         "mni", "sat", "ks", "sd", "mai", "sa", "tcy", "lus", "kha", "bho", "new", "dty"]
BATCH = 200

LABELS_Q = """
SELECT ?name ?item ?label ?kind WHERE {
  VALUES ?name { %s }
  ?item wdt:P225 ?name .
  { ?item rdfs:label ?label . BIND("label" AS ?kind) }
  UNION
  { ?item skos:altLabel ?label . BIND("alias" AS ?kind) }
  FILTER(LANG(?label) IN (%s))
}"""

IDS_Q = """
SELECT ?name ?item ?rdb ?inat ?gbif ?ncbi ?itis ?iucnid WHERE {
  VALUES ?name { %s }
  ?item wdt:P225 ?name .
  OPTIONAL { ?item wdt:P5473 ?rdb }
  OPTIONAL { ?item wdt:P3151 ?inat }
  OPTIONAL { ?item wdt:P846 ?gbif }
  OPTIONAL { ?item wdt:P685 ?ncbi }
  OPTIONAL { ?item wdt:P815 ?itis }
  OPTIONAL { ?item wdt:P627 ?iucnid }
}"""


def make_ssl_context():
    """Trust the same certificates the computer itself trusts (works on college/office networks and with
    antivirus that inspects HTTPS); fall back to certifi's list, then to Python's default."""
    try:
        import truststore
        return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT), "your computer's trusted certificates (truststore)"
    except ImportError:
        pass
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where()), "certifi"
    except ImportError:
        return None, "Python's default certificates"


SSL_CTX, SSL_SOURCE = make_ssl_context()

CERT_HELP = """
Python could not verify Wikidata's security certificate.
This usually means your network (college/office Wi-Fi, or antivirus software) inspects secure connections.
Fix it once, then run this script again:
    pip3 install truststore
That lets Python trust the same certificates your Mac already trusts.
"""


def run(query, tries=5):
    data = urllib.parse.urlencode({"query": query, "format": "json"}).encode()
    for attempt in range(tries):
        try:
            req = urllib.request.Request(ENDPOINT, data=data, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=90, context=SSL_CTX) as resp:
                return json.load(resp)["results"]["bindings"]
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After", 0) or 0) or 10 * (attempt + 1)
            print(f"   HTTP {e.code}; waiting {wait}s and retrying")
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError) as e:
            if isinstance(getattr(e, "reason", None), ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(e):
                raise SystemExit(CERT_HELP)
            print(f"   network problem ({e}); retrying")
            time.sleep(10 * (attempt + 1))
    raise SystemExit("Wikidata kept failing. Check your internet connection and run the script again.")


def lit(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    con = sqlite3.connect(DB)
    names = [r[0] for r in con.execute("SELECT scientific_name FROM species")]
    names += [r[0] for r in con.execute("SELECT DISTINCT name FROM synonyms")]
    # keep proper binomials/trinomials only ('Naja naja', 'Naja naja naja')
    names = sorted({n for n in names if re.fullmatch(r"[A-Z][a-z]+ [a-z\-]+( [a-z\-]+)?", n)})
    print(f"using {SSL_SOURCE} for secure connections")
    print(f"looking up {len(names)} names in batches of {BATCH}")

    langs = ",".join(lit(l) for l in LANGS)
    labels, ids = [], []
    for i in range(0, len(names), BATCH):
        chunk = " ".join(lit(n) for n in names[i:i + BATCH])
        labels += run(LABELS_Q % (chunk, langs))
        time.sleep(1.5)
        ids += run(IDS_Q % chunk)
        time.sleep(1.5)
        print(f"   {min(i + BATCH, len(names))}/{len(names)} names done, {len(labels)} labels so far")

    def flat(rows):
        out = []
        for r in rows:
            d = {k: v["value"] for k, v in r.items()}
            if "label" in r:
                d["lang"] = r["label"].get("xml:lang")
            out.append(d)
        return out

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"labels": flat(labels), "ids": flat(ids),
                               "fetched": time.strftime("%Y-%m-%d")}, ensure_ascii=False, indent=1))
    print("saved", OUT)


if __name__ == "__main__":
    main()
