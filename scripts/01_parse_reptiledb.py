"""
Step 1: turn the Reptile Database downloads into one clean JSON record per snake species.

Inputs (pass the folder that holds them):
  reptile_checklist_2026_10.xlsx           current list of species (names, authors, families)
  reptile_synonyms_2026_06.xlsx            old name -> current name
  reptile_database_2020_04/reptile_database_2020_04.txt   full 2020 dump (UTF-16, tab separated)

We keep FACTS only: names, classification, countries, Indian states, elevation range,
reproduction mode and the "venomous" flag. Descriptive prose (diagnosis, comments,
etymology) is NOT copied.

Usage: python3 01_parse_reptiledb.py <input_dir> <output_json>
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).parent))
from geo import COUNTRIES, INDIA_STATES  # noqa: E402

IN_DIR = Path(sys.argv[1])
OUT = Path(sys.argv[2])

# Reptile Database language prefixes -> ISO 639-1 codes
LANG = {
    "E": "en", "English": "en", "G": "de", "German": "de", "S": "es", "Spanish": "es", "F": "fr", "French": "fr",
    "D": "nl", "NL": "nl", "Dutch": "nl", "V": "vi", "Vietnamese": "vi", "Chinese": "zh", "Russian": "ru",
    "Croatian": "hr", "Farsi": "fa", "Thai": "th", "Sinhala": "si", "Indonesian": "id", "Portuguese": "pt",
    "Tamil": "ta", "Hindi": "hi", "Mizo": "lus", "Malayalam": "ml", "Bengali": "bn", "Marathi": "mr",
    "Kannada": "kn", "Telugu": "te", "Gujarati": "gu", "Japanese": "ja", "Korean": "ko", "Malay": "ms",
    "Arabic": "ar", "Turkish": "tr", "Greek": "el", "Italian": "it", "Hungarian": "hu", "Czech": "cs",
    "Polish": "pl", "Swedish": "sv", "Danish": "da", "Burmese": "my", "Khmer": "km", "Lao": "lo", "Nepali": "ne",
    "Afrikaans": "af", "Swahili": "sw", "Hebrew": "he", "Ukrainian": "uk", "Romanian": "ro", "Bulgarian": "bg",
    "Serbian": "sr", "Slovenian": "sl", "Slovak": "sk", "Finnish": "fi", "Norwegian": "no", "Catalan": "ca",
}


def clean(s):
    return (s or "").replace("\x1d", "").replace("\x0b", "\n").strip()


def build_matcher(table, extra=None):
    """Return a list of (regex, key) sorted longest-first so 'Papua New Guinea' wins over 'Guinea'."""
    pairs = []
    for name, (code, aliases) in table.items():
        for n in [name] + aliases:
            pairs.append((n, code))
    for n, code in (extra or []):
        pairs.append((n, code))
    pairs.sort(key=lambda p: -len(p[0]))
    return [(re.compile(r"(?<![A-Za-z])" + re.escape(n) + r"(?![A-Za-z])"), code) for n, code in pairs]


COUNTRY_RX = [(rx, c) for rx, c in build_matcher(COUNTRIES) if rx.pattern != r"(?<![A-Za-z])Georgia(?![A-Za-z])"]
STATE_RX = build_matcher(INDIA_STATES)
GEORGIA_RX = re.compile(r"(?<![A-Za-z])Georgia(?![A-Za-z])")
CAUCASUS_HINT = re.compile(r"Caucasus|Armenia|Azerbaijan|Transcaucasia|Abkhazia")


def find_codes(text, matchers):
    found, t = [], text
    for rx, code in matchers:
        if rx.search(t):
            if code not in found:
                found.append(code)
            t = rx.sub(" " * 3, t)  # mask so shorter names cannot match inside it
    return found


def distribution_part(text):
    """Distribution text before 'Type locality' (type localities describe one specimen, not the range)."""
    return re.split(r"Type locality", text, maxsplit=1)[0]


def india_segments(dist):
    """Text inside the parentheses that follow 'India', e.g. 'India (Kerala, Tamil Nadu)'."""
    segs = []
    for m in re.finditer(r"India\s*\(", dist):
        depth, i = 1, m.end()
        while i < len(dist) and depth:
            depth += {"(": 1, ")": -1}.get(dist[i], 0)
            i += 1
        segs.append(dist[m.end(): i - 1])
    # islands are often listed on their own
    for m in re.finditer(r"Andaman(?! Sea)[^,;\n]*|Nicobar[^,;\n]*|Lakshadweep", dist):
        segs.append(m.group(0))
    return " ; ".join(segs)


def parse_elevation(dist):
    m = re.search(r"elevation[^0-9\n]{0,25}?(\d[\d,.]*)\s*(?:-|–|to)\s*(\d[\d,.]*)\s*m\b", dist, re.I)
    if m:
        lo, hi = (int(float(x.replace(",", ""))) for x in m.groups())
        if lo <= hi < 6000:
            return lo, hi
    m = re.search(r"elevation[^0-9\n]{0,25}?(\d[\d,.]*)\s*m\b", dist, re.I)
    if m:
        v = int(float(m.group(1).replace(",", "")))
        if v < 6000:
            # "up to 1500 m" gives only a maximum
            return (None, v) if re.search(r"up to|below|under|<", m.group(0), re.I) else (v, v)
    return None, None


def parse_common_names(text):
    """'E: Spectacled Cobra, Indian Cobra\\nG: Brillenschlange' -> [{name, lang}]. Subspecies lines are kept apart."""
    names, sub = [], []
    for line in clean(text).split("\n"):
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^([^:]{1,30}):\s*(.+)$", line)
        prefix, rest = (m.group(1).strip(), m.group(2)) if m else ("E", line)
        if prefix in LANG:
            for n in re.split(r",\s*|;\s*", rest):
                n = n.strip(" .")
                tag = re.search(r"\[(\w+)\]", n)  # 'Sindh Saw-scaled Viper [sochureki]' is a subspecies name
                if tag:
                    sub.append({"subspecies": tag.group(1), "name": n[:tag.start()].strip(), "lang": LANG[prefix]})
                elif len(n) > 1:
                    names.append({"name": n, "lang": LANG[prefix]})
        elif prefix[:1].islower():  # e.g. 'elegans: Eastern Glossy Snake' -> subspecies name
            for n in re.split(r",\s*", re.sub(r"^E:\s*", "", rest)):
                if len(n.strip()) > 1:
                    sub.append({"subspecies": prefix, "name": n.strip(" ."), "lang": "en"})
    return names, sub


def parse_reproduction(text):
    t = clean(text).lower()
    if not t:
        return None
    ovi, vivi = "oviparous" in t, "viviparous" in t
    if "ovoviviparous" in t or "ovo-" in t:
        return "ovoviviparous"
    if ovi and not re.search(r"(?<!o)viviparous", t.replace("oviparous", "")):
        return "oviparous"
    if vivi and not ovi:
        return "viviparous"
    if ovi and vivi:
        return "both"
    return None


def parse_venom_flag(comments):
    t = clean(comments).lower()
    if re.search(r"\bnot venomous\b|\bnon-?venomous\b|\bharmless\b", t) and "venomous!" not in t:
        return "rdb_says_not_venomous"
    if "mildly venomous" in t or "weakly venomous" in t or "rear-fanged" in t or "rear fanged" in t:
        return "rdb_mildly_venomous"
    if "venomous" in t:
        return "rdb_venomous"
    return None


def higher_taxa(text):
    """'Elapidae (Hydrophiinae), Colubroidea, ...' -> family, subfamily"""
    first = text.split(",")[0].strip()
    m = re.match(r"([A-Za-z]+)\s*(?:\(([A-Za-z]+)\))?", first)
    return (m.group(1), m.group(2)) if m else (None, None)


# ---------- 1. current checklist ----------
wb = openpyxl.load_workbook(IN_DIR / "reptile_checklist_2026_10.xlsx", read_only=True)
rows = list(wb.worksheets[0].iter_rows(values_only=True))
hdr = rows[0]
species = {}
for r in rows[1:]:
    rec = dict(zip(hdr, r))
    if rec.get("order") != "Serpentes":
        continue
    name = rec["Species"].strip()
    species[name] = {
        "scientific_name": name,
        "genus": name.split()[0],
        "species_epithet": name.split()[1] if len(name.split()) > 1 else None,
        "author": (rec["Author"] or "").strip() or None,
        "year_described": int(rec["Year"]) if str(rec["Year"] or "").isdigit() else None,
        "family": rec["Family"],
        "subfamily": None,
        "reptile_db_id": rec["sp_id"],
        "reptile_db_photo_count": rec["photos_rdb"] or 0,
        "is_type_species": bool(rec.get("type_species")),
        "recent_change": rec.get("change"),
        "synonyms": [],
        "subspecies": [],
        "common_names": [],
        "subspecies_common_names": [],
        "countries": [],             # native range
        "introduced_countries": [],  # established outside native range
        "india_states": [],
        "elevation_min_m": None,
        "elevation_max_m": None,
        "reproduction": None,
        "venom_flag_rdb": None,
        "distribution_text": None,  # kept for internal curation only, not for publishing
        "matched_2020_record": None,
    }
print("snakes in Oct 2026 checklist:", len(species))

# ---------- 2. synonyms ----------
# One old name can point to several current species (2,000 cases), so keep ALL candidates.
wb = openpyxl.load_workbook(IN_DIR / "reptile_synonyms_2026_06.xlsx", read_only=True)
syn_candidates = defaultdict(list)
for syn, cur, *_ in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
    if not syn or not cur:
        continue
    syn, cur = syn.strip(), " ".join(cur.strip().split()[:2])  # 'Trimeresurus sabahi fucatus' -> species level
    if cur in species:
        if cur not in syn_candidates[syn]:
            syn_candidates[syn].append(cur)
        if syn != cur and syn not in species[cur]["synonyms"]:
            species[cur]["synonyms"].append(syn)
# The Oct 2026 release moved whole genera (e.g. Anilios -> Ramphotyphlops, Lycodon -> Dinodon) after the
# synonyms file was made; the 'changes this release' sheet says the old genus. These take priority.
genus_moves = {}
wb2 = openpyxl.load_workbook(IN_DIR / "reptile_checklist_2026_10.xlsx", read_only=True)
for r in list(wb2.worksheets[1].iter_rows(values_only=True))[1:]:
    name, change = (r[0] or "").strip(), r[5] or ""
    m = re.match(r"new genus \(was: (\w+)\)", change)
    if m and name in species:
        old = f"{m.group(1)} {name.split()[1]}"
        genus_moves[old] = name
        if old not in species[name]["synonyms"]:
            species[name]["synonyms"].append(old)
print("synonyms attached:", sum(len(s["synonyms"]) for s in species.values()))


def stem(epithet):
    """'nicobariense' and 'nicobariensis' share a stem (Latin gender endings differ)."""
    return epithet[: max(4, len(epithet) - 3)]


def record_countries(f):
    dist = distribution_part(clean(f[9]))
    return set(find_codes(dist, COUNTRY_RX)) if dist else set()


def resolve(name, rec_countries, own_countries):
    """Return (current species, how) or (None, reason)."""
    if name in species:
        return name, "direct"
    if name in genus_moves:
        return genus_moves[name], "genus_move"
    cands = syn_candidates.get(name, [])
    if not cands:
        return None, "no synonym"
    same_epithet = [c for c in cands if stem(c.split()[1]) == stem(name.split()[1])]
    pool = same_epithet or cands
    if len(pool) > 1:
        return None, "ambiguous: " + " | ".join(pool)
    target = pool[0]
    own = own_countries.get(target)
    if own and rec_countries and not (own & rec_countries):
        return None, f"ranges do not overlap with {target}"
    return target, "synonym"


# ---------- 3. 2020 full dump ----------
raw = (IN_DIR / "reptile_database_2020_04" / "reptile_database_2020_04.txt").read_bytes().decode("utf-16")
dump = [r.split("\t") for r in raw.split("\r")]
dump = [r for r in dump if len(r) == 18 and "Serpentes" in r[0]]
print("snake records in 2020 dump:", len(dump))


def apply_record(f, cur, name):
    merged_into[cur].append(name)
    s = species[cur]
    fam, subfam = higher_taxa(clean(f[0]))
    if fam == s["family"] and subfam and not s["subfamily"]:
        s["subfamily"] = subfam
    for line in clean(f[7]).split("\n"):  # subspecies
        line = line.strip()
        if line and line not in s["subspecies"]:
            s["subspecies"].append(line)
    names, subnames = parse_common_names(f[8])
    for n in names:
        if n not in s["common_names"]:
            s["common_names"].append(n)
    s["subspecies_common_names"] += [n for n in subnames if n not in s["subspecies_common_names"]]
    dist = distribution_part(clean(f[9]))
    if dist:
        s["distribution_text"] = (s["distribution_text"] + "\n" if s["distribution_text"] else "") + dist.strip()
        for para in re.split(r"\n\s*\n", dist):
            target = "introduced_countries" if re.search(r"introduc", para, re.I) else "countries"
            for c in find_codes(para, COUNTRY_RX):
                if c not in s[target]:
                    s[target].append(c)
        s["introduced_countries"] = [c for c in s["introduced_countries"] if c not in s["countries"]]
        if GEORGIA_RX.search(dist) and CAUCASUS_HINT.search(dist) and "GE" not in s["countries"]:
            s["countries"].append("GE")
        if "IN" in s["countries"]:
            for st in find_codes(india_segments(dist), STATE_RX):
                if st not in s["india_states"]:
                    s["india_states"].append(st)
        lo, hi = parse_elevation(dist)
        if lo is not None:
            s["elevation_min_m"] = lo if s["elevation_min_m"] is None else min(lo, s["elevation_min_m"])
        if hi is not None:
            s["elevation_max_m"] = hi if s["elevation_max_m"] is None else max(hi, s["elevation_max_m"])
    s["reproduction"] = s["reproduction"] or parse_reproduction(f[17])
    s["venom_flag_rdb"] = s["venom_flag_rdb"] or parse_venom_flag(f[10])
    s["matched_2020_record"] = ", ".join(merged_into[cur])


unmatched, skipped, merged_into = [], [], defaultdict(list)
own_countries = {}
names = [f"{f[1].strip()} {f[2].strip()}" for f in dump]
# pass 1: records whose name is still current; this also tells us each species' own range
for f, name in zip(dump, names):
    if name in species:
        own_countries[name] = record_countries(f)
        apply_record(f, name, name)
# pass 2: old names, matched carefully
for f, name in zip(dump, names):
    if name in species:
        continue
    cur, how = resolve(name, record_countries(f), own_countries)
    if cur:
        apply_record(f, cur, name)
    else:
        unmatched.append(name)
        skipped.append(f"{name}\t{how}")

# Andaman/Nicobar-only species have India in the islands, not in an 'India (...)' list
for s in species.values():
    if s["india_states"] and "IN" not in s["countries"]:
        s["countries"].append("IN")

no2020 = [n for n, s in species.items() if not s["matched_2020_record"]]
print("2020 records not matched to a current species:", len(unmatched))
print("current species with no 2020 record (new or renamed since 2020):", len(no2020))
print("species with India in range:", sum("IN" in s["countries"] for s in species.values()))

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(list(species.values()), ensure_ascii=False, indent=1))
(OUT.parent / "unmatched_2020_names.txt").write_text("\n".join(sorted(skipped)))
(OUT.parent / "species_missing_2020_data.txt").write_text("\n".join(sorted(no2020)))
print("wrote", OUT)
