import Link from "next/link";
import { Explorer } from "@/components/Explorer";
import { getIndex, getLanguages, getStates, getStats } from "@/lib/data";
import { SITE } from "@/lib/site";

export default function HomePage() {
  const snakes = getIndex();
  const states = getStates();
  const languages = getLanguages();
  const stats = getStats();

  return (
    <>
      <section className="hero">
        <div className="hero-text">
          <p className="eyebrow">Open data · every fact cited · {SITE.version}</p>
          <h1>Know India&apos;s snakes</h1>
          <p className="lead">
            Which snakes live near you, which ones are dangerous, how to tell look-alikes apart, and what people call
            them in Indian languages. {stats.species_in_india} species, free to use.
          </p>
          <div className="hero-actions">
            <a className="button" href="#find">
              Find snakes near you
            </a>
            <Link className="button button-danger" href="/first-aid/">
              Snakebite first aid
            </Link>
            <Link className="button button-light" href="/data/">
              Data &amp; API
            </Link>
          </div>
        </div>
        <dl className="stats">
          <div>
            <dt>Species in India</dt>
            <dd>{stats.species_in_india}</dd>
          </div>
          <div>
            <dt>Dangerously venomous</dt>
            <dd>{stats.venomous_in_india}</dd>
          </div>
          <div>
            <dt>Found only in India</dt>
            <dd>{stats.endemic_to_india}</dd>
          </div>
          <div>
            <dt>Names in Indian languages</dt>
            <dd>{stats.indian_language_names}</dd>
          </div>
        </dl>
      </section>

      <p className="dev-note">
        <strong>Still in development.</strong> Some details are missing because no source we could use records them yet,
        and the venom data is awaiting expert review. <Link href="/about/">How the data was collected</Link>
      </p>

      <div id="find" className="anchor" />
      <Explorer snakes={snakes} states={states} languages={languages} />
    </>
  );
}
