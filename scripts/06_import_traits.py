"""
Step 6: add traits from two published datasets.

  SquamBase 1.0  (Meiri 2024, CC0)    data/traits/Supplementary_Table_S1_-_squamBase1.xlsx
  ReptTraits v1-2 (Oskyrko et al. 2024) data/traits/ReptTraits dataset v1-2.xlsx

Fills: maximum length, day/night activity, lifestyle (ground/trees/water/burrowing), habitats, diet (prey types),
foraging style, colours, pattern, pupil shape, fang type, reproduction, clutch size, elevation, lifespan, biome,
and venom status. Also works out india_endemic from our own country data.

Venom safety rule: these datasets can only RAISE the danger level, never lower it.
ReptTraits counts rear-fanged snakes as venomous, so 'Yes' + rear fangs = at least 'mildly_venomous'.
Entries checked by an expert (or the Big Four) are never changed.

Usage: python3 scripts/06_import_traits.py snakes.db data/traits
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

import openpyxl

DB, TRAITS = Path(sys.argv[1]), Path(sys.argv[2])
SB_FILE = TRAITS / "Supplementary_Table_S1_-_squamBase1.xlsx"
RT_FILE = TRAITS / "ReptTraits dataset v1-2.xlsx"

DANGER = {"unknown": 0, "likely_non_venomous": 1, "non_venomous": 1, "mildly_venomous": 2,
          "venomous": 3, "highly_venomous": 4}
FRONT_FANGED_FAMILIES = {"Elapidae", "Viperidae", "Atractaspididae"}
PREY = {  # keyword in the source notes -> our diet label
    "fish": "fish", "eel": "fish", "frog": "frogs", "toad": "frogs", "tadpole": "frogs", "amphibian": "frogs",
    "lizard": "lizards", "skink": "lizards", "gecko": "lizards", "snake": "snakes", "rodent": "rodents",
    "rat": "rodents", "mice": "rodents", "mouse": "rodents", "mammal": "mammals", "bird": "birds",
    "egg": "eggs", "insect": "insects", "arthropod": "insects", "ant": "insects", "termite": "insects",
    "earthworm": "earthworms", "worm": "earthworms", "snail": "snails", "slug": "snails",
    "crab": "crustaceans", "crustacean": "crustaceans", "shrimp": "crustaceans", "centipede": "centipedes",
    "invertebrate": "invertebrates", "vertebrate": "vertebrates",
}


def na(v):
    return v is None or str(v).strip() in ("", "NA", "N/A", "?")


def num(v):
    if na(v):
        return None
    m = re.search(r"\d+(?:\.\d+)?", str(v).replace(",", ""))
    return float(m.group()) if m else None


def load(path, sheet, suborder_col, suborder="Serpentes"):
    wb = openpyxl.load_workbook(path, read_only=True)
    rows = wb[sheet].iter_rows(values_only=True)
    hdr = next(rows)
    return [d for d in (dict(zip(hdr, r)) for r in rows) if d.get(suborder_col) == suborder]


def split_vals(v, seps=r"[/&]"):
    return [x.strip().lower() for x in re.split(seps, str(v)) if x.strip()] if not na(v) else []


LIFESTYLE = {"terrestrial": "terrestrial", "arboreal": "arboreal", "fossorial": "fossorial", "aquatic": "aquatic",
             "semi-aquatic": "semi_aquatic", "semiaquatic": "semi_aquatic", "marine": "marine",
             "saxicolous": "rock_dwelling", "cryptic": "terrestrial"}


def lifestyle(v):
    out = []
    for x in split_vals(v):
        lab = LIFESTYLE.get(x)
        if lab and lab not in out:
            out.append(lab)
    return out


def diet_from(*texts):
    found = []
    for t in texts:
        if na(t) or "no actual data" in str(t).lower():
            continue
        low = str(t).lower()
        for kw, lab in PREY.items():
            if re.search(r"\b" + kw + r"s?\b", low) and lab not in found:
                found.append(lab)
    # 'vertebrates' / 'invertebrates' are vague; drop them when something specific exists
    specific = [d for d in found if d not in ("vertebrates", "invertebrates")]
    return specific or found


def pupil(v):
    if na(v):
        return None
    t = str(v).lower()
    if "slit" in t or "vertical" in t:
        return "vertical"
    if "keyhole" in t or "horizontal" in t:
        return "horizontal"
    if "round" in t or "circular" in t or "oval" in t:
        return "round"
    return None


def fang(v, family):
    if na(v):
        return None
    t = str(v).lower()
    if t.startswith("front"):
        if family not in FRONT_FANGED_FAMILIES:
            return "rear"  # e.g. mock vipers: fake front fang, real fangs at the back
        return "front_hinged" if family in ("Viperidae", "Atractaspididae") else "front_fixed"
    if t.startswith("rear"):
        return "rear"
    if t.startswith("non"):
        return "none"
    return None


def main():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    current = {r["scientific_name"]: r["id"] for r in con.execute("SELECT id, scientific_name FROM species")}
    syn = {}
    for r in con.execute("SELECT species_id, name FROM synonyms"):
        syn.setdefault(r["name"], r["species_id"])
    by_rdb = {int(r["external_id"]): r["species_id"]
              for r in con.execute("SELECT species_id, external_id FROM external_ids WHERE source='reptile_db'")}

    def match(name, rdb_id=None):
        if rdb_id is not None:
            try:
                if int(rdb_id) in by_rdb:
                    return by_rdb[int(rdb_id)]
            except (TypeError, ValueError):
                pass
        name = (name or "").strip()
        return current.get(name) or syn.get(name)

    sb = {}
    for r in load(SB_FILE, "data", "sub-order"):
        sid = match(r["Species name (Binomial)"], r.get("Reptile database id"))
        if sid:
            sb.setdefault(sid, r)
    rt = {}
    for r in load(RT_FILE, "Data", "Suborder"):
        sid = match(r["Species"])
        if sid:
            rt.setdefault(sid, r)
    print(f"matched: SquamBase {len(sb)}, ReptTraits {len(rt)} of {len(current)} species")

    counts = {}
    venom_changes = []
    for s in con.execute("SELECT * FROM species").fetchall():
        sid, a, b = s["id"], sb.get(s["id"]), rt.get(s["id"])
        if not a and not b:
            continue
        upd, src = {}, json.loads(s["trait_sources"] or "{}")

        def put(field, value, source, only_if_empty=False):
            if value in (None, [], ""):
                return
            if src.get(field) == "facts":  # typed into species_facts.csv with a source: keep it
                return
            if only_if_empty and s[field] not in (None, ""):
                return
            upd[field] = json.dumps(value) if isinstance(value, list) else value
            src[field] = source
            counts[field] = counts.get(field, 0) + 1

        def first(*pairs):
            """first non-empty (value, source) pair"""
            for v, source in pairs:
                if v not in (None, [], ""):
                    return v, source
            return None, None

        L, ls = first((num(a and a["maximum total length (mm)"]), "squambase"),
                      (num(b and b['Maximum total length ("TL", mm)']), "repttraits"))
        put("max_length_cm", round(L / 10, 1) if L else None, ls)
        act, s_act = first((None if not a or na(a["Activity time"]) else str(a["Activity time"]).strip().lower(), "squambase"),
                           (None if not b or na(b["Active time"]) else str(b["Active time"]).strip().lower(), "repttraits"))
        put("activity", act, s_act)
        v, vs = first((lifestyle(a["substrate"]) if a else [], "squambase"),
                      (lifestyle(b["Microhabitat"]) if b else [], "repttraits"))
        put("lifestyle", v, vs)
        if b:
            put("habitats", split_vals(b["Habitat type"]), "repttraits")
            put("colors", split_vals(b["Dorsal colour"]), "repttraits")
            put("pattern", None if na(b["Dorsal pattern"]) else str(b["Dorsal pattern"]).strip().lower(), "repttraits")
            put("pupil_shape", pupil(b["Pupil Shape"]), "repttraits")
            put("fang_type", fang(b["Fangs"], s["family"]), "repttraits", only_if_empty=True)
        put("diet", diet_from(a and a["Diet metadata"], b and b.get("Diet: comments")), "squambase+repttraits")
        fm = None
        if a and not na(a["Foraging mode"]):
            fm = {"active foraging": "active", "sit and wait": "ambush", "mixed": "mixed"}.get(
                str(a["Foraging mode"]).strip().lower())
        if not fm and b and not na(b["Foraging mode"]):
            fm = {"act": "active", "amb": "ambush", "mixed": "mixed"}.get(str(b["Foraging mode"]).strip().lower())
        put("foraging_mode", fm, "squambase" if a and not na(a["Foraging mode"]) else "repttraits")
        rep = None
        for v_ in ((a and a["Mode of reproduction"]), (b and b["Reproductive mode"])):
            if not na(v_):
                rep = {"oviparous": "oviparous", "viviparous": "viviparous", "ovoviviparous": "ovoviviparous",
                       "mixed": "both"}.get(str(v_).strip().lower())
                if rep:
                    break
        put("reproduction", rep, "squambase/repttraits", only_if_empty=True)
        cmin, cmax = (num(a["smallest brood"]), num(a["largest brood"])) if a else (None, None)
        if cmin is None and cmax is None and b:
            cmin, cmax = num(b["Smallest clutch size"]), num(b["Largest clutch size"])
        put("clutch_size_min", int(cmin) if cmin is not None else None, "squambase/repttraits")
        put("clutch_size_max", int(cmax) if cmax is not None else None, "squambase/repttraits")
        if a:
            put("elevation_min_m", num(a["Minimum elevation (m)"]), "squambase", only_if_empty=True)
            put("elevation_max_m", num(a["Maximum elevation (m)"]), "squambase", only_if_empty=True)
            put("biome", None if na(a["Major Biome (GARD 1.7)"]) else str(a["Major Biome (GARD 1.7)"]).strip(), "squambase")

        # ---- venom: raise only ----
        if b and not na(b["Venomous (yes or no)"]) and s["venom_status_source"] not in ("expert", "well_known"):
            yes = str(b["Venomous (yes or no)"]).strip().lower() == "yes"
            ft = fang(b["Fangs"], s["family"])
            # only trust 'front-fanged' in the truly front-fanged families: mock vipers (Psammodynastes) have a
            # FAKE front fang, so elsewhere it counts like a rear fang
            true_front = ft in ("front_fixed", "front_hinged") and s["family"] in FRONT_FANGED_FAMILIES
            proposed = ("venomous" if true_front else "mildly_venomous") if yes else "likely_non_venomous"
            if DANGER[proposed] > DANGER[s["venom_status"]]:
                upd["venom_status"], upd["venom_status_source"] = proposed, "repttraits"
                if yes and not true_front and src.get("fang_type") != "facts":
                    upd["fang_type"] = "rear"
                if yes and not true_front and s["venom_status"] == "likely_non_venomous":
                    upd["venom_note"] = ("Rear-fanged. ReptTraits lists it as venomous; usually considered harmless "
                                         "to people. Needs expert review.")
                src["venom_status"] = "repttraits"
                venom_changes.append((s["scientific_name"], s["venom_status"], proposed, s["in_india"]))

        if upd:
            upd["trait_sources"] = json.dumps(src)
            sets = ", ".join(f"{k}=?" for k in upd)
            con.execute(f"UPDATE species SET {sets}, updated_at=datetime('now') WHERE id=?", [*upd.values(), sid])

    # India endemic: India is the only native country (from our own country data)
    con.execute("""UPDATE species SET india_endemic = CASE
        WHEN NOT EXISTS (SELECT 1 FROM species_countries c WHERE c.species_id = species.id AND c.status='native') THEN NULL
        WHEN NOT EXISTS (SELECT 1 FROM species_countries c WHERE c.species_id = species.id AND c.status='native'
                         AND c.country_code <> 'IN') THEN 1 ELSE 0 END
        WHERE in_india = 1""")

    for key, title, url, lic, credit in [
        ("squambase_1_0", "Meiri, Shai (2024). SquamBase 1.0 – a dataset of squamate species traits [Dataset]. Dryad.",
         "https://doi.org/10.5061/dryad.76hdr7t3b", "CC0 1.0",
         "Meiri, S. (2024) SquamBase—A database of squamate (Reptilia: Squamata) traits. Global Ecology and Biogeography 33(4): e13812. https://doi.org/10.1111/geb.13812"),
        ("repttraits_v1_2", "Oskyrko, O., Mi, C., Meiri, S. & Du, W. ReptTraits: a comprehensive database of ecological traits in reptiles. figshare. Dataset (version v1-2).",
         "https://doi.org/10.6084/m9.figshare.24572683", "see figshare record",
         "Oskyrko, O., Mi, C., Meiri, S. & Du, W. (2024) ReptTraits: a comprehensive dataset of ecological traits in reptiles. Scientific Data 11: 243. https://doi.org/10.1038/s41597-024-03079-5"),
    ]:
        con.execute("INSERT OR REPLACE INTO sources (key,title,url,license,credit_line,accessed) VALUES (?,?,?,?,?,date('now'))",
                    (key, title, url, lic, credit))

    sys.path.insert(0, str(Path(__file__).parent))
    from common import COMPLETENESS_SQL
    con.execute(COMPLETENESS_SQL)
    con.commit()

    print("fields filled:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])))
    print(f"venom status raised for {len(venom_changes)} species "
          f"({sum(1 for c in venom_changes if c[3])} in India)")
    for name, old, new, ind in venom_changes:
        if ind:
            print(f"   India: {name}: {old} -> {new}")
    q = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
    print("venom unknown now:", q("SELECT count(*) FROM species WHERE venom_status='unknown'"),
          "| India-endemic species:", q("SELECT count(*) FROM species WHERE india_endemic=1"))


if __name__ == "__main__":
    main()
