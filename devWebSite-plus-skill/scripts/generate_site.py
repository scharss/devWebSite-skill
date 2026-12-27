#!/usr/bin/env python3
"""DevWebSite skill generator: GitHub account -> static developer portfolio site.

Fetches the public profile and all public repositories of a GitHub account via
the public GitHub REST API, keeps only non-fork repositories, and writes a
self-contained dark-mode index.html plus repos.json.

The visual theme (dark palette), page template, and client-side script live in
../assets/ so they stay part of the skill and can be customised there.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

API_BASE = "https://api.github.com"
USER_AGENT = "devWebSite-skill/1.0"
PER_PAGE = 100
MAX_PAGES = 50
TIMEOUT = 30

# Client-side pagination defaults for the generated site.
SITE_PER_PAGE_CHOICES = (12, 24, 48)
SITE_PER_PAGE_DEFAULT = 12
SITE_WEBSITES_PER_PAGE = 12

EXIT_OK = 0
EXIT_UNEXPECTED = 1
EXIT_USAGE = 2
EXIT_API = 3

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = SKILL_DIR / "assets"
ASSET_FILES = ("theme.css", "template.tpl", "app.js")

USERNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")

# GitHub linguist colours for common languages (used for the language dot).
LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "SCSS": "#c6538c",
    "PHP": "#4F5D95",
    "Java": "#b07219",
    "Kotlin": "#A97BFF",
    "C": "#555555",
    "C++": "#f34b7d",
    "C#": "#178600",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "Ruby": "#701516",
    "Shell": "#89e051",
    "PowerShell": "#012456",
    "Swift": "#F05138",
    "Dart": "#00B4AB",
    "Vue": "#41b883",
    "Svelte": "#ff3e00",
    "Astro": "#ff5a03",
    "Jupyter Notebook": "#DA5B0B",
    "R": "#198CE7",
    "Scala": "#c22d40",
    "Elixir": "#6e4a7e",
    "Erlang": "#B83998",
    "Haskell": "#5e5086",
    "Clojure": "#db5855",
    "Lua": "#000080",
    "Perl": "#0298c3",
    "Objective-C": "#438eff",
    "Assembly": "#6E4C13",
    "MATLAB": "#e16737",
    "TeX": "#3D6117",
    "Dockerfile": "#384d54",
    "Makefile": "#427819",
    "Blade": "#f7523f",
    "MDX": "#fcb32c",
    "Nix": "#7e7eff",
    "Zig": "#ec915c",
    "HCL": "#844FBA",
    "Terraform": "#7b42bc",
}
DEFAULT_LANGUAGE_COLOR = "#8b98ad"

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "skip_link": "Skip to repositories",
        "brand_label": "Back to top",
        "nav_label": "Main navigation",
        "nav_repos": "Repositories",
        "nav_github": "GitHub",
        "eyebrow": "Developer Portfolio",
        "avatar_alt": "Portrait of {name}",
        "cta_github": "View GitHub profile",
        "cta_website": "Visit website",
        "stats_label": "GitHub statistics",
        "stat_projects": "Projects",
        "stat_repos": "Public repositories",
        "stat_stars": "Total stars",
        "stat_forks": "Forks",
        "stat_langs": "Languages",
        "repos_title": "Repositories",
        "repos_subtitle": "Public, original projects",
        "repos_count": "{n} repositories",
        "repos_count_one": "1 repository",
        "search_label": "Search repositories",
        "search_placeholder": "Search repositories, topics, descriptions...",
        "language_label": "Filter by language",
        "all_languages": "All languages",
        "sort_label": "Sort repositories",
        "sort_stars": "Most stars",
        "sort_updated": "Recently updated",
        "sort_name": "Name (A–Z)",
        "showing_range": "Showing {start}–{end} of {total} repositories",
        "showing_empty": "No repositories to show",
        "per_page_label": "Repositories per page",
        "per_page_suffix": "per page",
        "pagination_label": "Repository pages",
        "prev_label": "Previous page",
        "next_label": "Next page",
        "go_to_page": "Go to page {page}",
        "empty_title": "No repositories match your filters",
        "empty_text": "Try a different search term or clear the filters.",
        "reset": "Clear filters",
        "no_description": "No description provided.",
        "archived": "Archived",
        "stars_label": "stars",
        "forks_label": "forks",
        "website_label": "Website",
        "nav_websites": "Projects",
        "websites_title": "Projects",
        "websites_count": "{n} Projects",
        "websites_count_one": "1 Project",
        "visit_website": "Visit website",
        "source_code": "Source code",
        "websites_range": "Showing {start}–{end} of {total} Projects",
        "websites_pagination_label": "Project pages",
        "default_bio": "Open Source Projects",
    },
    "es": {
        "skip_link": "Saltar a repositorios",
        "brand_label": "Volver arriba",
        "nav_label": "Navegación principal",
        "nav_repos": "Repositorios",
        "nav_github": "GitHub",
        "eyebrow": "Portafolio de desarrollador",
        "avatar_alt": "Retrato de {name}",
        "cta_github": "Ver perfil de GitHub",
        "cta_website": "Visitar sitio web",
        "stats_label": "Estadísticas de GitHub",
        "stat_projects": "Proyectos",
        "stat_repos": "Repositorios públicos",
        "stat_stars": "Estrellas totales",
        "stat_forks": "Forks",
        "stat_langs": "Lenguajes",
        "repos_title": "Repositorios",
        "repos_subtitle": "Proyectos públicos y originales",
        "repos_count": "{n} repositorios",
        "repos_count_one": "1 repositorio",
        "search_label": "Buscar repositorios",
        "search_placeholder": "Buscar repositorios, temas, descripciones...",
        "language_label": "Filtrar por lenguaje",
        "all_languages": "Todos los lenguajes",
        "sort_label": "Ordenar repositorios",
        "sort_stars": "Más estrellas",
        "sort_updated": "Actualizados recientemente",
        "sort_name": "Nombre (A–Z)",
        "showing_range": "Mostrando {start}–{end} de {total} repositorios",
        "showing_empty": "No hay repositorios para mostrar",
        "per_page_label": "Repositorios por página",
        "per_page_suffix": "por página",
        "pagination_label": "Páginas de repositorios",
        "prev_label": "Página anterior",
        "next_label": "Página siguiente",
        "go_to_page": "Ir a la página {page}",
        "empty_title": "Ningún repositorio coincide con los filtros",
        "empty_text": "Prueba con otro término de búsqueda o limpia los filtros.",
        "reset": "Limpiar filtros",
        "no_description": "Sin descripción.",
        "archived": "Archivado",
        "stars_label": "estrellas",
        "forks_label": "forks",
        "website_label": "Sitio web",
        "nav_websites": "Proyectos",
        "websites_title": "Proyectos",
        "websites_count": "{n} Proyectos",
        "websites_count_one": "1 Proyecto",
        "visit_website": "Visitar sitio web",
        "source_code": "Código fuente",
        "websites_range": "Mostrando {start}–{end} de {total} Proyectos",
        "websites_pagination_label": "Páginas de proyectos",
        "default_bio": "Proyectos Open Source",
    },
}

_ICONS = {
    "repo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
    "star": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2.5l2.9 5.9 6.5.95-4.7 4.58 1.1 6.47L12 17.35 6.2 20.4l1.1-6.47L2.6 9.35l6.5-.95L12 2.5z"/></svg>',
    "fork": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="5" r="2.5"/><circle cx="18" cy="5" r="2.5"/><circle cx="12" cy="19" r="2.5"/><path d="M6 7.5V10a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V7.5"/><path d="M12 13v3.5"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></svg>',
    "building": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 9h.01M9 13h.01M9 17h.01M15 9h.01M15 13h.01M15 17h.01"/></svg>',
    "link": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.07 0l3-3a5 5 0 0 0-7.07-7.07l-1.5 1.5"/><path d="M14 11a5 5 0 0 0-7.07 0l-3 3a5 5 0 0 0 7.07 7.07l1.5-1.5"/></svg>',
    "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
    "chevron-left": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 18-6-6 6-6"/></svg>',
    "chevron-right": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>',
}


class UsageError(Exception):
    """Invalid arguments or target (exit code 2)."""


class ApiError(Exception):
    """GitHub API or network failure (exit code 3)."""


# --------------------------------------------------------------------------- #
# Target parsing and GitHub API
# --------------------------------------------------------------------------- #

def parse_target(target: str) -> str:
    """Return the GitHub username from a username or profile/repositories URL."""
    value = (target or "").strip()
    if not value:
        raise UsageError("A GitHub username or profile URL is required.")

    if value.startswith("@"):
        value = value[1:].strip()

    lowered = value.lower()
    is_url = (
        "://" in value
        or lowered.startswith("github.com/")
        or lowered.startswith("www.github.com/")
    )

    if is_url:
        if "://" not in value:
            value = "https://" + value
        parsed = urllib.parse.urlparse(value)
        host = (parsed.hostname or "").lower()
        if parsed.scheme not in ("http", "https") or host not in ("github.com", "www.github.com"):
            raise UsageError(
                f"Unsupported URL {target!r}: expected a github.com profile or repositories URL."
            )
        segments = [segment for segment in parsed.path.split("/") if segment]
        if not segments:
            raise UsageError(
                f"Could not find a username in {target!r}. Example: https://github.com/scharss?tab=repositories"
            )
        value = segments[0]

    username = value.strip("/")
    if not USERNAME_RE.match(username) or username.endswith("-"):
        raise UsageError(f"Invalid GitHub username: {username!r}")
    return username


def _github_get(url: str, token: str | None) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": USER_AGENT,
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)

    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            body = json.loads(exc.read().decode("utf-8", "replace"))
            if isinstance(body, dict):
                detail = str(body.get("message") or "")
        except Exception:
            pass

        if exc.code == 404:
            raise ApiError(f"GitHub user not found (HTTP 404){': ' + detail if detail else ''}.") from exc

        remaining = (exc.headers.get("X-RateLimit-Remaining") or "") if exc.headers else ""
        if exc.code == 429 or (
            exc.code == 403 and ("rate limit" in detail.lower() or remaining == "0")
        ):
            note = ""
            reset = exc.headers.get("X-RateLimit-Reset") if exc.headers else None
            if reset and str(reset).isdigit():
                reset_time = datetime.fromtimestamp(int(reset), tz=timezone.utc)
                note = f" Limit resets at {reset_time.strftime('%Y-%m-%d %H:%M UTC')}."
            hint = "" if token else " Set GITHUB_TOKEN to raise the hourly limit."
            raise ApiError(
                f"GitHub API rate limit exceeded (HTTP {exc.code}).{note}{hint}"
            ) from exc

        raise ApiError(
            f"GitHub API error (HTTP {exc.code}){': ' + detail if detail else ''}."
        ) from exc
    except urllib.error.URLError as exc:
        raise ApiError(f"Could not reach the GitHub API: {exc.reason}") from exc
    except TimeoutError as exc:
        raise ApiError("The GitHub API request timed out.") from exc
    except json.JSONDecodeError as exc:
        raise ApiError("The GitHub API returned an invalid JSON response.") from exc


def fetch_profile(username: str, token: str | None) -> dict[str, Any]:
    profile = _github_get(f"{API_BASE}/users/{urllib.parse.quote(username, safe='')}", token)
    if not isinstance(profile, dict):
        raise ApiError("Unexpected response while reading the GitHub profile.")
    return profile


def fetch_repositories(username: str, token: str | None) -> list[dict[str, Any]]:
    """Fetch every public repository of the account across all API pages."""
    repositories: list[dict[str, Any]] = []
    quoted = urllib.parse.quote(username, safe="")
    for page in range(1, MAX_PAGES + 1):
        url = (
            f"{API_BASE}/users/{quoted}/repos"
            f"?per_page={PER_PAGE}&type=owner&sort=updated&page={page}"
        )
        batch = _github_get(url, token)
        if not isinstance(batch, list):
            raise ApiError("Unexpected response while listing repositories.")
        items = [item for item in batch if isinstance(item, dict)]
        repositories.extend(items)
        if len(batch) < PER_PAGE:
            break
    return repositories


# --------------------------------------------------------------------------- #
# Data selection and normalisation
# --------------------------------------------------------------------------- #

def _safe_url(value: Any) -> str | None:
    """Return an http(s) URL or None. Bare hosts such as example.com are accepted."""
    if not isinstance(value, str):
        return None
    candidate = value.strip()
    if not candidate:
        return None
    if candidate.startswith("//"):
        candidate = "https:" + candidate
    if SCHEME_RE.match(candidate):
        parsed = urllib.parse.urlparse(candidate)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return None
        return candidate
    candidate = "https://" + candidate
    parsed = urllib.parse.urlparse(candidate)
    if not parsed.netloc or " " in parsed.netloc:
        return None
    return candidate


def select_repositories(
    raw_repos: list[dict[str, Any]], exclude_archived: bool = False
) -> tuple[list[dict[str, Any]], int, int]:
    """Keep public non-fork repositories; return (selected, forks_excluded, archived_excluded)."""
    selected: list[dict[str, Any]] = []
    seen: set[Any] = set()
    forks_excluded = 0
    archived_excluded = 0

    for repo in raw_repos:
        if repo.get("fork"):
            forks_excluded += 1
            continue
        if repo.get("private"):
            continue
        if exclude_archived and repo.get("archived"):
            archived_excluded += 1
            continue
        key = repo.get("id") or repo.get("full_name") or repo.get("name")
        if key in seen:
            continue
        seen.add(key)
        selected.append(repo)

    return selected, forks_excluded, archived_excluded


def normalize_repo(repo: dict[str, Any]) -> dict[str, Any]:
    license_info = repo.get("license")
    spdx = None
    if isinstance(license_info, dict):
        candidate = license_info.get("spdx_id")
        if isinstance(candidate, str) and candidate not in ("NOASSERTION", "OTHER"):
            spdx = candidate

    topics = [
        str(topic).strip()
        for topic in (repo.get("topics") or [])
        if isinstance(topic, str) and topic.strip()
    ]

    description = repo.get("description")
    language = repo.get("language")
    pushed_at = repo.get("pushed_at") or repo.get("updated_at") or ""
    updated_at = repo.get("updated_at") or pushed_at

    return {
        "name": str(repo.get("name") or ""),
        "html_url": _safe_url(repo.get("html_url")) or "",
        "description": description.strip() if isinstance(description, str) else "",
        "homepage": _safe_url(repo.get("homepage")),
        "language": language if isinstance(language, str) and language.strip() else None,
        "topics": topics,
        "stars": int(repo.get("stargazers_count") or 0),
        "forks": int(repo.get("forks_count") or 0),
        "archived": bool(repo.get("archived")),
        "is_template": bool(repo.get("is_template")),
        "license": spdx,
        "updated_at": str(updated_at),
        "pushed_at": str(pushed_at),
        "created_at": str(repo.get("created_at") or ""),
        "default_branch": str(repo.get("default_branch") or ""),
    }


def normalize_profile(profile: dict[str, Any], username: str) -> dict[str, Any]:
    login = str(profile.get("login") or username)
    name = profile.get("name")
    bio = profile.get("bio")
    company = profile.get("company")
    location = profile.get("location")
    return {
        "login": login,
        "name": name.strip() if isinstance(name, str) and name.strip() else login,
        "avatar_url": _safe_url(profile.get("avatar_url")),
        "html_url": _safe_url(profile.get("html_url")) or f"https://github.com/{login}",
        "bio": bio.strip() if isinstance(bio, str) and bio.strip() else "",
        "blog": _safe_url(profile.get("blog")),
        "company": company.strip() if isinstance(company, str) and company.strip() else "",
        "location": location.strip() if isinstance(location, str) and location.strip() else "",
    }


def _parse_datetime(value: str) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def _timestamp(value: str) -> float:
    parsed = _parse_datetime(value)
    return parsed.timestamp() if parsed else 0.0


def sort_repositories(repos: list[dict[str, Any]], how: str) -> list[dict[str, Any]]:
    if how == "name":
        return sorted(repos, key=lambda repo: repo["name"].casefold())
    if how == "updated":
        return sorted(
            repos,
            key=lambda repo: (
                -_timestamp(repo["pushed_at"] or repo["updated_at"]),
                -repo["stars"],
                repo["name"].casefold(),
            ),
        )
    return sorted(
        repos,
        key=lambda repo: (
            -repo["stars"],
            -_timestamp(repo["pushed_at"] or repo["updated_at"]),
            repo["name"].casefold(),
        ),
    )


def build_stats(repos: list[dict[str, Any]]) -> dict[str, Any]:
    languages: dict[str, int] = {}
    total_stars = 0
    total_forks = 0
    for repo in repos:
        total_stars += repo["stars"]
        total_forks += repo["forks"]
        language = repo["language"]
        if language:
            languages[language] = languages.get(language, 0) + 1
    ordered_languages = dict(
        sorted(languages.items(), key=lambda item: (-item[1], item[0].casefold()))
    )
    return {
        "repositories": len(repos),
        "stars": total_stars,
        "forks": total_forks,
        "languages": ordered_languages,
    }


def build_payload(
    profile: dict[str, Any],
    repos: list[dict[str, Any]],
    forks_excluded: int,
    archived_excluded: int,
    username: str,
    websites: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": f"https://github.com/{username}?tab=repositories",
        "profile": profile,
        "stats": build_stats(repos),
        "excluded": {"forks": forks_excluded, "archived": archived_excluded},
        "websites": websites or [],
        "repositories": repos,
    }


# --------------------------------------------------------------------------- #
# Independent website projects (--projects)
# --------------------------------------------------------------------------- #

def load_websites(path_value: str) -> list[dict[str, Any]]:
    """Load and validate the local JSON file of independent website projects."""
    path = Path(path_value).expanduser()
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise UsageError(f"Cannot read projects file {path}: {exc}") from exc
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise UsageError(
            f"Invalid JSON in projects file {path}: {exc.msg} (line {exc.lineno}, column {exc.colno})."
        ) from exc

    if isinstance(data, dict):
        if "websites" not in data:
            raise UsageError(
                f"Projects file {path} must contain a 'websites' array (or be a JSON array)."
            )
        items = data["websites"]
    elif isinstance(data, list):
        items = data
    else:
        raise UsageError(
            f"Projects file {path} must be a JSON object with a 'websites' array or a JSON array."
        )

    if not isinstance(items, list):
        raise UsageError(f"The 'websites' field in {path} must be an array.")

    websites: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    for index, item in enumerate(items, start=1):
        prefix = f"Website #{index}"
        if not isinstance(item, dict):
            raise UsageError(f"{prefix}: expected a JSON object.")

        name = item.get("name")
        if not isinstance(name, str) or not name.strip():
            raise UsageError(f"{prefix}: 'name' is required and must be a non-empty string.")
        name = name.strip()

        url = _safe_url(item.get("url"))
        if not url:
            raise UsageError(f"{prefix} ({name}): 'url' must be a valid http(s) URL.")

        description = item.get("description")
        description = description.strip() if isinstance(description, str) else ""

        raw_tags = item.get("tags")
        if raw_tags is None:
            tags: list[str] = []
        elif isinstance(raw_tags, list):
            tags = [
                str(tag).strip()
                for tag in raw_tags
                if isinstance(tag, (str, int, float)) and str(tag).strip()
            ]
        else:
            raise UsageError(f"{prefix} ({name}): 'tags' must be an array of strings.")

        raw_source = item.get("source")
        if raw_source in (None, ""):
            source = None
        else:
            source = _safe_url(raw_source)
            if not source:
                raise UsageError(f"{prefix} ({name}): 'source' must be a valid http(s) URL.")

        if url in seen_urls:
            continue
        seen_urls.add(url)

        websites.append(
            {
                "name": name,
                "url": url,
                "description": description,
                "tags": tags[:8],
                "source": source,
            }
        )

    return websites


# --------------------------------------------------------------------------- #
# HTML rendering
# --------------------------------------------------------------------------- #

def _e(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _icon(name: str) -> str:
    return _ICONS[name]


def _logo_letter(login: str) -> str:
    """First character of the GitHub username (brand mark and favicon)."""
    for character in login or "":
        if character.isalnum():
            return character.upper()
    return "D"


def _favicon_data_uri(letter: str) -> str:
    """Inline SVG favicon: the username's first letter on the caramel gradient."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#e0e0e0"/>'
        '<stop offset="0.55" stop-color="#b0b0b0"/>'
        '<stop offset="1" stop-color="#888888"/>'
        "</linearGradient></defs>"
        '<rect width="64" height="64" rx="16" fill="url(#g)"/>'
        '<text x="32" y="34" text-anchor="middle" dominant-baseline="central" '
        'font-family="Segoe UI, Arial, sans-serif" font-size="34" font-weight="800" '
        f'fill="#121212">{html.escape(letter)}</text>'
        "</svg>"
    )
    return "data:image/svg+xml," + urllib.parse.quote(svg, safe="")


