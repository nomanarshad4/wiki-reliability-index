/* ==========================================================================
   WikiGuard — Options-First Discovery + Live Pop-Up Scanner + MA301 Engine
   ========================================================================== */

const WIKI_API = "https://en.wikipedia.org/w/api.php";
const REVERT_TAGS = new Set(["mw-undo", "mw-rollback", "mw-manual-revert", "mw-reverted"]);
const OLS_A = 1.6367;
const OLS_B = 0.0495;
const RECENT_STORAGE_KEY = "wikiguard_recent_searches_v1";

// --------------------------------------------------------------------------
// Live Dynamic Wikipedia Feed Cache (ZERO hardcoded built-in articles!)
// Pulls directly from Wikipedia's official Homepage REST Feed + Recent Changes
// --------------------------------------------------------------------------
const WIKI_REST_FEED = "https://en.wikipedia.org/api/rest_v1/feed/featured";
let LIVE_FEEDS = {
  trending: [],
  featured: [],
  news: [],
  live_edits: [],
  dateLabel: "",
  loaded: false,
};
let CURRENT_FEED_TAB = "trending";

const FALLBACK_CARD_ICON = `<div class="art-circle"><svg viewBox="0 0 80 80" width="48" height="48"><circle cx="40" cy="40" r="20" fill="none" stroke="#F4ECE2" stroke-width="2.4"/><path d="M22 40 H58 M40 20 V60" stroke="#F4ECE2" stroke-width="1.8"/><circle cx="40" cy="40" r="5" fill="#FF7854"/></svg></div>`;

function formatViews(n) {
  if (!n || isNaN(n)) return "Live";
  if (n >= 1000000) return `${(n / 1000000).toFixed(1)}M views`;
  if (n >= 1000) return `${Math.round(n / 1000)}K views`;
  return `${n} views`;
}

async function fetchBatchProtectionAndSize(titles) {
  const unique = [...new Set(titles)].filter(Boolean);
  const infoMap = {};
  if (!unique.length) return infoMap;

  const chunks = [];
  for (let i = 0; i < unique.length; i += 45) {
    chunks.push(unique.slice(i, i + 45));
  }

  for (const chunk of chunks) {
    try {
      const data = await wikiFetch({
        action: "query",
        titles: chunk.join("|"),
        redirects: "1",
        prop: "info|pageimages",
        inprop: "protection",
        pithumbsize: "400",
      });
      const pages = data?.query?.pages || [];
      for (const p of pages) {
        if (p.missing) continue;
        const editProt = (p.protection || []).filter((x) => x.type === "edit");
        infoMap[p.title] = {
          size_kb: (p.length || 0) / 1024.0,
          is_protected: editProt.length > 0,
          protection_level: editProt.length > 0 ? editProt[0].level : "unprotected",
          thumb: p.thumbnail?.source || null,
        };
      }
    } catch {
      // Graceful fallback if batch lookup fails
    }
  }
  return infoMap;
}

async function fetchLiveWikipediaFeeds(forceRefresh = false) {
  const grid = document.getElementById("optionsGrid");
  const label = document.getElementById("optionsCountLabel");
  const dateBadge = document.getElementById("feedDateBadge");

  if (!LIVE_FEEDS.loaded || forceRefresh) {
    label.textContent = "FETCHING LIVE WIKIPEDIA HOMEPAGE, TRENDING & RECENT EDITS...";
    grid.innerHTML = Array.from({ length: 8 })
      .map(() => `<div class="skeleton-card"></div>`)
      .join("");
  }

  try {
    // 1) Official Wikipedia Homepage REST Feed (tries today UTC, falls back to yesterday UTC if early in day)
    let feedJson = null;
    let feedDateStr = "";
    for (const deltaDays of [0, 1]) {
      const dt = new Date(Date.now() - deltaDays * 24 * 60 * 60 * 1000);
      const y = dt.getUTCFullYear();
      const m = String(dt.getUTCMonth() + 1).padStart(2, "0");
      const d = String(dt.getUTCDate()).padStart(2, "0");
      const resp = await fetch(`${WIKI_REST_FEED}/${y}/${m}/${d}`);
      if (resp.ok) {
        const j = await resp.json();
        if (j?.mostread?.articles?.length || j?.tfa) {
          feedJson = j;
          feedDateStr = `${y}-${m}-${d} UTC`;
          break;
        }
      }
    }

    // 2) Live "Edited Right Now" feed via MediaWiki RecentChanges API
    const rcData = await wikiFetch({
      action: "query",
      list: "recentchanges",
      rcnamespace: "0",
      rctype: "edit",
      rcshow: "!bot",
      rcprop: "title|timestamp|user|comment|sizes",
      rclimit: "80",
    });

    const trendingRaw = [];
    const featuredRaw = [];
    const newsRaw = [];
    const liveEditsRaw = [];

    const isGoodTitle = (t) =>
      t &&
      t !== "Main Page" &&
      !t.startsWith("Special:") &&
      !t.startsWith("Wikipedia:") &&
      !t.startsWith("Portal:") &&
      !t.startsWith("File:") &&
      !t.includes("XXX");

    if (feedJson) {
      // Trending (mostread)
      const mr = feedJson.mostread?.articles || [];
      for (const a of mr) {
        const title = a.titles?.normalized || a.normalizedtitle || a.title?.replace(/_/g, " ");
        if (!isGoodTitle(title)) continue;
        trendingRaw.push({
          title,
          tag: `#${trendingRaw.length + 1} Trending`,
          code: "TREND",
          desc: a.extract || a.description || "Currently one of the most-read articles on English Wikipedia.",
          metricLbl: "Daily Traffic",
          metricVal: formatViews(a.views),
          thumb: a.thumbnail?.source || null,
        });
        if (trendingRaw.length >= 32) break;
      }

      // Homepage Featured (TFA + On This Day + DYK)
      if (feedJson.tfa) {
        const a = feedJson.tfa;
        const title = a.titles?.normalized || a.normalizedtitle;
        if (isGoodTitle(title)) {
          featuredRaw.push({
            title,
            tag: "Today's Featured",
            code: "FRONT PAGE",
            desc: a.extract || a.description || "Spotlighted on the front page of English Wikipedia today.",
            metricLbl: "Placement",
            metricVal: "Wikipedia Home",
            thumb: a.thumbnail?.source || null,
          });
        }
      }
      const seenFeat = new Set(featuredRaw.map((x) => x.title));
      for (const ev of feedJson.onthisday || []) {
        const p = ev.pages?.[0];
        const title = p?.titles?.normalized || p?.normalizedtitle;
        if (!isGoodTitle(title) || seenFeat.has(title)) continue;
        seenFeat.add(title);
        featuredRaw.push({
          title,
          tag: `On This Day (${ev.year || "History"})`,
          code: "ON THIS DAY",
          desc: ev.text || p.extract || p.description || "Featured on Wikipedia's On This Day section.",
          metricLbl: "Year",
          metricVal: String(ev.year || "Archive"),
          thumb: p.thumbnail?.source || null,
        });
        if (featuredRaw.length >= 24) break;
      }

      // In the News
      const seenNews = new Set();
      for (const story of feedJson.news || []) {
        for (const p of story.links || []) {
          const title = p.titles?.normalized || p.normalizedtitle;
          if (!isGoodTitle(title) || seenNews.has(title)) continue;
          seenNews.add(title);
          newsRaw.push({
            title,
            tag: "In the News",
            code: "BREAKING",
            desc: p.extract || p.description || "Linked in Wikipedia's live In the News homepage section.",
            metricLbl: "Section",
            metricVal: "In the News",
            thumb: p.thumbnail?.source || null,
          });
          if (newsRaw.length >= 24) break;
        }
        if (newsRaw.length >= 24) break;
      }
    }

    // Edited Right Now (unique recent human edits)
    const seenRc = new Set();
    for (const rc of rcData?.query?.recentchanges || []) {
      const title = rc.title;
      if (!isGoodTitle(title) || seenRc.has(title)) continue;
      seenRc.add(title);
      const comment = rc.comment && rc.comment.trim() ? rc.comment.trim() : `Edited by ${rc.user || "contributor"}`;
      liveEditsRaw.push({
        title,
        tag: `Edited ${formatTimeAgo(rc.timestamp)}`,
        code: "LIVE EDIT",
        desc: comment.slice(0, 125) + (comment.length > 125 ? "…" : ""),
        metricLbl: "Last Editor",
        metricVal: (rc.user || "Editor").slice(0, 16),
        thumb: null,
      });
      if (liveEditsRaw.length >= 32) break;
    }

    // Batch-enrich all cards with real-time Size (KB) + Open/Locked status + Thumbnails!
    const allTitles = [
      ...trendingRaw.map((x) => x.title),
      ...featuredRaw.map((x) => x.title),
      ...newsRaw.map((x) => x.title),
      ...liveEditsRaw.map((x) => x.title),
    ];
    const metaMap = await fetchBatchProtectionAndSize(allTitles);

    const enrich = (arr) =>
      arr.map((item) => {
        const m = metaMap[item.title] || {};
        return {
          ...item,
          size_kb: m.size_kb || null,
          is_protected: Boolean(m.is_protected),
          protection_level: m.protection_level || "unprotected",
          thumb: item.thumb || m.thumb || null,
        };
      });

    LIVE_FEEDS = {
      trending: enrich(trendingRaw),
      featured: enrich(featuredRaw),
      news: enrich(newsRaw),
      live_edits: enrich(liveEditsRaw),
      dateLabel: feedDateStr || "Live UTC",
      loaded: true,
    };

    if (dateBadge) dateBadge.textContent = `Synced live · ${LIVE_FEEDS.dateLabel}`;
    renderDiscoveryOptions(CURRENT_FEED_TAB);
  } catch (err) {
    label.textContent = `COULD NOT LOAD LIVE WIKIPEDIA FEED (${err.message}) — USE THE SEARCH BAR ABOVE`;
    grid.innerHTML = "";
  }
}

