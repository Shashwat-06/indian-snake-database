"""
Step 9: add GBIF records (from step 8) to the database.

    python3 scripts/09_import_gbif.py snakes.db data/gbif/gbif_india.json

  - India states: a state is added when GBIF has at least MIN_RECORDS records of the snake there
    (one record alone could be a misidentification). Added states are marked source = 'gbif'.
    States we already have are kept as they are.
  - gbif_records / gbif_month_counts: how many records, and how many in each month (Jan..Dec).
    This shows when people have FOUND the snake, which is not exactly when it is active
    (people go out less in heavy rain, for example). The app should word it that way.
Only records licensed CC0 or CC BY 4.0 were downloaded, so all of this may be used commercially (with credit).
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from geo import INDIA_STATES  # noqa: E402

DB, SRC = Path(sys.argv[1]), Path(sys.argv[2])
MIN_RECORDS = 2
# season_active (only when empty): the shortest run of consecutive months that holds at least SEASON_SHARE of the
# snake's GBIF records, and only for snakes with at least SEASON_MIN_RECORDS records. It means "months it is most
# often recorded", not a confirmed active season; trait_sources marks it as 'gbif'.
SEASON_MIN_RECORDS = 20
SEASON_SHARE = 0.8


def busy_months(months):
    total = sum(months)
    if total < SEASON_MIN_RECORDS:
        return None
    for length in range(1, 13):
        best = None
        for start in range(12):
            got = sum(months[(start + k) % 12] for k in range(length))
            if got >= SEASON_SHARE * total and (best is None or got > best[0]):
                best = (got, start)
        if best:
            return [((best[1] + k) % 12) + 1 for k in range(length)]
# GBIF uses GADM boundaries, which sometimes use older or longer names
EXTRA = {"nct of delhi": "DL", "andaman and nicobar": "AN", "dadra and nagar haveli": "DH", "daman and diu": "DH",
         "uttaranchal": "UK", "orissa": "OD", "pondicherry": "PY"}


def norm(s):
    return re.sub(r"\s+", " ", s.lower().replace("&", "and")).strip()


def main():
    lookup = dict(EXTRA)
    for name, (code, aliases) in INDIA_STATES.items():
        for n in [name, *aliases]:
            lookup[norm(n)] = code
    data = json.loads(SRC.read_text(encoding="utf-8"))
    con = sqlite3.connect(DB)
    cols = {r[1] for r in con.execute("PRAGMA table_info(species)")}
    for col, typ in (("gbif_records", "INTEGER"), ("gbif_month_counts", "TEXT")):
        if col not in cols:  # older databases
            con.execute(f"ALTER TABLE species ADD COLUMN {col} {typ}")
    con.execute("DELETE FROM species_india_states WHERE source = 'gbif'")

    unmatched_states, skipped, added, newly_placed = {}, [], 0, 0
    datasets = set()
    seasons = 0
    for name, e in data["species"].items():
        row = con.execute("SELECT id FROM species WHERE scientific_name = ?", (name,)).fetchone()
        if not row:
            continue
        sid = row[0]
        if not e.get("gbif_key"):
            skipped.append(f"{name}: {e.get('match')}")
            continue
        con.execute("UPDATE species SET gbif_records = ?, gbif_month_counts = ? WHERE id = ?",
                    (e["records"], json.dumps(e["months"]) if e["records"] else None, sid))
        datasets.update(k for k in e["datasets"] if k)
        season = busy_months(e["months"]) if e["records"] else None
        cur_season, ts = con.execute("SELECT season_active, trait_sources FROM species WHERE id = ?", (sid,)).fetchone()
        if season and not cur_season:
            ts = json.loads(ts) if ts else {}
            ts["season_active"] = "gbif"
            con.execute("UPDATE species SET season_active = ?, trait_sources = ? WHERE id = ?",
                        (json.dumps(season), json.dumps(ts), sid))
            seasons += 1
        had = con.execute("SELECT count(*) FROM species_india_states WHERE species_id = ?", (sid,)).fetchone()[0]
        new = 0
        for state, count in e["states"].items():
            code = lookup.get(norm(state))
            if not code:
                unmatched_states[state] = unmatched_states.get(state, 0) + count
                continue
            if count >= MIN_RECORDS:
                cur = con.execute("INSERT OR IGNORE INTO species_india_states VALUES (?, ?, 'gbif', 0)", (sid, code))
                new += cur.rowcount
        added += new
        newly_placed += (had == 0 and new > 0)

    con.execute("INSERT OR REPLACE INTO sources (key,title,url,license,credit_line,accessed) VALUES (?,?,?,?,?,?)",
                ("gbif_india", f"GBIF.org occurrence records for Indian snakes in India ({len(datasets)} datasets, "
                               "CC0 / CC BY 4.0 only)", "https://www.gbif.org", "CC0 1.0 / CC BY 4.0",
                 "Occurrence data: GBIF.org and its data publishers (CC0 / CC BY 4.0)", data["meta"].get("accessed")))
    con.commit()
    print(f"states added from GBIF: {added} (snakes that had no state before and now have one: {newly_placed})")
    print("season_active filled from GBIF (months most often recorded):", seasons)
    print("snakes with GBIF records:", con.execute("SELECT count(*) FROM species WHERE gbif_records > 0").fetchone()[0])
    print("Indian snakes with no state at all:", con.execute(
        "SELECT count(*) FROM species s WHERE in_india = 1 AND NOT EXISTS "
        "(SELECT 1 FROM species_india_states x WHERE x.species_id = s.id)").fetchone()[0])
    if unmatched_states:
        print("GBIF state names not recognised (add to geo.py):", unmatched_states)
    if skipped:
        print(f"{len(skipped)} snakes skipped (name unclear in GBIF):")
        for s in skipped:
            print("  ", s)


if __name__ == "__main__":
    main()
