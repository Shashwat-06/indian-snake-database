# Data licence: CC BY-SA 4.0

The **data** in this repository is licensed under the
**Creative Commons Attribution-ShareAlike 4.0 International licence (CC BY-SA 4.0)**.

- Summary: https://creativecommons.org/licenses/by-sa/4.0/
- Full legal text: https://creativecommons.org/licenses/by-sa/4.0/legalcode

"The data" means:

- `snakes.db`
- everything in `data/curated/`
- the exported JSON in `web/data/`
- the text and facts shown on the website (https://indian-snakes.vercel.app)
- responses from the API (https://indian-snakes-api.vercel.app)

The **code** (`scripts/`, `api/`, `web/` apart from `web/data/`) is licensed under the MIT licence. See `LICENSE`.

## What you must do when you use the data

You may copy, share and adapt the data for any purpose, including commercial use, as long as you:

1. **Give credit.** Wherever the data is used or shown (an app's About screen, a website footer, a paper, a report, a
   dataset or model description), name the project and its author, link to the repository, and say whether you
   changed the data. Use this credit line or equivalent:

   > Data: Indian Snake Database by Shashwat (https://github.com/Shashwat-06/indian-snake-database), licensed CC BY-SA 4.0.

2. **Credit the underlying sources.** In particular The Reptile Database (CC BY 4.0) and GBIF.org. The exact credit
   lines are in the README under "Credits", and in the API at `/credits`.

3. **Share alike.** If you publish an adapted version of the data, release it under CC BY-SA 4.0 (or a compatible
   licence).

## Third-party input files

The source files in `data/` that come from other projects keep their own licences:

| File | Source | Licence |
|---|---|---|
| `data/interim/snakes_parsed.json` | The Reptile Database (checklist, synonyms, 2020 data dump) | CC BY 4.0 |
| `data/wikidata/wikidata_snakes.json` | Wikidata | CC0 1.0 |
| `data/traits/Supplementary_Table_S1_-_squamBase1.xlsx` | SquamBase 1.0 (Meiri 2024) | CC0 1.0 |
| `data/gbif/gbif_india.json` | GBIF.org (only CC0 / CC BY 4.0 records) | CC BY 4.0 (credit "GBIF.org and its data publishers") |
| `data/zsi/zsi_reptilia_2025_snakes.csv` | Checklist of Fauna of India: Reptilia v2.0, Zoological Survey of India (2025) | Government publication; snake names, legal schedules and CITES appendices only |

## Facts from books and papers

Facts taken from published books and papers are written in our own words, with no text, tables or images copied.
The source is cited in each row's `sources` column.

## No warranty

The data is provided "as is". It is **not medical advice**. Venom and safety information has not yet been checked by
an expert. After any snakebite, go to the nearest hospital with anti-snake venom.
