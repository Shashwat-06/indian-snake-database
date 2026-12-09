"""
All database reads for the snake API. Plain Python + SQLite only (no web code here), so it can be tested
and reused by the phone app later. The web layer is in main.py.

The database is opened READ-ONLY: the API can never change data.
"""
import json
import sqlite3
import unicodedata
from pathlib import Path

# What the app shows for each venom status. Safety first: anything not confirmed is "treat as venomous".
VENOM_LABELS = {
    "highly_venomous": ("Highly venomous", "Medical emergency. Go to a hospital with anti-snake venom immediately."),
    "venomous": ("Venomous", "Dangerous. If bitten, go to a hospital with anti-snake venom immediately."),
    "mildly_venomous": ("Mildly venomous", "Usually not dangerous to people, but if bitten see a doctor. "
                                           "If you are not sure which snake it was, treat it as venomous."),
    "likely_non_venomous": ("Probably harmless", "Not yet checked by an expert. "
                                                 "If you are not sure which snake it was, treat it as venomous."),
    "non_venomous": ("Harmless", "Not venomous. Wash any bite and check tetanus protection."),
    "unknown": ("Unknown", "Venom not known. Treat it as venomous."),
}
# General first aid from India's national snakebite guidelines (MoHFW 2016, "Do it R.I.G.H.T.").
# Used only when a snake has no species-specific first aid; marked as general in the API output.
GENERAL_FIRST_AID = {
    "dangerous": ("General first aid for any venomous snakebite: keep the person calm and still, immobilise the "
                  "bitten limb like a fracture, remove rings, watches and tight clothing, and go to a hospital with "
                  "anti-snake venom immediately. Do not cut, suck, burn, or use a tourniquet, ice or herbal remedies."),
    "probably_harmless": ("General first aid: wash the bite with soap and water and check tetanus protection. "
                          "If you are not sure which snake bit, treat it as venomous and go to a hospital."),
}
FIRST_AID_SOURCE = "Ministry of Health & Family Welfare (2016), Standard Treatment Guidelines: Management of Snakebite"
WHO_TEXT = {1: "Category 1: highest medical importance (WHO 2010, South-East Asia)",
            2: "Category 2: secondary medical importance (WHO 2010, South-East Asia)"}
INDIA_ASV_NOTE = ("No study found for this species. India's polyvalent anti-snake venom is made against the Big Four "
                  "only (spectacled cobra, common krait, Russell's viper, saw-scaled viper); doctors decide whether "
                  "to use it.")
INDIA_ASV_SOURCE = "Senji Laxme et al. 2019, PLoS Negl Trop Dis 13(12): e0007899"

LINKS = {
    "inaturalist": "https://www.inaturalist.org/taxa/{}",
    "gbif": "https://www.gbif.org/species/{}",
    "wikidata": "https://www.wikidata.org/wiki/{}",
    "ncbi": "https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id={}",
    "itis": "https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value={}",
}
SUMMARY_SQL = """
SELECT s.id, s.slug, s.scientific_name, s.family, s.venom_status, s.venom_verified, s.in_india, s.india_endemic,
       (SELECT name FROM vernacular_names v WHERE v.species_id = s.id AND v.lang = 'en'
        ORDER BY v.is_preferred DESC, v.id LIMIT 1) AS english_name
FROM species s"""


def connect(db_path):
    path = Path(db_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"database not found: {path}")
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con


def norm(text):
    return unicodedata.normalize("NFC", (text or "").strip())


def _json(value):
    if value in (None, ""):
        return None
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return value


def venom_block(status, verified):
    label, advice = VENOM_LABELS.get(status, VENOM_LABELS["unknown"])
    if status == "non_venomous" and not verified:  # never show 'harmless' unless an expert checked it
        label, advice = VENOM_LABELS["likely_non_venomous"]
    return {"status": status, "label": label, "advice": advice, "expert_verified": bool(verified)}


def _summary(con, row, lang=None):
    out = {
        "slug": row["slug"],
        "scientific_name": row["scientific_name"],
        "english_name": row["english_name"],
        "family": row["family"],
        "venom": venom_block(row["venom_status"], row["venom_verified"]),
        "in_india": bool(row["in_india"]),
        "india_endemic": bool(row["india_endemic"]),
    }
    if lang and lang != "en":
        out["local_names"] = [r["name"] for r in con.execute(
            "SELECT name FROM vernacular_names WHERE species_id = ? AND lang = ? ORDER BY is_preferred DESC, id",
            (row["id"], lang))]
    return out


