/* ==========================================================================
   THE ARCHIVES OF FIRE, BLOOD & GRACE — Cross-Universe Router & Omni-Search
   ========================================================================== */
(function () {
  "use strict";

  const DATA = window.PORTAL_DATA || { totals: {}, codices: {}, records: [] };
  const RECORDS = DATA.records || [];

  const UNIVERSE_META = {
    darksouls: {
      badge: "First Flame · DS",
      githubBase: "https://conniecombs.github.io/FIRSTFLAME/",
      localBase: "../DarkSouls/index.html",
    },
    bloodborne: {
      badge: "Paleblood · BB",
      githubBase: "https://conniecombs.github.io/bloodborne-codex/",
      localBase: "../Bloodborne/index.html",
    },
    eldenring: {
      badge: "Erdtree · ER",
      githubBase: "https://conniecombs.github.io/ERDTREE-SHADOW/",
      localBase: "../EldenRing/index.html",
    },
  };

  // Default to Live GitHub.io URLs everywhere on http/https (and by default),
  // while supporting 1-click switch to Local Disk sibling folders when browsing offline.
  const state = {
    targetMode: "github",
    universe: "all",
    type: "all",
    query: "",
  };

  function fold(str) {
    return String(str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  }

  function escHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // Pre-fold all 3,428 cross-universe records once on load (<8 ms)
  const INDEXED = RECORDS.map((r, idx) => {
    const titleFold = fold(r.title);
    const aliasFold = fold((r.aliases || []).join(" "));
    const subFold = fold(`${r.g || ""} ${r.sub || ""}`);
    const bodyFold = fold(r.snip || "");
    return {
      idx,
      raw: r,
      titleFold,
      titleWords: titleFold.split(/[^a-z0-9]+/).filter(Boolean),
      aliasFold,
      subFold,
      bodyFold,
    };
  });

  function buildTargetUrl(universe, hash) {
    const meta = UNIVERSE_META[universe];
    if (!meta) return "#";
    const base = state.targetMode === "local" ? meta.localBase : meta.githubBase;
    const cleanHash = hash && hash.startsWith("#") ? hash : hash ? `#${hash}` : "";
    return `${base}${cleanHash}`;
  }

  function syncStaticLinks() {
    document.querySelectorAll("a[data-universe]").forEach((a) => {
      const u = a.getAttribute("data-universe");
      const h = a.getAttribute("data-hash") || "";
      a.setAttribute("href", buildTargetUrl(u, h));
    });

    document.querySelectorAll(".mode-btn[data-mode]").forEach((btn) => {
      const active = btn.getAttribute("data-mode") === state.targetMode;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }

  function scoreDoc(doc, qFold, tokens) {
    let score = 0;
    if (doc.titleFold === qFold) {
      score += 2600;
    } else if (doc.titleFold.startsWith(qFold)) {
      score += 1950;
    } else if (doc.titleWords.includes(qFold)) {
      score += 1600;
    } else if (doc.titleFold.includes(qFold)) {
      score += 1320;
    }

    if (doc.aliasFold) {
      if (doc.aliasFold === qFold) score += 780;
      else if (doc.aliasFold.includes(qFold)) score += 420;
    }

    for (let i = 0; i < tokens.length; i++) {
      const tok = tokens[i];
      let matched = false;
      if (doc.titleWords.includes(tok)) {
        score += 320;
        matched = true;
      } else if (doc.titleFold.includes(tok)) {
        score += 220;
        matched = true;
      }
      if (doc.aliasFold.includes(tok)) {
        score += 110;
        matched = true;
      }
      if (doc.subFold.includes(tok)) {
        score += 65;
        matched = true;
      }
      if (doc.bodyFold.includes(tok)) {
        score += 45;
        matched = true;
      }
      if (!matched) return 0;
    }

    // Slight canonical boost for primary Character, Mystery & Ending entries on ties
    if (doc.raw.t === "Character") score += 28;
    else if (doc.raw.t === "Mystery" || doc.raw.t === "Ending") score += 20;
    else if (doc.raw.t === "Relic") score += 14;

    return score;
  }

  const FEATURED_DEFAULT = [
    ["darksouls", "Gwyn, Lord of Cinder"],
    ["bloodborne", "Lady Maria of the Astral Clocktower"],
    ["eldenring", "Miquella the Kind"],
    ["darksouls", "Slave Knight Gael"],
    ["bloodborne", "Moon Presence"],
    ["eldenring", "Queen Marika the Eternal"],
    ["darksouls", "Aldia, Scholar of the First Sin"],
    ["bloodborne", "Laurence, the First Vicar"],
    ["eldenring", "Lunar Princess Ranni"],
    ["darksouls", "Moonlight Greatsword"],
    ["bloodborne", "Holy Moonlight Sword"],
    ["eldenring", "Dark Moon Greatsword"],
  ];

  function getFeaturedDocs() {
    const picked = [];
    const used = new Set();
    for (const [u, title] of FEATURED_DEFAULT) {
      const hit = INDEXED.find(
        (d) =>
          d.raw.u === u &&
          d.raw.title === title &&
          (state.universe === "all" || d.raw.u === state.universe) &&
          (state.type === "all" || d.raw.t === state.type)
      );
      if (hit && !used.has(hit.idx)) {
        picked.push(hit.raw);
        used.add(hit.idx);
      }
    }
    if (picked.length < 12) {
      for (let i = 0; i < INDEXED.length && picked.length < 12; i++) {
        const d = INDEXED[i];
        if (used.has(d.idx)) continue;
        if (state.universe !== "all" && d.raw.u !== state.universe) continue;
        if (state.type !== "all" && d.raw.t !== state.type) continue;
        picked.push(d.raw);
        used.add(d.idx);
      }
    }
    return picked;
  }

  function renderSearch() {
    const grid = document.getElementById("omni-results-grid");
    const metaEl = document.getElementById("omni-results-meta");
    const clearBtn = document.getElementById("omni-clear-btn");
    if (!grid || !metaEl) return;

    const qRaw = state.query.trim();
    if (clearBtn) clearBtn.hidden = !qRaw;

    if (!qRaw) {
      const featured = getFeaturedDocs();
      metaEl.textContent = `Showing ${featured.length} featured entries across ${INDEXED.length.toLocaleString()} indexed cross-universe records — type above to search all three codices at once.`;
      grid.innerHTML = featured.map(renderResultCard).join("");
      return;
    }

    const t0 = performance.now();
    const qFold = fold(qRaw);
    const tokens = qFold.split(/\s+/).filter(Boolean);
    const scored = [];

    for (let i = 0; i < INDEXED.length; i++) {
      const doc = INDEXED[i];
      if (state.universe !== "all" && doc.raw.u !== state.universe) continue;
      if (state.type !== "all" && doc.raw.t !== state.type) continue;
      const s = scoreDoc(doc, qFold, tokens);
      if (s > 0) scored.push({ s, r: doc.raw });
    }

    scored.sort((a, b) => b.s - a.s || a.r.title.localeCompare(b.r.title));
    const elapsed = (performance.now() - t0).toFixed(1);
    const top = scored.slice(0, 24);

    if (!top.length) {
      metaEl.textContent = `0 matches for "${qRaw}" (${elapsed} ms) — try clearing a realm or category filter, or launch full verbatim dialogue search inside a codex.`;
      grid.innerHTML = `
        <a class="result-card u-darksouls" href="${escHtml(buildTargetUrl("darksouls", "#search?q=" + encodeURIComponent(qRaw)))}">
          <div class="result-badges"><span class="u-badge u-darksouls">First Flame · DS</span></div>
          <div class="result-title">Search "${escHtml(qRaw)}" in full 8,982-line Dark Souls Trilogy corpus →</div>
        </a>
        <a class="result-card u-bloodborne" href="${escHtml(buildTargetUrl("bloodborne", "#search?q=" + encodeURIComponent(qRaw)))}">
          <div class="result-badges"><span class="u-badge u-bloodborne">Paleblood · BB</span></div>
          <div class="result-title">Search "${escHtml(qRaw)}" in full 3,099-line Bloodborne corpus →</div>
        </a>
        <a class="result-card u-eldenring" href="${escHtml(buildTargetUrl("eldenring", "#search?q=" + encodeURIComponent(qRaw)))}">
          <div class="result-badges"><span class="u-badge u-eldenring">Erdtree · ER</span></div>
          <div class="result-title">Search "${escHtml(qRaw)}" in full 10,874-line Elden Ring corpus →</div>
        </a>
      `;
      return;
    }

    metaEl.textContent = `${scored.length.toLocaleString()} cross-universe matches for "${qRaw}" (${elapsed} ms)${scored.length > 24 ? " · showing top 24" : ""}`;
    grid.innerHTML = top.map((x) => renderResultCard(x.r)).join("");
  }

  function renderResultCard(r) {
    const uMeta = UNIVERSE_META[r.u] || UNIVERSE_META.darksouls;
    const href = buildTargetUrl(r.u, r.h);
    return `
      <a class="result-card u-${escHtml(r.u)}" href="${escHtml(href)}">
        <div class="result-badges">
          <span class="u-badge u-${escHtml(r.u)}">${escHtml(uMeta.badge)}</span>
          <span class="type-badge">${escHtml(r.t)}</span>
          ${r.g ? `<span class="type-badge">${escHtml(r.g)}</span>` : ""}
        </div>
        <div class="result-title">${escHtml(r.title)}</div>
        <div class="result-sub">${escHtml(r.sub)}</div>
        <div class="result-snip">${escHtml(r.snip)}</div>
      </a>
    `;
  }

  function init() {
    syncStaticLinks();
    renderSearch();

    const input = document.getElementById("omni-search-input");
    const clearBtn = document.getElementById("omni-clear-btn");

    if (input) {
      input.addEventListener("input", () => {
        state.query = input.value;
        renderSearch();
      });
    }

    if (clearBtn && input) {
      clearBtn.addEventListener("click", () => {
        state.query = "";
        input.value = "";
        renderSearch();
        input.focus();
      });
    }

    document.addEventListener("click", (e) => {
      const modeBtn = e.target.closest(".mode-btn[data-mode]");
      if (modeBtn) {
        state.targetMode = modeBtn.getAttribute("data-mode");
        syncStaticLinks();
        renderSearch();
        return;
      }

      const uPill = e.target.closest(".filter-pill[data-u]");
      if (uPill) {
        state.universe = uPill.getAttribute("data-u");
        document.querySelectorAll(".filter-pill[data-u]").forEach((b) =>
          b.classList.toggle("is-active", b === uPill)
        );
        renderSearch();
        return;
      }

      const tPill = e.target.closest(".filter-pill[data-t]");
      if (tPill) {
        state.type = tPill.getAttribute("data-t");
        document.querySelectorAll(".filter-pill[data-t]").forEach((b) =>
          b.classList.toggle("is-active", b === tPill)
        );
        renderSearch();
        return;
      }

      const tryChip = e.target.closest(".try-chip[data-q]");
      if (tryChip && input) {
        state.query = tryChip.getAttribute("data-q") || "";
        input.value = state.query;
        renderSearch();
      }
    });

    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (input) {
          input.focus();
          input.select();
        }
      } else if (
        e.key === "/" &&
        document.activeElement !== input &&
        !["INPUT", "TEXTAREA"].includes((document.activeElement || {}).tagName)
      ) {
        e.preventDefault();
        if (input) input.focus();
      } else if (e.key === "Escape" && document.activeElement === input && state.query) {
        state.query = "";
        input.value = "";
        renderSearch();
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