// --------------------------------------------------------------------------
// 1. MA301 3-Tier Lock Rule & Stat Explainer
// --------------------------------------------------------------------------
function evaluateArticleRule({ size_kb, edits_30d, anon_edits, reverted_edits, is_protected, protection_level }) {
  if (is_protected) {
    return {
      tier: "protected",
      badgeText: `ALREADY LOCKED (${protection_level.toUpperCase()})`,
      badgeClass: "tier-open",
      statPoints: [
        `Already protected (${protection_level}), blocking 100% of anonymous edits.`,
        `Lecture 5 contingency study: locked pages had 42% fewer revert incidents (28.3% vs 48.9% on open pages).`,
      ],
    };
  }

  const tier1 =
    (edits_30d >= 9 && (reverted_edits >= 2 || anon_edits >= 2)) ||
    (size_kb >= 170 && edits_30d >= 10 && (reverted_edits >= 1 || anon_edits >= 1));

  if (tier1) {
    return {
      tier: "t1",
      badgeText: "TIER 1 · LOCK NOW",
      badgeClass: "tier-lock",
      statPoints: [
        `Crosses the Edit Storm cutoff (Q3 = 9 edits, Lecture 3) with ${reverted_edits} undos and ${anon_edits} anon edits.`,
        `Locking top high-risk open pages stopped 42.2% of open-page reverts in our study.`,
      ],
    };
  }

  if (size_kb >= 100 || edits_30d >= 10) {
    const point1 = size_kb >= 100
      ? `Article size (${size_kb.toFixed(1)} KB) exceeds the 99.3 KB median — Lecture 5 found large pages have 2.43× higher storm risk (34% vs 14%).`
      : `Received ${edits_30d} edits with low undos (${reverted_edits}) — multi-signal checks avoid locking normal helpful bursts.`;
    return {
      tier: "t2",
      badgeText: "TIER 2 · WATCHLIST",
      badgeClass: "tier-watch",
      statPoints: [
        point1,
        `Keep on routine watchlist patrol without blocking edits yet.`,
      ],
    };
  }

  return {
    tier: "t3",
    badgeText: "TIER 3 · KEEP OPEN",
    badgeClass: "tier-open",
    statPoints: [
      `Below the 99.3 KB median and below the 10-edit storm cutoff (Q3 = 9).`,
      `Lecture 14 Z-test: small, quiet open pages stay safely within manual review limits (Z = -0.53), so keep it open.`,
    ],
  };
}

function formatOlsCheck(size_kb, edits_30d) {
  if (size_kb < 17.4 || size_kb > 362.15) {
    return `Size (${size_kb.toFixed(1)} KB) is outside our study's 17–362 KB range, so per Lecture 12 we do NOT extrapolate the OLS line.`;
  }
  const pred = OLS_A + OLS_B * size_kb;
  const diff = edits_30d - pred;
  return `Lecture 12 OLS line (ŷ = 1.64 + 0.0495x) expects ~${pred.toFixed(1)} edits/month for ${size_kb.toFixed(0)} KB. Actual is ${edits_30d} (residual ${diff >= 0 ? "+" : ""}${diff.toFixed(1)}).`;
}

function renderOlsSteps(size_kb, edits_30d) {
  const wrap = document.getElementById("olsStepsWrap");
  const btn = document.getElementById("toggleOlsStepsBtn");
  if (!wrap || !btn) return;

  wrap.classList.add("hidden");
  btn.textContent = "See full solution";
  btn.setAttribute("aria-expanded", "false");

  if (size_kb < 17.4 || size_kb > 362.15) {
    wrap.innerHTML = `
      <div class="ols-step-row"><span class="ols-step-num">1</span><span>Model domain: <span class="ols-step-code">17.4 KB ≤ x ≤ 362.15 KB</span></span></div>
      <div class="ols-step-row"><span class="ols-step-num">2</span><span>This article size: <span class="ols-step-code">x = ${size_kb.toFixed(1)} KB</span> (outside range)</span></div>
      <div class="ols-answer-pill">Answer: Do not extrapolate outside 17.4–362.2 KB</div>
    `;
    return;
  }

  const xVal = size_kb.toFixed(1);
  const bx = OLS_B * size_kb;
  const pred = OLS_A + bx;
  const diff = edits_30d - pred;
  const sign = diff >= 0 ? "+" : "";
  const statusNote = Math.abs(diff) <= 5 ? "Normal activity" : diff > 5 ? "Busier than expected" : "Quieter than expected";

  wrap.innerHTML = `
    <div class="ols-step-row"><span class="ols-step-num">1</span><span>Formula: <span class="ols-step-code">ŷ = 1.64 + 0.0495x</span> with <span class="ols-step-code">x = ${xVal} KB</span></span></div>
    <div class="ols-step-row"><span class="ols-step-num">2</span><span>Multiply: <span class="ols-step-code">0.0495 × ${xVal} = ${bx.toFixed(2)}</span></span></div>
    <div class="ols-step-row"><span class="ols-step-num">3</span><span>Add intercept: <span class="ols-step-code">ŷ = 1.64 + ${bx.toFixed(2)} = ${pred.toFixed(2)} ≈ ${pred.toFixed(1)}</span></span></div>
    <div class="ols-step-row"><span class="ols-step-num">4</span><span>Residual: <span class="ols-step-code">y − ŷ = ${edits_30d} − ${pred.toFixed(1)} = ${sign}${diff.toFixed(1)}</span></span></div>
    <div class="ols-answer-pill">Answer: Expected ${pred.toFixed(1)} edits/mo · Residual ${sign}${diff.toFixed(1)} (${statusNote})</div>
  `;
}

// --------------------------------------------------------------------------
// 2. Pop-Up Modal Open / Close Controls (Esc + Click Outside + X button)
// --------------------------------------------------------------------------
function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function formatTimeAgo(isoStr) {
  if (!isoStr) return "";
  const diffSec = Math.max(0, Math.floor((Date.now() - new Date(isoStr).getTime()) / 1000));
  if (diffSec < 60) return "just now";
  const mins = Math.floor(diffSec / 60);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  return `${days}d ago`;
}

// Trusted academic / gov / medical / reference / major news domains
const TRUSTED_DOMAIN_SUFFIXES = [".edu", ".gov", ".ac.uk", ".ac.in", ".edu.pk", ".gov.uk", ".gov.pk", ".int"];
const TRUSTED_DOMAINS = [
  "doi.org", "dx.doi.org", "pubmed.ncbi.nlm.nih.gov", "ncbi.nlm.nih.gov", "arxiv.org",
  "nature.com", "science.org", "sciencedirect.com", "springer.com", "jstor.org", "ieee.org",
  "acm.org", "oup.com", "academic.oup.com", "cambridge.org", "tandfonline.com", "wiley.com",
  "britannica.com", "worldcat.org", "archive.org", "books.google.com", "scholar.google.com",
  "bbc.com", "bbc.co.uk", "reuters.com", "apnews.com", "nytimes.com", "theguardian.com",
  "washingtonpost.com", "economist.com", "ft.com", "npr.org", "pbs.org", "unesco.org",
  "who.int", "un.org", "worldbank.org", "imf.org", "oecd.org", "nasa.gov", "nih.gov",
  "cdc.gov", "loc.gov", "smithsonianmag.com", "nationalgeographic.com", "dawn.com",
];
const CAUTION_DOMAINS = [
  "reddit.com", "youtube.com", "youtu.be", "tiktok.com", "facebook.com", "instagram.com",
  "twitter.com", "x.com", "quora.com", "blogspot.com", "wordpress.com", "medium.com",
  "fandom.com", "wikia.com", "tumblr.com", "pinterest.com", "dailymail.co.uk", "imdb.com",
];

function classifySourceUrl(rawUrl) {
  try {
    const u = new URL(rawUrl.startsWith("//") ? "https:" + rawUrl : rawUrl);
    if (!/^https?:$/.test(u.protocol)) return null;
    const host = u.hostname.replace(/^www\./i, "").toLowerCase();
    // Skip internal Wikimedia/tool links
    if (host.endsWith("wikipedia.org") || host.endsWith("wikimedia.org") || host.endsWith("wikidata.org")) {
      return null;
    }
    const isTrusted =
      TRUSTED_DOMAIN_SUFFIXES.some((sfx) => host.endsWith(sfx)) ||
      TRUSTED_DOMAINS.some((d) => host === d || host.endsWith("." + d));
    if (isTrusted) return { url: u.href, host, tier: "trusted" };

    const isCaution = CAUTION_DOMAINS.some((d) => host === d || host.endsWith("." + d));
    if (isCaution) return { url: u.href, host, tier: "caution" };

    return { url: u.href, host, tier: "general" };
  } catch {
    return null;
  }
}

