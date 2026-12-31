"""
MA301 — Probability and Statistics (Complex Computing Problem)
Live Wikipedia Data Collector via the Public MediaWiki Action API

Topic: When Should Wikipedia Lock an Article?
       A Statistical Study of Article Size and Edit Storms

Population Frame:
    English Wikipedia "Vital Articles — Level 3" (Wikipedia:Vital articles/Level/3),
    the officially curated ~1,000 core encyclopedia articles.

Sampling Protocol:
    Simple random sample WITHOUT replacement of n = 100 distinct mainspace articles
    using a fixed deterministic seed (RANDOM_SEED = 42).

Observation Window:
    Exact 30-day UTC revision window: 2026-11-26T12:00:00Z to 2026-12-26T12:00:00Z.

Usage:
    python src/collect_wikipedia_data.py
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import os
import random
import time
from pathlib import Path
from typing import Any

import requests

# ---------------------------------------------------------------------------
# Reproducibility Configuration
# ---------------------------------------------------------------------------
API_URL = "https://en.wikipedia.org/w/api.php"
USER_AGENT = (
    "MA301-StatCCP-WikipediaStudy/1.0 "
    "(Academic Course Project, NIIT BSCS; contact: f2025cs006@niit.edu.pk)"
)
SOURCE_LIST_PAGE = "Wikipedia:Vital articles/Level/3"
RANDOM_SEED = 42
SAMPLE_SIZE = 100

# Fixed 30-day UTC window anchored to collection date (26 Dec 2026, 12:00 UTC)
WINDOW_END_UTC = "2026-12-26T12:00:00Z"
WINDOW_START_UTC = "2026-11-26T12:00:00Z"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CSV_PATH = DATA_DIR / "wikipedia_vital100_raw.csv"
META_PATH = DATA_DIR / "collection_metadata.json"

REVERT_ACTION_TAGS = {"mw-undo", "mw-rollback", "mw-manual-revert"}


def make_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    return session


def api_get(session: requests.Session, params: dict[str, Any]) -> dict[str, Any]:
    """Perform a polite MediaWiki API GET with automatic retry on transient errors."""
    full_params = {"format": "json", "formatversion": "2", **params}
    for attempt in range(4):
        try:
            resp = session.get(API_URL, params=full_params, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            if attempt == 3:
                raise
            wait_s = 1.5 * (attempt + 1)
            print(f"  [retry {attempt+1}] {exc} — sleeping {wait_s:.1f}s")
            time.sleep(wait_s)
    raise RuntimeError("Unreachable")


def fetch_vital_level3_pool(session: requests.Session) -> list[str]:
    """Fetch all mainspace (ns=0) article titles linked from Vital Articles Level 3."""
    titles: set[str] = set()
    params: dict[str, Any] = {
        "action": "query",
        "titles": SOURCE_LIST_PAGE,
        "redirects": 1,
        "prop": "links",
        "plnamespace": 0,
        "pllimit": "max",
    }
    while True:
        data = api_get(session, params)
        pages = data.get("query", {}).get("pages", [])
        for page in pages:
            for link in page.get("links", []):
                title = link.get("title", "")
                if title:
                    titles.add(title)
        if "continue" in data:
            params.update(data["continue"])
        else:
            break
    # Sort deterministically before seeding so the frame order never varies
    return sorted(titles)


def fetch_page_metadata_batch(
    session: requests.Session, titles: list[str]
) -> dict[str, dict[str, Any]]:
    """Fetch canonical pageid, title, byte length, and edit-protection status in batches of 50."""
    resolved: dict[str, dict[str, Any]] = {}
    for i in range(0, len(titles), 50):
        chunk = titles[i : i + 50]
        data = api_get(
            session,
            {
                "action": "query",
                "titles": "|".join(chunk),
                "redirects": 1,
                "prop": "info",
                "inprop": "protection",
            },
        )
        for page in data.get("query", {}).get("pages", []):
            if page.get("missing") or page.get("ns", -1) != 0:
                continue
            pid = int(page["pageid"])
            title = page["title"]
            length_bytes = int(page.get("length", 0))
            edit_prot = [
                p for p in page.get("protection", []) if p.get("type") == "edit"
            ]
            if edit_prot:
                # Choose highest restriction if multiple apply
                rank_order = {"autoconfirmed": 1, "extendedconfirmed": 2, "sysop": 3}
                best = max(
                    edit_prot, key=lambda x: rank_order.get(x.get("level", ""), 0)
                )
                prot_level = best.get("level", "protected")
                prot_expiry = best.get("expiry", "")
                is_protected = 1
            else:
                prot_level = "unprotected"
                prot_expiry = "none"
                is_protected = 0

            resolved[title] = {
                "pageid": pid,
                "title": title,
                "article_size_bytes": length_bytes,
                "article_size_kb": round(length_bytes / 1024.0, 2),
                "is_protected": is_protected,
                "protection_level": prot_level,
                "protection_expiry": prot_expiry,
            }
        time.sleep(0.15)
    return resolved


def fetch_30d_revisions(session: requests.Session, pageid: int) -> list[dict[str, Any]]:
    """Fetch ALL revisions for a single article inside the fixed 30-day UTC window."""
    revs: list[dict[str, Any]] = []
    params: dict[str, Any] = {
        "action": "query",
        "pageids": str(pageid),
        "prop": "revisions",
        "rvprop": "ids|timestamp|user|userid|flags|tags|size|comment",
        "rvstart": WINDOW_END_UTC,
        "rvend": WINDOW_START_UTC,
        "rvlimit": "max",
    }
    while True:
        data = api_get(session, params)
        pages = data.get("query", {}).get("pages", [])
        if pages:
            revs.extend(pages[0].get("revisions", []))
        if "continue" in data:
            params.update(data["continue"])
            time.sleep(0.05)
        else:
            break
    return revs


def is_unregistered_edit(rev: dict[str, Any]) -> bool:
    """Detect unregistered (legacy IP anon or 2025+ MediaWiki temporary account) edits."""
    if rev.get("anon") or rev.get("temp"):
        return True
    user = str(rev.get("user", ""))
    if user.startswith("~20"):  # MediaWiki temporary accounts format e.g. ~2026-12345
        return True
    if rev.get("userid", -1) == 0:
        return True
    return False


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    session = make_session()

    print(f"[1/4] Fetching population frame from '{SOURCE_LIST_PAGE}'...")
    pool = fetch_vital_level3_pool(session)
    pop_n = len(pool)
    print(f"      Found N = {pop_n} unique mainspace articles in Level-3 Vital Articles.")

    print(f"[2/4] Sampling without replacement (seed={RANDOM_SEED}, target n={SAMPLE_SIZE})...")
    rng = random.Random(RANDOM_SEED)
    # Shuffle deterministically so we can skip any missing/duplicate redirect cleanly
    shuffled = pool[:]
    rng.shuffle(shuffled)

    # Resolve first 120 candidates to guarantee >= 100 distinct valid canonical articles
    meta_map = fetch_page_metadata_batch(session, shuffled[:120])
    selected: list[dict[str, Any]] = []
    seen_pids: set[int] = set()
    for title in shuffled[:120]:
        # Match either direct title or check canonical pool
        if title in meta_map and meta_map[title]["pageid"] not in seen_pids:
            seen_pids.add(meta_map[title]["pageid"])
            selected.append(meta_map[title])
            if len(selected) == SAMPLE_SIZE:
                break

    if len(selected) < SAMPLE_SIZE:
        for info in meta_map.values():
            if info["pageid"] not in seen_pids:
                seen_pids.add(info["pageid"])
                selected.append(info)
                if len(selected) == SAMPLE_SIZE:
                    break

    assert len(selected) == SAMPLE_SIZE, f"Expected {SAMPLE_SIZE}, got {len(selected)}"
    print(f"      Selected exactly n = {len(selected)} valid mainspace articles.")

    print(
        f"[3/4] Collecting 30-day revision logs ({WINDOW_START_UTC} to {WINDOW_END_UTC})..."
    )
    rows: list[dict[str, Any]] = []
    for idx, art in enumerate(selected, start=1):
        revs = fetch_30d_revisions(session, art["pageid"])
        edits_30d = len(revs)
        unique_editors = len({str(r.get("user", "")) for r in revs if r.get("user")})
        anon_temp_edits = sum(1 for r in revs if is_unregistered_edit(r))
        reverted_edits = sum(
            1 for r in revs if "mw-reverted" in set(r.get("tags", []))
        )
        revert_actions = sum(
            1
            for r in revs
            if (set(r.get("tags", [])) & REVERT_ACTION_TAGS)
            or "reverted" in str(r.get("comment", "")).lower()
            or "undid revision" in str(r.get("comment", "")).lower()
        )
        undone_or_revert = sum(
            1
            for r in revs
            if ("mw-reverted" in set(r.get("tags", [])))
            or (set(r.get("tags", [])) & REVERT_ACTION_TAGS)
        )
        minor_edits = sum(1 for r in revs if r.get("minor"))

        row = {
            "sample_id": idx,
            "pageid": art["pageid"],
            "title": art["title"],
            "article_size_bytes": art["article_size_bytes"],
            "article_size_kb": art["article_size_kb"],
            "edits_30d": edits_30d,
            "unique_editors_30d": unique_editors,
            "anon_temp_edits_30d": anon_temp_edits,
            "reverted_edits_30d": reverted_edits,
            "revert_actions_30d": revert_actions,
            "revert_involved_edits_30d": undone_or_revert,
            "minor_edits_30d": minor_edits,
            "is_protected": art["is_protected"],
            "protection_level": art["protection_level"],
            "protection_expiry": art["protection_expiry"],
            "edits_per_day": round(edits_30d / 30.0, 4),
            "anon_share_pct": round(100.0 * anon_temp_edits / edits_30d, 2)
            if edits_30d > 0
            else 0.0,
            "reverted_share_pct": round(100.0 * reverted_edits / edits_30d, 2)
            if edits_30d > 0
            else 0.0,
        }
        rows.append(row)
        if idx % 20 == 0 or idx == SAMPLE_SIZE:
            print(
                f"      Progress: {idx:3d}/{SAMPLE_SIZE} | latest='{art['title']}' "
                f"(size={art['article_size_kb']} KB, edits_30d={edits_30d}, prot={art['protection_level']})"
            )
        time.sleep(0.05)

    print(f"[4/4] Writing CSV and metadata...")
    fieldnames = list(rows[0].keys())
    with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    metadata = {
        "source_api": API_URL,
        "source_frame_page": SOURCE_LIST_PAGE,
        "population_N": pop_n,
        "sample_n": len(rows),
        "sampling_fraction_n_over_N": round(len(rows) / pop_n, 6),
        "fpc_applicable_gt_0_05": (len(rows) / pop_n) > 0.05,
        "random_seed": RANDOM_SEED,
        "window_start_utc": WINDOW_START_UTC,
        "window_end_utc": WINDOW_END_UTC,
        "window_days": 30,
        "collected_at_utc": dt.datetime.now(dt.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        ),
        "columns": fieldnames,
    }
    META_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    # Quick summary stdout
    edits_list = [r["edits_30d"] for r in rows]
    sizes_list = [r["article_size_kb"] for r in rows]
    prot_count = sum(r["is_protected"] for r in rows)
    print("\n=== COLLECTION COMPLETE ===")
    print(f"Saved CSV      : {CSV_PATH}")
    print(f"Saved Metadata : {META_PATH}")
    print(f"Population N   : {pop_n} | Sample n = {len(rows)} (n/N = {len(rows)/pop_n:.3%})")
    print(
        f"Article Size   : min={min(sizes_list):.1f} KB, max={max(sizes_list):.1f} KB, "
        f"mean={sum(sizes_list)/len(sizes_list):.1f} KB"
    )
    print(
        f"Edits (30d)    : min={min(edits_list)}, max={max(edits_list)}, "
        f"mean={sum(edits_list)/len(edits_list):.2f}, zeros={edits_list.count(0)}"
    )
    print(
        f"Protection     : protected={prot_count}, open={len(rows)-prot_count}"
    )
    print(
        f"Total Anon/Temp: {sum(r['anon_temp_edits_30d'] for r in rows)} | "
        f"Total Reverted: {sum(r['reverted_edits_30d'] for r in rows)} | "
        f"Total Revert Actions: {sum(r['revert_actions_30d'] for r in rows)}"
    )


if __name__ == "__main__":
    main()