def _truncate(text: str, limit: int = 160) -> str:
    collapsed = " ".join(text.split())
    if len(collapsed) <= limit:
        return collapsed
    return collapsed[: limit - 1].rstrip() + "…"


def _render_stat(label: str, value: int) -> str:
    return (
        f'<div class="stat-card"><dt>{_e(label)}</dt>'
        f"<dd>{_e(f'{value:,}')}</dd></div>"
    )


def _render_repo_card(repo: dict[str, Any], strings: dict[str, str]) -> str:
    name = repo["name"]
    description = repo["description"]
    language = repo["language"]
    homepage = repo["homepage"]
    topics = repo["topics"]
    pushed_at = repo["pushed_at"] or repo["updated_at"]

    search_text = " ".join(
        part for part in (name, description, " ".join(topics), language or "") if part
    ).lower()

    parts: list[str] = []
    parts.append(
        f'<article class="repo-card" data-name="{_e(name.casefold())}" '
        f'data-stars="{repo["stars"]}" data-pushed="{int(_timestamp(pushed_at))}" '
        f'data-language="{_e(language or "")}" data-search="{_e(search_text)}">'
    )

    archived = (
        f'<span class="badge badge-archived">{_e(strings["archived"])}</span>'
        if repo["archived"]
        else ""
    )
    parts.append(
        '<div class="repo-top">'
        f'<h3 class="repo-name">{_icon("repo")}'
        f'<a href="{_e(repo["html_url"])}" target="_blank" rel="noopener noreferrer">{_e(name)}</a>'
        f"</h3>{archived}</div>"
    )

    if description:
        parts.append(f'<p class="repo-desc">{_e(description)}</p>')
    else:
        parts.append(
            f'<p class="repo-desc repo-desc-empty">{_e(strings["no_description"])}</p>'
        )

    if topics:
        topic_items = "".join(f"<li>#{_e(topic)}</li>" for topic in topics[:8])
        parts.append(f'<ul class="repo-topics">{topic_items}</ul>')

    meta: list[str] = []
    if language:
        color = LANGUAGE_COLORS.get(language, DEFAULT_LANGUAGE_COLOR)
        meta.append(
            f'<span class="lang"><span class="lang-dot" style="--lang-color:{_e(color)}"></span>'
            f"{_e(language)}</span>"
        )
    meta.append(
        f'<span class="stat-stars" title="{repo["stars"]} {_e(strings["stars_label"])}">'
        f'{_icon("star")}{_e(f"{repo["stars"]:,}")}</span>'
    )
    meta.append(
        f'<span class="stat-forks" title="{repo["forks"]} {_e(strings["forks_label"])}">'
        f'{_icon("fork")}{_e(f"{repo["forks"]:,}")}</span>'
    )

    links = ""
    if homepage:
        links = (
            '<div class="repo-links">'
            f'<a href="{_e(homepage)}" target="_blank" rel="noopener noreferrer" '
            f'title="{_e(strings["website_label"])}" aria-label="{_e(strings["website_label"])}">'
            f'{_icon("globe")}</a></div>'
        )

    parts.append(
        f'<div class="repo-footer"><div class="repo-meta">{"".join(meta)}</div>{links}</div>'
    )
    parts.append("</article>")
    return "".join(parts)