function analyzeSourcesAndTrust(rawLinks, art) {
  const seenHosts = new Set();
  const parsed = [];
  for (const link of rawLinks) {
    const item = classifySourceUrl(link);
    if (!item) continue;
    // Keep up to 1 representative link per domain for clean display, while counting all unique URLs
    parsed.push(item);
  }
  const uniqueDisplay = [];
  for (const item of parsed) {
    if (!seenHosts.has(item.host)) {
      seenHosts.add(item.host);
      uniqueDisplay.push(item);
    }
  }

  const trustedCount = parsed.filter((x) => x.tier === "trusted").length;
  const cautionCount = parsed.filter((x) => x.tier === "caution").length;
  const generalCount = parsed.filter((x) => x.tier === "general").length;
  const total = parsed.length;

  // Compute transparent 0-100 Source Trust Score + Manipulation Watch
  const revertRate = art.edits_30d > 0 ? art.reverted_edits / art.edits_30d : 0;
  let score = 55;
  if (total === 0) score = 20;
  else {
    score = Math.round(
      45 +
      Math.min(40, (trustedCount / Math.max(1, total)) * 55 + Math.min(trustedCount, 12) * 1.5) -
      Math.min(25, cautionCount * 5) -
      Math.min(20, revertRate * 35) -
      (art.is_protected ? 0 : Math.min(12, art.anon_edits * 3))
    );
  }
  score = Math.max(10, Math.min(98, score));

  let manipStatus = "Low Risk";
  let bannerClass = "trust-high";
  let bannerPill = "HIGH RELIABILITY";
  let summary = "";

  if (total === 0 || (cautionCount >= 3 && trustedCount === 0) || (!art.is_protected && art.reverted_edits >= 3 && revertRate >= 0.25)) {
    manipStatus = "Watch Out";
    bannerClass = "trust-risk";
    bannerPill = "MANIPULATION RISK";
    summary =
      `Be careful relying on this page right now: found ${trustedCount} trusted sources, ${cautionCount} social/blog links, ` +
      `and ${art.reverted_edits} undone edits (${art.anon_edits} anonymous) in the last 30 days.`;
  } else if (art.reverted_edits >= 2 || art.anon_edits >= 2 || trustedCount < 3) {
    manipStatus = "Moderate";
    bannerClass = "trust-caution";
    bannerPill = "CHECK CAREFULLY";
    summary =
      `Found ${trustedCount} trusted academic/gov/news sources, but recent activity includes ${art.reverted_edits} undone edits ` +
      `and ${art.anon_edits} anonymous edits. Check the "Who Just Edited" and "Reliable Sources" tabs before citing.`;
  } else {
    manipStatus = "Low Risk";
    bannerClass = "trust-high";
    bannerPill = "HIGH RELIABILITY";
    summary =
      `Strong source backing (${trustedCount} trusted academic/gov/news links out of ${total} checked) with low recent disruption ` +
      `(${art.reverted_edits} undos, ${art.anon_edits} anonymous edits).`;
  }

  // Sort display list: trusted first, then caution (so reader sees warnings!), then general
  const order = { trusted: 0, caution: 1, general: 2 };
  uniqueDisplay.sort((a, b) => order[a.tier] - order[b.tier]);

  return {
    trustedCount,
    cautionCount,
    generalCount,
    total,
    score,
    manipStatus,
    bannerClass,
    bannerPill,
    summary,
    displayLinks: uniqueDisplay.slice(0, 18),
  };
}

function switchModalTab(tabKey) {
  document.querySelectorAll("#modalTabs .modal-tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.mtab === tabKey);
  });
  ["overview", "editors", "sources"].forEach((k) => {
    const pane = document.getElementById(`mtab-${k}`);
    if (pane) pane.classList.toggle("hidden", k !== tabKey);
  });
}

let articleModalCloseTimer = null;

function openArticleModal() {
  const backdrop = document.getElementById("articleModalBackdrop");
  if (articleModalCloseTimer) {
    clearTimeout(articleModalCloseTimer);
    articleModalCloseTimer = null;
  }
  backdrop.classList.remove("is-closing");
  switchModalTab("overview");
  backdrop.classList.remove("hidden");
  document.body.style.overflow = "hidden";
}

function closeArticleModal() {
  const backdrop = document.getElementById("articleModalBackdrop");
  if (!backdrop || backdrop.classList.contains("hidden") || backdrop.classList.contains("is-closing")) return;

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    backdrop.classList.add("hidden");
    document.body.style.overflow = "";
    return;
  }

  backdrop.classList.add("is-closing");
  const finishClose = () => {
    if (articleModalCloseTimer) {
      clearTimeout(articleModalCloseTimer);
      articleModalCloseTimer = null;
    }
    backdrop.classList.add("hidden");
    backdrop.classList.remove("is-closing");
    document.body.style.overflow = "";
  };

  articleModalCloseTimer = setTimeout(finishClose, 440);
}

function initModalControls() {
  const backdrop = document.getElementById("articleModalBackdrop");
  document.getElementById("closeModalBtn").addEventListener("click", closeArticleModal);

  document.querySelectorAll("#modalTabs .modal-tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      btn.classList.remove("is-bubble-pop");
      void btn.offsetWidth;
      btn.classList.add("is-bubble-pop");
      btn.addEventListener("animationend", () => btn.classList.remove("is-bubble-pop"), { once: true });
      switchModalTab(btn.dataset.mtab);
    });
  });

  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop) closeArticleModal();
  });

  document.getElementById("modalSearchAnotherBtn").addEventListener("click", () => {
    closeArticleModal();
    const input = document.getElementById("wikiSearchInput");
    input.focus();
    input.select();
  });

  const olsBtn = document.getElementById("toggleOlsStepsBtn");
  const olsWrap = document.getElementById("olsStepsWrap");
  if (olsBtn && olsWrap) {
    olsBtn.addEventListener("click", () => {
      const opening = olsWrap.classList.contains("hidden");
      olsWrap.classList.toggle("hidden", !opening);
      olsBtn.textContent = opening ? "Hide solution" : "See full solution";
      olsBtn.setAttribute("aria-expanded", opening ? "true" : "false");
      if (opening) {
        requestAnimationFrame(() => {
          olsWrap.scrollIntoView({ behavior: "smooth", block: "nearest" });
        });
      }
    });
  }

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (!backdrop.classList.contains("hidden")) closeArticleModal();
      const infoBackdrop = document.getElementById("infoModalBackdrop");
      if (infoBackdrop && !infoBackdrop.classList.contains("hidden")) closeInfoModal();
    }
    // "/" or Ctrl+K shortcut to focus navbar Search article (Linear / GitHub pattern)
    const activeTag = document.activeElement?.tagName?.toLowerCase();
    const typing = activeTag === "input" || activeTag === "textarea" || activeTag === "select";
    if ((e.key === "/" && !typing) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k")) {
      e.preventDefault();
      if (!backdrop.classList.contains("hidden")) closeArticleModal();
      const infoBackdrop = document.getElementById("infoModalBackdrop");
      if (infoBackdrop && !infoBackdrop.classList.contains("hidden")) closeInfoModal();
      const input = document.getElementById("wikiSearchInput");
      input.focus();
      input.select();
    }
  });
}

// --------------------------------------------------------------------------
// 2b. Footer Info Modal & Scroll-Reveal Pop-In Animation
// --------------------------------------------------------------------------
const FOOTER_INFO_TOPICS = {
  home: {
    kicker: "ABOUT · HOME",
    title: "About WikiGuard",
    quote: "\"An ounce of prevention is worth a pound of cure.\" — Benjamin Franklin",
    paragraphs: [
      "WikiGuard helps you see when a Wikipedia page needs a lock.",
      "It checks recent edits, undo counts, and cited links to show if a page is calm or busy."
    ],
    actionLabel: "Back to Top",
    actionTarget: "#top"
  },
  liveScanner: {
    kicker: "ABOUT · LIVE SCANNER",
    title: "Live Scanner",
    quote: "\"See what is changing on Wikipedia right now.\"",
    paragraphs: [
      "The Live Scanner pulls real pages straight from Wikipedia.",
      "Click any card to check its recent edits, lock status, and source trust."
    ],
    actionLabel: "Open Scanner",
    actionTarget: "#scanner"
  },
  searchArticle: {
    kicker: "EXPLORE · SEARCH",
    title: "Search Any Page",
    quote: "\"Find any Wikipedia topic in seconds.\"",
    paragraphs: [
      "Type a title in the search bar (or press /) to check any Wikipedia page.",
      "Your recent searches stay saved so you can open them again fast."
    ],
    actionLabel: "Go to Search",
    actionTarget: "#scannerSearchInput",
    focusInput: true
  },
  featuredPages: {
    kicker: "EXPLORE · FEATURED",
    title: "Featured & Trending",
    quote: "\"Compare calm classics with fast-moving news.\"",
    paragraphs: [
      "Switch tabs to view Trending, Featured, In the News, or Open Only pages.",
      "News pages often change fast, while featured pages stay steady."
    ],
    actionLabel: "View Featured",
    actionTarget: "#scanner",
    activateTab: "featured"
  },
  editVelocity: {
    kicker: "SIGNALS · EDIT SPEED",
    title: "Edit Speed & Undos",
    quote: "\"Many edits are fine—lots of undos mean trouble.\"",
    paragraphs: [
      "We count 30-day edits, unique editors, and how many edits were undone.",
      "This helps tell normal teamwork apart from an edit fight."
    ],
    actionLabel: "Check Signals",
    actionTarget: "#scanner"
  },
  sourceTrust: {
    kicker: "SIGNALS · SOURCE TRUST",
    title: "Source Trust",
    quote: "\"Good sources keep an article steady.\"",
    paragraphs: [
      "WikiGuard sorts cited links into Trusted (edu/gov/news), General, and Caution (blogs/social).",
      "Together with undo counts, this gives a quick trust score for readers."
    ],
    actionLabel: "Check a Page",
    actionTarget: "#scanner"
  },
  mediawikiApi: {
    kicker: "SOURCE · WIKIPEDIA API",
    title: "Live Wikipedia Data",
    quote: "\"Every number comes live from Wikipedia.\"",
    paragraphs: [
      "WikiGuard reads public data directly from Wikipedia's open API.",
      "Nothing is pre-saved—page size, edits, and links load fresh each time."
    ],
    actionLabel: "Open Wikipedia API ↗",
    actionHref: "https://en.wikipedia.org/w/api.php"
  },
  protectionPolicy: {
    kicker: "SOURCE · LOCK RULES",
    title: "Lock Rules",
    quote: "\"Lock only when needed, keep open pages open.\"",
    paragraphs: [
      "Wikipedia uses different lock levels—from open to everyone to trusted editors only.",
      "Locks stop spam and edit fights without slowing down helpful edits."
    ],
    actionLabel: "Read Lock Rules ↗",
    actionHref: "https://en.wikipedia.org/wiki/Wikipedia:Protection_policy"
  }
};

