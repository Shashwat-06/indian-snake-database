"""
Step 2: create snakes.db from schema.sql and load the parsed Reptile Database records.

Venom status is filled with cautious FAMILY-LEVEL defaults and marked venom_verified = 0.
An expert must review every entry before the app shows it to anyone.

Usage: python3 02_build_db.py <parsed_json> <schema.sql> <out.db>
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from geo import COUNTRIES, INDIA_STATES  # noqa: E402
from common import COMPLETENESS_SQL, PREFERRED_SQL  # noqa: E402

PARSED, SCHEMA, DB = (Path(p) for p in sys.argv[1:4])

# ---------------- reference data ----------------
LANGUAGES = [
    # code, English name, native name, script, is_indian
    ("hi", "Hindi", "हिन्दी", "Devanagari", 1), ("bn", "Bengali", "বাংলা", "Bengali", 1),
    ("ta", "Tamil", "தமிழ்", "Tamil", 1), ("te", "Telugu", "తెలుగు", "Telugu", 1),
    ("mr", "Marathi", "मराठी", "Devanagari", 1), ("kn", "Kannada", "ಕನ್ನಡ", "Kannada", 1),
    ("ml", "Malayalam", "മലയാളം", "Malayalam", 1), ("gu", "Gujarati", "ગુજરાતી", "Gujarati", 1),
    ("pa", "Punjabi", "ਪੰਜਾਬੀ", "Gurmukhi", 1), ("or", "Odia", "ଓଡ଼ିଆ", "Odia", 1),
    ("as", "Assamese", "অসমীয়া", "Bengali", 1), ("ur", "Urdu", "اردو", "Arabic", 1),
    ("ne", "Nepali", "नेपाली", "Devanagari", 1), ("kok", "Konkani", "कोंकणी", "Devanagari", 1),
    ("mni", "Manipuri (Meitei)", "ꯃꯤꯇꯩꯂꯣꯟ", "Meitei", 1), ("sat", "Santali", "ᱥᱟᱱᱛᱟᱲᱤ", "Ol Chiki", 1),
    ("ks", "Kashmiri", "کٲشُر", "Arabic", 1), ("sd", "Sindhi", "سنڌي", "Arabic", 1),
    ("mai", "Maithili", "मैथिली", "Devanagari", 1), ("doi", "Dogri", "डोगरी", "Devanagari", 1),
    ("brx", "Bodo", "बड़ो", "Devanagari", 1), ("sa", "Sanskrit", "संस्कृतम्", "Devanagari", 1),
    ("tcy", "Tulu", "ತುಳು", "Kannada", 1), ("lus", "Mizo", "Mizo ṭawng", "Latin", 1),
    ("kha", "Khasi", "Ka Ktien Khasi", "Latin", 1), ("bho", "Bhojpuri", "भोजपुरी", "Devanagari", 1),
    ("en", "English", "English", "Latin", 0), ("de", "German", "Deutsch", "Latin", 0),
    ("es", "Spanish", "Español", "Latin", 0), ("fr", "French", "Français", "Latin", 0),
    ("nl", "Dutch", "Nederlands", "Latin", 0), ("pt", "Portuguese", "Português", "Latin", 0),
    ("vi", "Vietnamese", "Tiếng Việt", "Latin", 0), ("zh", "Chinese", "中文", "Han", 0),
    ("ru", "Russian", "Русский", "Cyrillic", 0), ("hr", "Croatian", "Hrvatski", "Latin", 0),
    ("fa", "Persian", "فارسی", "Arabic", 0), ("th", "Thai", "ไทย", "Thai", 0),
    ("si", "Sinhala", "සිංහල", "Sinhala", 0), ("id", "Indonesian", "Bahasa Indonesia", "Latin", 0),
    ("ms", "Malay", "Bahasa Melayu", "Latin", 0), ("ja", "Japanese", "日本語", "Japanese", 0),
    ("ko", "Korean", "한국어", "Hangul", 0), ("ar", "Arabic", "العربية", "Arabic", 0),
    ("tr", "Turkish", "Türkçe", "Latin", 0), ("el", "Greek", "Ελληνικά", "Greek", 0),
    ("it", "Italian", "Italiano", "Latin", 0), ("hu", "Hungarian", "Magyar", "Latin", 0),
    ("cs", "Czech", "Čeština", "Latin", 0), ("pl", "Polish", "Polski", "Latin", 0),
    ("sv", "Swedish", "Svenska", "Latin", 0), ("da", "Danish", "Dansk", "Latin", 0),
    ("my", "Burmese", "မြန်မာ", "Myanmar", 0), ("km", "Khmer", "ខ្មែរ", "Khmer", 0),
    ("lo", "Lao", "ລາວ", "Lao", 0), ("af", "Afrikaans", "Afrikaans", "Latin", 0),
    ("sw", "Swahili", "Kiswahili", "Latin", 0), ("he", "Hebrew", "עברית", "Hebrew", 0),
    ("uk", "Ukrainian", "Українська", "Cyrillic", 0), ("ro", "Romanian", "Română", "Latin", 0),
    ("bg", "Bulgarian", "Български", "Cyrillic", 0), ("sr", "Serbian", "Српски", "Cyrillic", 0),
    ("sl", "Slovenian", "Slovenščina", "Latin", 0), ("sk", "Slovak", "Slovenčina", "Latin", 0),
    ("fi", "Finnish", "Suomi", "Latin", 0), ("no", "Norwegian", "Norsk", "Latin", 0),
    ("ca", "Catalan", "Català", "Latin", 0),
]
UNION_TERRITORIES = {"AN", "CH", "DH", "DL", "JK", "LA", "LD", "PY"}

# Family-level defaults. Deliberately cautious: we never default anything to 'non_venomous'.
FAMILY_VENOM = {
    "Elapidae": ("venomous", "front_fixed"),
    "Viperidae": ("venomous", "front_hinged"),
    "Atractaspididae": ("venomous", None),
    "Homalopsidae": ("mildly_venomous", "rear"),
    "Psammophiidae": ("mildly_venomous", "rear"),
    # families with no venom apparatus
    **{f: ("likely_non_venomous", "none") for f in [
        "Typhlopidae", "Leptotyphlopidae", "Gerrhopilidae", "Anomalepididae", "Xenotyphlopidae",
        "Uropeltidae", "Cylindrophiidae", "Anomochilidae", "Pythonidae", "Boidae", "Tropidophiidae",
        "Xenopeltidae", "Loxocemidae", "Aniliidae", "Bolyeriidae", "Acrochordidae", "Xenophidiidae",
        "Pareidae", "Xenodermidae"]},
}
BIG_FOUR = {  # India's 'Big Four': responsible for most snakebite deaths
    "Naja naja": ["neurotoxic", "cytotoxic"],
    "Bungarus caeruleus": ["neurotoxic"],
    "Daboia russelii": ["hemotoxic"],
    "Echis carinatus": ["hemotoxic"],
}
GENERAL_MYTHS = [  # (myth, fact) about snakes in general
    ("Snakes drink milk.",
     "Snakes are reptiles and cannot digest milk. Snakes forced to drink milk at festivals often get sick or die."),
    ("Snakes remember faces and take revenge.",
     "Snakes cannot recognise people or plan revenge. They bite only to defend themselves."),
    ("All snakes are venomous.",
     "Most snakes are harmless. In India, only about 60 of the 300+ species are venomous, and a few cause most serious bites."),
    ("You should cut the bite, suck out the venom or tie a tight tourniquet.",
     "These make things worse. Keep the person calm and still, remove rings and tight items, and go to a hospital that has antivenom immediately."),
    ("A healer, herbs or a 'snake stone' can cure a venomous bite.",
     "Only antivenom, given in a hospital, treats venomous snakebite. Delays to visit healers cost lives."),
    ("The sand boa has two heads.",
     "The red sand boa has a thick, blunt tail that looks like a head. It is harmless and protected by law in India."),
]
SOURCES = [
    ("reptile_db_2026_10", "The Reptile Database: species checklist, 1 Oct 2026",
     "http://www.reptile-database.org/data/", "CC BY 4.0",
     "Taxonomy data: The Reptile Database (Uetz, P., Freed, P., Aguilar, R., Reyes, F., Kudera, J. & Hošek, J., eds.), reptile-database.org"),
    ("reptile_db_synonyms_2026_06", "The Reptile Database: synonyms list, June 2026",
     "http://www.reptile-database.org/data/", "CC BY 4.0", None),
    ("reptile_db_dump_2020_04", "Uetz, Peter (2023). Reptile Database data dump 2020-04. figshare. Dataset.",
     "https://doi.org/10.6084/m9.figshare.22639438.v1", "CC BY 4.0",
     "Uetz, P., Freed, P, Aguilar, R., Reyes, F. & Hošek, J. (eds.) (2020) The Reptile Database, http://www.reptile-database.org, accessed May 2020"),
]


# Antivenom coverage. Only links that a published source states are added; no link = not known.
SRC_BIG4_ASV = ("Senji Laxme et al. 2019, PLoS Negl Trop Dis 13(12): e0007899, doi:10.1371/journal.pntd.0007899 "
                "(Indian polyvalent antivenom is produced against the 'big four'); "
                "MoHFW Standard Treatment Guidelines: Management of Snakebite 2016")
SRC_HYPNALE_ASV = ("Khochare et al. 2023, Int J Mol Sci 24(11): 9516, doi:10.3390/ijms24119516 "
                   "(preclinical, mice: Indian polyvalent antivenom did not protect against lethal H. hypnale venom "
                   "and did not stop its haemorrhage or necrosis)")
ANTIVENOM_LINKS = [  # (scientific_name, effectiveness, source)
    ("Naja naja", "specific", SRC_BIG4_ASV),
    ("Bungarus caeruleus", "specific", SRC_BIG4_ASV),
    ("Daboia russelii", "specific", SRC_BIG4_ASV),
    ("Echis carinatus", "specific", SRC_BIG4_ASV),
    ("Hypnale hypnale", "not_effective", SRC_HYPNALE_ASV),
]


def load_antivenoms(con):
    con.execute("INSERT INTO antivenoms (id, product_name, manufacturer, country_code, is_polyvalent) "
                "VALUES (1, 'Indian polyvalent anti-snake venom (ASV)', NULL, 'IN', 1)")
    for sci, eff, src in ANTIVENOM_LINKS:
        sid = con.execute("SELECT id FROM species WHERE scientific_name=?", (sci,)).fetchone()
        assert sid, f"antivenom link: {sci} not in database"
        con.execute("INSERT INTO species_antivenoms VALUES (?,1,?,?)", (sid[0], eff, src))
    print("  antivenom links:", len(ANTIVENOM_LINKS))


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")




DANGER = {"unknown": 0, "likely_non_venomous": 1, "non_venomous": 1, "mildly_venomous": 2,
          "venomous": 3, "highly_venomous": 4}


def apply_genus_rules(con, path):
    """data/curated/venom_genus_rules.csv: researched venom status per genus (more specific than family).
    If a rule and The Reptile Database disagree, keep the MORE dangerous label (safety first)."""
    import csv
    if not path.exists():
        return
    changed = 0
    with path.open(encoding="utf-8") as fh:
        for rule in csv.DictReader(fh):
            if not (rule.get("venom_status") or "").strip():
                continue  # genus listed but not filled yet (no source) -> its snakes stay as they are
            for sid, current, source in con.execute(
                    "SELECT id, venom_status, venom_status_source FROM species WHERE genus=?", (rule["genus"],)).fetchall():
                if source in ("expert", "well_known"):
                    continue  # never overwrite checked entries or the Big Four
                new = rule["venom_status"]
                if source == "reptile_db_flag" and DANGER[current] > DANGER[new]:
                    new = current
                con.execute("UPDATE species SET venom_status=?, venom_status_source='genus_rule', fang_type=?, venom_note=? "
                            "WHERE id=?", (new, rule["fang_type"] or None, rule["note"] or None, sid))
                changed += 1
    print("  venom genus rules applied to species:", changed)


def load_worklist(con, path, known_langs):
    """data/curated/india_names_worklist.csv: THE names file. One row per Indian snake, one column per language.
    A cell can hold several names separated by ';', and 'name|how it sounds' gives the transliteration.
    Names already in the database keep their original source; new ones are marked 'worklist'."""
    import csv
    if not path.exists():
        return
    added = 0
    with path.open(encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        lang_cols = {c: re.search(r"\((\w+)\)\s*$", c).group(1) for c in reader.fieldnames if re.search(r"\((\w+)\)\s*$", c)}
        lang_cols["english_name"] = "en"
        for row in reader:
            sid = con.execute("SELECT id FROM species WHERE scientific_name=?", (row["scientific_name"].strip(),)).fetchone()
            if not sid:
                print("  worklist: unknown snake skipped:", row["scientific_name"])
                continue
            for col, lang in lang_cols.items():
                if lang not in known_langs:
                    continue
                for part in (row.get(col) or "").split(";"):
                    name, _, translit = (x.strip() for x in part.partition("|"))
                    if not name:
                        continue
                    cur = con.execute(
                        "INSERT INTO vernacular_names (species_id,name,transliteration,lang,is_preferred,source,verified) "
                        "VALUES (?,?,?,?,0,'worklist',0) ON CONFLICT(species_id,name,lang) DO UPDATE SET "
                        "transliteration=COALESCE(excluded.transliteration, transliteration)",
                        (sid[0], name, translit or None, lang))
                    added += cur.rowcount
    print(f"  worklist names loaded: {added}")


def set_preferred_names(con):
    """One preferred name per snake per language: verified first, then species_facts.csv, then the earliest."""
    for sql in PREFERRED_SQL:
        con.execute(sql)


def load_species_facts(con, path):
    """data/curated/species_facts.csv: researched facts for Indian snakes, one row per snake.
    Columns english_name, family, venom_status are only shown for context and are not read back."""
    import csv
    if not path.exists():
        return
    TEXT = ["bite_symptoms", "first_aid_notes", "key_features", "scale_texture", "temperament",
            "seen_near_homes", "rescue_advice", "india_wpa_schedule", "cites_appendix"]
    TRAIT_TEXT = ["pattern", "pupil_shape", "fang_type", "activity", "reproduction", "foraging_mode", "biome"]
    TRAIT_NUM = ["max_length_cm", "clutch_size_min", "clutch_size_max",
                 "elevation_min_m", "elevation_max_m"]
    TRAIT_LIST = ["colors", "lifestyle", "habitats", "diet"]
    n = 0
    with path.open(encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            sci = row["scientific_name"].strip()
            r = con.execute("SELECT id FROM species WHERE scientific_name=?", (sci,)).fetchone() or \
                con.execute("SELECT species_id FROM synonyms WHERE name=?", (sci,)).fetchone()
            if not r:
                print("  facts: unknown snake skipped:", sci)
                continue
            sid = r[0]
            filled = {k: row[k].strip() for k in TEXT if (row.get(k) or "").strip()}
            if (row.get("medically_important") or "").strip():
                filled["medically_important"] = int(row["medically_important"])
            if (row.get("venom_types") or "").strip():
                filled["venom_types"] = json.dumps([v.strip() for v in row["venom_types"].split(";") if v.strip()])
            if (row.get("season_active") or "").strip():
                lo, _, hi = row["season_active"].partition("-")
                lo, hi = int(lo), int(hi or lo)
                filled["season_active"] = json.dumps([((m - 1) % 12) + 1 for m in range(lo, hi + (12 if hi < lo else 0) + 1)])
            # biology fields that the datasets (step 6) also fill: a value typed here wins, and step 6 leaves it alone
            trait_src = {}
            for k in TRAIT_TEXT:
                if (row.get(k) or "").strip():
                    filled[k] = row[k].strip(); trait_src[k] = "facts"
            for k in TRAIT_NUM:
                if (row.get(k) or "").strip():
                    filled[k] = float(row[k]); trait_src[k] = "facts"
            for k in TRAIT_LIST:
                if (row.get(k) or "").strip():
                    filled[k] = json.dumps([x.strip().lower() for x in row[k].split(";") if x.strip()])
                    trait_src[k] = "facts"
            if trait_src:
                old = con.execute("SELECT trait_sources FROM species WHERE id=?", (sid,)).fetchone()[0]
                filled["trait_sources"] = json.dumps({**json.loads(old or "{}"), **trait_src})
            if not filled and not any((row.get(k) or "").strip() for k in ("preferred_english_name", "lookalikes", "india_states")):
                continue
            filled["facts_sources"] = (row.get("sources") or "").strip() or None
            filled["facts_verified"] = int((row.get("verified") or "0").strip() == "1")
            filled["facts_verified_by"] = (row.get("verified_by") or "").strip() or None
            sets = ", ".join(f"{k}=?" for k in filled)
            con.execute(f"UPDATE species SET {sets} WHERE id=?", [*filled.values(), sid])

            pen = (row.get("preferred_english_name") or "").strip()
            if pen:
                con.execute("INSERT INTO vernacular_names (species_id,name,lang,is_preferred,source,verified) "
                            "VALUES (?,?,'en',0,'facts',0) ON CONFLICT(species_id,name,lang) DO UPDATE SET source='facts'",
                            (sid, pen))
            for item in (row.get("lookalikes") or "").split("|"):
                name, _, how = item.partition(":")
                other = con.execute("SELECT id FROM species WHERE scientific_name=?", (name.strip(),)).fetchone()
                if name.strip() and other:
                    con.execute("INSERT OR REPLACE INTO lookalikes VALUES (?,?,?)", (sid, other[0], how.strip() or None))
                elif name.strip():
                    print("  facts: lookalike not found:", sci, "->", name.strip())
            states = [x for x in re.split(r"[\s,;]+", row.get("india_states") or "") if x]
            if states:  # replaces the state list, and makes sure India is a native country
                con.execute("DELETE FROM species_india_states WHERE species_id=?", (sid,))
                con.executemany("INSERT INTO species_india_states VALUES (?,?,'facts',0)", [(sid, st) for st in states])
                con.execute("INSERT OR IGNORE INTO species_countries VALUES (?, 'IN', 'native', 'facts')", (sid,))
                con.execute("UPDATE species SET in_india=1 WHERE id=?", (sid,))
            n += 1
    print(f"  species facts loaded: {n} snakes")


def main():
    records = json.loads(PARSED.read_text())
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA.read_text())

    con.executemany("INSERT INTO countries VALUES (?,?)", [(c, n) for n, (c, _) in COUNTRIES.items()])
    con.executemany("INSERT INTO india_states VALUES (?,?,?)",
                    [(c, n, int(c in UNION_TERRITORIES)) for n, (c, _) in INDIA_STATES.items()])
    con.executemany("INSERT INTO languages VALUES (?,?,?,?,?)", LANGUAGES)
    con.executemany("INSERT INTO sources (key,title,url,license,credit_line,accessed) VALUES (?,?,?,?,?,date('now'))",
                    SOURCES)
    known_langs = {l[0] for l in LANGUAGES}
    indian_langs = {l[0] for l in LANGUAGES if l[4]}

    for r in records:
        venom, fang = FAMILY_VENOM.get(r["family"], ("unknown", None))
        venom_src = "family_rule" if venom != "unknown" else None
        flag = r["venom_flag_rdb"]
        if flag == "rdb_venomous" and venom in ("unknown", "mildly_venomous", "likely_non_venomous"):
            venom, venom_src = "venomous", "reptile_db_flag"
        elif flag == "rdb_mildly_venomous" and venom in ("unknown", "likely_non_venomous"):
            venom, venom_src = "mildly_venomous", "reptile_db_flag"
        venom_types, big4 = None, 0
        if r["scientific_name"] in BIG_FOUR:
            venom, venom_src, big4 = "highly_venomous", "well_known", 1
            venom_types = json.dumps(BIG_FOUR[r["scientific_name"]])

        row = dict(
            slug=slugify(r["scientific_name"]), scientific_name=r["scientific_name"], genus=r["genus"],
            species_epithet=r["species_epithet"], author=r["author"], year_described=r["year_described"],
            family=r["family"], subfamily=r["subfamily"], is_type_species=int(r["is_type_species"]),
            venom_status=venom, venom_status_source=venom_src, venom_verified=0, is_big_four=big4,
            venom_types=venom_types, fang_type=fang, reproduction=r["reproduction"],
            elevation_min_m=r["elevation_min_m"], elevation_max_m=r["elevation_max_m"],
            in_india=int("IN" in r["countries"]), reptile_db_photo_count=r["reptile_db_photo_count"],
            recent_change=r["recent_change"],
        )
        cols = ",".join(row)
        cur = con.execute(f"INSERT INTO species ({cols}) VALUES ({','.join('?' * len(row))})", list(row.values()))
        sid = cur.lastrowid

        con.execute("INSERT INTO external_ids VALUES (?,?,?)", (sid, "reptile_db", str(r["reptile_db_id"])))
        con.executemany("INSERT OR IGNORE INTO synonyms VALUES (?,?)", [(sid, s) for s in r["synonyms"]])
        sub_names = {}
        for n in r["subspecies_common_names"]:
            sub_names.setdefault(n["subspecies"], n["name"])
        for ss in r["subspecies"]:
            epithet = ss.split()[2] if len(ss.split()) > 2 else None
            con.execute("INSERT INTO subspecies (species_id,name,common_name) VALUES (?,?,?)",
                        (sid, ss, sub_names.get(epithet)))

        n_en = n_ind = 0
        first_en = True
        for n in r["common_names"]:
            if n["lang"] not in known_langs:
                continue
            con.execute(
                "INSERT OR IGNORE INTO vernacular_names (species_id,name,lang,is_preferred,source,verified) "
                "VALUES (?,?,?,?,?,0)",
                (sid, n["name"], n["lang"], int(n["lang"] == "en" and first_en), "reptile_db"))
            if n["lang"] == "en":
                n_en += 1
                first_en = False
            if n["lang"] in indian_langs:
                n_ind += 1

        for c in r["countries"]:
            con.execute("INSERT OR IGNORE INTO species_countries VALUES (?,?,'native','reptile_db_dump_2020_04')", (sid, c))
        for c in r["introduced_countries"]:
            con.execute("INSERT OR IGNORE INTO species_countries VALUES (?,?,'introduced','reptile_db_dump_2020_04')", (sid, c))
        for st in r["india_states"]:
            con.execute("INSERT OR IGNORE INTO species_india_states VALUES (?,?,'reptile_db_dump_2020_04',0)", (sid, st))
        if r["distribution_text"]:
            con.execute("INSERT INTO curation_notes (species_id,source,note_type,text) VALUES (?,?,?,?)",
                        (sid, "reptile_db_dump_2020_04", "distribution_text", r["distribution_text"]))
        if not r["matched_2020_record"]:
            con.execute("INSERT INTO curation_notes (species_id,source,note_type,text) VALUES (?,?,?,?)",
                        (sid, "build", "todo", "New or renamed since 2020: countries and common names still needed."))


    apply_genus_rules(con, PARSED.parent.parent / "curated" / "venom_genus_rules.csv")
    load_worklist(con, PARSED.parent.parent / "curated" / "india_names_worklist.csv", known_langs)
    load_species_facts(con, PARSED.parent.parent / "curated" / "species_facts.csv")
    set_preferred_names(con)
    load_antivenoms(con)

    con.executemany("INSERT INTO myths (species_id,myth,fact,lang) VALUES (NULL,?,?,'en')", GENERAL_MYTHS)
    # the sand boa myth belongs to a species too
    con.execute("UPDATE myths SET species_id=(SELECT id FROM species WHERE scientific_name='Eryx johnii') "
                "WHERE myth LIKE '%sand boa%'")
    con.execute(COMPLETENESS_SQL)
    con.commit()
    con.close()
    print("built", DB)


if __name__ == "__main__":
    main()
