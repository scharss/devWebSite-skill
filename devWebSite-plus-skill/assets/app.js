(function () {
  "use strict";

  var strings = window.__DWS__ || {};

  function format(template, values) {
    var output = template || "";
    Object.keys(values).forEach(function (key) {
      output = output.replace("{" + key + "}", String(values[key]));
    });
    return output;
  }

  function prefersReducedMotion() {
    return Boolean(
      window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches
    );
  }

  function getPageItems(current, total) {
    var items = [];
    var i;
    if (total <= 7) {
      for (i = 1; i <= total; i += 1) {
        items.push(i);
      }
      return items;
    }

    var left = Math.max(2, current - 1);
    var right = Math.min(total - 1, current + 1);
    if (current <= 3) {
      right = 5;
    }
    if (current >= total - 2) {
      left = total - 4;
    }

    items.push(1);
    if (left > 2) {
      items.push("ellipsis");
    }
    for (i = left; i <= right; i += 1) {
      items.push(i);
    }
    if (right < total - 1) {
      items.push("ellipsis");
    }
    items.push(total);
    return items;
  }

  function renderPageNumberButtons(container, currentPage, totalPages) {
    if (!container) {
      return;
    }
    container.innerHTML = "";
    getPageItems(currentPage, totalPages).forEach(function (item) {
      if (item === "ellipsis") {
        var ellipsis = document.createElement("span");
        ellipsis.className = "page-ellipsis";
        ellipsis.setAttribute("aria-hidden", "true");
        ellipsis.textContent = "…";
        container.appendChild(ellipsis);
        return;
      }
      var button = document.createElement("button");
      button.type = "button";
      button.className = "page-num";
      button.dataset.page = String(item);
      button.textContent = String(item);
      if (item === currentPage) {
        button.setAttribute("aria-current", "page");
      } else {
        button.setAttribute("aria-label", format(strings.go_to_page, { page: item }));
      }
      container.appendChild(button);
    });
  }

  function attachPageClick(container, goToPage) {
    if (!container) {
      return;
    }
    container.addEventListener("click", function (event) {
      var target = event.target;
      var button = target && target.closest ? target.closest("button[data-page]") : null;
      if (!button || !container.contains(button)) {
        return;
      }
      goToPage(Number(button.dataset.page) || 1);
    });
  }

  function initRepositories() {
    var grid = document.getElementById("repo-grid");
    var cards = Array.prototype.slice.call(document.querySelectorAll(".repo-card"));
    var search = document.getElementById("repo-search");
    var language = document.getElementById("repo-language");
    var sort = document.getElementById("repo-sort");
    var perPage = document.getElementById("repo-per-page");
    var meta = document.getElementById("results-meta");
    var empty = document.getElementById("empty-state");
    var reset = document.getElementById("reset-filters");
    var pagination = document.getElementById("pagination");
    var pageNumbers = document.getElementById("page-numbers");
    var prevButton = document.getElementById("page-prev");
    var nextButton = document.getElementById("page-next");
    var section = document.getElementById("repositories");

    if (!grid || !search || !language || !sort || !perPage || !cards.length) {
      return;
    }

    var defaultPerPage = Number(perPage.dataset.default) || 12;
    var state = { page: 1, pageSize: defaultPerPage, filtered: cards.slice() };

    function goToPage(page) {
      state.page = page;
      renderPage();
      if (section) {
        section.scrollIntoView({
          behavior: prefersReducedMotion() ? "auto" : "smooth",
          block: "start"
        });
      }
    }

    function renderPagination(totalPages, totalResults) {
      if (!pagination || !pageNumbers || !prevButton || !nextButton) {
        return;
      }
      if (totalResults === 0 || totalPages <= 1) {
        pagination.hidden = true;
        pageNumbers.innerHTML = "";
        return;
      }

      pagination.hidden = false;
      renderPageNumberButtons(pageNumbers, state.page, totalPages);
      prevButton.disabled = state.page <= 1;
      nextButton.disabled = state.page >= totalPages;
    }

    function renderPage() {
      var total = state.filtered.length;
      var totalPages = Math.max(1, Math.ceil(total / state.pageSize));
      if (state.page > totalPages) {
        state.page = totalPages;
      }
      if (state.page < 1) {
        state.page = 1;
      }

      var startIndex = (state.page - 1) * state.pageSize;
      var endIndex = Math.min(startIndex + state.pageSize, total);
      var visible = state.filtered.slice(startIndex, endIndex);

      cards.forEach(function (card) {
        card.hidden = visible.indexOf(card) === -1;
      });

      grid.hidden = total === 0;
      if (empty) {
        empty.hidden = total !== 0;
      }
      if (meta) {
        meta.textContent =
          total === 0
            ? strings.showing_empty || ""
            : format(strings.showing_range, {
                start: startIndex + 1,
                end: endIndex,
                total: total
              });
      }
      renderPagination(totalPages, total);
    }

    function applyFilters(resetPage) {
      var query = search.value.trim().toLowerCase();
      var wantedLanguage = language.value;
      state.filtered = cards.filter(function (card) {
        var haystack = (card.dataset.search || "").toLowerCase();
        var matchesQuery = !query || haystack.indexOf(query) !== -1;
        var matchesLanguage = !wantedLanguage || card.dataset.language === wantedLanguage;
        return matchesQuery && matchesLanguage;
      });
      if (resetPage) {
        state.page = 1;
      }
      renderPage();
    }

    function applySort() {
      var mode = sort.value;
      cards = cards.slice().sort(function (a, b) {
        if (mode === "name") {
          return (a.dataset.name || "").localeCompare(b.dataset.name || "");
        }
        if (mode === "updated") {
          return Number(b.dataset.pushed || 0) - Number(a.dataset.pushed || 0);
        }
        var starDiff = Number(b.dataset.stars || 0) - Number(a.dataset.stars || 0);
        if (starDiff !== 0) {
          return starDiff;
        }
        return Number(b.dataset.pushed || 0) - Number(a.dataset.pushed || 0);
      });
      cards.forEach(function (card) {
        grid.appendChild(card);
      });
    }

    function resetFilters() {
      search.value = "";
      language.value = "";
      sort.value = sort.dataset.default || "stars";
      perPage.value = String(defaultPerPage);
      state.pageSize = defaultPerPage;
      state.page = 1;
      applySort();
      applyFilters(false);
      search.focus();
    }

    search.addEventListener("input", function () {
      applyFilters(true);
    });
    language.addEventListener("change", function () {
      applyFilters(true);
    });
    sort.addEventListener("change", function () {
      state.page = 1;
      applySort();
      applyFilters(false);
    });
    perPage.addEventListener("change", function () {
      state.pageSize = Number(perPage.value) || defaultPerPage;
      state.page = 1;
      renderPage();
    });

    if (reset) {
      reset.addEventListener("click", resetFilters);
    }
    attachPageClick(pageNumbers, goToPage);
    if (prevButton) {
      prevButton.addEventListener("click", function () {
        if (state.page > 1) {
          goToPage(state.page - 1);
        }
      });
    }
    if (nextButton) {
      nextButton.addEventListener("click", function () {
        goToPage(state.page + 1);
      });
    }

    state.pageSize = Number(perPage.value) || defaultPerPage;
    applyFilters(false);
  }

  function initWebsites() {
    var cards = Array.prototype.slice.call(document.querySelectorAll(".website-card"));
    var meta = document.getElementById("websites-meta");
    var pagination = document.getElementById("websites-pagination");
    var pageNumbers = document.getElementById("websites-page-numbers");
    var prevButton = document.getElementById("websites-page-prev");
    var nextButton = document.getElementById("websites-page-next");
    var section = document.getElementById("websites");
    var pageSize = 12;

    if (!cards.length || cards.length <= pageSize) {
      return;
    }

    var currentPage = 1;
    var totalPages = Math.max(1, Math.ceil(cards.length / pageSize));

    function renderWebsites() {
      if (currentPage > totalPages) {
        currentPage = totalPages;
      }
      if (currentPage < 1) {
        currentPage = 1;
      }
      var startIndex = (currentPage - 1) * pageSize;
      var endIndex = Math.min(startIndex + pageSize, cards.length);
      var visible = cards.slice(startIndex, endIndex);

      cards.forEach(function (card) {
        card.hidden = visible.indexOf(card) === -1;
      });

      if (meta) {
        meta.textContent = format(strings.websites_range, {
          start: startIndex + 1,
          end: endIndex,
          total: cards.length
        });
      }
      if (pagination) {
        pagination.hidden = false;
      }
      renderPageNumberButtons(pageNumbers, currentPage, totalPages);
      if (prevButton) {
        prevButton.disabled = currentPage <= 1;
      }
      if (nextButton) {
        nextButton.disabled = currentPage >= totalPages;
      }
    }

    function goToWebsitePage(page) {
      currentPage = page;
      renderWebsites();
      if (section) {
        section.scrollIntoView({
          behavior: prefersReducedMotion() ? "auto" : "smooth",
          block: "start"
        });
      }
    }

    attachPageClick(pageNumbers, goToWebsitePage);
    if (prevButton) {
      prevButton.addEventListener("click", function () {
        if (currentPage > 1) {
          goToWebsitePage(currentPage - 1);
        }
      });
    }
    if (nextButton) {
      nextButton.addEventListener("click", function () {
        if (currentPage < totalPages) {
          goToWebsitePage(currentPage + 1);
        }
      });
    }

    renderWebsites();
  }

  initRepositories();
  initWebsites();
})();
