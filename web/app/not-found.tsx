import Link from "next/link";

export default function NotFound() {
  return (
    <section className="page">
      <h1>Page not found</h1>
      <p>
        That page doesn&apos;t exist. <Link href="/">Search all snakes</Link>
      </p>
    </section>
  );
}
