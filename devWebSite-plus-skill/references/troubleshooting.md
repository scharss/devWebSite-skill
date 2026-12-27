# Troubleshooting

## Exit codes

| Exit code | Meaning | What to do |
| --- | --- | --- |
| `0` | Success | Check the JSON summary on stdout and open `index.html`. |
| `2` | Invalid arguments, target or projects file | Use a GitHub username or `https://github.com/<user>?tab=repositories` URL; check `--sort` / `--lang` / `--projects` values. |
| `3` | GitHub API or network failure | See the messages below. |
| `1` | Unexpected failure | Re-run to see the message; try a known account such as `scharss`. |

## API problems (exit code 3)

**`GitHub user not found (HTTP 404)`**
The username does not exist or was mistyped. Check the URL or username (for example `https://github.com/scharss?tab=repositories`).

**`GitHub API rate limit exceeded (HTTP 403/429)`**
The unauthenticated API limit is 60 requests/hour per IP. The message includes the reset time in UTC. Options:
- Wait until the indicated time and rerun.
- Set `GITHUB_TOKEN` (or `GH_TOKEN`) in the environment and rerun; a classic token with no scopes is enough for public data. Never pass the token as a command-line argument or print it.

**`Could not reach the GitHub API` / `timed out`**
Check the network connection or proxy, then retry. Requests time out after 30 seconds.

**`Unsupported URL`**
Only `github.com` profile/repositories URLs are accepted. Convert other URLs to the username or the canonical GitHub URL.

## Projects file problems (exit code 2)

**`Cannot read projects file ...`**
The path passed to `--projects` does not exist or is not readable. Check the path; it is resolved from the current working directory.

**`Invalid JSON in projects file ...`**
The file is not valid JSON; the message includes the line and column. The expected shape is `{"websites": [...]}` or a plain JSON array.

**`Website #N: 'name' is required ...` / `'url' must be a valid http(s) URL`**
Each entry needs a non-empty `name` and an `http(s)` `url`. `source` (when present) must also be an `http(s)` URL; `tags` must be an array. Nothing is fetched from GitHub when the projects file is invalid.

**Duplicate websites do not appear twice**
Entries with the same URL are ignored after the first one; the file order is preserved.

## Repository selection

**Forks do not appear**
That is the intended behaviour: forks are always excluded. The JSON summary reports `forks_excluded`.

**Archived repositories appear**
They are included by default with an "Archived" badge. Pass `--exclude-archived` to omit them; the summary reports `archived_excluded`.

**The summary says `repositories: 0`**
The account has no public non-fork repositories, or all of them are forks. A valid empty portfolio is still generated (with an empty-state message).

**Private repositories are missing**
Only public data is used. The generator never asks for or uses private repository data.

## Site problems

**The avatar does not load offline**
The only external request in the generated page is the avatar image from GitHub. Everything else (CSS, JS, fonts, icons) is inline or embedded. If the avatar URL fails, the layout still works; you can delete the `avatar_url` value in `repos.json` and regenerate, or replace the `<img>` in `index.html`.

**Search or filters do nothing**
The page needs JavaScript enabled. Without JS, all repository cards are still visible in the initial order.

**It does not look dark / colours are wrong**
The theme is dark-mode only. If you edited `assets/theme.css`, restore the `:root` palette variables or check your changes. The palette is documented in `references/theme.md`.

**Missing `theme.css`, `template.tpl` or `app.js`**
The generator reads these files from the skill's `assets/` folder. Keep the folder structure intact (`scripts/`, `assets/`, `references/` next to `SKILL.md`) and rerun.

**Output directory does not exist**
It is created automatically. Existing `index.html` and `repos.json` in that folder are overwritten when you regenerate.

## Still stuck?

Run with a small public account and a temporary output folder to isolate the issue:

```bash
python scripts/generate_site.py scharss --out ./tmp-site
```