let infoModalCloseTimer = null;

function openInfoModal(topicKey) {
  const data = FOOTER_INFO_TOPICS[topicKey];
  if (!data) return;

  const backdrop = document.getElementById("infoModalBackdrop");
  if (infoModalCloseTimer) {
    clearTimeout(infoModalCloseTimer);
    infoModalCloseTimer = null;
  }
  backdrop.classList.remove("is-closing");
  document.getElementById("infoModalKicker").textContent = data.kicker;
  document.getElementById("infoModalTitle").textContent = data.title;

  const quoteEl = document.getElementById("infoModalQuote");
  if (data.quote) {
    quoteEl.textContent = data.quote;
    quoteEl.classList.remove("hidden");
  } else {
    quoteEl.classList.add("hidden");
  }

  const bodyEl = document.getElementById("infoModalBody");
  bodyEl.innerHTML = data.paragraphs.map((p) => `<p>${escapeHtml(p)}</p>`).join("");

  const actionBtn = document.getElementById("infoModalActionBtn");
  if (data.actionLabel) {
    actionBtn.textContent = data.actionLabel;
    actionBtn.classList.remove("hidden");
    actionBtn.onclick = () => {
      closeInfoModal();
      if (data.actionHref) {
        window.open(data.actionHref, "_blank", "noopener,noreferrer");
        return;
      }
      if (data.activateTab) {
        const tabBtn = document.querySelector(`#categoryTabs .pill-btn[data-cat="${data.activateTab}"]`);
        if (tabBtn) tabBtn.click();
      }
      if (data.actionTarget) {
        const target = document.querySelector(data.actionTarget);
        if (target) {
          target.scrollIntoView({ behavior: "smooth", block: "center" });
          if (data.focusInput) {
            setTimeout(() => target.focus(), 320);
          }
        }
      }
    };
  } else {
    actionBtn.classList.add("hidden");
    actionBtn.onclick = null;
  }

  backdrop.classList.remove("hidden");
  document.body.style.overflow = "hidden";
}

function closeInfoModal() {
  const backdrop = document.getElementById("infoModalBackdrop");
  if (!backdrop || backdrop.classList.contains("hidden") || backdrop.classList.contains("is-closing")) return;

  const finishClose = () => {
    if (infoModalCloseTimer) {
      clearTimeout(infoModalCloseTimer);
      infoModalCloseTimer = null;
    }
    backdrop.classList.add("hidden");
    backdrop.classList.remove("is-closing");
    const articleBackdrop = document.getElementById("articleModalBackdrop");
    if (!articleBackdrop || articleBackdrop.classList.contains("hidden")) {
      document.body.style.overflow = "";
    }
  };

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    finishClose();
    return;
  }

  backdrop.classList.add("is-closing");
  infoModalCloseTimer = setTimeout(finishClose, 440);
}

function initFooterInfoModal() {
  const backdrop = document.getElementById("infoModalBackdrop");
  const closeBtn = document.getElementById("closeInfoModalBtn");
  const closeActionBtn = document.getElementById("infoModalCloseActionBtn");
  if (!backdrop) return;

  if (closeBtn) closeBtn.addEventListener("click", closeInfoModal);
  if (closeActionBtn) closeActionBtn.addEventListener("click", closeInfoModal);
  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop) closeInfoModal();
  });

  document.querySelectorAll("[data-info-topic]").forEach((btn) => {
    btn.addEventListener("click", () => {
      openInfoModal(btn.dataset.infoTopic);
    });
  });

  const footerSearchBtn = document.getElementById("footerFocusSearchBtn");
  if (footerSearchBtn) {
    footerSearchBtn.addEventListener("click", () => {
      const input = document.getElementById("scannerSearchInput");
      if (input) {
        input.scrollIntoView({ behavior: "smooth", block: "center" });
        setTimeout(() => input.focus(), 320);
      }
    });
  }
}

function initFooterScrollReveal() {
  const footer = document.querySelector(".site-footer");
  if (!footer) return;

  const popItems = Array.from(
    footer.querySelectorAll(".footer-app-icon, .footer-cta-block, .footer-col h4, .footer-link-btn, .footer-col a, .footer-giant")
  );
  if (!popItems.length) return;

  popItems.forEach((el, idx) => {
    el.classList.add("footer-pop-item");
    el.style.transitionDelay = `${Math.min(idx * 45, 500)}ms`;
  });
  footer.classList.add("footer-reveal-ready");

  const setPopped = (visible) => {
    popItems.forEach((el) => {
      el.classList.toggle("is-popped", visible);
    });
  };

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          setPopped(entry.isIntersecting);
        });
      },
      { threshold: 0.18 }
    );
    observer.observe(footer);
  } else {
    const checkScroll = () => {
      const rect = footer.getBoundingClientRect();
      setPopped(rect.top <= window.innerHeight * 0.85 && rect.bottom >= 0);
    };
    window.addEventListener("scroll", checkScroll, { passive: true });
    checkScroll();
  }
}

// --------------------------------------------------------------------------
// 3. Recent Searches (localStorage)
// --------------------------------------------------------------------------
function loadRecentSearches() {
  try {
    return JSON.parse(localStorage.getItem(RECENT_STORAGE_KEY) || "[]");
  } catch {
    return [];
  }
}

function saveRecentSearch(title) {
  const list = loadRecentSearches().filter((t) => t.toLowerCase() !== title.toLowerCase());
  list.unshift(title);
  const trimmed = list.slice(0, 6);
  try {
    localStorage.setItem(RECENT_STORAGE_KEY, JSON.stringify(trimmed));
  } catch {}
  renderRecentSearches();
}

function renderRecentSearches() {
  const bar = document.getElementById("recentSearchesBar");
  const wrap = document.getElementById("recentChipsWrap");
  const list = loadRecentSearches();
  if (!list.length) {
    bar.classList.add("hidden");
    return;
  }
  bar.classList.remove("hidden");
  wrap.innerHTML = list.map((t) => `<button class="recent-chip" type="button" data-recent="${t}">${t}</button>`).join("");
  wrap.querySelectorAll("button[data-recent]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("wikiSearchInput").value = btn.dataset.recent;
      scanLiveArticle(btn.dataset.recent);
    });
  });
}

// --------------------------------------------------------------------------
// 4. Dynamic Live Discovery Grid (Powered by Wikipedia's Live Feeds)
// --------------------------------------------------------------------------
function getFeedPageSize() {
  return window.matchMedia("(max-width: 768px)").matches ? 4 : 8;
}

const VISIBLE_COUNTS = {
  trending: getFeedPageSize(),
  featured: getFeedPageSize(),
  news: getFeedPageSize(),
  live_edits: getFeedPageSize(),
  open_now: getFeedPageSize(),
};

