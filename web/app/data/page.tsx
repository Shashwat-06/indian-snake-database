import type { Metadata } from "next";
import { getStats } from "@/lib/data";
import { ATTRIBUTION_HTML, ATTRIBUTION_TEXT, SITE, fileUrl, rawUrl } from "@/lib/site";

export const metadata: Metadata = { title: "Data & API" };

const ENDPOINTS: [string, string, string][] = [
  ["/snakes?state=KL&limit=5", "List or search snakes", "Filters: q (any name, any language), state, venom, family, lang, limit, offset. Dangerous snakes first."],
  ["/snakes/naja-naja", "Everything about one snake", "Use a slug, a scientific name, or an old scientific name."],
  ["/states", "States and union territories", "With how many snakes are recorded in each."],
  ["/languages", "Languages", "How many snakes have a name in each language."],
  ["/myths", "Snake myths", "Common myths, with the facts."],
  ["/credits", "Credits", "The sources and the credit lines you must show."],
];

export default function DataPage() {
  const stats = getStats();
  return (
    <section className="page prose">
      <h1>Data &amp; API</h1>
      <p className="lead">
        Everything on this site is open data. Download it, query the API, or build your own app, as long as you credit
        the project.
      </p>

      <h2 id="credit">Credit required</h2>
      <div className="panel credit-panel">
        <p>
          The data is licensed <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. You can use it
          for anything, including commercial projects, if you:
        </p>
        <ol>
          <li>
            <strong>credit the project</strong>, with this line or equivalent, wherever the data appears (app
            &quot;About&quot; screen, website footer, paper, report, dataset description):
          </li>
        </ol>
        <p className="cite-box">{ATTRIBUTION_TEXT}</p>
        <p className="small">For a website, as HTML:</p>
        <pre className="code">{ATTRIBUTION_HTML}</pre>
        <ol start={2}>
          <li>
            <strong>credit the original sources</strong> too, especially The Reptile Database and GBIF (the list is at{" "}
            <a href={`${SITE.api}/credits`}>/credits</a> and on the <a href="/about/#credits">About page</a>),
          </li>
          <li>
            <strong>say if you changed the data</strong>, and share changed versions under the same licence.
          </li>
        </ol>
        <p className="small">
          The code is MIT-licensed: keep the copyright notice in copies. For research, please cite the repository
          (GitHub&apos;s &quot;Cite this repository&quot; button gives APA and BibTeX).
        </p>
      </div>

      <h2>Download</h2>
      <ul>
        <li>
          <a href={rawUrl("snakes.db")}>snakes.db</a>: the whole database as one SQLite file ({stats.species_worldwide.toLocaleString("en-IN")}{" "}
          species worldwide, {stats.species_in_india} in India)
        </li>
        <li>
          <a href={fileUrl("data/curated/species_facts.csv")}>species_facts.csv</a> /{" "}
          <a href={rawUrl("data/curated/species_facts.xlsx")}>.xlsx</a>: researched facts for every Indian snake, with
          sources
        </li>
        <li>
          <a href={fileUrl("data/curated/india_names_worklist.csv")}>india_names_worklist.csv</a>: names in Indian
          languages
        </li>
        <li>
          <a href={rawUrl("data/curated/missing_data.xlsx")}>missing_data.xlsx</a>: what each snake is still missing
        </li>
        <li>
          Everything else (build scripts, schema, source lists): <a href={SITE.repo}>GitHub repository</a>
        </li>
      </ul>

      <h2>API</h2>
      <p>
        A free, read-only JSON API. Base URL: <code>{SITE.api}</code>. Interactive docs:{" "}
        <a href={`${SITE.api}/docs`}>{SITE.api.replace("https://", "")}/docs</a>
      </p>
      <table className="table">
        <thead>
          <tr>
            <th>Try it</th>
            <th>What it gives</th>
          </tr>
        </thead>
        <tbody>
          {ENDPOINTS.map(([path, title, note]) => (
            <tr key={path}>
              <td>
                <a href={`${SITE.api}${path}`} target="_blank" rel="noreferrer">
                  <code>{path}</code>
                </a>
              </td>
              <td>
                <strong>{title}.</strong> {note}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="small">Example in JavaScript:</p>
      <pre className="code">{`const res = await fetch("${SITE.api}/snakes?state=KL&venom=highly_venomous");
const { results } = await res.json();`}</pre>
      <p className="small">Example in Python:</p>
      <pre className="code">{`import requests
snake = requests.get("${SITE.api}/snakes/naja-naja").json()
print(snake["venom"]["label"], snake["identify"]["key_features"])`}</pre>
      <p className="small">
        Safety rule for apps: show &quot;Unknown&quot; and &quot;Probably harmless&quot; snakes as &quot;treat as venomous if
        unsure&quot;, and always include the advice text the API returns. Venom data hasn&apos;t been checked by an expert yet.
      </p>
    </section>
  );
}