def list_snakes(con, q=None, state=None, venom=None, family=None, india_only=True, lang=None, limit=20, offset=0):
    """Snakes matching the filters. q searches scientific names, old names and names in every language."""
    where, args = [], []
    if india_only:
        where.append("s.in_india = 1")
    if state:
        where.append("EXISTS (SELECT 1 FROM species_india_states x WHERE x.species_id = s.id AND x.state_code = ?)")
        args.append(state.upper())
    if venom:
        where.append("s.venom_status = ?")
        args.append(venom)
    if family:
        where.append("s.family = ?")
        args.append(family.capitalize())
    if q:
        like = f"%{norm(q).lower()}%"
        where.append("""(lower(s.scientific_name) LIKE ?
            OR EXISTS (SELECT 1 FROM synonyms y WHERE y.species_id = s.id AND lower(y.name) LIKE ?)
            OR EXISTS (SELECT 1 FROM vernacular_names v WHERE v.species_id = s.id
                       AND (lower(v.name) LIKE ? OR lower(coalesce(v.transliteration, '')) LIKE ?)))""")
        args += [like] * 4
    sql_where = (" WHERE " + " AND ".join(where)) if where else ""
    total = con.execute(f"SELECT count(*) FROM species s{sql_where}", args).fetchone()[0]
    # dangerous snakes first, then alphabetical
    order = """ ORDER BY CASE s.venom_status WHEN 'highly_venomous' THEN 0 WHEN 'venomous' THEN 1
               WHEN 'mildly_venomous' THEN 2 WHEN 'unknown' THEN 3 ELSE 4 END, s.scientific_name"""
    rows = con.execute(f"{SUMMARY_SQL}{sql_where}{order} LIMIT ? OFFSET ?", [*args, limit, offset]).fetchall()
    return {"total": total, "limit": limit, "offset": offset, "results": [_summary(con, r, lang) for r in rows]}


def find_species_id(con, key):
    """Accepts a slug ('naja-naja'), a scientific name ('Naja naja') or an old scientific name."""
    key = norm(key)
    r = con.execute("SELECT id FROM species WHERE slug = ? OR lower(scientific_name) = lower(?)",
                    (key.lower(), key.replace("-", " "))).fetchone()
    if r:
        return r[0]
    r = con.execute("SELECT species_id FROM synonyms WHERE lower(name) = lower(?)", (key.replace("-", " "),)).fetchone()
    return r[0] if r else None