function renderDiscoveryOptions(tabKey = "trending") {
  CURRENT_FEED_TAB = tabKey;
  const grid = document.getElementById("optionsGrid");
  const countLabel = document.getElementById("optionsCountLabel");
  const showMoreWrap = document.getElementById("showMoreWrap");
  const showMoreBtn = document.getElementById("showMoreFeedBtn");
  const showLessBtn = document.getElementById("showLessFeedBtn");
  if (!LIVE_FEEDS.loaded) return;

  let allItems = [];
  let headingLabel = "";
  if (tabKey === "open_now") {
    const combined = [...LIVE_FEEDS.trending, ...LIVE_FEEDS.news, ...LIVE_FEEDS.featured, ...LIVE_FEEDS.live_edits];
    const seen = new Set();
    allItems = combined.filter((x) => {
      if (x.is_protected || seen.has(x.title)) return false;
      seen.add(x.title);
      return true;
    });
    headingLabel = "LIVE UNLOCKED ARTICLES FROM WIKIPEDIA RIGHT NOW";
  } else {
    allItems = LIVE_FEEDS[tabKey] || [];
    const names = {
      trending: "TRENDING ON WIKIPEDIA",
      featured: "WIKIPEDIA HOMEPAGE FEATURED & ON THIS DAY",
      news: "WIKIPEDIA IN THE NEWS",
      live_edits: "EDITED ON WIKIPEDIA RIGHT NOW",
    };
    headingLabel = names[tabKey] || "LIVE FEED";
  }

  const pageSize = getFeedPageSize();
  const limit = VISIBLE_COUNTS[tabKey] || pageSize;
  const items = allItems.slice(0, limit);
  const remaining = Math.max(0, allItems.length - items.length);

  countLabel.textContent =
    tabKey === "open_now"
      ? `SHOWING ${items.length} OF ${allItems.length} ${headingLabel}`
      : `SHOWING ${items.length} OF ${allItems.length} LIVE ARTICLES — ${headingLabel}`;

  if (showMoreWrap && showMoreBtn) {
    const canShowMore = remaining > 0;
    const canShowLess = items.length > pageSize;

    if (canShowMore) {
      const nextBatch = Math.min(pageSize, remaining);
      showMoreBtn.textContent = `Show ${nextBatch} more (${remaining} left)`;
      showMoreBtn.classList.remove("hidden");
    } else {
      showMoreBtn.classList.add("hidden");
    }

    if (showLessBtn) {
      showLessBtn.classList.toggle("hidden", !canShowLess);
    }

    showMoreWrap.classList.toggle("hidden", !canShowMore && !canShowLess);
  }

  if (!items.length) {
    grid.innerHTML = `<div class="edit-row"><div class="edit-comment">No live articles in this tab right now — click ↻ Refresh live feed or search any title above.</div></div>`;
    return;
  }

  const backThemes = ["", "is-back-orange", "is-back-camel", "is-back-ink"];
  const roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"];

  grid.innerHTML = items
    .map((item, idx) => {
      const artHtml = item.thumb
        ? `<img class="specimen-thumb" src="${escapeHtml(item.thumb)}" alt="${escapeHtml(item.title)}" loading="lazy" />`
        : FALLBACK_CARD_ICON;
      const statusText = item.is_protected ? `Locked (${item.protection_level})` : "Open · Editable";
      const pillText = item.is_protected ? "Protected" : "Open Page";
      const sizeStr = item.size_kb ? `${item.size_kb.toFixed(1)} KB` : "Live";
      const descShort = item.desc.length > 115 ? item.desc.slice(0, 112).trim() + "…" : item.desc;
      const backCls = backThemes[idx % backThemes.length];
      const backLabel = roman[idx % roman.length] || String(idx + 1);

      return `
      <article class="specimen-card" style="--flip: 1" data-scan="${escapeHtml(item.title)}">
        <div class="card-flip-inner">
          <div class="card-face card-front">
            <div class="specimen-art">${artHtml}</div>
            <div class="card-meta mono"><span>${escapeHtml(item.code)}</span><span>${escapeHtml(item.tag)}</span></div>
            <h4>${escapeHtml(item.title)}</h4>
            <p>${escapeHtml(descShort)}</p>
            <div class="card-specs">
              <div><span class="mono">${escapeHtml(item.metricLbl)}</span><strong>${escapeHtml(item.metricVal)}</strong></div>
              <div><span class="mono">Size / Status</span><strong>${escapeHtml(sizeStr)}</strong></div>
            </div>
            <div class="card-foot">
              <span class="price-tag ${!item.is_protected ? "coral-text" : ""}" title="${escapeHtml(statusText)}"><span class="status-diamond" aria-hidden="true">◆</span>${pillText}</span>
              <button class="btn-coral-sm" type="button">Inspect live</button>
            </div>
          </div>
          <div class="card-face card-back ${backCls}" aria-hidden="true">
            <div class="card-back-frame">
              <span class="card-back-num">${backLabel}</span>
              <span class="card-back-mark">WikiGuard</span>
              <span class="card-back-sub">LIVE WIKI CHECK</span>
            </div>
          </div>
        </div>
      </article>`;
    })
    .join("");

  grid.querySelectorAll(".specimen-card").forEach((card) => {
    card.addEventListener("click", () => {
      const t = card.dataset.scan;
      const navIn = document.getElementById("wikiSearchInput");
      if (navIn) navIn.value = t;
      scanLiveArticle(t);
    });
  });

  if (typeof syncDeckFanState === "function") syncDeckFanState();
}

let deckScrollWired = false;
let deckRafPending = false;

function updateDeckScrollProgress() {
  deckRafPending = false;
  const grid = document.getElementById("optionsGrid");
  if (!grid) return;

  const cards = grid.querySelectorAll(".specimen-card");
  if (!cards.length) return;

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    cards.forEach((c) => c.style.setProperty("--flip", "0"));
    return;
  }

  const vh = window.innerHeight || 800;
  const cols = window.matchMedia("(max-width: 768px)").matches ? 2 : 4;

  cards.forEach((card, idx) => {
    const rect = card.getBoundingClientRect();
    const colOffset = (idx % cols) * 22;
    const startY = vh * 0.94 - colOffset;
    const endY = vh * 0.56 - colOffset;
    const raw = (startY - rect.top) / Math.max(1, startY - endY);
    const clamped = Math.min(1, Math.max(0, raw));
    const eased = clamped * clamped * (3 - 2 * clamped);
    card.style.setProperty("--flip", (1 - eased).toFixed(4));
  });
}

function syncDeckFanState() {
  requestAnimationFrame(updateDeckScrollProgress);
  if (!deckScrollWired) {
    deckScrollWired = true;
    window.addEventListener(
      "scroll",
      () => {
        if (!deckRafPending) {
          deckRafPending = true;
          requestAnimationFrame(updateDeckScrollProgress);
        }
      },
      { passive: true }
    );
    window.addEventListener(
      "resize",
      () => {
        if (!deckRafPending) {
          deckRafPending = true;
          requestAnimationFrame(updateDeckScrollProgress);
        }
      },
      { passive: true }
    );
  }
}