def _render_website_card(website: dict[str, Any], strings: dict[str, str]) -> str:
    name = website["name"]
    url = website["url"]
    description = website["description"]
    tags = website["tags"]
    source = website["source"]

    parts: list[str] = ['<article class="website-card">']
    parts.append(
        '<div class="repo-top">'
        f'<h3 class="repo-name">{_icon("globe")}'
        f'<a href="{_e(url)}" target="_blank" rel="noopener noreferrer">{_e(name)}</a>'
        "</h3></div>"
    )

    if description:
        parts.append(f'<p class="repo-desc">{_e(description)}</p>')
    else:
        parts.append(
            f'<p class="repo-desc repo-desc-empty">{_e(strings["no_description"])}</p>'
        )

    if tags:
        tag_items = "".join(f"<li>#{_e(tag)}</li>" for tag in tags[:8])
        parts.append(f'<ul class="repo-topics">{tag_items}</ul>')

    source_link = ""
    if source:
        source_link = (
            f'<a class="website-source" href="{_e(source)}" target="_blank" '
            f'rel="noopener noreferrer" aria-label="{_e(strings["source_code"])}" '
            f'title="{_e(strings["source_code"])}">{_icon("repo")}</a>'
        )

    visit_link = (
        f'<a class="website-visit" href="{_e(url)}" target="_blank" rel="noopener noreferrer">'
        f'{_icon("globe")}<span>{_e(strings["visit_website"])}</span></a>'
    )

    parts.append(
        f'<div class="repo-footer"><div class="website-actions">{visit_link}{source_link}</div></div>'
    )
    parts.append("</article>")
    return "".join(parts)


