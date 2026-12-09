import type { Metadata } from "next";
import Link from "next/link";
import { getCredits, getStats } from "@/lib/data";
import { SITE, issuesUrl } from "@/lib/site";

export const metadata: Metadata = { title: "About the project" };

export default function AboutPage() {
  const stats = getStats();
  const credits = getCredits();
  return (
    <section className="page prose">
      <h1>About the project</h1>
      <p className="lead">
        {SITE.name} is an open, cited dataset of India&apos;s {stats.species_in_india} snake species, built on a world
        list of {stats.species_worldwide.toLocaleString("en-IN")} species. It is meant for snakebite awareness apps,
        researchers, rescuers, students and anyone curious about snakes.
      </p>

      <div className="panel dev">
        <h2>Still in development</h2>
        <p>
          This is version {SITE.version}. Many details are still missing, because no source we could use records them
          yet. The venom and safety information is waiting for review by snake experts. New data is added as it is
          found. If you&apos;re a herpetologist, snake rescuer or native speaker and would like to help, or you&apos;d like to
          use the data, please get in touch.
        </p>
        <p>
          <a className="button" href={`mailto:${SITE.author.email}`}>
            Email {SITE.author.name}
          </a>{" "}
          <a className="button button-light" href={issuesUrl} target="_blank" rel="noreferrer">
            Open an issue on GitHub
          </a>
        </p>
      </div>

      <h2>How the data was collected</h2>
      <ul>
        <li>
          <strong>No guessing.</strong> A detail is filled in only when a source states it for that species. Otherwise
          it stays empty, and the site says &quot;Not recorded yet&quot;.
        </li>
        <li>
          <strong>Every fact is cited.</strong> Each snake&apos;s page lists the papers, books and datasets it is based on.
        </li>
        <li>
          <strong>Facts only, in our own words.</strong> No text, tables or photos are copied from books or articles.
        </li>
        <li>
          <strong>Group facts are labelled.</strong> When a source says something about a whole genus or family (for
          example &quot;all shieldtails give birth to live young&quot;), it&apos;s used only where nothing more specific
          exists, and marked as group-level.
        </li>
        <li>
          <strong>Safety first.</strong> Nothing is ever labelled harmless unless an expert has checked it. Snakes we
          are unsure about are shown as &quot;Unknown: treat as venomous&quot;.
        </li>
        <li>
          <strong>Only sources that allow reuse.</strong> iNaturalist observations and IUCN Red List data are not used,
          because their licences don&apos;t allow commercial reuse.
        </li>
      </ul>

      <h2>How complete is it?</h2>
      <p>Share of the {stats.species_in_india} Indian species with each detail filled in:</p>
      <table className="table completeness">
        <tbody>
          {stats.fields.map((f) => {
            const pct = Math.round((f.filled / f.total) * 100);
            return (
              <tr key={f.field}>
                <td>{f.label}</td>
                <td className="bar-cell">
                  <span className="pct-bar" style={{ width: `${pct}%` }} />
                </td>
                <td className="num">{pct}%</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="small">
        Most gaps are rarely seen species whose natural history hasn&apos;t been published yet. The full list of what
        each snake is missing is in the GitHub repository (<code>data/curated/missing_data.xlsx</code>).
      </p>

      <h2>Use the data</h2>
      <p>
        Everything is free to use, including commercially, under{" "}
        <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>, as long as you{" "}
        <strong>credit the project and its sources</strong>. Downloads, the API and the exact credit line are on the{" "}
        <Link href="/data/">Data &amp; API page</Link>. The code is MIT-licensed.
      </p>
      <p>
        <strong>Please cite:</strong> {SITE.author.name} (2026). {SITE.name}, {SITE.version}. {SITE.repo}
      </p>

      <h2 id="credits">Sources and credits</h2>
      <p>The main data sources (each snake&apos;s page lists the sources for that snake):</p>
      <ul className="credits">
        {credits.map((c) => (
          <li key={c.key}>
            {c.url ? (
              <a href={c.url} target="_blank" rel="noreferrer">
                {c.title}
              </a>
            ) : (
              c.title
            )}
            {c.license ? <span className="small"> · {c.license}</span> : null}
            {c.credit_line ? <div className="small">{c.credit_line}</div> : null}
          </li>
        ))}
        <li>
          GBIF.org and its data publishers: occurrence records in India licensed CC0 or CC BY 4.0
        </li>
        <li>
          Species descriptions and revisions, Sharma (2007, Zoological Survey of India), Smith (1943), Wall (1905–1919),
          Whitaker &amp; Captain (2004), WHO SEARO (2016) and the Ministry of Health &amp; Family Welfare (2016): facts
          only, cited on each species page.
        </li>
      </ul>

      <h2>Contact</h2>
      <p>
        Built by {SITE.author.name}. For questions, corrections, collaboration or data use:{" "}
        <a href={`mailto:${SITE.author.email}`}>{SITE.author.email}</a> ·{" "}
        <a href={SITE.author.linkedin}>LinkedIn</a> · <a href={SITE.author.x}>X</a> ·{" "}
        <a href={SITE.author.github}>GitHub</a>
      </p>
      <p className="small">
        Not medical advice. After any snakebite, go to the nearest hospital with anti-snake venom.
      </p>
    </section>
  );
}