function initDiscoveryTabs() {
  const tabs = document.querySelectorAll("#categoryTabs .pill-btn");
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      tab.classList.remove("is-bubble-pop");
      void tab.offsetWidth;
      tab.classList.add("is-bubble-pop");
      tab.addEventListener("animationend", () => tab.classList.remove("is-bubble-pop"), { once: true });
      renderDiscoveryOptions(tab.dataset.cat);
    });
  });

  const showMoreBtn = document.getElementById("showMoreFeedBtn");
  if (showMoreBtn) {
    showMoreBtn.addEventListener("click", () => {
      const step = getFeedPageSize();
      VISIBLE_COUNTS[CURRENT_FEED_TAB] = (VISIBLE_COUNTS[CURRENT_FEED_TAB] || step) + step;
      renderDiscoveryOptions(CURRENT_FEED_TAB);
    });
  }

  const showLessBtn = document.getElementById("showLessFeedBtn");
  if (showLessBtn) {
    showLessBtn.addEventListener("click", () => {
      VISIBLE_COUNTS[CURRENT_FEED_TAB] = getFeedPageSize();
      renderDiscoveryOptions(CURRENT_FEED_TAB);
      const scanner = document.getElementById("scanner");
      if (scanner) scanner.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  const refreshBtn = document.getElementById("refreshFeedBtn");
  if (refreshBtn) {
    refreshBtn.addEventListener("click", () => {
      const base = getFeedPageSize();
      Object.keys(VISIBLE_COUNTS).forEach((k) => {
        VISIBLE_COUNTS[k] = base;
      });
      fetchLiveWikipediaFeeds(true);
    });
  }

  document.getElementById("clearRecentBtn").addEventListener("click", () => {
    try {
      localStorage.removeItem(RECENT_STORAGE_KEY);
    } catch {}
    renderRecentSearches();
  });

  renderRecentSearches();
  fetchLiveWikipediaFeeds(false);
}

// --------------------------------------------------------------------------
// 5. Live Wikipedia Search & Pop-Up Scanner (Any Wikipedia Article!)
// --------------------------------------------------------------------------
async function wikiFetch(params) {
  const url = new URL(WIKI_API);
  Object.entries({ format: "json", formatversion: "2", origin: "*", ...params }).forEach(([k, v]) =>
    url.searchParams.set(k, v)
  );
  const res = await fetch(url.toString());
  if (!res.ok) throw new Error(`Wikipedia API HTTP ${res.status}`);
  return res.json();
}

let activeScanId = 0;

function setModalLoading(isLoading, titleText = "") {
  const loader = document.getElementById("modalLoadingState");
  const content = document.getElementById("modalContentWrap");
  const loaderTitle = document.getElementById("loaderArticleTitle");
  if (loaderTitle && titleText) loaderTitle.textContent = `Scanning "${titleText}"...`;
  if (loader) loader.classList.toggle("hidden", !isLoading);
  if (content) content.classList.toggle("hidden", isLoading);
}

async function scanLiveArticle(rawTitle) {
  const title = rawTitle.trim();
  if (!title) return;
  const myScanId = ++activeScanId;
  const scanStartedAt = performance.now();

  // Pop up the modal immediately in clean Xotoe-style loading state
  openArticleModal();
  setModalLoading(true, title);
  const badge = document.getElementById("resTierBadge");
  badge.textContent = "SCANNING LIVE...";
  badge.className = "tier-badge tier-watch";
  document.getElementById("resMetaTag").textContent = "CONNECTING TO WIKIPEDIA API...";
  document.getElementById("resTitle").textContent = title;
  document.getElementById("resDesc").textContent = "Checking live editability/protection status and last 30 days of revisions...";
  ["mSize", "mEdits", "mEditors", "mAnon", "mReverts", "mProt"].forEach((id) => {
    document.getElementById(id).textContent = "…";
  });
  document.getElementById("btnEditWiki").classList.add("hidden");
  document.getElementById("editLockedNote").classList.add("hidden");
  const trustBanner = document.getElementById("trustBanner");
  trustBanner.className = "trust-banner trust-neutral";
  document.getElementById("trustLevelPill").textContent = "CHECKING TRUST...";
  document.getElementById("trustSummaryText").textContent = "Scanning recent editors, undo rate, and live cited sources...";
  document.getElementById("trustScoreVal").textContent = "…";
  document.getElementById("tabEditorsCount").textContent = "…";
  document.getElementById("tabSourcesCount").textContent = "…";

  try {
    const infoData = await wikiFetch({
      action: "query",
      titles: title,
      redirects: "1",
      prop: "info|extracts|extlinks",
      inprop: "protection",
      exintro: "1",
      explaintext: "1",
      exsentences: "2",
      ellimit: "100",
    });

    const page = infoData?.query?.pages?.[0];
    if (myScanId !== activeScanId) return;
    if (!page || page.missing) {
      setModalLoading(false);
      document.getElementById("resMetaTag").textContent = "ARTICLE NOT FOUND";
      document.getElementById("resTitle").textContent = `"${title}" was not found on English Wikipedia`;
      const descEl = document.getElementById("resDesc");
      descEl.textContent = "Check the spelling or select a title from the Search article dropdown suggestions.";
      descEl.classList.remove("hidden");
      badge.textContent = "NOT FOUND";
      return;
    }

    const size_kb = (page.length || 0) / 1024.0;
    const editProt = (page.protection || []).filter((p) => p.type === "edit");
    const is_protected = editProt.length > 0 ? 1 : 0;
    const protection_level = is_protected ? editProt[0].level : "unprotected";
    const protection_expiry = is_protected ? (editProt[0].expiry || "infinity") : "none";
    const rawExtLinks = (page.extlinks || []).map((l) => l.url || l["*"]).filter(Boolean);

    const now = new Date();
    const past30 = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000);
    let revs = [];
    let cont = null;
    for (let pageLoop = 0; pageLoop < 3; pageLoop++) {
      const q = {
        action: "query",
        pageids: String(page.pageid),
        prop: "revisions",
        rvprop: "ids|timestamp|user|userid|flags|tags|comment",
        rvstart: now.toISOString(),
        rvend: past30.toISOString(),
        rvlimit: "500",
      };
      if (cont) Object.assign(q, cont);
      const revData = await wikiFetch(q);
      const rPage = revData?.query?.pages?.[0];
      if (rPage?.revisions) revs = revs.concat(rPage.revisions);
      if (revData?.continue) cont = revData.continue;
      else break;
    }

    // If article had 0 edits in last 30 days, fetch its 5 most recent historical edits so "Who Just Edited" is never blank!
    let latestRevs = revs.slice(0, 8);
    if (latestRevs.length === 0) {
      const fbData = await wikiFetch({
        action: "query",
        pageids: String(page.pageid),
        prop: "revisions",
        rvprop: "ids|timestamp|user|userid|flags|tags|comment",
        rvlimit: "5",
      });
      latestRevs = fbData?.query?.pages?.[0]?.revisions || [];
    }

    if (myScanId !== activeScanId) return;

    const edits_30d = revs.length;
    const unique_editors = new Set(revs.map((r) => r.user).filter(Boolean)).size;
    const anon_edits = revs.filter(
      (r) => r.anon || r.temp || r.userid === 0 || String(r.user || "").startsWith("~20")
    ).length;
    const reverted_edits = revs.filter(
      (r) => Array.isArray(r.tags) && r.tags.some((t) => REVERT_TAGS.has(t))
    ).length;

    const art = {
      title: page.title,
      size_kb,
      edits_30d,
      unique_editors,
      anon_edits,
      reverted_edits,
      is_protected,
      protection_level,
      protection_expiry,
    };

    const trustAnalysis = analyzeSourcesAndTrust(rawExtLinks, art);
    saveRecentSearch(page.title);

    const elapsed = performance.now() - scanStartedAt;
    if (elapsed < 3000) {
      await new Promise((r) => setTimeout(r, 3000 - elapsed));
    }
    if (myScanId !== activeScanId) return;

    setModalLoading(false);
    renderLiveResult(
      art,
      page.extract || "Live English Wikipedia article scanned via MediaWiki Action API.",
      latestRevs,
      trustAnalysis
    );
  } catch (err) {
    if (myScanId !== activeScanId) return;
    setModalLoading(false);
    document.getElementById("resMetaTag").textContent = "CONNECTION ERROR";
    const descEl = document.getElementById("resDesc");
    descEl.textContent = `Could not reach Wikipedia API (${err.message}).`;
    descEl.classList.remove("hidden");
    badge.textContent = "API ERROR";
  }
}

function renderLiveResult(art, extract, latestRevs, trust) {
  const verdict = evaluateArticleRule(art);
  const lockText = art.is_protected
    ? (art.protection_expiry === "infinity" ? `Locked (${art.protection_level}, Permanent)` : `Locked (${art.protection_level})`)
    : "Open (Editable by Anyone)";

  document.getElementById("resMetaTag").textContent = `LIVE STATUS: ${lockText.toUpperCase()}`;
  document.getElementById("resTitle").textContent = art.title;
  const descEl = document.getElementById("resDesc");
  if (descEl) {
    descEl.textContent = "";
    descEl.classList.add("hidden");
  }

  const badge = document.getElementById("resTierBadge");
  badge.textContent = verdict.badgeText;
  badge.className = `tier-badge ${verdict.badgeClass}`;

  // Reader Trust Banner
  const trustBanner = document.getElementById("trustBanner");
  trustBanner.className = `trust-banner ${trust.bannerClass}`;
  document.getElementById("trustLevelPill").textContent = trust.bannerPill;
  document.getElementById("trustSummaryText").textContent = trust.summary;
  document.getElementById("trustScoreVal").textContent = `${trust.score}%`;

  document.getElementById("tabEditorsCount").textContent = String(latestRevs.length);
  document.getElementById("tabSourcesCount").textContent = String(trust.total);

  // Tab 1: Overview & MA301 Stats
  document.getElementById("mSize").textContent = `${art.size_kb.toFixed(1)} KB`;
  document.getElementById("mEdits").textContent = art.edits_30d >= 500 ? `${art.edits_30d}+` : String(art.edits_30d);
  document.getElementById("mEditors").textContent = String(art.unique_editors);
  document.getElementById("mAnon").textContent = String(art.anon_edits);
  document.getElementById("mReverts").textContent = String(art.reverted_edits);
  document.getElementById("mProt").textContent = art.is_protected ? art.protection_level : "Open (Editable)";

  const statEl = document.getElementById("resStatExplain");
  if (statEl) {
    statEl.innerHTML = (verdict.statPoints || [])
      .map((pt, i) => `<div class="stat-point-row"><span class="ols-step-num">${i + 1}</span><span>${escapeHtml(pt)}</span></div>`)
      .join("");
  }
  document.getElementById("resOlsExplain").textContent = formatOlsCheck(art.size_kb, art.edits_30d);
  renderOlsSteps(art.size_kb, art.edits_30d);

  // Tab 2: Who Just Edited (Recent Live Revisions)
  const editsWrap = document.getElementById("recentEditsList");
  if (!latestRevs.length) {
    editsWrap.innerHTML = `<div class="edit-row"><div class="edit-comment">No recent edits returned by Wikipedia API.</div></div>`;
  } else {
    editsWrap.innerHTML = latestRevs
      .map((r) => {
        const isAnon = Boolean(r.anon || r.temp || r.userid === 0 || String(r.user || "").startsWith("~20"));
        const isRev = Array.isArray(r.tags) && r.tags.some((t) => REVERT_TAGS.has(t));
        const userBadge = isAnon
          ? `<span class="edit-badge eb-anon">ANON / TEMP</span>`
          : `<span class="edit-badge eb-reg">REGISTERED</span>`;
        const revBadge = isRev ? `<span class="edit-badge eb-rev">UNDONE / REVERT</span>` : "";
        const comment = r.comment && r.comment.trim() ? escapeHtml(r.comment.trim()) : "No edit summary provided.";
        return `
          <div class="edit-row">
            <div class="edit-row-top">
              <div class="edit-user-group">
                <span class="edit-user">${escapeHtml(r.user || "Unknown editor")}</span>
                ${userBadge}
                ${revBadge}
              </div>
              <span class="edit-time mono">${formatTimeAgo(r.timestamp)}</span>
            </div>
            <div class="edit-comment">${comment}</div>
          </div>`;
      })
      .join("");
  }

  // Tab 3: Reliable Sources & Manipulation Check
  document.getElementById("srcTrustedCount").textContent = String(trust.trustedCount);
  document.getElementById("srcGeneralCount").textContent = String(trust.generalCount);
  document.getElementById("srcCautionCount").textContent = String(trust.cautionCount);
  document.getElementById("srcManipStatus").textContent = trust.manipStatus;

  const srcWrap = document.getElementById("sourcesList");
  if (!trust.displayLinks.length) {
    srcWrap.innerHTML = `<div class="source-row"><span class="source-domain">No external citations found on this page — verify claims carefully!</span></div>`;
  } else {
    srcWrap.innerHTML = trust.displayLinks
      .map((item) => {
        const tagCls = item.tier === "trusted" ? "st-trusted" : item.tier === "caution" ? "st-caution" : "st-general";
        const tagLbl = item.tier === "trusted" ? "TRUSTED" : item.tier === "caution" ? "CAUTION" : "GENERAL";
        return `
          <div class="source-row">
            <div class="source-left">
              <span class="src-tag ${tagCls}">${tagLbl}</span>
              <span class="source-domain">${escapeHtml(item.host)}</span>
            </div>
            <a class="source-open-link" href="${escapeHtml(item.url)}" target="_blank" rel="noopener noreferrer">Verify ↗</a>
          </div>`;
      })
      .join("");
  }

  const wikiSlug = encodeURIComponent(art.title.replace(/ /g, "_"));
  const readBtn = document.getElementById("btnReadWiki");
  const editBtn = document.getElementById("btnEditWiki");
  const lockedNote = document.getElementById("editLockedNote");

  readBtn.href = `https://en.wikipedia.org/wiki/${wikiSlug}`;
  if (art.is_protected) {
    editBtn.classList.add("hidden");
    lockedNote.classList.remove("hidden");
    lockedNote.textContent = `Edit restricted on Wikipedia (${art.protection_level})`;
  } else {
    editBtn.href = `https://en.wikipedia.org/w/index.php?title=${wikiSlug}&action=edit`;
    editBtn.classList.remove("hidden");
    lockedNote.classList.add("hidden");
  }
}

function wireSearchBar(inputId, listId, btnId, wrapId) {
  const input = document.getElementById(inputId);
  const list = document.getElementById(listId);
  const scanBtn = document.getElementById(btnId);
  if (!input || !list || !scanBtn) return;

  let timer = null;
  let activeIndex = -1;

  function hideList() {
    list.classList.add("hidden");
    activeIndex = -1;
  }

  function updateActiveItem() {
    const items = list.querySelectorAll("li");
    items.forEach((li, idx) => {
      const active = idx === activeIndex;
      li.classList.toggle("is-active", active);
      li.setAttribute("aria-selected", active ? "true" : "false");
      if (active) li.scrollIntoView({ block: "nearest" });
    });
  }

  input.addEventListener("input", () => {
    clearTimeout(timer);
    const val = input.value.trim();
    if (val.length < 2) {
      hideList();
      return;
    }
    timer = setTimeout(async () => {
      try {
        const data = await wikiFetch({ action: "opensearch", search: val, limit: "6", namespace: "0" });
        const titles = data?.[1] || [];
        if (!titles.length) {
          hideList();
          return;
        }
        activeIndex = -1;
        list.innerHTML = titles.map((t) => `<li role="option" aria-selected="false">${escapeHtml(t)}</li>`).join("");
        list.classList.remove("hidden");
        list.querySelectorAll("li").forEach((li, idx) => {
          li.addEventListener("mouseenter", () => {
            activeIndex = idx;
            updateActiveItem();
          });
          li.addEventListener("click", () => {
            input.value = li.textContent;
            hideList();
            scanLiveArticle(li.textContent);
          });
        });
      } catch {
        hideList();
      }
    }, 220);
  });

  scanBtn.addEventListener("click", () => {
    hideList();
    if (input.value.trim()) {
      scanLiveArticle(input.value);
    } else {
      input.focus();
    }
  });

  input.addEventListener("keydown", (e) => {
    const items = list.querySelectorAll("li");
    const isOpen = !list.classList.contains("hidden") && items.length > 0;

    if (e.key === "ArrowDown" && isOpen) {
      e.preventDefault();
      activeIndex = (activeIndex + 1) % items.length;
      updateActiveItem();
      return;
    }

    if (e.key === "ArrowUp" && isOpen) {
      e.preventDefault();
      activeIndex = activeIndex <= 0 ? items.length - 1 : activeIndex - 1;
      updateActiveItem();
      return;
    }

    if (e.key === "Escape" && isOpen) {
      e.preventDefault();
      hideList();
      return;
    }

    if (e.key === "Enter") {
      e.preventDefault();
      if (isOpen && activeIndex >= 0 && items[activeIndex]) {
        const chosen = items[activeIndex].textContent;
        input.value = chosen;
        hideList();
        scanLiveArticle(chosen);
      } else {
        hideList();
        if (input.value.trim()) scanLiveArticle(input.value);
      }
    }
  });

  document.addEventListener("click", (e) => {
    if (!e.target.closest(`#${wrapId}`)) hideList();
  });
}

function initSearch() {
  wireSearchBar("wikiSearchInput", "autocompleteList", "scanBtn", "navSearchWrap");
  wireSearchBar("scannerSearchInput", "scannerAutocompleteList", "scannerScanBtn", "scannerSearchWrap");
}

// --------------------------------------------------------------------------
// 6. Section 02: Interactive MA301 Blueprint Selector
// --------------------------------------------------------------------------
const MATH_MODULES = {
  desc: {
    code: "MA301-LEC-01-03",
    badge: "DESCRIPTIVE STATS",
    dimTop: "Q3 = 9 EDITS  (75% OF ARTICLES STAY QUIET)",
    foot: "AM ≥ GM ≥ HM verified on all variables. Edit spread (CV = 139.6%) is over double article size spread (64.2%).",
    svg: `
      <svg viewBox="0 0 420 185" width="100%" height="185">
        <line x1="35" y1="145" x2="395" y2="145" stroke="#546458" stroke-width="1.5"/>
        <rect x="48" y="25" width="52" height="120" rx="4" fill="#1D3024"/>
        <rect x="112" y="128" width="52" height="17" rx="4" fill="#365743"/>
        <rect x="176" y="136" width="52" height="9" rx="3" fill="#546458"/>
        <rect x="240" y="141" width="52" height="4" rx="2" fill="#8D9B87"/>
        <rect x="330" y="141" width="38" height="4" rx="2" fill="#FF7854"/>
        <text x="74" y="18" text-anchor="middle" fill="#1D3024" font-size="12" font-weight="bold">83 pages</text>
        <text x="138" y="121" text-anchor="middle" fill="#1D3024" font-size="11" font-weight="bold">10</text>
        <text x="202" y="129" text-anchor="middle" fill="#1D3024" font-size="11" font-weight="bold">5</text>
        <text x="349" y="131" text-anchor="middle" fill="#FF7854" font-size="11" font-weight="bold">Ali (85)</text>
        <text x="74" y="164" text-anchor="middle" fill="#546458" font-size="10">0–10 edits</text>
        <text x="138" y="164" text-anchor="middle" fill="#546458" font-size="10">11–21</text>
        <text x="202" y="164" text-anchor="middle" fill="#546458" font-size="10">22–32</text>
        <text x="349" y="164" text-anchor="middle" fill="#546458" font-size="10">Tail</text>
      </svg>`,
  },
  prob: {
    code: "MA301-LEC-05-06-08",
    badge: "PROBABILITY & POISSON",
    dimTop: "2.43× STORM RISK ON LARGE PAGES  |  14.68× POISSON OVERDISPERSION",
    foot: "P(Large ∩ Storm) = 0.17 ≠ P(Large)·P(Storm) = 0.12 proves dependence. Sample variance (110.55) is 14.68× the mean (7.53), proving bursts.",
    svg: `
      <svg viewBox="0 0 420 185" width="100%" height="185">
        <line x1="40" y1="145" x2="380" y2="145" stroke="#546458" stroke-width="1.5"/>
        <line x1="40" y1="74" x2="380" y2="74" stroke="#FF7854" stroke-dasharray="5,4" stroke-width="1.8"/>
        <rect x="85" y="42" width="76" height="103" rx="6" fill="#FF7854"/>
        <rect x="255" y="103" width="76" height="42" rx="6" fill="#1D3024"/>
        <text x="123" y="34" text-anchor="middle" fill="#1D3024" font-size="13" font-weight="bold">34.0% (17/50)</text>
        <text x="293" y="95" text-anchor="middle" fill="#1D3024" font-size="13" font-weight="bold">14.0% (7/50)</text>
        <text x="378" y="66" text-anchor="end" fill="#FF7854" font-size="10" font-weight="bold">Overall 24%</text>
        <text x="123" y="165" text-anchor="middle" fill="#546458" font-size="11">Large ≥99.3 KB</text>
        <text x="293" y="165" text-anchor="middle" fill="#546458" font-size="11">Short &lt;99.3 KB</text>
      </svg>`,
  },
  inf: {
    code: "MA301-LEC-10-14",
    badge: "CLT, Z-TEST & OLS",
    dimTop: "Z_CALC = +2.406 > Z_CRIT = +1.645 (REJECT H0)  |  OLS CROSSES 10 AT 169 KB",
    foot: "CLT gives 95% Z-CI [5.47, 9.59]. 9-step test rejects H0: μ ≤ 5. OLS line (ŷ = 1.64 + 0.0495x) has r = +0.360, Spearman r_s = +0.460.",
    svg: `
      <svg viewBox="0 0 420 185" width="100%" height="185">
        <line x1="35" y1="145" x2="385" y2="145" stroke="#546458" stroke-width="1.5"/>
        <path d="M55 144 C115 142, 145 32, 200 32 C255 32, 285 142, 345 144" fill="rgba(29,48,36,0.14)" stroke="#1D3024" stroke-width="2.5"/>
        <path d="M268 106 C288 130, 310 142, 345 144 L268 144 Z" fill="#FF7854" opacity="0.85"/>
        <line x1="268" y1="28" x2="268" y2="145" stroke="#FF7854" stroke-dasharray="4,3" stroke-width="2"/>
        <line x1="296" y1="28" x2="296" y2="145" stroke="#1D3024" stroke-width="2.2"/>
        <text x="264" y="24" text-anchor="end" fill="#FF7854" font-size="10.5" font-weight="bold">z_crit +1.645</text>
        <text x="302" y="42" text-anchor="start" fill="#1D3024" font-size="11" font-weight="bold">Z = +2.41</text>
        <text x="302" y="56" text-anchor="start" fill="#FF7854" font-size="10.5" font-weight="bold">Reject H0</text>
      </svg>`,
  },
};

function initMathSelector() {
  const btns = document.querySelectorAll("#mathSelectorList .selector-item");
  if (!btns.length || !document.getElementById("bpCode")) return;
  const render = (key) => {
    const m = MATH_MODULES[key];
    document.getElementById("bpCode").textContent = m.code;
    document.getElementById("bpBadge").textContent = m.badge;
    document.getElementById("bpDimTop").textContent = m.dimTop;
    document.getElementById("bpVisualBox").innerHTML = m.svg;
    document.getElementById("bpFoot").textContent = m.foot;
  };
  btns.forEach((b) => {
    b.addEventListener("click", () => {
      btns.forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      render(b.dataset.module);
    });
  });
  render("desc");
}

// --------------------------------------------------------------------------
// 7. Section 03: Tier Tabs + Source & Pending Review Sandbox
// --------------------------------------------------------------------------
const TIER_INFO = {
  t1: {
    heading: "Proactive Semi-Protect (High-Risk Pages)",
    body: "Lock an open page early when it hits 9+ edits in 30 days with 2+ undone or anonymous edits (or 170+ KB with 10+ edits and any undo/anon activity). Locking just the top risky open pages stops 42.2% of open-page reverts!",
    share: "12.8% of open pages",
    impact: "42.2% undos stopped",
  },
  t2: {
    heading: "Automated Watchlist (Monitor Only)",
    body: "Monitor larger pages (100+ KB) or busy pages (10+ edits) that have zero or minimal undos. This keeps helpful single-editor bursts like Mathematical proof (32 edits, 0 undos) completely open.",
    share: "27.7% of open pages",
    impact: "Spares benign edits",
  },
  t3: {
    heading: "Keep Fully Open (Low-Risk Pages)",
    body: "Smaller, quiet pages (<100 KB and <10 edits) stay 100% open to welcome new contributors without adding extra friction or review queues.",
    share: "59.6% of open pages",
    impact: "87.2% total stay open",
  },
};

function initPolicyAndSandbox() {
  const tabs = document.querySelectorAll("#tierTabs .pill-btn");
  if (!tabs.length) return;
  tabs.forEach((t) => {
    t.addEventListener("click", () => {
      tabs.forEach((x) => x.classList.remove("active"));
      t.classList.add("active");
      const d = TIER_INFO[t.dataset.tier];
      document.getElementById("tierHeading").textContent = d.heading;
      document.getElementById("tierBody").textContent = d.body;
      document.getElementById("tierShare").textContent = d.share;
      document.getElementById("tierImpact").textContent = d.impact;
    });
  });

  const form = document.getElementById("reviewSandboxForm");
  if (!form) return;
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const tier = document.getElementById("sbArticle").value;
    const text = document.getElementById("sbEditText").value.trim();
    const src = document.getElementById("sbSourceUrl").value.trim();
    const box = document.getElementById("sbResult");
    box.classList.remove("hidden", "ok", "warn");

    if (!text) {
      box.classList.add("warn");
      box.innerHTML = "<strong>Blocked:</strong> Please enter an edit summary first.";
      return;
    }

    if (tier === "tier1") {
      if (!src || !src.startsWith("http")) {
        box.classList.add("warn");
        box.innerHTML =
          "<strong>Tier-1 Protection Triggered:</strong> This high-risk page requires a valid source link (<code>https://...</code>) before entering the Pending Review queue.";
        return;
      }
      box.classList.add("ok");
      box.innerHTML =
        `<strong>Sent to Pending Review Queue:</strong> Source attached (<code>${src}</code>). A trusted volunteer reviewer will confirm this edit before readers see it.`;
    } else if (tier === "tier2") {
      box.classList.add("ok");
      box.innerHTML =
        "<strong>Published &amp; Logged on Watchlist:</strong> Edit went live immediately and was flagged for routine patrol check.";
    } else {
      box.classList.add("ok");
      box.innerHTML =
        "<strong>Published Instantly (Tier 3):</strong> Quiet low-risk pages stay open with zero delay so helpful contributors are never slowed down.";
    }
  });
}

