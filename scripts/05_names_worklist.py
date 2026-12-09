"""
Step 5: refresh data/curated/india_names_worklist.csv, THE names file.

    python3 scripts/05_names_worklist.py snakes.db data/curated/india_names_worklist.csv

One row per Indian snake, one column per language. Fill empty cells with names:
  - several names in one cell: separate with ;
  - add how it sounds in English letters after a |   e.g.  நல்ல பாம்பு|Nalla paambu
The build (step 2) reads this file straight into the database.

This script rewrites the file with every name now in the database (e.g. after a Wikidata update).
It refuses to run if the file has names the database doesn't have yet: run step 2 first, so nothing is lost.
"""
import csv
import re
import sqlite3
import sys
from pathlib import Path

LANGS = ["hi", "bn", "ta", "te", "mr", "kn", "ml", "gu", "pa", "or", "as", "ur", "ne", "kok", "tcy", "mni", "lus", "kha"]
LANG_NAMES = {"hi": "Hindi", "bn": "Bengali", "ta": "Tamil", "te": "Telugu", "mr": "Marathi", "kn": "Kannada",
              "ml": "Malayalam", "gu": "Gujarati", "pa": "Punjabi", "or": "Odia", "as": "Assamese", "ur": "Urdu",
              "ne": "Nepali", "kok": "Konkani", "tcy": "Tulu", "mni": "Manipuri", "lus": "Mizo", "kha": "Khasi"}
FIXED = ["scientific_name", "english_name", "family", "venom_status", "india_states"]

DB, OUT = sys.argv[1], Path(sys.argv[2])
con = sqlite3.connect(DB)

# safety check: every name typed into the current file must already be in the database
if OUT.exists():
    missing = []
    with OUT.open(encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        cols = {c: re.search(r"\((\w+)\)\s*$", c).group(1) for c in reader.fieldnames if re.search(r"\((\w+)\)\s*$", c)}
        for r in reader:
            for col, lang in cols.items():
                for part in (r.get(col) or "").split(";"):
                    name = part.partition("|")[0].strip()
                    if name and not con.execute(
                            "SELECT 1 FROM vernacular_names v JOIN species s ON s.id = v.species_id "
                            "WHERE s.scientific_name=? AND v.lang=? AND v.name=?", (r["scientific_name"], lang, name)).fetchone():
                        missing.append(f"{r['scientific_name']} / {lang} / {name}")
    if missing:
        print("Not overwriting: the worklist has names the database doesn't have yet, e.g.:")
        print("  " + "\n  ".join(missing[:5]))
        raise SystemExit("Run step 2 (and 4) first so these names are saved, then run this again.")

rows = con.execute("""
    SELECT s.id, s.scientific_name,
           (SELECT name FROM vernacular_names v WHERE v.species_id=s.id AND v.lang='en' ORDER BY is_preferred DESC LIMIT 1),
           s.family, s.venom_status,
           (SELECT group_concat(state_code, ' ') FROM species_india_states WHERE species_id=s.id)
    FROM species s WHERE s.in_india=1
    ORDER BY s.is_big_four DESC,
             CASE s.venom_status WHEN 'highly_venomous' THEN 0 WHEN 'venomous' THEN 1 WHEN 'mildly_venomous' THEN 2 ELSE 3 END,
             s.scientific_name""").fetchall()
with OUT.open("w", newline="", encoding="utf-8-sig") as fh:  # utf-8-sig so Excel shows Indian scripts correctly
    w = csv.writer(fh)
    w.writerow(FIXED + [f"{LANG_NAMES[l]} ({l})" for l in LANGS])
    for sid, sci, en, fam, venom, states in rows:
        cells = []
        for l in LANGS:
            names = con.execute("SELECT name, transliteration FROM vernacular_names WHERE species_id=? AND lang=? "
                                "ORDER BY is_preferred DESC, id", (sid, l)).fetchall()
            cells.append("; ".join(n + (f"|{t}" if t else "") for n, t in names))
        w.writerow([sci, en or "", fam, venom, states or ""] + cells)
print(f"wrote {len(rows)} snakes to {OUT}")
