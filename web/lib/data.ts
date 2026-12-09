// Reads the JSON files made by scripts/10_export_web.py. Runs only at build time (server side).
import fs from "node:fs";
import path from "node:path";

const DATA_DIR = path.join(process.cwd(), "data");

function readJson<T>(file: string): T {
  return JSON.parse(fs.readFileSync(path.join(DATA_DIR, file), "utf-8")) as T;
}

export type VenomStatus =
  | "highly_venomous"
  | "venomous"
  | "mildly_venomous"
  | "likely_non_venomous"
  | "non_venomous"
  | "unknown";

export interface VenomSummary {
  status: VenomStatus;
  label: string;
  expert_verified: boolean;
}

export interface SnakeSummary {
  slug: string;
  scientific_name: string;
  english_name: string | null;
  family: string;
  venom: VenomSummary;
  big_four: boolean;
  endemic: boolean;
  states: string[];
  local_names: Record<string, string[]>;
  max_length_cm: number | null;
  completeness: number | null;
  search: string;
}

export interface NameEntry {
  name: string;
  transliteration: string | null;
  preferred: boolean;
  verified: boolean;
}

export interface Lookalike {
  slug: string;
  scientific_name: string;
  english_name: string | null;
  how_to_tell_apart: string | null;
  venom: VenomSummary & { advice: string };
}

export interface Snake {
  slug: string;
  scientific_name: string;
  author: string | null;
  year_described: number | null;
  family: string;
  subfamily: string | null;
  names: Record<string, { language: string | null; names: NameEntry[] }>;
  venom: VenomSummary & {
    advice: string;
    fang_type: string | null;
    note: string | null;
    venom_types: string[] | null;
    who_medical_category: number | null;
    who_medical_category_text: string | null;
    big_four: boolean;
    bite_symptoms: string | null;
    first_aid: string;
    first_aid_is_general: boolean;
    first_aid_source: string | null;
    antivenoms: { product: string; effectiveness: string; source: string }[];
    antivenom_note: string | null;
    antivenom_note_source: string | null;
  };
  identify: {
    key_features: string | null;
    max_length_cm: number | null;
    colours: string[] | null;
    pattern: string | null;
    pupil_shape: string | null;
    scale_texture: string | null;
    lookalikes: Lookalike[];
  };
  life: {
    activity: string | null;
    lifestyle: string[] | null;
    habitats: string[] | null;
    diet: string[] | null;
    reproduction: string | null;
    clutch_size: [number | null, number | null] | null;
    temperament: string | null;
    foraging_mode: string | null;
    biome: string | null;
    elevation_m: [number | null, number | null] | null;
  };
  where: {
    countries: { code: string; name: string; status: string }[];
    india: {
      found_in_india: boolean;
      endemic_to_india: boolean;
      on_official_checklist: boolean;
      states: { code: string; name: string; source: string }[];
    };
    records_by_month: number[] | null;
    active_months: number[] | null;
    active_months_source: string | null;
  };
  safety: { seen_near_homes: string | null; rescue_advice: string | null };
  law: { india_wildlife_act_schedule: string | null; cites_appendix: string | null };
  myths: { myth: string; fact: string }[];
  links: Record<string, string>;
  sources: { facts: string | null; traits: Record<string, string> | null; venom_status: string | null };
  facts_expert_verified: boolean;
  completeness: number | null;
}

export interface StateInfo {
  code: string;
  name: string;
  is_union_territory: number;
  snake_count: number;
}

export interface LanguageInfo {
  code: string;
  name: string;
  native_name: string | null;
  snakes_with_names: number;
  names: number;
}

export interface Credit {
  key: string;
  title: string;
  url: string | null;
  license: string | null;
  credit_line: string | null;
}

export interface Stats {
  species_worldwide: number;
  species_in_india: number;
  venomous_in_india: number;
  endemic_to_india: number;
  indian_language_names: number;
  species_with_local_names: number;
  languages_with_names: number;
  states_with_records: number;
  fields: { field: string; label: string; filled: number; total: number }[];
}

export const getIndex = () => readJson<SnakeSummary[]>("snakes.json");
export const getSnake = (slug: string) => readJson<Snake>(path.join("snakes", `${slug}.json`));
export const getStates = () => readJson<StateInfo[]>("states.json");
export const getLanguages = () => readJson<LanguageInfo[]>("languages.json");
export const getCredits = () => readJson<Credit[]>("credits.json");
export const getMyths = () => readJson<{ myth: string; fact: string }[]>("myths.json");
export const getStats = () => readJson<Stats>("stats.json");