// --------------------------------------------------------------------------
// Boot (Notice: NO auto-opened article on load — options only until searched!)
// --------------------------------------------------------------------------
function initKprNavbar() {
  const navLinks = document.querySelectorAll(".nav-kpr-link");
  const glyphs = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/._-";

  const setActiveLink = (targetLink) => {
    navLinks.forEach((el) => el.classList.remove("active"));
    if (targetLink) targetLink.classList.add("active");
  };

  const homeLink = document.querySelector('.nav-kpr-link[href="#top"]');
  const scannerLink = document.querySelector('.nav-kpr-link[href="#scanner"]:not([data-nav-cat])');
  const scannerSection = document.getElementById("scanner");
  const brandLink = document.querySelector(".brand");

  if (brandLink && homeLink) {
    brandLink.addEventListener("click", () => setActiveLink(homeLink));
  }

  navLinks.forEach((link) => {
    const targetText = link.dataset.scramble || link.textContent.trim();
    let frameTimer = null;

    link.addEventListener("mouseenter", () => {
      clearInterval(frameTimer);
      let iteration = 0;
      frameTimer = setInterval(() => {
        link.textContent = targetText
          .split("")
          .map((ch, idx) => {
            if (ch === " ") return " ";
            if (idx < iteration) return targetText[idx];
            return glyphs[Math.floor(Math.random() * glyphs.length)];
          })
          .join("");
        iteration += 0.6;
        if (iteration >= targetText.length) {
          clearInterval(frameTimer);
          link.textContent = targetText;
        }
      }, 24);
    });

    link.addEventListener("click", () => {
      setActiveLink(link);
      const cat = link.dataset.navCat;
      if (cat) {
        const tabBtn = document.querySelector(`#categoryTabs .pill-btn[data-cat="${cat}"]`);
        if (tabBtn) tabBtn.click();
      }
    });
  });

  const navbar = document.querySelector(".navbar");
  const progressBar = document.getElementById("navScrollProgress");
  const updateNavOnScroll = () => {
    if (navbar) navbar.classList.toggle("scrolled", window.scrollY > 12);
    if (progressBar) {
      const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const pct = Math.min(100, Math.max(0, (window.scrollY / maxScroll) * 100));
      progressBar.style.width = `${pct.toFixed(1)}%`;
    }
    if (scannerSection && homeLink) {
      const scannerTop = scannerSection.getBoundingClientRect().top;
      if (scannerTop > 180) {
        setActiveLink(homeLink);
      } else if (homeLink.classList.contains("active") && scannerLink) {
        setActiveLink(scannerLink);
      }
    }
  };
  window.addEventListener("scroll", updateNavOnScroll, { passive: true });
  updateNavOnScroll();
}

