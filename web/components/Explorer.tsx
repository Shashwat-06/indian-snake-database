"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import type { LanguageInfo, SnakeSummary, StateInfo } from "@/lib/data";
import { VENOM_FILTER_LABELS, displayName } from "@/lib/format";
import { VenomBadge } from "./VenomBadge";

const PAGE = 48;

export function Explorer({
  snakes,
  states,
  languages,
}: {
  snakes: SnakeSummary[];
  states: StateInfo[];
  languages: LanguageInfo[];
}) {
  const params = useSearchParams();
  const [q, setQ] = useState("");
  const [state, setState] = useState("");
  const [venom, setVenom] = useState("");
  const [family, setFamily] = useState("");
  const [lang, setLang] = useState("");
  const [bigFour, setBigFour] = useState(false);
  const [shown, setShown] = useState(PAGE);

  // Filters can come from the address bar, e.g. /?state=KL (links from the States page).
  useEffect(() => {
    setQ(params.get("q") ?? "");
    setState((params.get("state") ?? "").toUpperCase());
    setVenom(params.get("venom") ?? "");
    setFamily(params.get("family") ?? "");
    setLang(params.get("lang") ?? "");
  }, [params]);

  useEffect(() => setShown(PAGE), [q, state, venom, family, bigFour]);

  const families = useMemo(() => Array.from(new Set(snakes.map((s) => s.family))).sort(), [snakes]);
  const langsWithNames = languages.filter((l) => l.snakes_with_names > 0);

  const results = useMemo(() => {
    const needle = q.trim().toLowerCase();
    return snakes.filter(
      (s) =>
        (!needle || s.search.includes(needle)) &&
        (!state || s.states.includes(state)) &&
        (!venom || s.venom.status === venom) &&
        (!family || s.family === family) &&
        (!bigFour || s.big_four),
    );
  }, [snakes, q, state, venom, family, bigFour]);

  const clear = () => {
    setQ("");
    setState("");
    setVenom("");
    setFamily("");
    setBigFour(false);
  };
  const filtered = q || state || venom || family || bigFour;

  return (
    <section className="explorer" aria-label="Search snakes">
      <div className="filters">
        <label className="search">
          <span className="sr-only">Search</span>
          <input
            type="search"
            placeholder="Search any name: cobra, नाग, நாகம், Naja naja…"
            value={q}
            onChange={(e) => setQ(e.target.value)}
          />
        </label>
        <select value={state} onChange={(e) => setState(e.target.value)} aria-label="State">
          <option value="">All states</option>
          {states.map((s) => (
            <option key={s.code} value={s.code}>
              {s.name} ({s.snake_count})
            </option>
          ))}
        </select>
        <select value={venom} onChange={(e) => setVenom(e.target.value)} aria-label="Venom">
          <option value="">Any venom status</option>
          {Object.entries(VENOM_FILTER_LABELS).map(([k, v]) => (
            <option key={k} value={k}>
              {v}
            </option>
          ))}
        </select>
        <select value={family} onChange={(e) => setFamily(e.target.value)} aria-label="Family">
          <option value="">All families</option>
          {families.map((f) => (
            <option key={f} value={f}>
              {f}
            </option>
          ))}
        </select>
        <select value={lang} onChange={(e) => setLang(e.target.value)} aria-label="Show names in">
          <option value="">Names in: English</option>
          {langsWithNames.map((l) => (
            <option key={l.code} value={l.code}>
              Names in: {l.name}
              {l.native_name ? ` (${l.native_name})` : ""}
            </option>
          ))}
        </select>
        <label className="check">
          <input type="checkbox" checked={bigFour} onChange={(e) => setBigFour(e.target.checked)} />
          Big Four only
        </label>
      </div>

      <p className="result-count">
        {results.length} of {snakes.length} snakes{filtered ? " match" : ""} · most dangerous first
        {filtered ? (
          <>
            {" · "}
            <button className="link-button" onClick={clear}>
              clear filters
            </button>
          </>
        ) : null}
      </p>

      <ul className="cards">
        {results.slice(0, shown).map((s) => {
          const local = lang ? s.local_names[lang]?.[0] : null;
          return (
            <li key={s.slug}>
              <Link href={`/snakes/${s.slug}/`} className="card">
                <div className="card-top">
                  <VenomBadge status={s.venom.status} label={s.venom.label} />
                  {s.big_four && <span className="tag tag-dark">Big Four</span>}
                  {s.endemic && <span className="tag">Only in India</span>}
                </div>
                <h3>{displayName(s)}</h3>
                <p className="sci">{s.scientific_name}</p>
                {lang && <p className={local ? "local" : "local missing"}>{local ?? "No name yet in this language"}</p>}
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