def _render_websites_section(
    websites: list[dict[str, Any]], strings: dict[str, str]
) -> str:
    if not websites:
        return ""

    total = len(websites)
    cards_html = "".join(_render_website_card(site, strings) for site in websites)
    count_label = (
        strings["websites_count_one"]
        if total == 1
        else strings["websites_count"].format(n=total)
    )
    meta_html = ""
    pagination_html = ""

    if total > SITE_WEBSITES_PER_PAGE:
        first_page_end = min(SITE_WEBSITES_PER_PAGE, total)
        initial_range = strings["websites_range"].format(
            start=1, end=first_page_end, total=total
        )
        meta_html = (
            f'<p class="results-meta" id="websites-meta" aria-live="polite">'
            f"{_e(initial_range)}</p>"
        )
        pagination_html = (
            f'<nav class="pagination" id="websites-pagination" '
            f'aria-label="{_e(strings["websites_pagination_label"])}" hidden>'
            f'<button type="button" class="page-btn" id="websites-page-prev" '
            f'aria-label="{_e(strings["prev_label"])}">{_icon("chevron-left")}</button>'
            '<div class="page-numbers" id="websites-page-numbers"></div>'
            f'<button type="button" class="page-btn" id="websites-page-next" '
            f'aria-label="{_e(strings["next_label"])}">{_icon("chevron-right")}</button>'
            "</nav>"
        )

    return (
        '<section id="websites" class="websites container" aria-labelledby="websites-title">\n'
        '      <div class="section-head">\n'
        "        <div>\n"
        f'          <h2 id="websites-title">{_e(strings["websites_title"])}</h2>\n'
        "        </div>\n"
        f'        <span class="count-badge">{_e(count_label)}</span>\n'
        "      </div>\n"
        f"      {meta_html}\n"
        '      <div class="website-grid" id="website-grid">\n'
        f"        {cards_html}\n"
        "      </div>\n"
        f"      {pagination_html}\n"
        "    </section>"
    )


