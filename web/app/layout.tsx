import type { Metadata, Viewport } from "next";
import Link from "next/link";
import { SITE } from "@/lib/site";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(SITE.url),
  title: { default: `${SITE.name}: know India's snakes`, template: `%s · ${SITE.name}` },
  description: SITE.tagline,
  authors: [{ name: SITE.author.name, url: SITE.author.github }],
  icons: { icon: "/favicon.svg" },
  openGraph: { title: SITE.name, description: SITE.tagline, url: SITE.url, siteName: SITE.name, type: "website" },
};

export const viewport: Viewport = { themeColor: "#1f4d3a", width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <a className="skip" href="#main">
          Skip to content
        </a>
        <div className="emergency" role="note">
          <strong>Snakebite?</strong> Keep still and go to the nearest hospital with anti-snake venom now. Call{" "}
          <a href="tel:108">108</a> or <a href="tel:112">112</a>.{" "}
          <Link href="/first-aid/">What to do</Link>
        </div>
        <header className="site-header">
          <div className="wrap header-inner">
            <Link href="/" className="brand">
              <span className="brand-mark" aria-hidden>
                <svg viewBox="0 0 64 64" width="22" height="22">
                  <path d="M10 40c6-12 12-12 18 0s12 12 18 0" fill="none" stroke="currentColor" strokeWidth="7" strokeLinecap="round" />
                </svg>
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
              <Link href="/data/">Data &amp; API</Link>
              <Link href="/about/">About</Link>
              <a href={SITE.repo} target="_blank" rel="noreferrer">
                GitHub
              </a>
            </nav>
          </div>
        </header>
        <main id="main" className="wrap">
          {children}
        </main>
        <a className="sos" href="tel:108" aria-label="Call 108 ambulance">
          Call 108
        </a>
        <footer className="site-footer">
          <div className="wrap footer-grid">
            <div>
              <p className="footer-title">{SITE.name}</p>
              <p>An open, cited database of India&apos;s snakes. Still in development.</p>
              <p>
                <strong>Not medical advice.</strong> Venom information hasn&apos;t been checked by an expert yet. After any
                snakebite, go to the nearest hospital with anti-snake venom.
              </p>
              <p>
                Data <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · Code MIT · Using the data?{" "}
                <Link href="/data/#credit">Please credit the project</Link>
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
                <li>
                  <a href={SITE.repo} target="_blank" rel="noreferrer">
                    Source code &amp; data
                  </a>{" "}
                  ·{" "}
                  <a href={`${SITE.api}/docs`} target="_blank" rel="noreferrer">
                    API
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
