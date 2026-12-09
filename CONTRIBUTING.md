# Contributing

Thank you for helping. This project is still in development, and the most useful contributions come from
**herpetologists, snake rescuers, researchers and native speakers** of Indian languages.

Questions first? Email **Shashwat** at work.shashwatojha@gmail.com, or open an issue.
Website: https://indian-snakes.vercel.app · API: https://indian-snakes-api.vercel.app/docs

## Ground rules

1. **No guessing.** Only add a fact that a source states for that exact species. If you aren't sure, leave it out.
2. **Cite a source** for every fact: a paper, book, official document or dataset (with page or link).
3. **Facts only, in your own words.** Don't copy sentences, tables or images from books, papers or websites.
4. **Fill empty boxes only.** If you think an existing value is wrong, open an issue with your source instead of
   overwriting it.
5. **Sources must allow reuse.** Please don't use iNaturalist observations, IUCN Red List data, or anything with a
   non-commercial licence.
6. **Group facts:** if your source says something about a whole genus or family, say so. We tag it `[group-level]`.

## Ways to help

### Report a mistake or a missing fact
Open an issue. Include the snake's scientific name, what is wrong or missing, and your source.

### Add facts
- Edit `data/curated/species_facts.csv`. One row per Indian snake; the column meanings and allowed values are in
  the README ("Fields" and "Value lists").
- Add your source to the row's `sources` column, e.g. `Author et al. (2024) Journal 12: 34-56 (used for: diet)`.
- `data/curated/missing_data.xlsx` lists exactly what each snake is still missing.

### Add names in Indian languages
- Edit `data/curated/india_names_worklist.csv`. Write the name in its own script.
- Several names: separate with `;`. How it sounds in English letters: add it after `|`
  (e.g. `நல்ல பாம்பு|Nalla paambu`).
- In the pull request, say where the name is used (state or district) and how you know it.

### Check venom and safety data (experts)
Venom status, venom types, bite symptoms and look-alikes all still need expert review. Reviewers are credited by
name (or kept anonymous if they prefer). Please get in touch by email.

## After editing

Rebuild the database and the website data (see "Rebuild the database" in the README), then open a pull request.
By contributing, you agree that your contribution is released under the project's licences (data: CC BY-SA 4.0,
code: MIT). Contributors are credited in the repository history and, for expert reviews, by name in the data.
If you can't run the scripts, just send the edited CSV. That's fine.

## Code of conduct

Be kind and constructive. Snakes and snakebite affect real people, so please keep the data careful and honest.