def load_assets() -> tuple[str, str, str]:
    loaded: dict[str, str] = {}
    for name in ASSET_FILES:
        path = ASSETS_DIR / name
        try:
            loaded[name] = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise UsageError(f"Missing skill asset {path}: {exc}") from exc
    return loaded["theme.css"], loaded["template.tpl"], loaded["app.js"]


def render_html(
    payload: dict[str, Any],
    theme_css: str,
    template: str,
    app_js: str,
    lang: str,
    sort: str,
    title_override: str | None = None,
) -> str:
    strings = STRINGS[lang]
    profile = payload["profile"]
    stats = payload["stats"]
    repos = payload["repositories"]
    websites = payload.get("websites") or []

    websites_section = _render_websites_section(websites, strings)
    nav_websites = (
        f'<a href="#websites">{_e(strings["nav_websites"])}</a>' if websites else ""
    )

    login = profile["login"]
    display_name = profile["name"]
    site_title = title_override.strip() if title_override and title_override.strip() else display_name
    page_title = f"{site_title} · {strings['eyebrow']}"
    bio_text = profile["bio"] or strings["default_bio"]
    meta_description = _truncate(bio_text, 160)
    profile_url = profile["html_url"]
    avatar_url = profile["avatar_url"]
    blog = profile["blog"]

    logo_letter = _logo_letter(login)
    brand_name = site_title

    if avatar_url:
        avatar = (
            f'<img class="hero-avatar" src="{_e(avatar_url)}" '
            f'alt="{_e(strings["avatar_alt"].format(name=display_name))}" '
            f'width="128" height="128" loading="eager" referrerpolicy="no-referrer">'
        )
        og_image = f'<meta property="og:image" content="{_e(avatar_url)}">'
    else:
        avatar = f'<div class="avatar-fallback" aria-hidden="true">{_e(logo_letter)}</div>'
        og_image = ""

    bio = f'<p class="hero-bio">{_e(bio_text)}</p>'

    chips: list[str] = []
    if profile["location"]:
        chips.append(
            f'<li class="chip">{_icon("pin")}<span>{_e(profile["location"])}</span></li>'
        )
    if profile["company"]:
        chips.append(
            f'<li class="chip">{_icon("building")}<span>{_e(profile["company"])}</span></li>'
        )
    if blog:
        domain = urllib.parse.urlparse(blog).netloc or blog
        chips.append(
            f'<li class="chip">{_icon("link")}'
            f'<a href="{_e(blog)}" target="_blank" rel="noopener noreferrer">{_e(domain)}</a></li>'
        )
    meta_chips = f'<ul class="meta-chips">{"".join(chips)}</ul>' if chips else ""

    if blog:
        website_button = (
            f'<a class="btn btn-secondary" href="{_e(blog)}" target="_blank" '
            f'rel="noopener noreferrer">{_e(strings["cta_website"])}</a>'
        )
        nav_website = (
            f'<a class="nav-website" href="{_e(blog)}" target="_blank" rel="noopener noreferrer">'
            f'{_e(strings["website_label"])}</a>'
        )
    else:
        website_button = ""
        nav_website = ""

    stat_items: list[str] = []
    if websites:
        stat_items.append(_render_stat(strings["stat_projects"], len(websites)))
    stat_items.extend(
        [
            _render_stat(strings["stat_repos"], stats["repositories"]),
            _render_stat(strings["stat_stars"], stats["stars"]),
            _render_stat(strings["stat_forks"], stats["forks"]),
            _render_stat(strings["stat_langs"], len(stats["languages"])),
        ]
    )
    stats_html = "".join(stat_items)

    language_options = "".join(
        f'<option value="{_e(name)}">{_e(name)} ({count})</option>'
        for name, count in stats["languages"].items()
    )

    sort_keys = ("stars", "updated", "name")
    sort_options = "".join(
        f'<option value="{key}"{" selected" if key == sort else ""}>'
        f"{_e(strings['sort_' + key])}</option>"
        for key in sort_keys
    )

    per_page_options = "".join(
        f'<option value="{choice}"{" selected" if choice == SITE_PER_PAGE_DEFAULT else ""}>'
        f'{choice} {_e(strings["per_page_suffix"])}</option>'
        for choice in SITE_PER_PAGE_CHOICES
    )
    if repos:
        first_page_end = min(SITE_PER_PAGE_DEFAULT, len(repos))
        initial_meta = strings["showing_range"].format(
            start=1, end=first_page_end, total=len(repos)
        )
    else:
        initial_meta = strings["showing_empty"]

    cards_html = "".join(_render_repo_card(repo, strings) for repo in repos)
    empty_hidden = " hidden" if repos else ""
    repo_count = (
        strings["repos_count_one"]
        if len(repos) == 1
        else strings["repos_count"].format(n=len(repos))
    )

    strings_json = json.dumps(strings, ensure_ascii=False).replace("<", "\\u003c")

    replacements = {
        "LANG": _e(lang),
        "THEME_CSS": theme_css,
        "TITLE": _e(page_title),
        "META_DESCRIPTION": _e(meta_description),
        "OG_IMAGE": og_image,
        "SKIP_LINK": _e(strings["skip_link"]),
        "LOGO_LETTER": _e(logo_letter),
        "FAVICON": _e(_favicon_data_uri(logo_letter)),
        "BRAND_NAME": _e(brand_name),
        "BRAND_LABEL": _e(strings["brand_label"]),
        "NAV_LABEL": _e(strings["nav_label"]),
        "NAV_WEBSITES": nav_websites,
        "NAV_REPOS": _e(strings["nav_repos"]),
        "NAV_GITHUB": _e(strings["nav_github"]),
        "NAV_WEBSITE": nav_website,
        "PROFILE_URL": _e(profile_url),
        "AVATAR": avatar,
        "EYEBROW": _e(strings["eyebrow"]),
        "DISPLAY_NAME": _e(display_name),
        "LOGIN": _e(login),
        "BIO": bio,
        "META_CHIPS": meta_chips,
        "CTA_GITHUB": _e(strings["cta_github"]),
        "WEBSITE_BUTTON": website_button,
        "STATS_LABEL": _e(strings["stats_label"]),
        "STATS": stats_html,
        "WEBSITES_SECTION": websites_section,
        "REPOS_TITLE": _e(strings["repos_title"]),
        "REPOS_SUBTITLE": _e(strings["repos_subtitle"]),
        "REPO_COUNT": _e(repo_count),
        "SEARCH_LABEL": _e(strings["search_label"]),
        "SEARCH_PLACEHOLDER": _e(strings["search_placeholder"]),
        "LANGUAGE_LABEL": _e(strings["language_label"]),
        "ALL_LANGUAGES": _e(strings["all_languages"]),
        "SORT_LABEL": _e(strings["sort_label"]),
        "DEFAULT_SORT": _e(sort),
        "SORT_OPTIONS": sort_options,
        "PER_PAGE_LABEL": _e(strings["per_page_label"]),
        "PER_PAGE_OPTIONS": per_page_options,
        "DEFAULT_PER_PAGE": str(SITE_PER_PAGE_DEFAULT),
        "LANGUAGE_OPTIONS": language_options,
        "RESULTS_META": _e(initial_meta),
        "PAGINATION_LABEL": _e(strings["pagination_label"]),
        "PREV_LABEL": _e(strings["prev_label"]),
        "NEXT_LABEL": _e(strings["next_label"]),
        "REPO_CARDS": cards_html,
        "EMPTY_HIDDEN": empty_hidden,
        "EMPTY_ICON": _icon("search"),
        "EMPTY_TITLE": _e(strings["empty_title"]),
        "EMPTY_TEXT": _e(strings["empty_text"]),
        "RESET_FILTERS": _e(strings["reset"]),
        "STRINGS_JSON": strings_json,
        "APP_JS": app_js,
    }

    output = template
    for key, value in replacements.items():
        output = output.replace("{{" + key + "}}", value)

    leftovers = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", output)))
    if leftovers:
        raise RuntimeError(f"Unresolved template placeholders: {', '.join(leftovers)}")
    return output


