import Link from "next/link";
import { Suspense } from "react";
import { Explorer } from "@/components/Explorer";
import { getIndex, getLanguages, getStates, getStats } from "@/lib/data";

export default function HomePage() {
  const snakes = getIndex();
  const states = getStates();
  const languages = getLanguages();
  const stats = getStats();

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Open data · every fact cited</p>
        <h1>India&apos;s snakes, in one open database</h1>
        <p className="lead">
          How to identify each of India&apos;s {stats.species_in_india} snake species, whether it&apos;s venomous, which
          snakes look alike, where it lives, and what people call it in Indian languages.
        </p>
        <dl className="stats">
          <div>
            <dt>Species in India</dt>
            <dd>{stats.species_in_india}</dd>
          </div>
          <div>
            <dt>Venomous</dt>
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
        <p className="dev-note">
          This project is still growing. Some details are missing because no source we could use records them yet, and
          the venom data is awaiting expert review. <Link href="/about/">How the data was collected</Link>
        </p>
      </section>
      <Suspense fallback={<p className="result-count">Loading snakes…</p>}>
        <Explorer snakes={snakes} states={states} languages={languages} />
      </Suspense>
    </>
  );
}
