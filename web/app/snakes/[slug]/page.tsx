import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { DangerIcon, VenomBadge, dangerGroup } from "@/components/VenomBadge";
import { getIndex, getLanguages, getSnake, type Snake } from "@/lib/data";
import { LINK_LABELS, MONTHS, cap, label, list, pattern, range, splitSources } from "@/lib/format";
import { SITE, issuesUrl } from "@/lib/site";
import { pairSlug } from "@/lib/pairs";

export const dynamicParams = false;

export function generateStaticParams() {
  return getIndex().map((s) => ({ slug: s.slug }));
}

type Props = { params: Promise<{ slug: string }> };

function englishName(s: Snake): string | null {
  return s.names.en?.names[0]?.name ?? null;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const s = getSnake(slug);
  const en = englishName(s);
  return {
    title: en ? `${en} (${s.scientific_name})` : s.scientific_name,
    description: `${s.venom.label}. ${s.identify.key_features ?? ""}`.slice(0, 300),
  };
}

function Row({ name, value }: { name: string; value: React.ReactNode }) {
  const empty = value === null || value === undefined || value === "";
  return (
    <div className="row">
      <dt>{name}</dt>
      <dd className={empty ? "missing" : undefined}>{empty ? "Not recorded yet" : value}</dd>
    </div>
  );
}

function MonthBars({ counts }: { counts: number[] }) {
  const max = Math.max(...counts, 1);
  return (
    <div className="months" aria-label="Records by month">
      {counts.map((c, i) => (
        <div key={MONTHS[i]} className="month" title={`${MONTHS[i]}: ${c} records`}>
          <div className="bar" style={{ height: `${Math.round((c / max) * 100)}%` }} />
          <span>{MONTHS[i][0]}</span>
        </div>
      ))}
    </div>
  );
}

