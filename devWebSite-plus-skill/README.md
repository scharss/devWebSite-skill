# devWebSite-plus-skill

An AI-agent skill that builds a modern, dark-mode (charcoal black and neutral gray palette) developer portfolio website from a GitHub account's public, non-fork repositories, plus optional independent website projects from a local JSON file.

## What is this skill for?

**devWebSite-plus-skill** lets developers turn their GitHub account — and any live website projects that are not on GitHub — into a professional, ready-to-publish developer portfolio website, with the help of an AI agent, without writing front-end code, configuring servers, or maintaining a separate web project.

If you are a developer, freelancer, student, or open-source maintainer, your work lives on GitHub and sometimes on your own websites. This skill reads your public profile, every public, non-fork repository and an optional local JSON file of independent website projects, and turns them into a polished portfolio that presents who you are and what you have built:

- a profile header with avatar, display name, handle, bio, location/company and website links;
- key stats: projects (when independent projects are provided), public repositories, total stars, forks and languages;
- a **Projects** section shown first, for live projects that are not on GitHub (text-only cards with description, tags, "Visit website" button and optional source-code link);
- a searchable, filterable and paginated catalogue of your GitHub projects, ordered by **most stars first and then most recently updated**;
- repository cards with description, language colour, stars, forks, topics, website link and an "Archived" badge (no update dates are shown);
- a self-contained static site (`index.html`) you can open locally or publish for free on GitHub Pages or any static host.

You do not need to code the website or install anything beyond Python: ask your AI agent to build your developer portfolio from GitHub, give it your username or profile URL and, if you want, your independent website projects, and the skill does the rest.

## What it generates

Give it a GitHub username or a repositories URL such as `https://github.com/scharss?tab=repositories`; the skill fetches the public profile and every public, non-fork repository across all API pages, then writes:

- `index.html` — dark-mode portfolio with profile header, stats, optional **Projects** section (independent website projects, shown first), search, language filter, sorting, pagination and repository cards (HTML, CSS and JS all inline).
- `repos.json` — the filtered, normalised data (profile, statistics, websites, repositories) for reuse.

Works with any AI agent that loads `SKILL.md` skills. It needs only **Python 3.10+** (standard library only), with no pip packages, API keys, Docker, database, or build step.

## Structure

```text
devWebSite-plus-skill/
├── SKILL.md                    # agent instructions (frontmatter + workflow)
├── README.md                   # this file
├── LICENSE                     # MIT
├── .gitignore                  # ignores Python caches and the generated site/
├── scripts/
│   └── generate_site.py        # GitHub API -> static dark-mode site
├── assets/
│   ├── theme.css               # dark theme + colour palette (CSS variables)
│   ├── template.tpl            # internal page template ({{PLACEHOLDERS}}; not a page)
│   └── app.js                  # client-side search, language filter, sorting, pagination
├── examples/
│   └── web-projects.example.json  # template for independent website projects
└── references/
    ├── setup.md                # requirements, usage, publishing
    ├── troubleshooting.md      # rate limits, 404s, empty results, projects file errors
    ├── theme.md                # palette reference and customisation
    └── extra-projects.md       # --projects JSON schema and behaviour
```

## Quick start

From the directory containing `SKILL.md`:

```powershell
python scripts/generate_site.py "https://github.com/scharss?tab=repositories" --out ./site

# With independent website projects (not on GitHub), shown first on the page:
python scripts/generate_site.py "https://github.com/scharss" --out ./site --projects web-projects.json
```

Then open `site/index.html` in a browser, or upload the folder to GitHub Pages or any static host.

To add projects that are not on GitHub, copy `examples/web-projects.example.json` to a local file such as `web-projects.json`, fill in your websites and pass it with `--projects`. The user can also simply list them in the chat and the agent will create the file. Full schema: [`references/extra-projects.md`](references/extra-projects.md).

### Options

| Flag | Description |
| --- | --- |
| `TARGET` | GitHub username or profile/repositories URL. |
| `--out-dir DIR` (`--out`) | Output directory (default: `./site`). |
| `--sort stars\|updated\|name` | Initial order of repositories (default: `stars`). |
| `--lang en\|es` | Language of the generated site labels (default: `en`). |
| `--exclude-archived` | Omit archived repositories. |
| `--title TEXT` | Override the site title / brand name (default: GitHub display name). |
| `--projects FILE` | Local JSON file with independent website projects (`websites` array or JSON array). Shown first, above the repositories. |

The command prints a JSON summary to stdout (paths, website count, repository count, stars, excluded forks, languages) and errors to stderr. Exit codes: `0` success, `2` invalid arguments/target/projects file, `3` GitHub API or network failure.

## What the generated site includes

- **Profile header:** avatar, display name, `@handle`, bio (defaults to "Open Source Projects" when the GitHub bio is empty), location/company/website chips and action buttons. The header brand mark and the inline SVG favicon show the **first letter of the GitHub username** (e.g. `S` for `scharss`).
- **Stats:** projects (shown first, only when `--projects` is used), public repositories, total stars, forks and languages.
- **Projects (first section, with `--projects`):** independent website projects that are not on GitHub, in file order and above the repositories. Heading `Projects` with no subtitle and count badge `1 Project` / `N Projects`. Text-only cards (no images, no dates) with a globe icon, linked name, description, `#tags`, "Visit website" button and optional "Source code" link. A `Projects` nav link is added; more than 12 projects paginate at 12 per page. Without `--projects` this section is not rendered.
- **Controls:** search (name, description, topics), language filter, sort selector (stars, recently updated, name) and page-size selector (12 / 24 / 48 per page, default 12), with pagination controls (previous, numbered pages with ellipses, next). Filters, sort and pagination work together: the visible page shows only the matching repositories for the current page.
- **Repository cards:** link to GitHub, description, language colour dot, stars, forks, topic tags, optional website link and an "Archived" badge (no update dates are shown).
- **Design:** dark mode only with the reference palette — charcoal black `#121212` background, light gray `#E0E0E0` primary text, medium gray `#B0B0B0` secondary text, dark gray `#444444` borders and soft gray `#888888` accent (plus derived neutral shades); responsive from small phones (320 px) to desktop, accessible, reduced-motion friendly, system fonts, no external CSS/JS/fonts. The palette is defined in `assets/theme.css`. There is no footer: the page does not include generator credits or a data date.

Only public repositories are included, and forks are always excluded (the summary tells you how many were skipped).

## GitHub API and rate limits

- Unauthenticated: 60 requests/hour per IP. A typical account needs 2–6 requests (profile + one page per 100 repositories).
- Optional: set `GITHUB_TOKEN` (or `GH_TOKEN`) in the environment for 5000 requests/hour. The token is read from the environment only, never from a CLI flag, and is never printed.

## Customising the theme

Edit the CSS custom properties at the top of `assets/theme.css` (background, surfaces, text, accent gradient, radii, fonts) and regenerate. See `references/theme.md` for the full palette reference.

## License

MIT — see [`LICENSE`](LICENSE). Copyright (c) 2025 Scharss.

## Credits and support

Created by **Scharss** — <https://github.com/scharss>.

If this skill is useful to you, you can support the project with PayPal:

[![Donate with PayPal](https://www.paypalobjects.com/en_US/i/btn/btn_donateCC_LG.gif)](https://paypal.me/mercaplace)