function initMouseXoxTrail() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const zones = document.querySelectorAll(".hero-section, .site-footer");
  const glyphs = ["x", "o", "x"];
  const variants = ["", "is-yellow", "is-white"];
  let step = 0;

  zones.forEach((zone) => {
    let lastX = -999;
    let lastY = -999;
    let lastTime = 0;

    zone.addEventListener("mousemove", (e) => {
      const now = performance.now();
      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;
      if (now - lastTime < 65 && dx * dx + dy * dy < 1600) return;

      lastX = e.clientX;
      lastY = e.clientY;
      lastTime = now;

      const rect = zone.getBoundingClientRect();
      const el = document.createElement("span");
      el.className = `xox-pop ${variants[step % variants.length]}`.trim();
      el.setAttribute("aria-hidden", "true");
      el.textContent = glyphs[step % glyphs.length];
      el.style.left = `${e.clientX - rect.left}px`;
      el.style.top = `${e.clientY - rect.top}px`;
      step += 1;

      zone.appendChild(el);
      el.addEventListener("animationend", () => el.remove(), { once: true });
    }, { passive: true });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initKprNavbar();
  initMouseXoxTrail();
  initModalControls();
  initFooterInfoModal();
  initFooterScrollReveal();
  initSearch();
  initDiscoveryTabs();
  initMathSelector();
  initPolicyAndSandbox();
});
