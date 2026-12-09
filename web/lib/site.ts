// Project and author details used across the site. Change these if you fork or rename the project.
export const SITE = {
  name: "Indian Snake Database",
  version: "v0.2",
  tagline: "An open, cited database of India's snakes: identification, venom and first aid, and names in Indian languages.",
  url: "https://indian-snakes.vercel.app",
  api: "https://indian-snakes-api.vercel.app",
  repo: "https://github.com/Shashwat-06/indian-snake-database",
  author: {
    name: "Shashwat",
    email: "work.shashwatojha@gmail.com",
    linkedin: "https://www.linkedin.com/in/shashwat006/",
    x: "https://x.com/shashwat_06_",
    github: "https://github.com/Shashwat-06",
  },
};

export const issuesUrl = `${SITE.repo}/issues`;
export const fileUrl = (path: string) => `${SITE.repo}/blob/main/${path}`;
export const rawUrl = (path: string) => `${SITE.repo}/raw/main/${path}`;

// The credit line people must show when they use the data (CC BY-SA 4.0).
export const ATTRIBUTION_TEXT = `Data: Indian Snake Database by ${SITE.author.name} (${SITE.repo}), licensed CC BY-SA 4.0.`;
export const ATTRIBUTION_HTML = `Data: <a href="${SITE.repo}">Indian Snake Database</a> by ${SITE.author.name}, licensed <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.`;
