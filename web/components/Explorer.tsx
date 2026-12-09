"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import type { LanguageInfo, SnakeSummary, StateInfo } from "@/lib/data";
import { displayName } from "@/lib/format";
import { DANGER_GROUPS, DangerIcon, VenomBadge, dangerGroup, type DangerGroup } from "./VenomBadge";

const PAGE = 48;

type Filters = { q: string; state: string; danger: DangerGroup | ""; family: string; lang: string; bigFour: boolean };
const EMPTY: Filters = { q: "", state: "", danger: "", family: "", lang: "", bigFour: false };

// Filters live in the address bar (e.g. /?state=KL&danger=danger), so any view can be shared as a link.
function readUrl(): Filters {
  const p = new URLSearchParams(window.location.search);
  const danger = p.get("danger") ?? "";
  return {
    q: p.get("q") ?? "",
    state: (p.get("state") ?? "").toUpperCase(),
    danger: (["danger", "mild", "unknown", "harmless"].includes(danger) ? danger : "") as Filters["danger"],
    family: p.get("family") ?? "",
    lang: p.get("lang") ?? "",
    bigFour: p.get("big4") === "1",
  };
}

function writeUrl(f: Filters) {
  const p = new URLSearchParams();
  if (f.q) p.set("q", f.q);
  if (f.state) p.set("state", f.state);
  if (f.danger) p.set("danger", f.danger);
  if (f.family) p.set("family", f.family);
  if (f.lang) p.set("lang", f.lang);
  if (f.bigFour) p.set("big4", "1");
  const qs = p.toString();
  window.history.replaceState(null, "", qs ? `?${qs}` : window.location.pathname);
}