def get_snake(con, key):
    sid = find_species_id(con, key)
    if sid is None:
        return None
    s = con.execute("SELECT * FROM species WHERE id = ?", (sid,)).fetchone()

    names = {}
    for r in con.execute("""SELECT v.lang, l.name AS language, v.name, v.transliteration, v.is_preferred, v.verified
                            FROM vernacular_names v LEFT JOIN languages l ON l.code = v.lang
                            WHERE v.species_id = ? ORDER BY v.lang, v.is_preferred DESC, v.id""", (sid,)):
        names.setdefault(r["lang"], {"language": r["language"], "names": []})["names"].append(
            {"name": r["name"], "transliteration": r["transliteration"],
             "preferred": bool(r["is_preferred"]), "verified": bool(r["verified"])})

    antivenoms = [dict(r) for r in con.execute(
        """SELECT a.product_name AS product, x.effectiveness, x.source FROM species_antivenoms x
           JOIN antivenoms a ON a.id = x.antivenom_id WHERE x.species_id = ?""", (sid,))]
    lookalikes = []
    for r in con.execute("""SELECT o.slug, o.scientific_name, k.how_to_tell_apart, o.venom_status, o.venom_verified,
                                   (SELECT name FROM vernacular_names v WHERE v.species_id = o.id AND v.lang = 'en'
                                    ORDER BY v.is_preferred DESC, v.id LIMIT 1) AS english_name
                            FROM lookalikes k JOIN species o ON o.id = k.lookalike_species_id
                            WHERE k.species_id = ?""", (sid,)):
        lookalikes.append({"slug": r["slug"], "scientific_name": r["scientific_name"],
                           "english_name": r["english_name"], "how_to_tell_apart": r["how_to_tell_apart"],
                           "venom": venom_block(r["venom_status"], r["venom_verified"])})

    countries = [dict(r) for r in con.execute(
        """SELECT c.code, c.name, x.status FROM species_countries x JOIN countries c ON c.code = x.country_code
           WHERE x.species_id = ? ORDER BY c.name""", (sid,))]
    states = [dict(r) for r in con.execute(
        """SELECT st.code, st.name, x.source FROM species_india_states x JOIN india_states st ON st.code = x.state_code
           WHERE x.species_id = ? ORDER BY st.name""", (sid,))]
    myths = [dict(r) for r in con.execute("SELECT myth, fact FROM myths WHERE species_id = ?", (sid,))]

    ids = {r["source"]: r["external_id"] for r in con.execute(
        "SELECT source, external_id FROM external_ids WHERE species_id = ?", (sid,))}
    links = {k: LINKS[k].format(v) for k, v in ids.items() if k in LINKS}
    genus, _, epithet = s["scientific_name"].partition(" ")
    links["reptile_database"] = f"https://reptile-database.reptarium.cz/species?genus={genus}&species={epithet}"
    if "iucn" in ids:  # link only; the Red List status itself is not stored (IUCN does not allow commercial use)
        links["iucn_red_list"] = f"https://www.iucnredlist.org/search?query={genus}%20{epithet}&searchType=species"

    cols = s.keys()
    status = s["venom_status"]
    first_aid, first_aid_general = s["first_aid_notes"], False
    if not first_aid:
        first_aid_general = True
        first_aid = GENERAL_FIRST_AID["probably_harmless" if status in ("likely_non_venomous", "non_venomous")
                                      else "dangerous"]
    who = s["medically_important"]
    who_text = WHO_TEXT.get(who) if who else (
        "Not on WHO's 2010 list of medically important snakes for South-East Asia" if s["in_india"] else None)
    antivenom_note = None
    if not antivenoms and s["in_india"] and status in ("highly_venomous", "venomous"):
        antivenom_note = INDIA_ASV_NOTE
    month_counts = _json(s["gbif_month_counts"]) if "gbif_month_counts" in cols else None

    return {
        "slug": s["slug"],
        "scientific_name": s["scientific_name"],
        "author": s["author"],
        "year_described": s["year_described"],
        "family": s["family"],
        "subfamily": s["subfamily"],
        "names": names,
        "venom": {
            **venom_block(s["venom_status"], s["venom_verified"]),
            "fang_type": s["fang_type"],
            "note": s["venom_note"],
            "venom_types": _json(s["venom_types"]),
            "who_medical_category": who,
            "who_medical_category_text": who_text,
            "big_four": bool(s["is_big_four"]),
            "bite_symptoms": s["bite_symptoms"],
            "first_aid": first_aid,
            "first_aid_is_general": first_aid_general,  # True = general snakebite advice, not specific to this snake
            "first_aid_source": FIRST_AID_SOURCE if first_aid_general else None,
            "antivenoms": antivenoms,
            "antivenom_note": antivenom_note,
            "antivenom_note_source": INDIA_ASV_SOURCE if antivenom_note else None,
        },
        "identify": {
            "key_features": s["key_features"],
            "max_length_cm": s["max_length_cm"],
            "colours": _json(s["colors"]),
            "pattern": s["pattern"],
            "pupil_shape": s["pupil_shape"],
            "scale_texture": s["scale_texture"],
            "lookalikes": lookalikes,
        },
        "life": {
            "activity": s["activity"],
            "lifestyle": _json(s["lifestyle"]),
            "habitats": _json(s["habitats"]),
            "diet": _json(s["diet"]),
            "reproduction": s["reproduction"],
            "clutch_size": [s["clutch_size_min"], s["clutch_size_max"]] if s["clutch_size_min"] else None,
            "temperament": s["temperament"],
            "foraging_mode": s["foraging_mode"],
            "biome": s["biome"],
            "elevation_m": [s["elevation_min_m"], s["elevation_max_m"]] if s["elevation_max_m"] else None,
        },
        "where": {
            "countries": countries,
            "india": {
                "found_in_india": bool(s["in_india"]),
                "endemic_to_india": bool(s["india_endemic"]),
                "on_official_checklist": bool(s["in_zsi_checklist"]),
                "states": states,
            },
            "records_by_month": month_counts,  # Jan..Dec: when people FOUND it (GBIF), not a confirmed active season
            "active_months": _json(s["season_active"]),
            "active_months_source": ("gbif: months most often recorded, not a confirmed active season"
                                     if _json(s["trait_sources"] or "{}").get("season_active") == "gbif"
                                     else ("species_facts" if s["season_active"] else None)),
        },
        "safety": {
            "seen_near_homes": s["seen_near_homes"],
            "rescue_advice": s["rescue_advice"],
        },
        "law": {
            "india_wildlife_act_schedule": s["india_wpa_schedule"],
            "cites_appendix": s["cites_appendix"],
        },
        "myths": myths,
        "links": links,
        "sources": {
            "facts": s["facts_sources"],
            "traits": _json(s["trait_sources"]),
            "venom_status": s["venom_status_source"],
        },
        "facts_expert_verified": bool(s["facts_verified"]),
        "completeness": s["completeness_score"],
    }


def list_states(con):
    return [dict(r) for r in con.execute(
        """SELECT st.code, st.name, st.is_union_territory,
                  (SELECT count(*) FROM species_india_states x JOIN species s ON s.id = x.species_id
                   WHERE x.state_code = st.code AND s.in_india = 1) AS snake_count
           FROM india_states st ORDER BY st.name""")]


def list_languages(con):
    return [dict(r) for r in con.execute(
        """SELECT l.code, l.name, l.native_name, l.is_indian,
                  (SELECT count(DISTINCT species_id) FROM vernacular_names v WHERE v.lang = l.code) AS snakes_with_names
           FROM languages l ORDER BY l.is_indian DESC, l.name""")]


def general_myths(con):
    return [dict(r) for r in con.execute("SELECT myth, fact FROM myths WHERE species_id IS NULL")]


def credits(con):
    return [dict(r) for r in con.execute(
        "SELECT key, title, url, license, credit_line FROM sources ORDER BY id")]


def stats(con):
    q = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
    return {
        "species_worldwide": q("SELECT count(*) FROM species"),
        "species_in_india": q("SELECT count(*) FROM species WHERE in_india = 1"),
        "indian_species_with_local_names": q(
            """SELECT count(DISTINCT v.species_id) FROM vernacular_names v JOIN languages l ON l.code = v.lang
               JOIN species s ON s.id = v.species_id WHERE l.is_indian = 1 AND s.in_india = 1"""),
    }
