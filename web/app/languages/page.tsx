import type { Metadata } from "next";
import Link from "next/link";
import { getLanguages, getStats } from "@/lib/data";
import { issuesUrl } from "@/lib/site";

export const metadata: Metadata = { title: "Names in Indian languages" };

export default function LanguagesPage() {
  const languages = getLanguages();
  const stats = getStats();
  return (
    <section className="page">
      <h1>Names in Indian languages</h1>
      <p className="lead">
        People rarely know a snake by its scientific name. We collect what snakes are called across India:{" "}
        {stats.indian_language_names} names so far, for {stats.species_with_local_names} of the{" "}
        {stats.species_in_india} species.
      </p>
      <p className="small">
        Names come from Wikidata, government forest-department material, papers, dictionaries and articles. None are
        checked by native speakers yet. This is the biggest gap in the project, and the easiest place to help.
      </p>
      <table className="table">
        <thead>
          <tr>
            <th>Language</th>
            <th>Snakes with a name</th>
            <th>Names</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {languages.map((l) => (
            <tr key={l.code} className={l.snakes_with_names ? undefined : "muted"}>
              <td>
                {l.name}
                {l.native_name ? <span className="native"> {l.native_name}</span> : null}
              </td>
              <td>
                {l.snakes_with_names} / {stats.species_in_india}
              </td>
              <td>{l.names}</td>
              <td>{l.snakes_with_names ? <Link href={`/?lang=${l.code}`}>Browse</Link> : "Needed"}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p>
        Know what a snake is called where you live?{" "}
        <a href={issuesUrl} target="_blank" rel="noreferrer">
          Add it on GitHub
        </a>{" "}
        or email us (see the footer). Please say where the name is used and, if you can, how it sounds.
      </p>
    </section>
  );
}
