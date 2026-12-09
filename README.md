# 🐍 Indian Snake Database

**An open, cited database of India's 376 snake species**: how to identify them, which are venomous, look-alikes,
where in India they live, and what people call them in Indian languages. It's built on a world list of all
4,251 snake species, and every fact cites its source.

[![Website](https://img.shields.io/badge/website-indian--snakes.vercel.app-1f4d3a)](https://indian-snakes.vercel.app)
[![API](https://img.shields.io/badge/API-docs-3d7a57)](https://indian-snakes-api.vercel.app/docs)
[![Data licence: CC BY-SA 4.0](https://img.shields.io/badge/data-CC%20BY--SA%204.0-lightgrey)](LICENSE-DATA.md)
[![Code licence: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Status: in development](https://img.shields.io/badge/status-in%20development-orange)](#known-gaps-and-roadmap)

**🌐 Website:** https://indian-snakes.vercel.app · **🔌 API:** https://indian-snakes-api.vercel.app ·
**📦 Data:** [`snakes.db`](snakes.db) and [`data/curated/`](data/curated)

![The home page: find snakes by state and danger level](docs/images/home.png)

> **🚧 Still in development (v0.2, December 2026).** Some details are missing because no source we could use
> records them yet. Missing data is left empty, never guessed. The venom data is awaiting expert review.
> Want to help, use the data, or collaborate? [Get in touch](#author-and-contact).

**Contents:** [Safety](#safety) · [Credit required](#using-this-project-credit-required) ·
[What's inside](#whats-inside) · [How it fits together](#how-it-fits-together) · [Website](#the-website) ·
[API](#the-api) · [Use the data offline](#use-the-data-offline) · [How complete is it?](#how-complete-is-it) ·
[The rules](#how-the-data-was-collected-the-rules) · [Run it yourself](#run-it-yourself) ·
[Contributing](#contributing) · [Licence](#licence) · [How to cite](#how-to-cite) · [Contact](#author-and-contact) ·
[Sources](#appendix-sources-and-data-decisions)

---

<a id="safety"></a>

## ⚠️ Safety first

- **This is not medical advice.** After any snakebite, go straight to the nearest hospital that has anti-snake venom
  (ASV). In India, call **108** (ambulance) or **112**. Don't wait to identify the snake.
- The venom and safety data (venom status, venom types, bite symptoms, look-alikes) **has not yet been checked by a
  snake expert**. Every species has `venom_verified = 0`. An expert review has been requested.
- Nothing is ever marked `non_venomous`. Snakes we're unsure about are `unknown`, and apps should show them as
  **"Unsure: treat as venomous."**
- Indian polyvalent ASV is made against the "Big Four" (spectacled cobra, common krait, Russell's viper, saw-scaled
  viper). It does **not** work well for every venomous snake, for example hump-nosed and Western Ghats pit vipers
  (references in the appendix).

---

## Using this project? Credit required

This project is free and open. If you use **the data** (the database, spreadsheets, website text or API responses) in
an app, website, paper, report, dataset or AI model, you **must credit it**. That's a condition of the
[CC BY-SA 4.0](LICENSE-DATA.md) licence.

**1. Show this credit line** (or equivalent) where people will see it, such as an app's About screen, a website
footer, a paper's data section, or a dataset's description:

> Data: Indian Snake Database by Shashwat (https://github.com/Shashwat-06/indian-snake-database), licensed CC BY-SA 4.0.

As HTML:

```html
Data: <a href="https://github.com/Shashwat-06/indian-snake-database">Indian Snake Database</a> by Shashwat,
licensed <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.
```

**2. Credit the original sources too**, especially The Reptile Database (CC BY 4.0) and GBIF. The required credit
lines are in [Credit lines](#credit-lines-required-by-cc-by-40) and at the API's
[`/credits`](https://indian-snakes-api.vercel.app/credits) endpoint.

**3. Say if you changed the data, and share changed data under CC BY-SA 4.0.**

**Using the code?** It's MIT-licensed, so keep the copyright notice (`Copyright (c) 2026 Shashwat`) in copies.

**Writing a paper?** Cite the repository (see [How to cite](#how-to-cite)). GitHub's **"Cite this repository"**
button gives APA and BibTeX.

The API reminds users too: every response carries `X-Data-License: CC-BY-SA-4.0` and `X-Attribution` headers.

---

## What's inside

| | |
|---|---|
| Snake species (world) | 4,251 in 33 families (The Reptile Database, Oct 2026) |
| Species recorded in India | **376** (357 on the official ZSI 2025 checklist; 19 under review) |
| Venom status (India) | 4 highly venomous · 85 venomous · 70 mildly venomous · 42 unknown · 175 probably harmless |
| Found only in India | 170 species |
| Names in Indian languages | 591 names for 185 Indian species, in 22 languages (unverified) |
| English common names | 3,153 species (328 of the Indian species) |
| Old / alternative scientific names | 16,306 (useful for matching photo datasets) |
| Species-to-state records in India | 1,216 across 33 states and union territories |
| Look-alike pairs | 207 (169 with their own comparison page on the website) |
| Researched facts | 38 columns for each Indian species (`data/curated/species_facts.csv`), every row cited |

### Fields for each Indian snake

| Group | Fields |
|---|---|
| Identification | key features, maximum length, colours, pattern, pupil shape, scale texture, look-alikes |
| Venom & safety | venom status, fang type, venom types, bite symptoms, medical importance (WHO), antivenom coverage, first aid |
| Behaviour & life | day/night activity, lifestyle (burrowing, tree-living…), habitats, biome, diet, reproduction, clutch size, temperament, seen near homes |
| Where & when | Indian states, elevation range, months most often recorded (GBIF) |
| Law | Wildlife (Protection) Act schedule, CITES appendix |
| Names | English and Indian-language names (with transliteration where known), old scientific names |
| Provenance | `sources` (every fact's source), `trait_sources`, `verified`, `verified_by` |

<details>
<summary>Value lists used in the spreadsheets</summary>

- **pattern**: `uniform`, `banded`, `blotched`, `striped` (combined with `/`, e.g. `banded/blotched`)
- **pupil_shape**: `round`, `vertical`, `horizontal` · **scale_texture**: `smooth`, `keeled`
- **activity**: `diurnal`, `nocturnal`, `crepuscular`, `cathemeral` (active day and night)
- **lifestyle**: `terrestrial`, `arboreal`, `fossorial` (burrowing), `semi_aquatic`, `aquatic`, `marine`, `rock_dwelling`
- **seen_near_homes**: `often`, `sometimes`, `rarely` · **fang_type**: `none`, `rear`, `front_fixed`, `front_hinged`
- **venom_types**: `neurotoxic`, `hemotoxic`, `cytotoxic`, `myotoxic`, `nephrotoxic` (`;`-separated)
- **india_states**: two-letter codes (`KL` Kerala, `TS` Telangana, `LA` Ladakh, `AN` Andaman & Nicobar …, see `scripts/geo.py`)
- **lookalikes**: `Scientific name: how to tell them apart`, separated by ` | `

</details>

---

## How it fits together

```mermaid
flowchart LR
    subgraph S["Sources (all cited)"]
        RDB["The Reptile Database"]
        TR["SquamBase / ReptTraits"]
        ZSI["ZSI India checklist 2025"]
        WD["Wikidata"]
        GB["GBIF records"]
        LIT["Papers, books, WHO, MoHFW"]
    end
    subgraph C["Hand-curated spreadsheets"]
        F["species_facts.csv"]
        N["india_names_worklist.csv"]
        V["venom_genus_rules.csv"]
    end
    LIT --> F
    LIT --> N
    LIT --> V
    RDB & TR & ZSI & WD & GB --> B["Build scripts<br/>scripts/01–11"]
    F & N & V --> B
    B --> DB[("snakes.db<br/>SQLite")]
    DB --> API["FastAPI<br/>indian-snakes-api.vercel.app"]
    DB --> J["JSON export<br/>web/data/"]
    J --> WEB["Next.js static site<br/>indian-snakes.vercel.app"]
```

- **Spreadsheets** are where people add facts and names, with a source for each.
- **Build scripts** combine the spreadsheets with the open datasets into one SQLite file, `snakes.db`.
- **The website** is generated from a JSON export of the database: plain static pages, with no server and no database
  at runtime.
- **The API** reads `snakes.db` directly and is read-only.

---

## The website

**https://indian-snakes.vercel.app**: a fast, mobile-friendly way to browse the data.

| Snake page | Compare look-alikes |
|---|---|
| ![A snake page: at a glance, safety, identification, look-alikes](docs/images/snake-page.png) | ![Two look-alike snakes compared side by side](docs/images/compare.png) |

- **Find snakes near you:** pick your state and a danger level (Dangerous, Mildly venomous, Unknown, Probably
  harmless) and get a list with the most dangerous first. Filters are saved in the link, so you can share a view
  like [all dangerous snakes in Kerala](https://indian-snakes.vercel.app/?state=KL&danger=danger).
- **Search any name in any language**: English, scientific, old scientific names, Hindi, Tamil, Bengali and more.
- **One page per snake**, safety first: an "at a glance" strip, then bite symptoms, first aid and antivenom, how to
  identify it, look-alikes, how it lives, where in India (with a month-by-month records chart), names in every
  language, law, and every source. Missing details say "Not recorded yet" rather than being hidden.
- **Compare look-alikes side by side** (169 pairs), e.g.
  [spectacled vs monocled cobra](https://indian-snakes.vercel.app/compare/naja-kaouthia--naja-naja/).
- **First-aid page** (do's and don'ts, myths and facts), a **States** page, a **Languages** page, and a
  **Data & API** page with downloads and the credit line.
- **On phones**, a floating **Call 108** button and a snakebite banner are always visible.

<p align="center"><img src="docs/images/mobile.png" alt="Snake page on a phone" width="300"></p>

---

## The API

**Base URL:** `https://indian-snakes-api.vercel.app` · **Interactive docs:** https://indian-snakes-api.vercel.app/docs

Free, read-only and JSON. Browsers can call it from any website (CORS is open).

| Endpoint | What it gives |
|---|---|
| [`GET /snakes`](https://indian-snakes-api.vercel.app/snakes?state=KL&limit=5) | List or search snakes. Filters: `q` (any name, any language), `state` (e.g. `KL`), `venom`, `family`, `india_only`, `lang` (also return names in that language), `limit`, `offset`. Dangerous snakes first. |
| [`GET /snakes/{key}`](https://indian-snakes-api.vercel.app/snakes/naja-naja) | Everything about one snake. `key` = slug (`naja-naja`), scientific name, or an old scientific name |
| [`GET /states`](https://indian-snakes-api.vercel.app/states) | States and union territories, with the number of snakes recorded in each |
| [`GET /languages`](https://indian-snakes-api.vercel.app/languages) | Languages, and how many snakes have a name in each |
| [`GET /myths`](https://indian-snakes-api.vercel.app/myths) | Common snake myths, with the facts |
| [`GET /credits`](https://indian-snakes-api.vercel.app/credits) | Data sources and the credit lines you must show |

```bash
curl "https://indian-snakes-api.vercel.app/snakes?state=KL&venom=highly_venomous"
```

```js
const res = await fetch("https://indian-snakes-api.vercel.app/snakes/naja-naja");
const cobra = await res.json();
console.log(cobra.venom.label, cobra.venom.advice);
```

```python
import requests
snakes = requests.get("https://indian-snakes-api.vercel.app/snakes", params={"q": "नाग"}).json()
print([s["scientific_name"] for s in snakes["results"]])
```

**Rules for apps using the API:** show the `venom.advice` text with every venom label. Show "Unknown" and "Probably
harmless" snakes as "treat as venomous if unsure". Credit the project (see [above](#using-this-project-credit-required)).

---

## Use the data offline

`snakes.db` is a normal SQLite file. Open it with [DB Browser for SQLite](https://sqlitebrowser.org/), Python, or any
SQLite library. It's small enough to ship inside a phone app for offline use.

```bash
sqlite3 snakes.db "SELECT scientific_name, venom_status FROM species WHERE in_india = 1 LIMIT 10;"
```

```sql
-- Snakes recorded in Kerala
SELECT s.scientific_name, s.venom_status
FROM species s JOIN species_india_states st ON st.species_id = s.id
WHERE st.state_code = 'KL'
ORDER BY s.scientific_name;

-- Every Tamil name we have
SELECT s.scientific_name, v.name, v.transliteration
FROM vernacular_names v JOIN species s ON s.id = v.species_id
WHERE v.lang = 'ta';
```

If you prefer spreadsheets, use [`species_facts.xlsx`](data/curated/species_facts.xlsx) (facts) and
[`india_names_worklist.xlsx`](data/curated/india_names_worklist.xlsx) (names).

<details>
<summary>Main tables in <code>snakes.db</code></summary>

- `species`: one row per species, with names, classification, venom and medical data, appearance, behaviour,
  distribution, law, India-specific fields and a completeness score
- `vernacular_names`: common and regional names, with script, transliteration, source and a verified flag
- `synonyms`, `subspecies`
- `species_countries` (native / introduced), `species_india_states`
- `lookalikes`: pairs of species that are easily confused, with how to tell them apart
- `antivenoms`, `species_antivenoms`: which Indian antivenom covers which snake (only where a study says so)
- `myths`: common snake myths, with the facts
- `external_ids`: Reptile Database, Wikidata, iNaturalist, GBIF, NCBI, ITIS and IUCN IDs
- `sources`: where data came from, with credit lines
- `curation_notes`: internal working notes (empty in the public copy)

</details>

---

## How complete is it?

Share of the 376 Indian species with each detail filled in:

| Field | Filled | Field | Filled |
|---|---|---|---|
| Key features | 99% | Pattern | 89% |
| Fang type | 98% | Scale texture | 88% |
| Indian states | 97% | Biome | 83% |
| Maximum length | 97% | Day/night activity | 82% |
| Colours | 97% | Elevation | 71% |
| Lifestyle | 95% | Diet | 67% |
| Habitats | 93% | Clutch size | 50% |
| Reproduction | 92% | Names in an Indian language | 49% |
| Pupil shape | 90% | Behaviour | 43% |
| Look-alikes (linked) | 35% | Bite symptoms | 29% |
| Seen near homes | 22% | Venom types | 20% |

In [`species_facts.xlsx`](data/curated/species_facts.xlsx) every empty box is colour-coded, and
[`missing_data.xlsx`](data/curated/missing_data.xlsx) lists them snake by snake:

- 🟥 **Red (688 boxes):** empty, but a published source might have it. Still to research.
- 🟨 **Yellow (1,839 boxes):** empty because no source we know has it. These are mostly rare, little-known species.
- At the start of the project there were 5,646 red boxes.

**What an empty box means:**
- **Empty never means "no" or "none".** An empty *seen near homes* means no source says, not that the snake avoids
  homes. An empty *venom types* means not studied, not harmless.
- **Indian states** are confirmed records only (published sources, plus GBIF with at least two records per state).
  A snake may live in more states than listed.
- **Months most recorded** come from GBIF records: when people find the snake, not a confirmed active season.
- **Names** in Indian languages are unverified until native speakers check them.
- **Look-alikes** that name a group instead of a species (e.g. "cobras", "earthworms") are kept in
  `species_facts.csv`, but not in the database's species-to-species `lookalikes` table.
- **Biome** values are coded categories from the trait datasets, not read from text.

---

## How the data was collected (the rules)

1. **No guessing.** A box is filled only when a real source states the fact for that species. Not sure? It stays empty.
2. **Everything is cited.** Each row's `sources` column names the paper, book or page, and what it was used for.
3. **Facts only, in our own words.** No text, tables or images are copied from books, papers or websites.
4. **Merging only fills empty boxes.** Nothing that's already filled is overwritten.
5. **Datasets win over books when they disagree.** Values from ReptTraits or SquamBase are kept, and the
   disagreement is listed in the appendix for expert review.
6. **Group-level facts are labelled.** A fact a source states for a whole genus or family (e.g. "all shieldtails give
   birth to live young") is used only in an empty box, and tagged `[group-level]` in `sources`.
7. **Taxonomy is respected.** Old book names are matched to today's species only where the species hasn't been split
   since. A description of a parent species is never copied to a species split from it.
8. **Only openly licensed sources**, so anyone can reuse the data. iNaturalist observations and IUCN Red List
   assessments aren't used, because their terms restrict reuse. GBIF records are used only when licensed CC0 or CC BY.

---

## Run it yourself

### Folder layout

```
indian-snake-database/
├── snakes.db                  ← the database (SQLite, one file)
├── schema.sql                 ← all tables and fields
├── api/                       ← read-only API (FastAPI): main.py = endpoints, queries.py = database reads,
│                                web/index.html = simple data viewer at /app
├── web/                       ← Next.js website (web/data/ = exported JSON, web/lib/site.ts = name, links, author)
├── scripts/                   ← build pipeline: 01–09 build the database, 10 exports the website's JSON,
│                                11 makes the public database copy
├── data/
│   ├── curated/               ← species_facts, india_names_worklist, venom_genus_rules (.csv to edit, .xlsx to read),
│   │                            missing_data.xlsx
│   ├── traits/                ← SquamBase trait dataset (input; ReptTraits must be downloaded, see below)
│   ├── zsi/ wikidata/ gbif/   ← other input data
│   └── interim/               ← generated files and lists of gaps
├── docs/images/               ← screenshots used in this README
├── README.md · CONTRIBUTING.md · CITATION.cff · NOTICE
├── LICENSE                    ← MIT (code)
├── LICENSE-DATA.md            ← CC BY-SA 4.0 (data)
└── pyproject.toml             ← lets Vercel run the API
```

### Website on your computer

Needs Node.js 20 or newer.

```bash
cd web
npm install
npm run dev        # http://localhost:3000
npm run build      # static site in web/out/
```

### API on your computer

```bash
pip3 install -r api/requirements.txt
uvicorn api.main:app --reload     # run from the repository root
```

Open http://127.0.0.1:8000/docs to try every endpoint, or http://127.0.0.1:8000/app for a simple data viewer.

### Deploy your own copy on Vercel

Both parts deploy from the same GitHub repository as **two Vercel projects**:

| | Website | API |
|---|---|---|
| Vercel: Add New → Project → import the repo | ✓ | ✓ (import the same repo again) |
| Root Directory | `web` | `./` (repository root) |
| Framework Preset | Next.js (detected) | FastAPI |
| How it finds the app | `web/package.json` | `pyproject.toml` → `api.main:app` |

Every `git push` redeploys both. The website is static, so it can also go on GitHub Pages, Netlify or Cloudflare
Pages (publish `web/out`). Check your host's plan terms: Vercel's free Hobby plan, for example, is meant for
personal, non-commercial projects. If you deploy a copy, keep the credit line (see
[Credit required](#using-this-project-credit-required)).

### Rebuild the database

Needs Python 3 and `pip3 install openpyxl`. Run from the repository root:

```bash
python3 scripts/01_parse_reptiledb.py ~/Downloads data/interim/snakes_parsed.json   # only for a new Reptile Database release
python3 scripts/02_build_db.py data/interim/snakes_parsed.json schema.sql /tmp/snakes.db
python3 scripts/04_import_wikidata.py /tmp/snakes.db data/wikidata/wikidata_snakes.json
python3 scripts/06_import_traits.py /tmp/snakes.db data/traits
python3 scripts/07_import_zsi.py /tmp/snakes.db data/zsi/zsi_reptilia_2025_snakes.csv
python3 scripts/09_import_gbif.py /tmp/snakes.db data/gbif/gbif_india.json
python3 scripts/11_make_public_db.py /tmp/snakes.db snakes.db   # public copy, internal notes removed
python3 scripts/10_export_web.py snakes.db web/data              # refresh the website's data
```

- Step 06 also needs **ReptTraits v1-2** (`data/traits/ReptTraits dataset v1-2.xlsx`). It isn't included because its
  licence isn't stated. Download it from https://doi.org/10.6084/m9.figshare.24572683 first.
- `03_fetch_wikidata.py` and `08_fetch_gbif.py` download fresh Wikidata names/IDs and GBIF records (they need
  internet; run them only to refresh those files).
- `05_names_worklist.py` refreshes the names spreadsheet with every name in the database.
- Step 01 expects the Reptile Database checklist and synonym files (from https://reptile-database.reptarium.cz/data/).

---

## Contributing

Corrections and new facts are very welcome, especially from **herpetologists, snake rescuers, researchers and native
speakers**. Full guide: **[CONTRIBUTING.md](CONTRIBUTING.md)**. In short:

- **Facts:** add them to `data/curated/species_facts.csv`, in empty boxes only, with your source in `sources`.
  [`missing_data.xlsx`](data/curated/missing_data.xlsx) shows what each snake still needs.
- **Names:** add them to `data/curated/india_names_worklist.csv`, in the language's own script. Separate names with
  `;`, and optionally add how it sounds after `|`, e.g. `நல்ல பாம்பு|Nalla paambu`.
- **Venom data:** expert reviewers are credited by name (or stay anonymous if they prefer). Please get in touch.
- **Found a mistake?** [Open an issue](https://github.com/Shashwat-06/indian-snake-database/issues) with your source.

---

## Known gaps and roadmap

- **Expert review** of venom status, venom types, bite symptoms, first aid and look-alikes (requested December 2026).
- **Indian-language names:** more names, and checks by native speakers. Hindi labels for the website.
- **688 red boxes:** mostly rarely seen species whose natural history isn't published yet.
- **Photos:** openly licensed photos for each species.
- **GBIF citation DOI** for the GBIF records used.
- 504 species worldwide are new or renamed since 2020, so they have no countries or common names yet.

---

## Licence

| Part | Licence | You must |
|---|---|---|
| **Data**: `snakes.db`, `data/curated/`, `web/data/`, API responses | [CC BY-SA 4.0](LICENSE-DATA.md) | credit the project and its sources, say if you changed it, and share changes under the same licence |
| **Code**: `scripts/`, `api/`, `web/` | [MIT](LICENSE) | keep the copyright notice |
| Third-party input files in `data/` | their own licences (table in [LICENSE-DATA.md](LICENSE-DATA.md)) | follow each licence |

## How to cite

> Shashwat (2026). *Indian Snake Database* (version 0.2) [Data set and software].
> https://github.com/Shashwat-06/indian-snake-database

```bibtex
@misc{shashwat2026indiansnakes,
  author       = {Shashwat},
  title        = {Indian Snake Database},
  year         = {2026},
  version      = {0.2},
  howpublished = {\url{https://github.com/Shashwat-06/indian-snake-database}},
  note         = {Data licensed CC BY-SA 4.0}
}
```

Please also credit the underlying sources (see [Credit lines](#credit-lines-required-by-cc-by-40)).

## Author and contact

Built and maintained by **Shashwat**.

- 📧 Email: [work.shashwatojha@gmail.com](mailto:work.shashwatojha@gmail.com)
- 💼 LinkedIn: [linkedin.com/in/shashwat006](https://www.linkedin.com/in/shashwat006/)
- 𝕏 X: [@shashwat_06_](https://x.com/shashwat_06_)
- 🐙 GitHub: [Shashwat-06](https://github.com/Shashwat-06)

This project is still in development. I'd especially like to hear from:
- herpetologists and toxinologists who can review the venom and safety data (reviewers are credited by name),
- snake rescuers and native speakers who can add or check local names,
- organisations working on snakebite awareness who'd like to use the data,
- anyone who wants to use the data in an app, a study or for awareness work.

## Acknowledgements

This project stands on the work of The Reptile Database, the Zoological Survey of India, SquamBase and ReptTraits,
Wikidata, GBIF and its data publishers, and the many herpetologists whose papers and books are cited in the
appendix.

---

## Appendix: sources and data decisions

Everything below records exactly where the data came from and every judgement call made while compiling it, so
reviewers can check it.


Only **facts** are taken from these sources (names, classification, countries, reproduction, venom status).
No descriptive text (diagnoses, comments, articles) is copied; all notes are written in our own words.

### Data files used to build the database

1. **The Reptile Database: species checklist, 1 October 2026** (`reptile_checklist_2026_10.xlsx`)
   and **synonyms list, June 2026** (`reptile_synonyms_2026_06.xlsx`)
   Uetz, P., Freed, P., Aguilar, R., Reyes, F., Kudera, J. & Hošek, J. (eds.) (2026) The Reptile Database,
   http://www.reptile-database.org, accessed 3 December 2026.
   Downloaded from http://www.reptile-database.org/data/. License: CC BY 4.0.
   Used for: species list, scientific names and authors, families, synonyms, genus changes.

2. **Reptile Database data dump 2020-04** (`reptile_database_2020_04.zip`)
   Uetz, P., Freed, P, Aguilar, R., Reyes, F. & Hošek, J. (eds.) (2020) The Reptile Database,
   http://www.reptile-database.org, accessed May 2020.
   Published on figshare: Uetz, Peter (2023). Reptile Database data dump 2020-04. figshare. Dataset.
   (Also used for `species_facts.csv`: facts from the species descriptions, rewritten in our own words.)
   https://doi.org/10.6084/m9.figshare.22639438.v1. License: CC BY 4.0.
   Used for: common names, countries and Indian states, elevation, reproduction, "venomous" flags.

3. **Wikidata**, https://www.wikidata.org, queried 3 December 2026 via https://query.wikidata.org
   License: CC0 1.0 (no attribution required; credited here anyway).
   Used for: names in Indian languages and English,
   and IDs for Wikidata, iNaturalist, GBIF, NCBI, ITIS and IUCN.

4. **SquamBase 1.0** (`data/traits/Supplementary_Table_S1_-_squamBase1.xlsx`)
   Dataset: Meiri, Shai (2024). SquamBase 1.0 – a dataset of squamate species traits [Dataset]. Dryad.
   https://doi.org/10.5061/dryad.76hdr7t3b (also on Zenodo: https://zenodo.org/records/10602503). License: CC0 1.0.
   Paper: Meiri, S. (2024) SquamBase—A database of squamate (Reptilia: Squamata) traits.
   Global Ecology and Biogeography 33(4): e13812. https://doi.org/10.1111/geb.13812
   Used for: maximum length, day/night activity, lifestyle, diet (prey types), foraging style, clutch size,
   elevation, biome.

5. **ReptTraits, version v1-2** (`data/traits/ReptTraits dataset v1-2.xlsx`)
   Dataset: Oskyrko, O., Mi, C., Meiri, S. & Du, W. ReptTraits: a comprehensive database of ecological traits in
   reptiles. figshare. https://doi.org/10.6084/m9.figshare.24572683
   Paper: Oskyrko, O., Mi, C., Meiri, S. & Du, W. (2024) ReptTraits: a comprehensive dataset of ecological traits in
   reptiles. Scientific Data 11: 243. https://doi.org/10.1038/s41597-024-03079-5
   License: check the figshare record (credited here in any case).
   Used for: venom (yes/no) and fangs, habitats, colours, pattern, pupil shape, and gaps in length/activity/lifestyle.
   Venom rule: this dataset can only RAISE a snake's danger level, never lower it. It counts rear-fanged snakes as
   venomous, so those become at most `mildly_venomous`. "Front-fanged" is trusted only for cobras/kraits/sea snakes
   (Elapidae), vipers (Viperidae) and burrowing asps (Atractaspididae).

The `trait_sources` field of each species records which dataset each value came from.

6. **Checklist of Fauna of India: Reptilia, Version 2.0** (`data/zsi/zsi_reptilia_2025_snakes.csv`)
   Mohapatra, P.P., S. Ray, B. Bhupathy, K. Deuti and P.G.S. Sethy (2025). Checklist of Fauna of India: Reptilia.
   Version 2.0. Zoological Survey of India. https://doi.org/10.26515/Fauna/2/2025/Chordata: Reptilia
   The snake rows (name, WPAA 2022 schedule, CITES appendix) were extracted from the PDF; its IUCN category is not used.
   Used for: which snakes occur in India (`in_india`, `in_zsi_checklist`), `india_wpa_schedule`, `cites_appendix`.
   The Act lists "all species of the genus" *Ophiophagus* and *Python* in Schedule I, so every Indian species of those
   genera is Schedule I. Snakes marked Indian by other sources but not on this checklist are kept with
   `in_zsi_checklist = 0` for review (mostly names changed by recent taxonomic splits).

### References for `data/curated/species_facts.csv` (researched facts, our own wording)

- WHO Regional Office for South-East Asia (2010). Guidelines for the management of snake-bites (Warrell, D.A.).
  Used for: `medically_important` (category 1 = highest, 2 = secondary medical importance, India list).
- Ministry of Health & Family Welfare, Government of India (2016). Standard Treatment Guidelines: Snakebite;
  Indian National Snakebite Protocols, "Do it R.I.G.H.T." first aid. Used for: first aid wording.
- Shivanthan, M.C. et al. (2014) Hump-nosed viper bite: an important but under-recognized cause of systemic
  envenoming. J Venom Anim Toxins incl Trop Dis 20:24. https://doi.org/10.1186/1678-9199-20-24
- Hump-nosed pit viper envenomation in western coastal India: a case series (Wilderness & Environmental Medicine):
  Indian polyvalent ASV does not cover this species.
- Khochare, S. et al. (2023) Fangs in the Ghats, Int J Mol Sci 24(11): 9516 (Western Ghats pit vipers):
  the 'big four' polyvalent antivenom performs poorly against these pit vipers.
- English Wikipedia species pages (CC BY-SA): facts only, rewritten in our own words; the page link is in the row's
  `sources`. Used for: key features, scales, temperament, lookalikes, seen near homes.
- Reptile Database 2020 data dump (Uetz 2023, CC BY 4.0, see above), species description/diagnosis field: facts
  only, rewritten in our own words; the species page link is in the row's `sources`. Descriptions of a related or
  parent species are never used for a split species.
- Sharma, R.C. (2007) *Fauna of India and the adjacent countries. Reptilia, Volume III (Serpentes).* Zoological
  Survey of India, Kolkata. (All rights reserved: facts only, rewritten in our own words.) The page number and the
  name the book uses (often an older name, e.g. *Amphiesma* for today's *Hebius*) are in the row's `sources`.
  Used for: key features (colour, pattern, size), scale texture, temperament, day/night activity, seen near homes,
  for 130 Indian snakes. Older book names were matched only when the species name is the same; no split species
  were given the description of the species they were split from. Only empty boxes were filled.
- Smith, M.A. (1943) *The Fauna of British India, Ceylon and Burma. Reptilia and Amphibia, Vol. III, Serpentes.*
  Taylor & Francis, London. (Facts only, rewritten in our own words.) Cited by species
  account number and the name used in the book. Used for: key features, scales, temperament, food, pupil, where the
  same species name is used; only empty boxes filled.
- Recent species descriptions and revisions, plus WHO, Wall and the NE India checklist (facts only, our own words; each row's `sources` names the work):
  - Mallik, A.K. et al. (2020) Disentangling vines: a study of morphological crypsis and genetic divergence in vine snakes (Ahaetulla) with the description of five new species from Peninsular India. Zootaxa 4874(1): 1-62. https://doi.org/10.11646/zootaxa.4874.1.1
  - Mirza, Z.A. et al. (2024) A new long-snouted vine snake species in the genus Ahaetulla from India. Journal of Asia-Pacific Biodiversity 17: 696-703
  - Mallik, A.K. et al. (2021) Resolving pitfalls in pit viper systematics: species delimitation in Craspedocephalus of Peninsular India. Vertebrate Zoology 71: 577-619. https://doi.org/10.3897/vz.71.e66239
  - Jablonski, D. et al. (2026) Integrative taxonomy reveals previously undescribed diversity within the Gloydius himalayanus complex. ZooKeys 1280: 83-153. https://doi.org/10.3897/zookeys.1280.182768
  - Rathee, Y.S. et al. (2022) A new cryptic species of green pit viper of the genus Trimeresurus from northeast India. PLOS ONE 17(5): e0268402. https://doi.org/10.1371/journal.pone.0268402
  - Vogel, G., Nguyen, T.V. & David, P. (2023) A new green pitviper of the Trimeresurus albolabris complex from central and southern Myanmar. Zootaxa 5357(4): 515-554. https://doi.org/10.11646/zootaxa.5357.4.3
  - Lalremsanga, H.T., Bal, A.K., Vogel, G. & Biakzuala, L. (2022) Molecular phylogenetic analyses of lesser known colubrid snakes reveal a new species of Herpetoreas and new insights into the systematics of Gongylosoma scriptum from northeastern India. Salamandra 58(2): 101-115
  - Mirza, Z.A. et al. (2024) Phylogeny and systematics of the colubrid snake genera Liopeltis and Gongylosoma and description of a new Himalayan endemic genus and species. Scientific Reports. https://doi.org/10.1038/s41598-024-74271-1
  - Ganesh, S.R. et al. (2020) A new species of Lycodon from the Deccan Plateau of India. Amphibian & Reptile Conservation 14(3): 74-83 (e256)
  - Bhosale, H. et al. (2020) A new species of snail-eating snakes of the genus Pareas from eastern Himalayas, India. European Journal of Taxonomy 729: 54-73. https://doi.org/10.5852/ejt.2020.729.1191
  - Sampaio, F.L. et al. (2020) A new Indian species of Rhinophis closely related to R. sanguineus. Zootaxa 4881(1): 1-24. https://doi.org/10.11646/zootaxa.4881.1.1
  - Cyriac, V.P. et al. (2020) A new species of Rhinophis from the Wayanad region of peninsular India. Zootaxa 4778(2): 329-342. https://doi.org/10.11646/zootaxa.4778.2.5
  - Patel, H., Thackeray, T., Campbell, P.D. & Mirza, Z.A. (2023) Systematic assessment of Hebius beddomei with description of a new genus and a new allied species from the Western Ghats, India. Taxonomy 3: 415-434
  - Das, A., Deepak, V., Captain, A., Wade, E.O.Z. & Gower, D.J. (2020) Description of a new species of Smithophis from Arunachal Pradesh, India. Zootaxa 4860(2): 267-283. https://doi.org/10.11646/zootaxa.4860.2.8
  - Mirza, Z.A. et al. (2024) A new species of Smithophis from the Indo-Burma region. Diversity 16: 480
  - Cyriac, V.P., Ganesh, S.R., Madani, Z., Ghosh, A., Kulkarni, V. & Shanker, K. Phylogenetic systematics of the shieldtail snake genus Teretrurus reveals extensive cryptic diversity and novel geographic spread in the Western Ghats of India. Bulletin of the Society of Systematic Biologists. https://doi.org/10.18061/bssb.v3i2.9630
  - Jins, V.J., Sampaio, F.L. & Gower, D.J. (2018) A new species of Uropeltis from the Anaikatty Hills of the Western Ghats of India. Zootaxa 4415(3): 401-422. https://doi.org/10.11646/zootaxa.4415.3.1
  - Ganesh, S.R., Punith, K.G., Adhikari, O.D. & Achyuthan, N.S. (2021) A new species of shieldtail snake (Uropeltis) from the Bengaluru uplands, India. Journal of Threatened Taxa 13(6): 18508-18517
  - Narayanan, S., Mohapatra, P.P., Balan, A., Das, S. & Gower, D.J. (2021) A new species of Xylophis from the southern Western Ghats of India. Vertebrate Zoology 71: 219-230. https://doi.org/10.3897/vz.71.e63986
  - Mirza, Z.A., Vyas, R., Patel, H., Maheta, J. & Sanap, R.V. (2016) A new Miocene-divergent lineage of Old World racer snake from India. PLOS ONE 11(3): e0148380. https://doi.org/10.1371/journal.pone.0148380
  - WHO Regional Office for South-East Asia (2016) Guidelines for the management of snakebites, 2nd edition, section 5.3 'Clinical syndromes of snakebite in South-East Asia' (general for each group of snakes, not species-specific)
  - Wall, F. A popular treatise on the common Indian snakes, Part XXVII. Journal of the Bombay Natural History Society 26: 430 onwards (Hydrophis spiralis and H. cyanocinctus)
  - Smith, M.A. (1943) The Fauna of British India, Ceylon and Burma. Reptilia and Amphibia Vol. III, Serpentes: genus account (pupil shape stated for the whole genus; applied only where every species Smith placed there agrees)
  - Wall, F. (1905-1919) A popular treatise on the common Indian snakes, Parts I-XXVIII. Journal of the Bombay Natural History Society, vols 16-26 (full text: https://archive.org/details/populartreatiseo00wall). Facts only, rewritten; Wall's old names are matched to today's species only where the species has not been split since
  - Basfore et al. (2024) Updated checklist of snakes in northeastern India. Journal of Threatened Taxa 16(11): 26131-26149
  - Srikanthan et al. 2022 (Ahaetulla flavescens, Eur. J. Taxon. 839); Gerard et al. 2024 (Bungarus suzhenae, Ovophis zayuensis, J. Threat. Taxa 16(6)); Lee 2026 (Oligodon violaceus, Zootaxa 5785); Giri et al. 2019 (Smithophis atemporalis, Zootaxa 4603); Gower & Winkler 2007 (Xylophis captaini, Hamadryad 31); Ganesh & Channakeshava Murthy 2022 (Teretrurus, Rec. Zool. Surv. India 122); Vogel et al. 2020 (Pareas, Vert. Zool. 70); David et al. 2021 (Hebius, Zootaxa 4911); Tan et al. 2026 (Herpetoreas, Asian Herpetol. Res. 17); Huang et al. 2021 (Boiga siamensis, Russ. J. Herpetol. 28); Köhler et al. 2023 (Boiga, Zootaxa 5270); Mahamud et al. 2022 (Fowlea schnurrenbergeri, Bangladesh J. Zool. 50); O'Shea et al. 2018 (Lycodon capucinus, Reptiles & Amphibians 25); Herlambang et al. 2022 (Cerberus schneiderii, Sci. Rep. 12); Lalrinhlua (MSc dissertation, Mizoram University; Indotyphlops jerdoni); Kanagavel 2013 (Oligodon nikhili, Reptile Rap 15); Vogel et al. 2014 (Trimeresurus mutabilis, Zootaxa 3786); Das 1998 (Boiga wallachi, J. South Asian Nat. Hist. 3); Slowinski et al. 2001 (Lycodon zawi, Proc. Calif. Acad. Sci. 52). Full citations are in each row's `sources`.
- **Colours and pattern** for about 190 snakes were read by hand from each snake's own description (`key_features`),
  so they share that row's sources. Pattern words: banded, blotched, striped, uniform.
- **Scale texture** (keeled/smooth) for 70 snakes also comes from Smith's genus accounts, same rule (every species Smith
  placed in the genus agrees, and no dataset had a value).
- **Pupil shape** for 60 snakes comes from Smith's genus accounts, only for genera where every species Smith covered has
  the same pupil, and only where no dataset had a value.
- **Group-level facts (stated by a source for a whole family or genus, applied only to empty boxes):**
  Shieldtails (Uropeltidae): round pupil, viviparous, burrowing, quiet temperament (Smith 1943 family account),
  smooth scales (Sharma 2007 family account), mostly night-active (Ganesh 2015). Blind snakes (Typhlopidae, Gerrhopilidae):
  smooth, polished scales (Smith 1943). Elapids except *Hydrophis platurus*: round pupil (Smith 1943). Smith's genus accounts
  for Oligodon, Dendrelaphis, Trachischium (species known by 1943), Naja, Laticauda and Python. Cat snakes, vine snakes and
  a few others: bite effects from WHO (2016) group statements, labelled as group-level in the text. Where a dataset already
  had a value it was kept.
- **Pass 2 (5 Dec 2026):** boxes a paper or book already in the sources states but that earlier passes left empty
  (Teretrurus pattern and habitats, *Boiga stoliczkae* and *Herpetoreas murlen* habitats, *Lycodon zawi* scales,
  several patterns from Smith/Sharma accounts, pupil of *Proahaetulla antiqua*). Each is cited in the row.
- **Whitaker, R. & Captain, A. (2004) *Snakes of India: The Field Guide.* Draco Books, Chengalpattu.** (All rights
  reserved.) Used for **facts only, rewritten in our own words, never its text**; the book is cited in each row it
  was used for. Pass 3 (5 Dec 2026) filled 180 red boxes for 92 snakes, empty
  boxes only. Rules used for this book:
  - Old book names were matched to today's names only where the species has not been split (for example *Ramphotyphlops
    braminus* = *Indotyphlops braminus*, *Enhydrina schistosa* = *Hydrophis schistosus*, *Argyrogena fasciolata* =
    *Platyceps plinii*, *Bungarus sindanus walli* = *Bungarus walli*). The book's "Andaman Keelback" (*Xenochrophis
    melanzostus*) was matched to *Fowlea tytleri*, today's name for the Andaman population (needs expert check).
  - Not used at all, because the book's species covers several of today's species: *Ahaetulla nasuta*, *Dendrelaphis pictus*,
    *Trimeresurus albolabris*, *Gloydius himalayanus*, *Boiga ochracea*, *Boiga ocellata*, *Dryocalamus nympha* (no account in our copy).
  - For snakes split or redrawn since 2004 (e.g. *Lycodon aulicus*, *Boiga ceylonensis*, *Craspedocephalus gramineus*,
    *Fowlea piscator*, *Ovophis monticola*), states and elevation were not taken from the book, because its range covers
    the old, wider species.
  - Not used: anything the book says "probably" or "as for the genus" about (except pit viper live-bearing, labelled
    group-level for *Craspedocephalus strigatus*), diets seen only in captivity, single clutch records, "none" or vague
    look-alikes ("other keelbacks"), and "at least X m" elevations (not a true maximum).
  - Scale texture filled only where all body scales are smooth or all are keeled; "smooth or weakly keeled" left empty.
  - Look-alikes are written as Scientific name: book's common name, plus how to tell them apart where the book says so.
  - Left empty on purpose although the book has text: temperament of *Eryx conicus* and *Xenopeltis unicolor* (sources disagree, see below).
  - New look-alikes and temperament for venomous snakes were added after the expert review sheet was sent, so the reviewers have not seen them yet.
  - The Texas field guides (Price 2009, University of Texas Press) in the same folder cover no Indian species and were not used.
- **Pass 4 (5 Dec 2026): second look at the sources already used.** Every red box was searched again in Sharma (2007),
  Smith (1943) and the species papers in the sources folder. 28 more boxes were filled (states, pattern, colours, scale
  texture, pupil, one key-features text), each cited in its row. Smith/Sharma names were matched to today's names only
  where the old name belongs to exactly one species today. Most of what is still red is not stated in any of these
  sources; "smooth or feebly keeled" scales, patterns that vary a lot, single records and type localities other than
  a clear state were left empty.
- **Pass 5 (5 Dec 2026): English Wikipedia (CC BY-SA), facts only, our own words.** Pages read for the snakes with the
  most red boxes; 31 boxes filled for 16 snakes, each row links its page. Two of these were yellow boxes (clutch size of
  *Oligodon russelius*: 4-5 eggs), now filled because a source turned up. Many of these pages are short stubs with no
  natural history (e.g. *Oligodon tillacki*, *Lycodon hypsirhinoides*, *Boiga quincunciata*); *Sinomicrurus gorei* and
  *Stoliczkia vanhnuailianai* have no page. *Rhabdophis bindi* states: Assam and Tripura only (the page's
  "Assam-Mizoram border" record was not counted as Mizoram).
- **Pass 6 (7 Dec 2026): research sheet compiled for this project** (one row per fact, with source and link).
  345 facts were offered (plus 209 "not documented" rows, which were left red). **185 were used** for 94 snakes and
  rewritten into our own words and value lists; each row's `sources` names the paper/page and what it was used for.
  Group-level statements (for a genus or family) are tagged `[group-level]` in `sources`. Not used, and why:
  - Biome (26): our biome values are coded categories from SquamBase/ReptTraits, not read from text descriptions.
  - Venom types (20): the sheet gave "mild / not medically significant", which is not a venom type; left for the experts.
    Two bite-symptom texts were used (*Platyceps ventromaculatus*, a hospital case report; *Dieurostus dussumieri*,
    fishermen's reports, labelled as such): the venom reviewers have not seen these yet.
  - Sources not safe or not reliable enough: Britannica, Thai National Parks, Animal Diversity Web (non-commercial
    licence), news sites, blogs, Kingsnake, SerpentResearch, Roundglass Sustain, an uncited university web page.
  - Single clutch records, captive or dissected counts from one female, and a Wikipedia clutch for a live-bearing pit
    viper that says it lays eggs.
  - "Seen near homes" when the source only mentions plantations, roads, fields, shipyards or beaches.
  - Scale texture where only scale-row counts or "smooth in front, keeled behind" were given; lengths given as
    snout-vent length or from one specimen; pupil of *Sahyadriophis uttaraghati* (genus says round, holotype elliptic).
  - Disagreements with earlier sources: pattern of *Gerrhopilus beddomii* (Sharma: dark back line), scale texture of
    *Chrysopelea paradisi* (Sharma: smooth to faintly keeled), temperament of *Xenopeltis unicolor* and *Dryocalamus nympha*.
  - Look-alikes that live only outside India (e.g. *Tropidolaemus wagleri*, *Hydrophis donaldi*, *Dendrelaphis formosus*).
  - Under review: the sheet says *Homalopsis buccata*, *Homalopsis hardwickii* and *Dendrelaphis caudolineolatus* are
    not confirmed in India (ZSI checklist / Reptile Database); they are still marked in_india=1 until checked.
- **Pass 7 (9 Dec 2026): second version of the research sheet.** 228 new facts; **148 used** for 62 snakes
  under the same rules as pass 6. New rule calls:
  - Smith (1943) statements for the whole shieldtail family (3-8 young, eat earthworms and soft insect larvae,
    "often seen on roads or in gardens after heavy rain") were used only in empty boxes and tagged `[group-level]`.
  - Maximum length taken from the largest of a measured type series (e.g. *Uropeltis caudomaculata* 37.5 cm), but
    not from a single specimen or from snout-vent length.
  - *Ophiophagus kaalinga*: Agumbe radio-telemetry study (Bhaisare et al.) used, as Das et al. (2024) place Western
    Ghats king cobras in this species; clutch 15-50 from R. Whitaker's article on Western Ghats king cobras.
  - One venom type added (*Rhabdophis helleri*: hemotoxic, from Reptile Database citing Weinstein 2017); not yet
    seen by the venom reviewers.
  - Not used: "mild" as a venom type, bite texts without symptoms, websites (Snakes of Taiwan, Wildlife SOS,
    Thailand Snakes, Sanctuary magazine), IUCN-derived statements, Taiwan/Iran-only observations, genus-wide diet
    lists, "smooth or feebly keeled" scales, variable patterns, and states from records on a state border.
- **Pupil and scales from species papers:** *Hebius taronensis* (keeled scales, round pupil; David et al. 2021), *Smithophis atemporalis*
  (round pupil; Giri et al. 2019). Four Teretrurus species (*T. travancoricus*, *T. siruvaniensis*, *T. periyarensis*, *T. agumbensis*):
  the paper (Cyriac et al.) says "pupil subcircular" (almost round), recorded here as round. Where a paper says only a few
  rows are slightly keeled (*Pareas andersonii*, *P. modestus*), scale texture is left empty.
- **Bite symptoms** for pit vipers, sea snakes and four kraits use WHO's group descriptions; the text says so, because no
  species-specific case reports were found.
- **Sources disagree (dataset value kept, needs an expert):** activity of *Calliophis melanurus*, *Oligodon taeniolatus*,
  *Spalerosophis diadema*, *Uropeltis macrolepis*; diet of *Fordonia leucobalia*, *Gerarda prevostiana*,
  *Spalerosophis atriceps*, *S. diadema*; temperament of *Eryx conicus* and *Xenopeltis unicolor* (left empty: Sharma/Smith and Wall disagree). Pupil shape in ReptTraits differs
  from Smith/Mallik for *Acrochordus granulatus*, *Ahaetulla anomala*, *A. flavescens*, *Lytorhynchus paradoxus*
  (dataset value kept); for *Ahaetulla malabarica* the species' own description (Mallik et al. 2020, horizontal pupil) is used.
- **Name check:** every book name was checked against our synonym list. Two old Smith names turned out to belong to
  other species and were moved: *Coluber fasciolatus* (banded racer) is *Platyceps plinii*, not *Lycodon fasciolatus*;
  *Elaphe leonardi* is *Archelaphe bella*, not *Rhabdophis leonardi*.
- Dropped on purpose (almost never recorded): average length, head shape, maximum lifespan.
- **Active months** (`season_active`) for 64 snakes come from GBIF (step 9), only when empty and only for snakes with at
  least 20 CC0/CC BY records: the shortest run of months holding 80% of the records. This means "months most often
  recorded", not a confirmed active season; the API returns it with `active_months_source` saying so.
- Anything a source does not state is **left empty** (no guesswork). Each row's `sources` column lists what that
  row is based on.

### Sources for names in Indian languages (`data/curated/india_names_worklist.csv`)

Names are facts about how people talk, so they are recorded as given. **All names are unverified** until native
speakers check them. Besides Wikidata (CC0) and Wikipedia (English, Punjabi and Odia), names came from:
- Government: MP Forest Department snake poster (https://mpforest.gov.in/img/files/Pre_snake.pdf); Goa Forest
  Department, fauna of North Goa (https://forest.goa.gov.in/sites/default/files/2022-06/ffnorth.pdf).
- Papers and books: checklist of the herpetofauna of Telangana (Journal of Threatened Taxa); IJMR 159(3&4)
  supplement S2, local snake names in Odisha; a vernacular-name list in core.ac.uk/download/11821943.pdf;
  M.S. Khan (2012) Common English and Urdu names of amphibians and reptiles of Pakistan; U. Singh, Khasi-English
  Dictionary (archive.org); *Saanp aur Ham* (Hindi book, archive.org); Xobdo Assamese dictionary.
- Popular and news articles (used only as evidence that a name is in use): Telangana Today, Gomantak Times,
  Asianet News, The Daily Star Bangla, Khoborsangjog, Onlinekhabar, JLR Explore (Vipers of Karnataka),
  wildlifeofpakistan.com, a Kerala snake booklet (fliphtml5), Know About Kannada Language blog, k9sfangs blog,
  Santosh Takaler's snake myths slides.


### References for antivenom links (`species_antivenoms`, set in `scripts/02_build_db.py`)

- Senji Laxme, R.R., Khochare, S., de Souza, H.F., Ahuja, B., Suranse, V., Martin, G., Whitaker, R. & Sunagar, K. (2019)
  Beyond the 'big four': Venom profiling of the medically important yet neglected Indian snakes reveals disturbing
  antivenom deficiencies. PLoS Negl Trop Dis 13(12): e0007899. https://doi.org/10.1371/journal.pntd.0007899
  Used for: Indian polyvalent ASV is made against Naja naja, Bungarus caeruleus, Daboia russelii, Echis carinatus.
- Ministry of Health & Family Welfare (2016). Standard Treatment Guidelines: Management of Snakebite.
- Khochare, S., Senji Laxme, R.R., Jaikumar, P., Kaur, N., Attarde, S., Martin, G. & Sunagar, K. (2023) Fangs in the
  Ghats: Preclinical insights into the medical importance of pit vipers from the Western Ghats. Int J Mol Sci 24(11):
  9516. https://doi.org/10.3390/ijms24119516  Used for: Hypnale hypnale marked `not_effective` (tests in mice).
- Every other snake has no antivenom link, meaning "not known", not "no antivenom needed".

### References consulted for venom status (`data/curated/venom_genus_rules.csv`)

Every rule has its source in the file's `source` column; the notes are our own wording. One line per genus:
- *Rhabdophis* → venomous: https://en.wikipedia.org/wiki/Rhabdophis
- *Boiga* → mildly_venomous: https://en.wikipedia.org/wiki/Boiga_forsteni
- *Ahaetulla* → mildly_venomous: https://en.wikipedia.org/wiki/Ahaetulla
- *Proahaetulla* → mildly_venomous: Mallik et al. 2019, PLOS ONE 14(7): e0218851, doi:10.1371/journal.pone.0218851; https://en.wikipedia.org/wiki/Ahaetulla
- *Chrysopelea* → mildly_venomous: https://en.wikipedia.org/wiki/Chrysopelea
- *Psammodynastes* → mildly_venomous: https://www.helsinki.fi/en/news/evolution/viper-mimicking-snake-asia-unique-branch-reptile-evolutionary-tree
- *Lycodon* → likely_non_venomous: https://en.wikipedia.org/wiki/Lycodon; https://www.britannica.com/animal/wolf-snake
- *Dinodon* → likely_non_venomous: https://www.wikiwand.com/en/articles/Dinodon (redirects to Lycodon)
- *Dendrelaphis* → likely_non_venomous: https://en.wikipedia.org/wiki/Dendrelaphis
- *Oligodon* → likely_non_venomous: https://en.wikipedia.org/wiki/Oligodon_arnensis; https://en.wikipedia.org/wiki/Oligodon_taeniolatus; https://biosch.hku.hk/ecology/hkreptiles/snake/Oligodon_cinereus_cinereus.html
- *Fowlea* → likely_non_venomous: https://en.wikipedia.org/wiki/Fowlea_piscator
- *Amphiesma* → likely_non_venomous: Guo et al. 2014, Zootaxa 3873(4): 425-440, doi:10.11646/zootaxa.3873.4.5
- *Atretium* → likely_non_venomous: https://en.wikipedia.org/wiki/Atretium
- *Ptyas* → likely_non_venomous: https://en.wikipedia.org/wiki/Rat_snake; https://eol.org/pages/35519/articles
- *Coelognathus* → likely_non_venomous: https://en.wikipedia.org/wiki/Coelognathus_radiatus; https://en.wikipedia.org/wiki/Rat_snake
- *Elaphe* → likely_non_venomous: https://www.britannica.com/animal/rat-snake
- *Euprepiophis* → likely_non_venomous: https://en.wikipedia.org/wiki/Euprepiophis
- *Gonyosoma* → likely_non_venomous: https://en.wikipedia.org/wiki/Rat_snake
- *Oreocryptophis* → likely_non_venomous: https://en.wikipedia.org/wiki/Oreocryptophis; https://en.wikipedia.org/wiki/Rat_snake
- *Sibynophis* → likely_non_venomous: https://en.wikipedia.org/wiki/Sibynophis; https://en.wikipedia.org/wiki/Sibynophiinae
- *Calamaria* → likely_non_venomous: https://singapore.biodiversity.online/taxo4254/mainSpace/Calamaria%20schlegeli.html
- *Lytorhynchus* → likely_non_venomous: https://en.wikipedia.org/wiki/Lytorhynchus_diadema
- *Wallophis* → likely_non_venomous: https://en.wikipedia.org/wiki/Wallophis
- *Plagiopholis* → likely_non_venomous: https://en.wikipedia.org/wiki/Pseudoxenodontinae
- *Pseudoxenodon* → mildly_venomous: https://en.wikipedia.org/wiki/Pseudoxenodon_macrops; https://en.wikipedia.org/wiki/Pseudoxenodontinae
- *Platyceps* → mildly_venomous: Weinstein et al., Toxicon (WCH hazard levels for non-front-fanged colubroids): https://www.ndm.ox.ac.uk/publications/394096
- *Thamnophis* → mildly_venomous: https://en.wikipedia.org/wiki/Common_garter_snake; https://cpw.state.co.us/species/terrestrial-garter-snake
- Genera with no rule (no source found yet, so their snakes stay `unknown` = treat as venomous): Anguiculus, Archelaphe, Dryocalamus, Gongylosoma, Hebius, Herpetoreas, Liopeltis, Rhabdops, Sahyadriophis, Smithophis, Spalerosophis, Trachischium, Trimerodytes, Wallaceophis, Xenochrophis.

### GBIF records (steps 8-9)

- GBIF.org occurrence search API, records in India licensed **CC0 or CC BY 4.0 only** (iNaturalist's CC BY-NC
  records are excluded by this filter). The datasets used and their record counts are listed
  per snake in `data/gbif/gbif_india.json`; credit "GBIF.org and its data publishers".
- Used for: extra India states (a state needs at least 2 records; source = 'gbif') and `gbif_month_counts`
  (when people have found the snake, Jan..Dec). Month counts are shown as "when it is most often found",
  not as a confirmed active season.

### Licences of the sources

- Used with credit: The Reptile Database (CC BY 4.0), GBIF.org records (CC0 / CC BY 4.0 only), Wikidata (CC0),
  SquamBase (CC0). Facts from Wikipedia (CC BY-SA), government documents, books and papers are written in our own
  words, never copied.
- **IUCN Red List:** assessments are not included, because IUCN's terms restrict reuse. Only the IUCN ID is kept, so
  apps can link to the species' page on iucnredlist.org. India's legal protection (Wildlife Act schedule) and CITES
  appendices are included.
- **ReptTraits:** the dataset's licence isn't stated, so its file isn't redistributed here (download link above).
- **iNaturalist observations** (CC BY-NC) are not used; GBIF data is filtered to CC0 / CC BY records.

### Credit lines (required by CC BY 4.0)

> Taxonomy and distribution data: The Reptile Database (Uetz, P., Freed, P., Aguilar, R., Reyes, F., Kudera, J. &
> Hošek, J., eds.), www.reptile-database.org, licensed under CC BY 4.0. Species traits: SquamBase (Meiri 2024, CC0)
> and ReptTraits (Oskyrko, Mi, Meiri & Du 2024). Indian species list and legal status: Checklist of Fauna of India:
> Reptilia v2.0 (Zoological Survey of India, 2025). Names and identifiers: Wikidata (CC0). Occurrence records: GBIF.org (CC0 / CC BY 4.0 records only).
