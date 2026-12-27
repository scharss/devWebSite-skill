# Setup

## Prerequisites

- Python 3.10 or newer.
- Network access to `api.github.com`.
- Optional: a GitHub token in `GITHUB_TOKEN` or `GH_TOKEN` for higher API rate limits.

No pip packages, virtual environment, API keys, Docker, or build tools are needed — the generator uses only the Python standard library.

## Run

From the skill directory (the one containing `SKILL.md`):

```bash
python scripts/generate_site.py "https://github.com/<user>?tab=repositories" --out ./site

# Optional: independent website projects (not on GitHub), shown first on the page
python scripts/generate_site.py "https://github.com/<user>" --out ./site --projects web-projects.json
```

The target can be:

- a repositories or profile URL: `https://github.com/scharss?tab=repositories`, `https://github.com/scharss/`
- a bare username: `scharss`
- an `@handle`: `@scharss`

Outputs:

```text
site/
├── index.html   # self-contained dark-mode developer portfolio
└── repos.json   # profile, stats, excluded counts, websites and the filtered repositories
```

The command prints a JSON summary to stdout:

```json
{
  "site": ".../site/index.html",
  "data": ".../site/repos.json",
  "username": "scharss",
  "websites": 2,
  "repositories": 39,
  "stars": 42,
  "forks_excluded": 61,
  "archived_excluded": 0,
  "languages": {"Python": 12, "PHP": 7},
  "generated_at": "2026-12-27T05:00:00Z"
}
```

## Options

| Flag | Description |
| --- | --- |
| `--out-dir DIR` (`--out`) | Output directory (default: `./site`). |
| `--sort stars\|updated\|name` | Initial order (default: `stars`). |
| `--lang en\|es` | Language of the site labels (default: `en`). |
| `--exclude-archived` | Omit archived repositories. |
| `--title TEXT` | Override the site title / brand name. |
| `--projects FILE` | Local JSON file with independent website projects (shown first, above repositories). Schema: `references/extra-projects.md`. |

## Optional token (rate limits)

The public GitHub API allows 60 requests/hour per IP without authentication. Listing a typical account takes 2–6 requests (profile + pages of 100 repositories), so no token is normally needed.

For repeated runs or large accounts, export a token (a classic token with no scopes is enough for public data):

```powershell
# PowerShell
$env:GITHUB_TOKEN = "your_token_here"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="your_token_here"
```

`GH_TOKEN` is accepted as an alias. The token is never required, never passed as an argument, and never printed. Do not commit it or paste it into shared files.

## Publishing the site

`index.html` is fully self-contained and opens by double-clicking. To publish it:

- **GitHub Pages:** create a repository (or use an existing one), add `index.html` to the branch/folder configured for Pages, and enable Pages in the repository settings.
- **Any static host:** upload the generated folder (`index.html` and, optionally, `repos.json`) to any static hosting provider.

No build step or server runtime is required.

## Portability

The skill folder is self-contained (`SKILL.md`, `scripts/`, `assets/`, `references/`). Copy it into any agent's skills directory and run the script from there; nothing is tied to a specific agent, model provider, or operating system.

## Credits

Created by Scharss — <https://github.com/scharss>. Support the project on PayPal: <https://paypal.me/mercaplace>.