export function Explorer({
  snakes,
  states,
  languages,
}: {
  snakes: SnakeSummary[];
  states: StateInfo[];
  languages: LanguageInfo[];
}) {
  const [f, setF] = useState<Filters>(EMPTY);
  const [ready, setReady] = useState(false);
  const [shown, setShown] = useState(PAGE);

  useEffect(() => {
    setF(readUrl());
    setReady(true);
  }, []);
  useEffect(() => {
    if (ready) writeUrl(f);
    setShown(PAGE);
  }, [f, ready]);

  const set = <K extends keyof Filters>(key: K, value: Filters[K]) => setF((old) => ({ ...old, [key]: value }));

  const families = useMemo(() => Array.from(new Set(snakes.map((s) => s.family))).sort(), [snakes]);
  const langsWithNames = languages.filter((l) => l.snakes_with_names > 0);
  const stateName = states.find((s) => s.code === f.state)?.name;

  // Everything except the danger filter, so the danger chips can show counts.
  const base = useMemo(() => {
    const needle = f.q.trim().toLowerCase();
    return snakes.filter(
      (s) =>
        (!needle || s.search.includes(needle)) &&
        (!f.state || s.states.includes(f.state)) &&
        (!f.family || s.family === f.family) &&
        (!f.bigFour || s.big_four),
    );
  }, [snakes, f.q, f.state, f.family, f.bigFour]);

  const counts = useMemo(() => {
    const c: Record<DangerGroup, number> = { danger: 0, mild: 0, unknown: 0, harmless: 0 };
    base.forEach((s) => c[dangerGroup(s.venom.status)]++);
    return c;
  }, [base]);

  const results = f.danger ? base.filter((s) => dangerGroup(s.venom.status) === f.danger) : base;
  const filtered = f.q || f.state || f.danger || f.family || f.bigFour;

  return (
    <section className="explorer" aria-label="Find snakes">
      <div className="finder">
        <div className="finder-row">
          <label className="finder-state">
            <span>Where are you?</span>
            <select value={f.state} onChange={(e) => set("state", e.target.value)}>
              <option value="">All of India</option>
              {states.map((s) => (
                <option key={s.code} value={s.code}>
                  {s.name} ({s.snake_count})
                </option>
              ))}
            </select>
          </label>
          <label className="finder-search">
            <span>Search any name</span>
            <input
              type="search"
              placeholder="cobra, नाग, நாகம், Naja naja…"
              value={f.q}
              onChange={(e) => set("q", e.target.value)}
            />
          </label>
        </div>

        <div className="chips-row" role="group" aria-label="Danger level">
          <button className={`chip ${f.danger === "" ? "on" : ""}`} onClick={() => set("danger", "")}>
            All <b>{base.length}</b>
          </button>
          {DANGER_GROUPS.map((g) => (
            <button
              key={g.key}
              className={`chip chip-${g.key} ${f.danger === g.key ? "on" : ""}`}
              onClick={() => set("danger", f.danger === g.key ? "" : g.key)}
              title={g.hint}
            >
              <DangerIcon group={g.key} size={14} /> {g.label} <b>{counts[g.key]}</b>
            </button>
          ))}
        </div>

        <details className="more-filters">
          <summary>More filters</summary>
          <div className="finder-row">
            <select value={f.family} onChange={(e) => set("family", e.target.value)} aria-label="Family">
              <option value="">All families</option>
              {families.map((x) => (
                <option key={x} value={x}>
                  {x}
                </option>
              ))}
            </select>
            <select value={f.lang} onChange={(e) => set("lang", e.target.value)} aria-label="Show names in">
              <option value="">Show names in: English</option>
              {langsWithNames.map((l) => (
                <option key={l.code} value={l.code}>
                  Show names in: {l.name}
                  {l.native_name ? ` (${l.native_name})` : ""}
                </option>
              ))}
            </select>
            <label className="check">
              <input type="checkbox" checked={f.bigFour} onChange={(e) => set("bigFour", e.target.checked)} />
              Only the &quot;Big Four&quot;
            </label>
          </div>
        </details>
      </div>

      {f.danger === "danger" && stateName && (
        <p className="callout">
          <DangerIcon group="danger" /> {results.length} dangerous snake{results.length === 1 ? "" : "s"} recorded in{" "}
          {stateName}. If one bites, go straight to a hospital with anti-snake venom.
        </p>
      )}

      <p className="result-count">
        {results.length} of {snakes.length} snakes
        {stateName ? ` in ${stateName}` : ""} · most dangerous first
        {filtered ? (
          <>
            {" · "}
            <button className="link-button" onClick={() => setF({ ...EMPTY, lang: f.lang })}>
              clear filters
            </button>
          </>
        ) : null}
      </p>

      <ul className="cards">
        {results.slice(0, shown).map((s) => {
          const g = dangerGroup(s.venom.status);
          const local = f.lang ? s.local_names[f.lang]?.[0] : null;
          return (
            <li key={s.slug}>
              <Link href={`/snakes/${s.slug}/`} className={`card card-${g}`}>
                <div className="card-top">
                  <VenomBadge status={s.venom.status} label={s.venom.label} />
                  {s.big_four && <span className="tag tag-dark">Big Four</span>}
                  {s.endemic && <span className="tag">Only in India</span>}
                </div>
                <h3>{displayName(s)}</h3>
                <p className="sci">{s.scientific_name}</p>
                {f.lang && <p className={local ? "local" : "local missing"}>{local ?? "No name yet in this language"}</p>}
                <p className="meta">
                  {s.family}
                  {s.max_length_cm ? ` · up to ${Math.round(s.max_length_cm)} cm` : ""}
                  {` · ${s.states.length} state${s.states.length === 1 ? "" : "s"}`}
                </p>
              </Link>
            </li>
          );
        })}
      </ul>
      {results.length === 0 && (
        <p className="empty">No snake matches these filters. Try another spelling, or clear the filters.</p>
      )}
      {shown < results.length && (
        <div className="more">
          <button className="button" onClick={() => setShown((n) => n + PAGE)}>
            Show more ({results.length - shown} left)
          </button>
        </div>
      )}
    </section>
  );
}
