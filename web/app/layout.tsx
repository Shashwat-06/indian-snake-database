import type { Metadata } from "next";
import Link from "next/link";
import { SITE } from "@/lib/site";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: `${SITE.name}: snakes of India`, template: `%s · ${SITE.name}` },
  description: SITE.tagline,
  authors: [{ name: SITE.author.name, url: SITE.author.github }],
  icons: { icon: "/favicon.svg" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="emergency" role="note">
          <strong>Snakebite?</strong> Keep still and go to the nearest hospital with anti-snake venom now. Call{" "}
          <a href="tel:108">108</a> or <a href="tel:112">112</a>. Don&apos;t wait to identify the snake.{" "}
          <Link href="/first-aid/">First aid</Link>
        </div>
        <header className="site-header">
          <div className="wrap header-inner">
            <Link href="/" className="brand">
              <span className="brand-mark" aria-hidden>
                ∿
              </span>
              <span>
                {SITE.name}
                <small>{SITE.version} · in development</small>
              </span>
            </Link>
            <nav aria-label="Main">
              <Link href="/">Explore</Link>
              <Link href="/states/">States</Link>
              <Link href="/languages/">Languages</Link>
              <Link href="/first-aid/">First aid</Link>
              <Link href="/about/">About</Link>
              <a href={SITE.repo} target="_blank" rel="noreferrer">
                GitHub
              </a>
            </nav>
          </div>
        </header>
        <main className="wrap">{children}</main>
        <footer className="site-footer">
          <div className="wrap footer-grid">
            <div>
              <p className="footer-title">{SITE.name}</p>
              <p>
                Still in development. Not medical advice: venom data hasn&apos;t been checked by an expert yet.
              </p>
              <p>
                Data: <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · Code: MIT ·{" "}
                <Link href="/about/#credits">Sources and credits</Link>
              </p>
            </div>
            <div>
              <p className="footer-title">Built by {SITE.author.name}</p>
              <ul className="contact">
                <li>
                  <a href={`mailto:${SITE.author.email}`}>{SITE.author.email}</a>
                </li>
                <li>
                  <a href={SITE.author.linkedin} target="_blank" rel="noreferrer">
                    LinkedIn
                  </a>{" "}
                  ·{" "}
                  <a href={SITE.author.x} target="_blank" rel="noreferrer">
                    X
                  </a>{" "}
                  ·{" "}
                  <a href={SITE.author.github} target="_blank" rel="noreferrer">
                    GitHub
                  </a>
                </li>
              </ul>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
