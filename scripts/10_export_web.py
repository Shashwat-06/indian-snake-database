"""
Step 10: export the data the website needs, as JSON files, into web/data/.

The website (Next.js, in web/) does not read SQLite. It reads these JSON files when it is built and turns them
into ready-made pages, so the live site needs no server. Run this after every database rebuild, then commit the
new JSON files.

The JSON for each snake is exactly what the API returns for /snakes/{slug} (same code: api/queries.py).

Usage (from the repository root):
    python3 scripts/10_export_web.py snakes.db web/data
"""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from api import queries  # noqa: E402

DB = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "snakes.db"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "web" / "data"

DANGER_ORDER = {"highly_venomous": 0, "venomous": 1, "mildly_venomous": 2, "unknown": 3,
                "likely_non_venomous": 4, "non_venomous": 5}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main():
    con = queries.connect(DB)
    indian_langs = {r["code"] for r in con.execute("SELECT code FROM languages WHERE is_indian = 1")}

    rows = con.execute("SELECT id, slug FROM species WHERE in_india = 1 ORDER BY scientific_name").fetchall()
    index = []
    for r in rows:
        snake = queries.get_snake(con, r["slug"])
        write(OUT / "snakes" / f"{r['slug']}.json", snake)

        english = None
        if snake["names"].get("en"):
            english = snake["names"]["en"]["names"][0]["name"]
        local = {lang: [n["name"] for n in block["names"]]
                 for lang, block in snake["names"].items() if lang in indian_langs}
        search_terms = {snake["scientific_name"]}
        for block in snake["names"].values():
            for n in block["names"]:
                search_terms.add(n["name"])
                if n["transliteration"]:
                    search_terms.add(n["transliteration"])
        for y in con.execute("SELECT name FROM synonyms WHERE species_id = ?", (r["id"],)):
            search_terms.add(y["name"])

        index.append({
            "slug": snake["slug"],
            "scientific_name": snake["scientific_name"],
            "english_name": english,
            "family": snake["family"],
            "venom": {k: snake["venom"][k] for k in ("status", "label", "expert_verified")},
            "big_four": snake["venom"]["big_four"],
            "endemic": snake["where"]["india"]["endemic_to_india"],
            "states": [s["code"] for s in snake["where"]["india"]["states"]],
            "local_names": local,
            "max_length_cm": snake["identify"]["max_length_cm"],
            "completeness": snake["completeness"],
            "search": " | ".join(sorted(search_terms)).lower(),
        })

    index.sort(key=lambda s: (DANGER_ORDER.get(s["venom"]["status"], 9), s["scientific_name"]))
    write(OUT / "snakes.json", index)

    states = [s for s in queries.list_states(con) if s["snake_count"] > 0]
    write(OUT / "states.json", states)
    langs = con.execute(
        """SELECT l.code, l.name, l.native_name,
                  (SELECT count(DISTINCT v.species_id) FROM vernacular_names v JOIN species s ON s.id = v.species_id
                   WHERE v.lang = l.code AND s.in_india = 1) AS snakes_with_names,
                  (SELECT count(*) FROM vernacular_names v JOIN species s ON s.id = v.species_id
                   WHERE v.lang = l.code AND s.in_india = 1) AS names
           FROM languages l WHERE l.is_indian = 1 ORDER BY snakes_with_names DESC, l.name""").fetchall()
    write(OUT / "languages.json", [dict(x) for x in langs])
    write(OUT / "credits.json", queries.credits(con))
    write(OUT / "myths.json", queries.general_myths(con))

    q = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
    stats = {
        "species_worldwide": q("SELECT count(*) FROM species"),
        "species_in_india": len(index),
        "venomous_in_india": q("SELECT count(*) FROM species WHERE in_india = 1 AND venom_status IN "
                               "('highly_venomous','venomous')"),
        "endemic_to_india": q("SELECT count(*) FROM species WHERE in_india = 1 AND india_endemic = 1"),
        "indian_language_names": q(
            """SELECT count(*) FROM vernacular_names v JOIN languages l ON l.code = v.lang
               JOIN species s ON s.id = v.species_id WHERE l.is_indian = 1 AND s.in_india = 1"""),
        "species_with_local_names": sum(1 for s in index if s["local_names"]),
        "languages_with_names": sum(1 for x in langs if x["snakes_with_names"]),
        "states_with_records": len(states),
    }
    fields = [("key_features", "Key features"), ("max_length_cm", "Maximum length"), ("colors", "Colours"),
              ("pattern", "Pattern"), ("pupil_shape", "Pupil shape"), ("scale_texture", "Scale texture"),
              ("fang_type", "Fang type"), ("activity", "Day/night activity"), ("lifestyle", "Lifestyle"),
              ("habitats", "Habitats"), ("biome", "Biome"), ("diet", "Diet"), ("reproduction", "Reproduction"),
              ("clutch_size_max", "Clutch size"), ("temperament", "Behaviour"),
              ("elevation_max_m", "Elevation"), ("seen_near_homes", "Seen near homes"),
              ("venom_types", "Venom types"), ("bite_symptoms", "Bite symptoms"),
              ("season_active", "Months most recorded")]
    n = len(index)
    stats["fields"] = [{"field": f, "label": lab, "filled": q(
        f"SELECT count(*) FROM species WHERE in_india = 1 AND {f} IS NOT NULL AND {f} != '' AND {f} != '[]'"),
        "total": n} for f, lab in fields]
    stats["fields"].append({"field": "states", "label": "Indian states", "total": n, "filled": q(
        "SELECT count(DISTINCT x.species_id) FROM species_india_states x JOIN species s ON s.id = x.species_id "
        "WHERE s.in_india = 1")})
    stats["fields"].append({"field": "lookalikes", "label": "Look-alikes (linked)", "total": n, "filled": q(
        "SELECT count(DISTINCT k.species_id) FROM lookalikes k JOIN species s ON s.id = k.species_id "
        "WHERE s.in_india = 1")})
    stats["fields"].append({"field": "local_names", "label": "Names in an Indian language", "total": n,
                            "filled": stats["species_with_local_names"]})
    stats["fields"].sort(key=lambda x: -x["filled"])
    write(OUT / "stats.json", stats)
    print(f"exported {len(index)} snakes to {OUT}")
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
