-- Snake database schema (SQLite; written in plain SQL so it can move to PostgreSQL later)
-- Lists/sets are stored as JSON text arrays, e.g. '["forest","grassland"]'.

PRAGMA foreign_keys = ON;

-- ---------- reference tables ----------
CREATE TABLE countries (
    code TEXT PRIMARY KEY,              -- ISO 3166-1 alpha-2, e.g. 'IN'
    name TEXT NOT NULL
);

CREATE TABLE india_states (
    code TEXT PRIMARY KEY,              -- e.g. 'KL'
    name TEXT NOT NULL,
    is_union_territory INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE languages (
    code TEXT PRIMARY KEY,              -- ISO 639 code, e.g. 'ta'
    name TEXT NOT NULL,                 -- 'Tamil'
    native_name TEXT,                   -- 'தமிழ்'
    script TEXT,                        -- 'Tamil'
    is_indian INTEGER NOT NULL DEFAULT 0
);

-- ---------- the main table: one row per species ----------
CREATE TABLE species (
    id                     INTEGER PRIMARY KEY,
    slug                   TEXT NOT NULL UNIQUE,          -- 'naja-naja'
    scientific_name        TEXT NOT NULL UNIQUE,          -- 'Naja naja'
    genus                  TEXT NOT NULL,
    species_epithet        TEXT,
    author                 TEXT,
    year_described         INTEGER,
    family                 TEXT NOT NULL,
    subfamily              TEXT,
    is_type_species        INTEGER DEFAULT 0,

    -- venom & medical  (NEVER show 'non_venomous' to users unless venom_verified = 1)
    venom_status           TEXT NOT NULL DEFAULT 'unknown'
        CHECK (venom_status IN ('highly_venomous','venomous','mildly_venomous',
                                'likely_non_venomous','non_venomous','unknown')),
    venom_status_source    TEXT,       -- 'family_rule' | 'reptile_db_flag' | 'expert' | 'who_list'
    venom_verified         INTEGER NOT NULL DEFAULT 0,
    venom_verified_by      TEXT,
    venom_verified_date    TEXT,
    medically_important    INTEGER,    -- WHO category: 1 = highest importance, 2 = secondary, NULL = not listed
    is_big_four            INTEGER NOT NULL DEFAULT 0,
    venom_types            TEXT,       -- JSON: ["neurotoxic","hemotoxic","cytotoxic","myotoxic","nephrotoxic"]
    fang_type              TEXT CHECK (fang_type IN ('front_fixed','front_hinged','rear','none') OR fang_type IS NULL),
    venom_note             TEXT,       -- short plain-language note, e.g. 'Rear-fanged; venom not medically significant'
    bite_symptoms          TEXT,
    first_aid_notes        TEXT,

    -- appearance (also useful for the image model later)
    max_length_cm          REAL,
    colors                 TEXT,       -- JSON
    pattern                TEXT,       -- banded / striped / blotched / spotted / plain / ...
    pupil_shape            TEXT,       -- round / vertical
    scale_texture          TEXT,       -- keeled / smooth
    key_features           TEXT,       -- how to recognise it (our own words)

    -- behaviour & ecology
    activity               TEXT,       -- diurnal / nocturnal / crepuscular
    lifestyle              TEXT,       -- JSON: ["terrestrial","arboreal","aquatic","marine","fossorial"]
    habitats               TEXT,       -- JSON
    diet                   TEXT,       -- JSON
    reproduction           TEXT CHECK (reproduction IN ('oviparous','viviparous','ovoviviparous','both') OR reproduction IS NULL),
    clutch_size_min        INTEGER,
    clutch_size_max        INTEGER,
    temperament            TEXT,
    foraging_mode          TEXT,       -- active / ambush / mixed
    biome                  TEXT,       -- main biome, e.g. 'Tropical & Subtropical Moist Broadleaf Forests'

    -- distribution
    elevation_min_m        INTEGER,
    elevation_max_m        INTEGER,
    range_map_geojson      TEXT,

    -- conservation & law
    cites_appendix         TEXT,       -- I / II / III
    india_wpa_schedule     TEXT,       -- Wild Life (Protection) Amendment Act 2022: 'I' (highest protection) or 'II'

    -- India focus
    in_india               INTEGER NOT NULL DEFAULT 0,
    in_zsi_checklist       INTEGER,    -- 1 = on India's official checklist (ZSI 2025); 0 = marked Indian by other sources only
    india_endemic          INTEGER,
    seen_near_homes        TEXT,       -- often / sometimes / rarely
    season_active          TEXT,       -- JSON: month numbers
    gbif_records           INTEGER,    -- GBIF records in India (CC0 / CC BY only)
    gbif_month_counts      TEXT,       -- JSON: 12 counts, Jan..Dec = when people found it (not exactly 'active')
    rescue_advice          TEXT,

    -- for the image model later
    reptile_db_photo_count INTEGER,
    image_count            INTEGER DEFAULT 0,
    model_supported        INTEGER DEFAULT 0,

    -- housekeeping
    completeness_score     REAL,       -- 0..1, how many key fields are filled
    trait_sources          TEXT,
    facts_sources          TEXT,       -- where the hand-researched facts (species_facts.csv) came from
    facts_verified         INTEGER NOT NULL DEFAULT 0,
    facts_verified_by      TEXT,       -- JSON: which dataset each trait value came from, e.g. {"max_length_cm": "squambase"}
    recent_change          TEXT,       -- taxonomic change noted in the latest Reptile Database release
    created_at             TEXT DEFAULT (datetime('now')),
    updated_at             TEXT DEFAULT (datetime('now'))
);

-- ---------- names ----------
CREATE TABLE vernacular_names (
    id               INTEGER PRIMARY KEY,
    species_id       INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    name             TEXT NOT NULL,          -- in its own script: 'நல்ல பாம்பு'
    transliteration  TEXT,                   -- in English letters: 'Nalla paambu'
    lang             TEXT NOT NULL REFERENCES languages(code),
    region_state     TEXT REFERENCES india_states(code),   -- where this name is used (NULL = widely)
    is_preferred     INTEGER NOT NULL DEFAULT 0,
    shared_with_other_species INTEGER NOT NULL DEFAULT 0,  -- one local name used for several snakes
    source           TEXT NOT NULL,          -- 'reptile_db' | 'wikidata' | 'community' | ...
    verified         INTEGER NOT NULL DEFAULT 0,
    verified_by      TEXT,
    UNIQUE (species_id, name, lang)
);

CREATE TABLE synonyms (
    species_id  INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,
    PRIMARY KEY (species_id, name)
);

CREATE TABLE subspecies (
    id          INTEGER PRIMARY KEY,
    species_id  INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,             -- with author, as listed
    common_name TEXT
);

-- ---------- where it lives ----------
CREATE TABLE species_countries (
    species_id   INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    country_code TEXT NOT NULL REFERENCES countries(code),
    status       TEXT NOT NULL DEFAULT 'native' CHECK (status IN ('native','introduced','uncertain')),
    source       TEXT NOT NULL,
    PRIMARY KEY (species_id, country_code)
);

CREATE TABLE species_india_states (
    species_id  INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    state_code  TEXT NOT NULL REFERENCES india_states(code),
    source      TEXT NOT NULL,
    verified    INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (species_id, state_code)
);

-- ---------- medical ----------
CREATE TABLE antivenoms (
    id            INTEGER PRIMARY KEY,
    product_name  TEXT NOT NULL,
    manufacturer  TEXT,
    country_code  TEXT REFERENCES countries(code),
    is_polyvalent INTEGER
);

CREATE TABLE species_antivenoms (
    species_id   INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    antivenom_id INTEGER NOT NULL REFERENCES antivenoms(id) ON DELETE CASCADE,
    effectiveness TEXT,                       -- 'specific' | 'paraspecific' | 'not_effective' (no row = not known)
    source       TEXT,
    PRIMARY KEY (species_id, antivenom_id)
);

-- ---------- awareness ----------
CREATE TABLE lookalikes (
    species_id            INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    lookalike_species_id  INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    how_to_tell_apart     TEXT,
    PRIMARY KEY (species_id, lookalike_species_id)
);

CREATE TABLE myths (
    id          INTEGER PRIMARY KEY,
    species_id  INTEGER REFERENCES species(id) ON DELETE CASCADE,   -- NULL = about snakes in general
    myth        TEXT NOT NULL,
    fact        TEXT NOT NULL,
    lang        TEXT NOT NULL DEFAULT 'en' REFERENCES languages(code)
);

-- ---------- links & provenance ----------
CREATE TABLE external_ids (
    species_id   INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    source       TEXT NOT NULL,   -- 'reptile_db' | 'wikidata' | 'gbif' | 'inaturalist' | 'ncbi' | 'itis' | 'iucn'
    external_id  TEXT NOT NULL,
    PRIMARY KEY (species_id, source)
);

CREATE TABLE sources (
    id          INTEGER PRIMARY KEY,
    key         TEXT NOT NULL UNIQUE,     -- 'reptile_db_2026_10'
    title       TEXT NOT NULL,
    url         TEXT,
    license     TEXT,
    credit_line TEXT,                     -- what to show on the app's Credits screen
    accessed    TEXT
);

-- internal notes for curators; NOT for publishing in the app or API
CREATE TABLE curation_notes (
    id          INTEGER PRIMARY KEY,
    species_id  INTEGER NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    source      TEXT NOT NULL,
    note_type   TEXT NOT NULL,            -- 'distribution_text' | 'todo' | ...
    text        TEXT NOT NULL
);

CREATE INDEX idx_species_family   ON species(family);
CREATE INDEX idx_species_venom    ON species(venom_status);
CREATE INDEX idx_species_india    ON species(in_india);
CREATE INDEX idx_vern_name        ON vernacular_names(name);
CREATE INDEX idx_vern_translit    ON vernacular_names(transliteration);
CREATE INDEX idx_vern_lang        ON vernacular_names(lang);
CREATE INDEX idx_syn_name         ON synonyms(name);
CREATE INDEX idx_sc_country       ON species_countries(country_code);
CREATE INDEX idx_sis_state        ON species_india_states(state_code);
