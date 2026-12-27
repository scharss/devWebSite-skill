# Theme and palette

The generated portfolio is **dark-mode only** and uses this neutral gray reference palette:

| Swatch | Hex | Role |
| --- | --- | --- |
| Charcoal black | `#121212` | Page background |
| Light gray | `#E0E0E0` | Primary text, silver gradient start |
| Medium gray | `#B0B0B0` | Secondary text, gradient middle |
| Dark gray | `#444444` | Borders and dividers |
| Soft gray | `#888888` | Accent, gradient end |

A few neutral shades between these colors are derived for card surfaces, hover states and faint labels. Every colour, radius, and font is a CSS custom property at the top of `assets/theme.css`; the generator embeds that stylesheet into `index.html`, so the palette stays part of the skill.

## Palette reference (`assets/theme.css` → `:root`)

### Base surfaces (charcoal + derived neutral grays)

| Variable | Value | Use |
| --- | --- | --- |
| `--bg` | `#121212` | Page background (charcoal black) |
| `--bg-elevated` | `#181818` | Inputs, icon buttons (derived) |
| `--surface` | `#1c1c1c` | Card bottom gradient, pagination buttons (derived) |
| `--surface-2` | `#222222` | Card top gradient, chips, secondary buttons (derived) |
| `--surface-3` | `#2b2b2b` | Hover surfaces (derived) |
| `--border` | `#444444` | Default borders and dividers (dark gray) |
| `--border-strong` | `#5a5a5a` | Emphasised borders (derived) |

### Text

| Variable | Value | Use |
| --- | --- | --- |
| `--text` | `#e0e0e0` | Primary text (light gray) |
| `--text-muted` | `#b0b0b0` | Descriptions, secondary text (medium gray) |
| `--text-faint` | `#8a8a8a` | Labels, meta, placeholders (derived) |

### Brand accent (silver gradient: light gray → medium gray → soft gray)

| Variable | Value | Use |
| --- | --- | --- |
| `--accent` | `#888888` | Accent, links, language dots fallback (soft gray) |
| `--accent-2` | `#b0b0b0` | Middle of the gradient (medium gray) |
| `--accent-3` | `#e0e0e0` | Start of the gradient (light gray) |
| `--accent-gradient` | `linear-gradient(135deg, accent-3 0%, accent-2 55%, accent 100%)` | Brand mark, primary button, avatar ring, active page number |
| `--accent-soft` | `rgba(136, 136, 136, 0.14)` | Topic pills, count badge, empty icon background |
| `--accent-border` | `rgba(136, 136, 136, 0.42)` | Accent borders |
| `--on-accent` | `#121212` | Text on accent backgrounds (charcoal black) |

### Semantic colours (monochrome)

| Variable | Value | Use |
| --- | --- | --- |
| `--star` | `#e0e0e0` | Star icon (light gray) |
| `--fork` | `#b0b0b0` | Fork icon (medium gray) |
| `--archived` | `#888888` | Archived badge (soft gray) |

### Shadows, shape and type (flat theme — no ambient glows)

| Variable | Value |
| --- | --- |
| `--shadow-card` / `--shadow-hover` | Deep black shadows for repository cards |
| `--radius-sm` / `--radius-md` / `--radius-lg` | `10px` / `16px` / `24px` |
| `--ring` | `0 0 0 3px rgba(224, 224, 224, 0.4)` focus ring |
| `--font-sans` | System UI sans-serif stack (no external fonts) |
| `--font-mono` | System monospace stack for handle, stats, labels |

The page `theme-color` meta tag in `assets/template.tpl` is `#121212` to match `--bg`. The inline SVG favicon (first letter of the GitHub username) uses the silver accent gradient (`#E0E0E0` → `#B0B0B0` → `#888888`) with charcoal text (`#121212`), defined in `_favicon_data_uri()` in `scripts/generate_site.py`.

## Language dot colours

`LANGUAGE_COLORS` in `scripts/generate_site.py` maps common GitHub languages to their familiar colours (for example Python `#3572A5`, JavaScript `#f1e05a`, TypeScript `#3178c6`, PHP `#4F5D95`, HTML `#e34c26`). Unknown languages use `DEFAULT_LANGUAGE_COLOR` (`#8b98ad`). Dots have a subtle light border so dark language colours stay visible on the dark gray surfaces. Add entries there to support more languages.

## Customising

1. Edit the variables in the `:root` block of `assets/theme.css` (keep the variable names).
2. Rerun `python scripts/generate_site.py <user> --out ./site` — the new stylesheet is embedded in `index.html`.
3. To change layout or markup, edit `assets/template.tpl` and keep its `{{PLACEHOLDER}}` tokens intact. This is the internal template: always open the generated `index.html`, never the template. Client-side search, filtering, sorting, pagination, the page-size selector and the optional website pagination live in `assets/app.js`.

## Layout of the generated page

- Sticky translucent header (charcoal blur, dark gray border) with brand mark (first letter of the GitHub username on the silver gradient) and navigation. The browser tab favicon is an inline SVG with the same letter.
- Hero: flat charcoal background with a subtle grid (no glow or halo around the hero section), silver-ring avatar, eyebrow, light-gray gradient name, handle, bio (default tagline: "Open Source Projects"), meta chips, flat action buttons, five stat cards when `--projects` is used (Projects first, then public repositories, total stars, forks and languages) or four otherwise.
- Projects (only with `--projects`, shown **above** Repositories): heading `Projects` (no subtitle), count badge `1 Project` / `N Projects`, optional results counter (`Showing 1–12 of N Projects`) and responsive 3/2/1-column grid of `.website-card` cards (same surface/gradient styles as repository cards). Text-only cards: globe icon, name link, description, `#tags`, "Visit website" pill button and optional "Source code" icon button; no images and no dates. A `Projects` link is added at the start of the navigation. More than 12 projects paginate at 12 per page with the same pagination styling. On screens up to 480 px the external profile "Website" nav link is hidden to keep the header on one line.
- Repositories: section heading with count badge; toolbar with search, language filter, sort selector, and page-size selector (12 / 24 / 48 per page, default 12); results counter (`Showing 1–12 of 276 repositories`); responsive 3/2/1-column card grid; pagination controls (previous, numbered pages with ellipses, next, active page in the silver gradient); empty state with a reset button.
- No footer: the generated page does not include generator credits or a data date (the page ends after the Repositories section).
- Responsive and mobile-friendly at 980, 720, 480 and 420 px: 3/2/1-column grid, single-column toolbar on phones, wrapping navigation (brand text hidden on very small screens), touch-friendly controls (inputs and buttons at least 44 px tall), fluid hero/typography, and safe wrapping of long names/descriptions with no horizontal overflow from 320 px phones up to desktop. Respects `prefers-reduced-motion`; keyboard focus rings via `:focus-visible`.