export default async function SnakePage({ params }: Props) {
  const { slug } = await params;
  const index = getIndex();
  if (!index.some((s) => s.slug === slug)) notFound();
  const indian = new Set(index.map((x) => x.slug));
  const s = getSnake(slug);
  const en = englishName(s);
  const langNames = Object.fromEntries(getLanguages().map((l) => [l.code, l]));
  const indianNames = Object.entries(s.names).filter(([code]) => code in langNames);
  const otherNames = Object.entries(s.names).filter(([code]) => code !== "en" && !(code in langNames));
  const v = s.venom;
  const dangerous = ["highly_venomous", "venomous", "unknown"].includes(v.status);
  const sources = splitSources(s.sources.facts);
  const months = s.where.records_by_month;
  const recordedMonths = s.where.active_months;
  const group = dangerGroup(v.status);
  const glance: [string, string][] = [
    ["Danger", v.label],
    ["Max length", s.identify.max_length_cm ? `${Math.round(s.identify.max_length_cm)} cm` : "Not recorded"],
    ["Active", label(s.life.activity) || "Not recorded"],
    ["Lives", list(s.life.lifestyle) || "Not recorded"],
    ["Near homes", label(s.safety.seen_near_homes) || "Not recorded"],
    ["In India", s.where.india.states.length ? `${s.where.india.states.length} state${s.where.india.states.length === 1 ? "" : "s"}` : "Not recorded"],
  ];

  return (
    <article className="snake">
      <p className="crumbs">
        <Link href="/">All snakes</Link> / {s.family}
      </p>

      <header className="snake-head">
        <div>
          <h1>{en ?? <em>{s.scientific_name}</em>}</h1>
          <p className="sci-big">
            <em>{s.scientific_name}</em> {s.author ? <span className="author">{s.author.toLowerCase().replace(/(^|[\s&(])(\w)/g, (m) => m.toUpperCase())}{s.year_described ? `, ${s.year_described}` : ""}</span> : null}
          </p>
          <div className="badges">
            <VenomBadge status={v.status} label={v.label} size="lg" />
            {v.big_four && <span className="tag tag-dark">One of the Big Four</span>}
            {s.where.india.endemic_to_india && <span className="tag">Found only in India</span>}
            {s.law.india_wildlife_act_schedule && (
              <span className="tag">Protected: Wildlife Act Schedule {s.law.india_wildlife_act_schedule}</span>
            )}
          </div>
        </div>
      </header>

      <dl className={`glance glance-${group}`} aria-label="At a glance">
        {glance.map(([k, val]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{k === "Danger" ? (<><DangerIcon group={group} /> {val}</>) : val}</dd>
          </div>
        ))}
      </dl>

      <section className={`panel safety ${dangerous ? "safety-danger" : "safety-calm"}`} aria-label="Safety">
        <h2>
          <DangerIcon group={group} size={20} /> Safety
        </h2>
        <p className="advice">{v.advice}</p>
        <dl className="facts">
          <Row name="Bite symptoms" value={v.bite_symptoms} />
          <Row
            name={v.first_aid_is_general ? "First aid (general advice)" : "First aid"}
            value={
              <>
                {v.first_aid}
                {v.first_aid_source && <span className="src"> Source: {v.first_aid_source}.</span>}
              </>
            }
          />
          <Row
            name="Antivenom"
            value={
              v.antivenoms.length > 0 ? (
                <ul className="plain">
                  {v.antivenoms.map((a) => (
                    <li key={a.product}>
                      {a.product}:{" "}
                      <strong>{a.effectiveness === "not_effective" ? "does not work well" : "made for this snake"}</strong>
                      <span className="src"> ({a.source})</span>
                    </li>
                  ))}
                </ul>
              ) : (
                v.antivenom_note && (
                  <>
                    {v.antivenom_note}
                    <span className="src"> Source: {v.antivenom_note_source}.</span>
                  </>
                )
              )
            }
          />
          <Row name="Venom type" value={list(v.venom_types)} />
          <Row name="Fangs" value={label(v.fang_type)} />
          {v.who_medical_category_text && <Row name="Medical importance" value={v.who_medical_category_text} />}
          <Row name="Seen near homes" value={label(s.safety.seen_near_homes)} />
          {s.safety.rescue_advice && <Row name="If you see one" value={s.safety.rescue_advice} />}
        </dl>
        {v.note && <p className="note">{v.note}</p>}
        <p className="verify">
          {v.expert_verified
            ? "Venom information checked by an expert."
            : "Venom information not yet checked by an expert. If you're unsure which snake it was, treat it as venomous."}
        </p>
      </section>

      <div className="two-col">
        <section className="panel" aria-label="How to identify">
          <h2>How to identify it</h2>
          {s.identify.key_features && <p>{s.identify.key_features}</p>}
          <dl className="facts">
            <Row name="Maximum length" value={s.identify.max_length_cm ? `${Math.round(s.identify.max_length_cm)} cm` : null} />
            <Row name="Colours" value={list(s.identify.colours)} />
            <Row name="Pattern" value={pattern(s.identify.pattern)} />
            <Row name="Pupil" value={label(s.identify.pupil_shape)} />
            <Row name="Scales" value={label(s.identify.scale_texture)} />
          </dl>
        </section>

        <section className="panel" aria-label="Look-alikes">
          <h2>Easily confused with</h2>
          {s.identify.lookalikes.length === 0 ? (
            <p className="missing">No look-alikes recorded yet.</p>
          ) : (
            <ul className="lookalikes">
              {s.identify.lookalikes.map((l) => (
                <li key={l.slug}>
                  {indian.has(l.slug) ? (
                    <Link href={`/snakes/${l.slug}/`}>{l.english_name ?? l.scientific_name}</Link>
                  ) : (
                    <span>{l.english_name ?? l.scientific_name}</span>
                  )}{" "}
                  <VenomBadge status={l.venom.status} label={l.venom.label} />
                  <span className="sci"> {l.scientific_name}</span>
                  {l.how_to_tell_apart && <p>{cap(l.how_to_tell_apart)}</p>}
                  {indian.has(l.slug) && (
                    <Link className="compare-link" href={`/compare/${pairSlug(s.slug, l.slug)}/`}>
                      Compare side by side →
                    </Link>
                  )}
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>

      <div className="two-col">
        <section className="panel" aria-label="How it lives">
          <h2>How it lives</h2>
          <dl className="facts">
            <Row name="When active" value={label(s.life.activity)} />
            <Row name="Where it lives" value={list(s.life.lifestyle)} />
            <Row name="Habitats" value={list(s.life.habitats)} />
            <Row name="Biome" value={s.life.biome} />
            <Row name="Eats" value={list(s.life.diet)} />
            <Row name="Young" value={label(s.life.reproduction)} />
            <Row name="Clutch or litter" value={range(s.life.clutch_size)} />
            <Row name="Behaviour" value={s.life.temperament} />
            <Row name="Elevation" value={range(s.life.elevation_m, " m")} />
          </dl>
        </section>

        <section className="panel" aria-label="Where in India">
          <h2>Where in India</h2>
          {s.where.india.states.length > 0 ? (
            <ul className="chips">
              {s.where.india.states.map((st) => (
                <li key={st.code}>
                  <Link href={`/?state=${st.code}`}>{st.name}</Link>
                </li>
              ))}
            </ul>
          ) : (
            <p className="missing">No state records yet.</p>
          )}
          <p className="small">State lists show confirmed records, not the full range.</p>
          {!s.where.india.on_official_checklist && (
            <p className="small warn">Not on the Zoological Survey of India&apos;s 2025 checklist: under review.</p>
          )}
          {months && months.some((m) => m > 0) && (
            <>
              <h3>When people have found it</h3>
              <MonthBars counts={months} />
              <p className="small">
                GBIF records by month (CC0 / CC BY records only). This shows when people find it, not a confirmed
                active season.
                {recordedMonths && recordedMonths.length > 0
                  ? ` Most often recorded: ${recordedMonths.map((m) => MONTHS[m - 1]).join(", ")}.`
                  : ""}
              </p>
            </>
          )}
          {s.where.countries.length > 0 && (
            <p className="small">Also found in: {s.where.countries.filter((c) => c.code !== "IN").map((c) => c.name).join(", ") || "India only"}</p>
          )}
        </section>
      </div>

      <section className="panel" aria-label="Names">
        <h2>Names</h2>
        <dl className="names">
          {s.names.en && (
            <div className="row">
              <dt>English</dt>
              <dd>{s.names.en.names.map((n) => n.name).join(", ")}</dd>
            </div>
          )}
          {indianNames.map(([code, block]) => (
            <div className="row" key={code}>
              <dt>
                {langNames[code].name}
                {langNames[code].native_name ? <span className="native"> {langNames[code].native_name}</span> : null}
              </dt>
              <dd>
                {block.names.map((n, i) => (
                  <span key={n.name} className="name">
                    {n.name}
                    {n.transliteration ? <span className="translit"> ({n.transliteration})</span> : null}
                    {i < block.names.length - 1 ? ", " : ""}
                  </span>
                ))}
              </dd>
            </div>
          ))}
        </dl>
        {indianNames.length === 0 && <p className="missing">No names in Indian languages yet.</p>}
        <p className="small">
          Names are not yet checked by native speakers. Know a local name?{" "}
          <a href={issuesUrl} target="_blank" rel="noreferrer">
            Tell us on GitHub
          </a>
          .
        </p>
        {otherNames.length > 0 && (
          <details>
            <summary>Names in other languages ({otherNames.length})</summary>
            <p className="small">
              {otherNames.map(([code, block]) => `${block.language ?? code}: ${block.names.map((n) => n.name).join(", ")}`).join(" · ")}
            </p>
          </details>
        )}
      </section>

      <section className="panel" aria-label="Law and links">
        <h2>Law and links</h2>
        <dl className="facts">
          <Row name="Wildlife (Protection) Act" value={s.law.india_wildlife_act_schedule ? `Schedule ${s.law.india_wildlife_act_schedule}` : null} />
          <Row name="CITES" value={s.law.cites_appendix ? `Appendix ${s.law.cites_appendix}` : null} />
        </dl>
        <ul className="chips">
          {Object.entries(s.links).map(([k, url]) => (
            <li key={k}>
              <a href={url} target="_blank" rel="noreferrer">
                {LINK_LABELS[k] ?? k}
              </a>
            </li>
          ))}
        </ul>
      </section>

      <section className="panel cite" aria-label="Credit">
        <h2>Using this information?</h2>
        <p className="small">
          It&apos;s free to reuse under CC BY-SA 4.0 if you credit the project. Copy this credit line:
        </p>
        <p className="cite-box">
          {`${en ? `${en} (${s.scientific_name})` : s.scientific_name}. Indian Snake Database by ${SITE.author.name}, ${SITE.url}/snakes/${s.slug}/, CC BY-SA 4.0.`}
        </p>
      </section>

      <details className="panel sources" aria-label="Sources">
        <summary>
          <h2>Sources for this page ({sources.length})</h2>
        </summary>
        {sources.length > 0 ? (
          <ol>
            {sources.map((src, i) => (
              <li key={i}>{src}</li>
            ))}
          </ol>
        ) : (
          <p className="missing">Only database-wide sources (see About).</p>
        )}
        {s.sources.traits && Object.keys(s.sources.traits).length > 0 && (
          <p className="small">
            Trait values from datasets:{" "}
            {Object.entries(s.sources.traits)
              .map(([field, src]) => `${field.replace(/_/g, " ")}: ${src}`)
              .join(" · ")}
          </p>
        )}
        {s.sources.venom_status && <p className="small">Venom status: {s.sources.venom_status}</p>}
        <p className="small">
          Something wrong or missing?{" "}
          <a href={issuesUrl} target="_blank" rel="noreferrer">
            Open an issue on GitHub
          </a>{" "}
          with a source.
          {s.completeness != null && ` This page is about ${Math.round(s.completeness * 100)}% complete.`}
        </p>
      </details>
    </article>
  );
}
