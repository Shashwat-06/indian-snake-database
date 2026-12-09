import type { Metadata } from "next";
import Link from "next/link";
import { getStates } from "@/lib/data";

export const metadata: Metadata = { title: "Snakes by state" };

export default function StatesPage() {
  const states = getStates();
  const max = Math.max(...states.map((s) => s.snake_count), 1);
  return (
    <section className="page">
      <h1>Snakes by state</h1>
      <p className="lead">
        How many snake species have been recorded in each Indian state and union territory. Tap a state to see its
        snakes, most dangerous first.
      </p>
      <p className="small">
        These are confirmed records from published sources and GBIF (at least two records per state), not full
        ranges. A snake can live in a state where nobody has recorded it yet.
      </p>
      <ul className="state-list">
        {states.map((s) => (
          <li key={s.code}>
            <Link href={`/?state=${s.code}`}>
              <span className="state-name">
                {s.name}
                {s.is_union_territory ? <span className="small"> (UT)</span> : null}
              </span>
              <span className="state-bar" style={{ width: `${Math.round((s.snake_count / max) * 100)}%` }} />
              <span className="state-count">{s.snake_count}</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
