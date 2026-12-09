"""
Step 4: merge the Wikidata download into snakes.db.

Adds: regional-language names (marked unverified), English names that are missing,
and IDs for Wikidata, iNaturalist, GBIF, NCBI, ITIS and IUCN.
Safe to run again: it replaces earlier Wikidata rows.

Usage: python3 scripts/04_import_wikidata.py snakes.db data/wikidata/wikidata_snakes.json
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

DB, SRC = Path(sys.argv[1]), Path(sys.argv[2])

LANG_FIX = {"gom": "kok"}  # Wikidata's Konkani code -> ours
ID_FIELDS = {"inat": "inaturalist", "gbif": "gbif", "ncbi": "ncbi", "itis": "itis", "iucnid": "iucn"}
LATIN_BINOMIAL = re.compile(r"^[A-Z][a-z]+ [a-z\-]+( [a-z\-]+)?$")


def main():
    data = json.loads(SRC.read_text())
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    known_langs = {r[0] for r in con.execute("SELECT code FROM languages")}

    current = {n: i for n, i in con.execute("SELECT scientific_name, id FROM species")}
    via_syn = {}
    for sid, n in con.execute("SELECT species_id, name FROM synonyms"):
        via_syn.setdefault(n, sid)
    all_sci = {n.lower() for n in current} | {n.lower() for n in via_syn}
    genera = {n.split()[0] for n in list(current) + list(via_syn)}

    def species_for(name):
        if name in current:
            return current[name], True
        return via_syn.get(name), False

    con.execute("DELETE FROM external_ids WHERE source IN ('wikidata','inaturalist','gbif','ncbi','itis','iucn')")

    # ---- IDs: prefer the Wikidata item that uses the CURRENT name ----
    best = {}
    for r in data["ids"]:
        name = r["name"]
        if len(name.split()) != 2:  # subspecies items carry subspecies IDs
            continue
        sid, is_current = species_for(name)
        if sid and (sid not in best or (is_current and not best[sid][0])):
            best[sid] = (is_current, r)
        elif sid and best[sid][1]["item"] == r["item"]:
            for k, v in r.items():  # several rows per item when a property has several values
                best[sid][1].setdefault(k, v)
    for sid, (_, r) in best.items():
        con.execute("INSERT OR REPLACE INTO external_ids VALUES (?,?,?)", (sid, "wikidata", r["item"].rsplit("/", 1)[-1]))
        for k, src in ID_FIELDS.items():
            if r.get(k):
                con.execute("INSERT OR REPLACE INTO external_ids VALUES (?,?,?)", (sid, src, r[k]))
        # IUCN Red List status is NOT imported: IUCN does not allow use that earns money. Only the IUCN ID (a link).

    # ---- names ----
    # names a reviewer marked as wrong in data/curated/snake_names.csv must not come back
    import csv
    wrong = set()
    names_file = DB.parent / "data" / "curated" / "snake_names.csv"
    if names_file.exists():
        with names_file.open(encoding="utf-8-sig") as fh:
            wrong = {(r["scientific_name"], r["lang"], r["name"]) for r in csv.DictReader(fh)
                     if (r.get("verified") or "").strip().lower() == "wrong"}
    sci_of = {i: n for n, i in current.items()}
    latin_script_langs = {r[0] for r in con.execute("SELECT code FROM languages WHERE script='Latin'")}
    pieces = []
    for r in data["labels"]:
        # 'ଚିଟି ସାପ, କଲେଁତ' holds two names
        for part in re.split(r"\s*[,،;]\s*", r["label"]):
            if part.strip():
                pieces.append(dict(r, label=part))
    added = 0
    for r in pieces:
        sid, _ = species_for(r["name"])
        lang = LANG_FIX.get(r.get("lang"), r.get("lang"))
        label = r["label"].strip()
        if not sid or lang not in known_langs or len(r["name"].split()) != 2:
            continue
        if lang not in latin_script_langs and re.fullmatch(r"[A-Za-z0-9 '’\-().]+", label):
            continue  # English text filed under an Indian language, e.g. 'King Cobra' as Malayalam
        if label.lower() in all_sci or (LATIN_BINOMIAL.match(label) and label.split()[0] in genera):
            continue  # just a scientific name again, not a common name
        if (sci_of[sid], lang, label) in wrong:
            continue  # a reviewer rejected this name
        if con.execute("SELECT 1 FROM vernacular_names WHERE species_id=? AND lang=? AND lower(name)=lower(?)",
                       (sid, lang, label)).fetchone():
            continue  # same name, different capitalisation
        cur = con.execute(
            "INSERT OR IGNORE INTO vernacular_names (species_id,name,lang,is_preferred,source,verified) "
            "VALUES (?,?,?,0,'wikidata',0)", (sid, label, lang))
        added += cur.rowcount
    sys.path.insert(0, str(Path(__file__).parent))
    from common import PREFERRED_SQL
    for sql in PREFERRED_SQL:
        con.execute(sql)
    con.execute("""INSERT OR IGNORE INTO sources (key,title,url,license,credit_line,accessed)
                   VALUES ('wikidata','Wikidata','https://www.wikidata.org','CC0 1.0',NULL,?)""", (data.get("fetched"),))

    sys.path.insert(0, str(Path(__file__).parent))
    from common import COMPLETENESS_SQL
    con.execute(COMPLETENESS_SQL)
    con.commit()

    q = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
    print("species linked to Wikidata:", len(best))
    print("names added:", added)
    print("Indian species with at least one Indian-language name:", q("""
        SELECT count(DISTINCT s.id) FROM species s JOIN vernacular_names v ON v.species_id = s.id
        JOIN languages l ON l.code = v.lang WHERE s.in_india = 1 AND l.is_indian = 1"""))
    print("species with iNaturalist ID:", q("SELECT count(*) FROM external_ids WHERE source='inaturalist'"))


if __name__ == "__main__":
    main()
