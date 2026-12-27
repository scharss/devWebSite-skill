# Independent website projects (`--projects`)

Some developer projects are live websites that are not on GitHub. The generator can list them in a **Projects** section that appears **before** the GitHub repositories.

Pass a local JSON file with `--projects`:

```bash
python scripts/generate_site.py "https://github.com/<user>" --out ./site --projects web-projects.json
```

Without `--projects` (or with an empty list) the generated page is identical to the GitHub-only version: no Projects section and no Projects link in the navigation.

## File format

`web-projects.json` is either an object with a `websites` array or a plain JSON array. The object form is recommended (see `examples/web-projects.example.json`):

```json
{
  "websites": [
    {
      "name": "Mi SaaS",
      "url": "https://mi-saas.com",
      "description": "Gestión de citas para clínicas.",
      "tags": ["SaaS", "PHP", "MySQL"],
      "source": "https://github.com/scharss/mi-saas"
    }
  ]
}
```

| Field | Required | Rules |
| --- | --- | --- |
| `name` | Yes | Non-empty string. Shown as the card title and link text. |
| `url` | Yes | Valid `http(s)` URL (bare domains such as `example.com` are normalised to `https://example.com`). The card title and the "Visit website" button link here. |
| `description` | No | Plain text. HTML is escaped, never rendered as markup. |
| `tags` | No | Array of strings (numbers are converted to text). Up to 8 are displayed as `#tag` pills. |
| `source` | No | Valid `http(s)` URL for the source code or repository. Shows a "Source code" icon link. |

There are **no images or screenshots** and **no dates** in the website cards (text-only cards). Unknown fields are ignored.

## Ordering, pagination and rendering

- The **Projects** section is rendered above **Repositories** (after the hero/stats): heading `Projects` (no subtitle) and count badge `1 Project` / `N Projects`. A `Projects` link is added at the start of the navigation.
- Projects appear in the same order as in the JSON file.
- If there are more than 12 projects, the section paginates client-side at 12 per page with its own previous / numbered / next controls and a `Showing 1–12 of N Projects` counter. With 12 or fewer, all are shown without pagination.
- GitHub repositories keep their own order (most stars first, then most recently updated), filters and page-size selector untouched. No update dates are shown on any card.
- All labels are localised (`--lang en|es`): "Projects" / "Proyectos", "Visit website" / "Visitar sitio web", "Source code" / "Código fuente", count badge "N Projects" / "N Proyectos".
- Normalised projects are stored under `"websites"` in the generated `repos.json` (the JSON key stays `websites`).

## Validation and errors

The file is loaded before any GitHub API request. Invalid input stops the generator with a clear message on stderr and exit code `2`:

- file not found or unreadable;
- invalid JSON (message includes line and column);
- root is neither an object with `websites` nor an array;
- `websites` is not an array;
- an entry without `name` or with an invalid `url`/`source`, or `tags` that is not an array.

Duplicate URLs are ignored (the first entry wins).

## How to provide the projects

- **User edits the file:** copy `examples/web-projects.example.json` to a local file (for example `web-projects.json`), fill in the projects and pass `--projects <path>`.
- **Agent prepares the file:** the user lists the non-GitHub projects in the chat (name, URL, optional description, tags and source); the agent writes or updates the JSON file and runs the generator with `--projects`.
- Update a project later by editing the JSON and regenerating — the skill itself does not need to change.
