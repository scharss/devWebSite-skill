<!-- DevWebSite-skill internal template (NOT a web page).
     The generator replaces the double-brace placeholder tokens and embeds
     theme.css + app.js; open the generated index.html instead
     (see scripts/generate_site.py). -->
<!DOCTYPE html>
<html lang="{{LANG}}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="color-scheme" content="dark">
  <meta name="theme-color" content="#121212">
  <link rel="icon" type="image/svg+xml" href="{{FAVICON}}">
  <title>{{TITLE}}</title>
  <meta name="description" content="{{META_DESCRIPTION}}">
  <meta property="og:type" content="profile">
  <meta property="og:title" content="{{TITLE}}">
  <meta property="og:description" content="{{META_DESCRIPTION}}">
  {{OG_IMAGE}}
  <style>
{{THEME_CSS}}
  </style>
</head>
<body>
  <a class="skip-link" href="#repositories">{{SKIP_LINK}}</a>
  <div class="bg-decor" aria-hidden="true"></div>

  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="#top" aria-label="{{BRAND_LABEL}}">
        <span class="brand-mark" aria-hidden="true">{{LOGO_LETTER}}</span>
        <span class="brand-text">{{BRAND_NAME}}</span>
      </a>
      <nav class="site-nav" aria-label="{{NAV_LABEL}}">
        <a href="#repositories">{{NAV_REPOS}}</a>
        <a href="{{PROFILE_URL}}" target="_blank" rel="noopener noreferrer">{{NAV_GITHUB}}</a>
        {{NAV_WEBSITE}}
      </nav>
    </div>
  </header>

  <main id="top">
    <section class="hero container" aria-labelledby="hero-title">
      <div class="hero-avatar-wrap">
        {{AVATAR}}
      </div>
      <p class="eyebrow">{{EYEBROW}}</p>
      <h1 id="hero-title" class="hero-title">{{DISPLAY_NAME}}</h1>
      <p class="hero-handle"><a href="{{PROFILE_URL}}" target="_blank" rel="noopener noreferrer">@{{LOGIN}}</a></p>
      {{BIO}}
      {{META_CHIPS}}
      <div class="hero-actions">
        <a class="btn btn-primary" href="{{PROFILE_URL}}" target="_blank" rel="noopener noreferrer">{{CTA_GITHUB}}</a>
        {{WEBSITE_BUTTON}}
      </div>
      <dl class="stats" aria-label="{{STATS_LABEL}}">
        {{STATS}}
      </dl>
    </section>

    <section id="repositories" class="repositories container" aria-labelledby="repos-title">
      <div class="section-head">
        <div>
          <h2 id="repos-title">{{REPOS_TITLE}}</h2>
          <p class="section-sub">{{REPOS_SUBTITLE}}</p>
        </div>
        <span class="count-badge">{{REPO_COUNT}}</span>
      </div>

      <div class="toolbar" role="search">
        <label class="field field-search">
          <span class="sr-only">{{SEARCH_LABEL}}</span>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
          <input id="repo-search" type="search" placeholder="{{SEARCH_PLACEHOLDER}}" autocomplete="off" spellcheck="false">
        </label>
        <label class="field">
          <span class="sr-only">{{LANGUAGE_LABEL}}</span>
          <select id="repo-language" aria-label="{{LANGUAGE_LABEL}}">
            <option value="">{{ALL_LANGUAGES}}</option>
            {{LANGUAGE_OPTIONS}}
          </select>
        </label>
        <label class="field">
          <span class="sr-only">{{SORT_LABEL}}</span>
          <select id="repo-sort" aria-label="{{SORT_LABEL}}" data-default="{{DEFAULT_SORT}}">
            {{SORT_OPTIONS}}
          </select>
        </label>
        <label class="field field-perpage">
          <span class="sr-only">{{PER_PAGE_LABEL}}</span>
          <select id="repo-per-page" aria-label="{{PER_PAGE_LABEL}}" data-default="{{DEFAULT_PER_PAGE}}">
            {{PER_PAGE_OPTIONS}}
          </select>
        </label>
      </div>

      <p class="results-meta" id="results-meta" aria-live="polite">{{RESULTS_META}}</p>

      <div class="repo-grid" id="repo-grid">
        {{REPO_CARDS}}
      </div>

      <div class="empty-state" id="empty-state"{{EMPTY_HIDDEN}}>
        <div class="empty-icon" aria-hidden="true">{{EMPTY_ICON}}</div>
        <h3 id="empty-title">{{EMPTY_TITLE}}</h3>
        <p id="empty-text">{{EMPTY_TEXT}}</p>
        <button type="button" class="btn btn-ghost" id="reset-filters">{{RESET_FILTERS}}</button>
      </div>

      <nav class="pagination" id="pagination" aria-label="{{PAGINATION_LABEL}}" hidden>
        <button type="button" class="page-btn" id="page-prev" aria-label="{{PREV_LABEL}}">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 18-6-6 6-6"/></svg>
        </button>
        <div class="page-numbers" id="page-numbers"></div>
        <button type="button" class="page-btn" id="page-next" aria-label="{{NEXT_LABEL}}">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>
        </button>
      </nav>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <p>{{FOOTER_TEXT}}</p>
      <p class="footer-meta">{{FOOTER_META}}</p>
    </div>
  </footer>

  <script>
    window.__DWS__ = {{STRINGS_JSON}};
  </script>
  <script>
{{APP_JS}}
  </script>
</body>
</html>