# --------------------------------------------------------------------------- #
# Orchestration and CLI
# --------------------------------------------------------------------------- #

def generate_site(
    target: str,
    out_dir: str | Path,
    sort: str = "stars",
    lang: str = "en",
    exclude_archived: bool = False,
    title: str | None = None,
    token: str | None = None,
    projects_path: str | None = None,
) -> dict[str, Any]:
    username = parse_target(target)
    websites = load_websites(projects_path) if projects_path else []
    raw_profile = fetch_profile(username, token)
    raw_repos = fetch_repositories(username, token)

    selected, forks_excluded, archived_excluded = select_repositories(
        raw_repos, exclude_archived=exclude_archived
    )
    repos = sort_repositories(
        [normalize_repo(repo) for repo in selected], sort
    )
    profile = normalize_profile(raw_profile, username)
    payload = build_payload(
        profile, repos, forks_excluded, archived_excluded, username, websites
    )

    theme_css, template, app_js = load_assets()
    page = render_html(payload, theme_css, template, app_js, lang, sort, title)

    output_directory = Path(out_dir).expanduser()
    output_directory.mkdir(parents=True, exist_ok=True)
    html_path = output_directory / "index.html"
    data_path = output_directory / "repos.json"
    html_path.write_text(page, encoding="utf-8")
    data_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    return {
        "site": str(html_path.resolve()),
        "data": str(data_path.resolve()),
        "username": profile["login"],
        "websites": len(websites),
        "repositories": len(repos),
        "stars": payload["stats"]["stars"],
        "forks_excluded": forks_excluded,
        "archived_excluded": archived_excluded,
        "languages": payload["stats"]["languages"],
        "generated_at": payload["generated_at"],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="generate_site.py",
        description=(
            "Build a dark-mode developer portfolio site from a GitHub account's "
            "public, non-fork repositories (self-contained index.html + repos.json)."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            '  python scripts/generate_site.py "https://github.com/scharss?tab=repositories" --out ./site\n'
            "  python scripts/generate_site.py scharss --out ./site --sort updated --lang es\n"
            "  python scripts/generate_site.py scharss --out ./site --exclude-archived --title \"Scharss\"\n"
            "  python scripts/generate_site.py scharss --out ./site --projects web-projects.json\n"
            "\n"
            "Environment:\n"
            "  GITHUB_TOKEN or GH_TOKEN  Optional token for higher GitHub API rate limits.\n"
            "\n"
            "Exit codes:\n"
            "  0  success\n"
            "  2  invalid arguments or target\n"
            "  3  GitHub API or network failure\n"
        ),
    )
    parser.add_argument(
        "target",
        help="GitHub username or profile/repositories URL (https://github.com/<user>?tab=repositories).",
    )
    parser.add_argument(
        "--out-dir",
        "--out",
        dest="out_dir",
        metavar="DIR",
        default="site",
        help="Output directory for index.html and repos.json (default: ./site).",
    )
    parser.add_argument(
        "--sort",
        choices=("stars", "updated", "name"),
        default="stars",
        help="Initial order of repositories (default: stars).",
    )
    parser.add_argument(
        "--lang",
        choices=("en", "es"),
        default="en",
        help="Language of the generated site labels (default: en).",
    )
    parser.add_argument(
        "--exclude-archived",
        action="store_true",
        help="Leave archived repositories out of the site.",
    )
    parser.add_argument(
        "--title",
        metavar="TEXT",
        default=None,
        help="Override the site title / brand name (default: GitHub display name).",
    )
    parser.add_argument(
        "--projects",
        metavar="FILE",
        default=None,
        help=(
            "Local JSON file with independent website projects (a 'websites' array or a "
            "JSON array). They are shown first, above the GitHub repositories."
        ),
    )
    return parser


def _force_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip() or None

    summary = generate_site(
        target=args.target,
        out_dir=args.out_dir,
        sort=args.sort,
        lang=args.lang,
        exclude_archived=args.exclude_archived,
        title=args.title,
        token=token,
        projects_path=args.projects,
    )

    if summary["repositories"] == 0:
        suffix = (
            " generated an empty portfolio." if summary.get("websites", 0) == 0 else ""
        )
        print(
            f"warning: no public non-fork repositories found.{suffix}",
            file=sys.stderr,
        )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return EXIT_OK


def cli(argv: list[str] | None = None) -> int:
    _force_utf8_stdio()
    try:
        return run(argv)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except ApiError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_API
    except KeyboardInterrupt:
        print("error: interrupted", file=sys.stderr)
        return 130
    except SystemExit:
        raise
    except Exception as exc:  # pragma: no cover - defensive fallback
        print(f"error: unexpected failure: {exc}", file=sys.stderr)
        return EXIT_UNEXPECTED


if __name__ == "__main__":
    sys.exit(cli())
