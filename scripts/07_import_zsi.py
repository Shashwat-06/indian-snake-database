"""
Step 7: apply India's official reptile checklist (Zoological Survey of India, 2025).

  data/zsi/zsi_reptilia_2025_snakes.csv  (extracted from 'Checklist of Fauna of India: Reptilia', Version 2.0)

For every snake on the checklist:
  - marks it as Indian (adds India to its countries if missing) and in_zsi_checklist = 1
  - india_wpa_schedule: Wild Life (Protection) Amendment Act 2022 schedule, 'I' or 'II'
  - cites_appendix: 'I', 'II' or 'III'
  - (the checklist's IUCN category is NOT used: IUCN does not allow use that earns money)
Snakes we list as Indian that are NOT on the checklist get in_zsi_checklist = 0 (kept, but flagged for review;
usually a name change, e.g. India's green vine snake is no longer Ahaetulla nasuta after the 2020 split).

Usage: python3 scripts/07_import_zsi.py snakes.db data/zsi/zsi_reptilia_2025_snakes.csv
"""
import csv
import sqlite3
import sys
from pathlib import Path

DB, SRC = Path(sys.argv[1]), Path(sys.argv[2])
# The Act lists these genera as "All species of the Genus ..." in Schedule I
WHOLE_GENUS_SCHEDULE_I = ["Ophiophagus", "Python"]


def main():
    con = sqlite3.connect(DB)
    ids = {n: i for n, i in con.execute("SELECT scientific_name, id FROM species")}
    was_indian = {i for (i,) in con.execute("SELECT id FROM species WHERE in_india = 1")}
    on_list, added, missing = set(), [], []
    with SRC.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sid = ids.get(r["scientific_name"])
            if not sid:
                missing.append(r["scientific_name"])
                continue
            on_list.add(sid)
            if sid not in was_indian:
                added.append(r["scientific_name"])
            con.execute("""UPDATE species SET in_india = 1, in_zsi_checklist = 1,
                               india_wpa_schedule = ?, cites_appendix = ?
                           WHERE id = ?""",
                        (r["wpa_schedule"] or None, r["cites_appendix"] or None, sid))
            con.execute("INSERT OR IGNORE INTO species_countries VALUES (?, 'IN', 'native', 'zsi_2025')", (sid,))

    con.execute(f"UPDATE species SET in_zsi_checklist = 0 WHERE in_india = 1 AND id NOT IN ({','.join('?' * len(on_list))})",
                list(on_list))
    for genus in WHOLE_GENUS_SCHEDULE_I:
        con.execute("UPDATE species SET india_wpa_schedule = 'I' WHERE genus = ? AND in_india = 1", (genus,))

    # recompute 'found only in India' now that more snakes are marked Indian
    con.execute("""UPDATE species SET india_endemic = CASE
        WHEN NOT EXISTS (SELECT 1 FROM species_countries c WHERE c.species_id = species.id AND c.status='native'
                         AND c.country_code <> 'IN') THEN 1 ELSE 0 END
        WHERE in_india = 1""")
    con.execute("""INSERT OR REPLACE INTO sources (key,title,url,license,credit_line,accessed) VALUES
        ('zsi_reptilia_2025', 'Mohapatra, P.P., S. Ray, B. Bhupathy, K. Deuti and P.G.S. Sethy (2025). Checklist of Fauna of India: Reptilia. Version 2.0. Zoological Survey of India.',
         'https://doi.org/10.26515/Fauna/2/2025/Chordata:Reptilia', 'Government of India publication',
         'Checklist of Fauna of India: Reptilia, Version 2.0 (2025), Zoological Survey of India', date('now'))""")

    sys.path.insert(0, str(Path(__file__).parent))
    from common import COMPLETENESS_SQL
    con.execute(COMPLETENESS_SQL)
    con.commit()

    q = lambda sql: con.execute(sql).fetchall()  # noqa: E731
    print(f"checklist snakes matched: {len(on_list)}; newly marked as Indian: {len(added)}; not found: {missing or 'none'}")
    print("Indian snakes now:", q("SELECT count(*) FROM species WHERE in_india = 1")[0][0],
          "| on official checklist:", len(on_list),
          "| Indian by other sources only (flagged):", q("SELECT count(*) FROM species WHERE in_zsi_checklist = 0")[0][0])
    print("WPA schedule:", q("SELECT COALESCE(india_wpa_schedule,'not listed'), count(*) FROM species WHERE in_india=1 GROUP BY 1"))
    print("CITES:", q("SELECT COALESCE(cites_appendix,'not listed'), count(*) FROM species WHERE in_india=1 GROUP BY 1"))
    print("venom status of Indian snakes:", q("SELECT venom_status, count(*) FROM species WHERE in_india=1 GROUP BY 1"))


if __name__ == "__main__":
    main()
