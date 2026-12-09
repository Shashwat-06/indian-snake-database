/** @type {import('next').NextConfig} */
const nextConfig = {
  // Every page is built ahead of time from the JSON in ./data, so the site is plain static files
  // (folder "out/") and can be hosted anywhere: Vercel, GitHub Pages, Netlify, Cloudflare Pages.
  output: "export",
  trailingSlash: true,
  images: { unoptimized: true },
};

export default nextConfig;
