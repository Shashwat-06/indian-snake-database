// Plain-English labels for the coded values in the database.

export const VENOM_ORDER = [
  "highly_venomous",
  "venomous",
  "mildly_venomous",
  "unknown",
  "likely_non_venomous",
  "non_venomous",
] as const;

export const VENOM_FILTER_LABELS: Record<string, string> = {
  highly_venomous: "Highly venomous",
  venomous: "Venomous",
  mildly_venomous: "Mildly venomous",
  unknown: "Unknown (treat as venomous)",
  likely_non_venomous: "Probably harmless",
};

const WORDS: Record<string, string> = {
  // activity
  diurnal: "Active by day",
  nocturnal: "Active at night",
  crepuscular: "Active at dawn and dusk",
  cathemeral: "Active day and night",
  // lifestyle
  terrestrial: "On the ground",
  arboreal: "In trees and bushes",
  fossorial: "Burrowing",
  semi_aquatic: "Near and in water",
  aquatic: "In fresh water",
  marine: "In the sea",
  rock_dwelling: "Among rocks",
  // reproduction
  oviparous: "Lays eggs",
  viviparous: "Gives birth to live young",
  ovoviviparous: "Gives birth to live young (eggs hatch inside the mother)",
  both: "Lays eggs or gives birth",
  // fangs
  none: "No fangs",
  rear: "Grooved fangs at the back of the mouth",
  front_fixed: "Fixed fangs at the front (cobras, kraits, sea snakes)",
  front_hinged: "Long folding fangs at the front (vipers)",
  // pupil / scales
  round: "Round",
  vertical: "Vertical (cat-like)",
  horizontal: "Horizontal",
  smooth: "Smooth",
  keeled: "Keeled (ridged)",
  // seen near homes
  often: "Often",
  sometimes: "Sometimes",
  rarely: "Rarely",
  // habitats
  "marine neritic": "Coastal sea",
};

export function label(value: string | null | undefined): string {
  if (!value) return "";
  const key = value.trim();
  if (WORDS[key]) return WORDS[key];
  return key.replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());
}

export function list(values: string[] | null | undefined): string {
  if (!values || values.length === 0) return "";
  return values.map((v) => label(v)).join(", ");
}

export function pattern(value: string | null): string {
  if (!value) return "";
  return value
    .split("/")
    .map((p) => label(p))
    .join(" / ");
}

export function range(r: [number | null, number | null] | null, unit = ""): string {
  if (!r) return "";
  const [a, b] = r;
  if (a != null && b != null) return a === b ? `${a}${unit}` : `${a}–${b}${unit}`;
  if (b != null) return `up to ${b}${unit}`;
  if (a != null) return `from ${a}${unit}`;
  return "";
}

export const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

export function displayName(s: { english_name: string | null; scientific_name: string }): string {
  return s.english_name || s.scientific_name;
}

// The facts "sources" text is one string with sources separated by "; ". Split it at top level only,
// so semicolons inside brackets stay with their source.
export function splitSources(text: string | null): string[] {
  if (!text) return [];
  const out: string[] = [];
  let depth = 0;
  let current = "";
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (ch === "(" || ch === "[") depth++;
    if (ch === ")" || ch === "]") depth = Math.max(0, depth - 1);
    if (ch === ";" && depth === 0) {
      if (current.trim()) out.push(current.trim());
      current = "";
      continue;
    }
    current += ch;
  }
  if (current.trim()) out.push(current.trim());
  return out;
}

export const LINK_LABELS: Record<string, string> = {
  reptile_database: "The Reptile Database",
  wikidata: "Wikidata",
  gbif: "GBIF",
  inaturalist: "iNaturalist",
  ncbi: "NCBI Taxonomy",
  itis: "ITIS",
  iucn_red_list: "IUCN Red List",
};

// Capitalise the first letter of a sentence taken from the data.
export function cap(text: string | null | undefined): string {
  if (!text) return "";
  return text.charAt(0).toUpperCase() + text.slice(1);
}
