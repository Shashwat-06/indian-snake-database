import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { VenomBadge } from "@/components/VenomBadge";
import { getIndex, getSnake, type Snake } from "@/lib/data";
import { cap, label, list, pattern, range } from "@/lib/format";
import { pairSlug, splitPair } from "@/lib/pairs";

export const dynamicParams = false;

function allPairs(): string[] {
  const index = getIndex();
  const indian = new Set(index.map((s) => s.slug));
  const pairs = new Set<string>();
  for (const s of index) {
    for (const l of getSnake(s.slug).identify.lookalikes) {
      if (indian.has(l.slug) && l.slug !== s.slug) pairs.add(pairSlug(s.slug, l.slug));
    }
  }
  return Array.from(pairs).sort();
}

export function generateStaticParams() {
  return allPairs().map((pair) => ({ pair }));
}

type Props = { params: Promise<{ pair: string }> };

const nameOf = (s: Snake) => s.names.en?.names[0]?.name ?? s.scientific_name;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { pair } = await params;
  const [a, b] = splitPair(pair).map(getSnake);
  return {
    title: `${nameOf(a)} vs ${nameOf(b)}`,
    description: `How to tell the ${nameOf(a)} and the ${nameOf(b)} apart.`,
  };
}

export default async function ComparePage({ params }: Props) {
  const { pair } = await params;
  if (!allPairs().includes(pair)) notFound();
  const [a, b] = splitPair(pair).map(getSnake);
  const tips = [
    ...a.identify.lookalikes.filter((l) => l.slug === b.slug && l.how_to_tell_apart).map((l) => l.how_to_tell_apart!),
    ...b.identify.lookalikes.filter((l) => l.slug === a.slug && l.how_to_tell_apart).map((l) => l.how_to_tell_apart!),
  ];
  const statesA = new Set(a.where.india.states.map((x) => x.code));
  const shared = b.where.india.states.filter((x) => statesA.has(x.code)).map((x) => x.name);

  const rows: [string, (s: Snake) => React.ReactNode][] = [
    ["Danger", (s) => <VenomBadge status={s.venom.status} label={s.venom.label} />],
    ["Key features", (s) => s.identify.key_features],
    ["Maximum length", (s) => (s.identify.max_length_cm ? `${Math.round(s.identify.max_length_cm)} cm` : null)],
    ["Colours", (s) => list(s.identify.colours)],
    ["Pattern", (s) => pattern(s.identify.pattern)],
    ["Pupil", (s) => label(s.identify.pupil_shape)],
    ["Scales", (s) => label(s.identify.scale_texture)],
    ["Fangs", (s) => label(s.venom.fang_type)],
    ["When active", (s) => label(s.life.activity)],
    ["Where it lives", (s) => list(s.life.lifestyle)],
    ["Habitats", (s) => list(s.life.habitats)],
    ["Elevation", (s) => range(s.life.elevation_m, " m")],
    ["Indian states", (s) => `${s.where.india.states.length}`],
  ];

  return (
    <article className="page compare">
      <p className="crumbs">
        <Link href="/">All snakes</Link> / Compare look-alikes
      </p>
      <h1>
        {nameOf(a)} <span className="vs">vs</span> {nameOf(b)}
      </h1>
      <p className="lead">These two are easily confused. Here&apos;s how they differ.</p>

      {tips.length > 0 && (
        <section className="panel tips">
          <h2>How to tell them apart</h2>
          <ul>
            {tips.map((t) => (
              <li key={t}>{cap(t)}</li>
            ))}
          </ul>
        </section>
      )}

      <div className="compare-table-wrap">
        <table className="table compare-table">
          <thead>
            <tr>
              <th />
              {[a, b].map((s) => (
                <th key={s.slug}>
                  <Link href={`/snakes/${s.slug}/`}>{nameOf(s)}</Link>
                  <div className="sci">{s.scientific_name}</div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map(([k, fn]) => (
              <tr key={k}>
                <th scope="row">{k}</th>
                {[a, b].map((s) => {
                  const v = fn(s);
                  return (
                    <td key={s.slug} className={v ? undefined : "missing"}>
                      {v || "Not recorded yet"}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="small">
        {shared.length > 0
          ? `Both recorded in: ${shared.join(", ")}.`
          : "No Indian state has records of both yet."}{" "}
        If you&apos;re not sure which one you saw, treat it as the more dangerous one.
      </p>
    </article>
  );
}
