#!/usr/bin/env python3
"""knowledge_updater.py — Freedom to Operate (FTO) Analysis (idea 212).

Crawls patent-office resources and IP case-law summaries, appending dated,
deduplicated entries to SECOND-KNOWLEDGE-BRAIN.md.

Usage:
    python tools/knowledge_updater.py              # live crawl
    python tools/knowledge_updater.py --dry-run      # validate without network
    python tools/knowledge_updater.py --max-pages 5  # limit crawl depth
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BRAIN = Path(__file__).resolve().parent.parent / "SECOND-KNOWLEDGE-BRAIN.md"

SOURCES: dict[str, str] = {
    "uspto": "https://www.uspto.gov/patents/search",
    "uspto_news": "https://www.uspto.gov/about-us/newsroom/news",
    "espacenet": "https://worldwide.espacenet.com/",
    "epo_news": "https://www.epo.org/news-events/news.html",
    "patentscope": "https://patentscope.wipo.int/",
    "wipo_news": "https://www.wipo.int/wipo_magazine/en/",
    "wipo_handbook": "https://www.wipo.int/publications/en/",
    "cpc": "https://www.cooperativepatentclassification.org/",
}

FEEDS: dict[str, str] = {
    "uspto": "https://www.uspto.gov/feeds/press/press-releases",
    "epo": "https://www.epo.org/about-us/press/releases/rss.html",
    "wipo": "https://www.wipo.int/rss/wn_index.xml",
}

KEYWORDS: list[str] = [
    "freedom to operate", "fto", "infringement", "claim construction",
    "doctrine of equivalents", "patent landscape", "prior art", "design around",
    "cpc", "patent status", "invalidity", "patent search", "patent analytics",
]

DEFAULT_TIMEOUT = 20
DEFAULT_MAX_PAGES = 10
DEFAULT_MAX_PER_SOURCE = 20


try:
    import requests
    from bs4 import BeautifulSoup
    _HAS_REQUESTS_BS4 = True
except ImportError as _import_err:  # pragma: no cover
    requests = None  # type: ignore
    BeautifulSoup = None  # type: ignore
    _HAS_REQUESTS_BS4 = False
    logger.warning("Optional dependencies missing: %s. Install requirements.txt for live crawling.", _import_err)


try:
    import feedparser
    _HAS_FEEDPARSER = True
except ImportError:  # pragma: no cover
    feedparser = None  # type: ignore
    _HAS_FEEDPARSER = False


try:
    from dateutil.parser import parse as parse_date
except ImportError:  # pragma: no cover
    parse_date = None  # type: ignore


def _url_hash(url: str) -> str:
    """Stable 12-char SHA-256 hash of a normalized URL."""
    normalized = url.strip().lower().rstrip("/")
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:12]


def _existing_hashes(text: str) -> set[str]:
    return set(re.findall(r"<!--h:([0-9a-f]{12})-->", text))


def _extract_year(value: Any) -> int | None:
    """Extract a publication year from a date string, datetime, or None."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.year
    if isinstance(value, date) and not isinstance(value, datetime):
        return value.year
    text = str(value)
    m = re.search(r"(19|20)\d{2}", text)
    return int(m.group(0)) if m else None


def _score_entry(entry: dict[str, Any]) -> float:
    """Score an entry by keyword relevance and recency."""
    text = " ".join(str(entry.get(k, "")) for k in ("title", "summary", "source")).lower()
    keyword_hits = sum(1 for k in KEYWORDS if k in text)
    year = _extract_year(entry.get("published") or entry.get("updated") or entry.get("year"))
    recency = 1.0 if year and year >= date.today().year - 1 else 0.5
    return keyword_hits * recency


def _http_get(url: str, timeout: int = DEFAULT_TIMEOUT) -> str | None:
    """Fetch a URL with a browser-like User-Agent."""
    if requests is None:
        return None
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except Exception as exc:  # pragma: no cover - network failures are logged
        logger.debug("Failed to fetch %s: %s", url, exc)
        return None


def _parse_rss_feed(feed_url: str, source_label: str, max_entries: int) -> list[dict[str, Any]]:
    """Parse an RSS/Atom feed and return entry dicts."""
    if feedparser is None:
        return []
    try:
        parsed = feedparser.parse(feed_url)
    except Exception as exc:  # pragma: no cover
        logger.debug("Failed to parse feed %s: %s", feed_url, exc)
        return []

    entries: list[dict[str, Any]] = []
    for item in parsed.entries[:max_entries]:
        link = getattr(item, "link", "")
        if not link:
            continue
        title = getattr(item, "title", "(untitled)")
        summary = getattr(item, "summary", "")[:500]
        year = _extract_year(getattr(item, "published_parsed", None) or getattr(item, "updated_parsed", None))
        entries.append({
            "title": title,
            "source": source_label,
            "year": year or date.today().year,
            "url": link,
            "summary": summary,
        })
    return entries


def _parse_html_links(base_url: str, html: str, source_label: str, max_entries: int) -> list[dict[str, Any]]:
    """Parse an HTML page and return candidate article/news entries."""
    if BeautifulSoup is None:
        return []
    soup = BeautifulSoup(html, "lxml")
    entries: list[dict[str, Any]] = []
    seen = set()
    for tag in soup.find_all("a", href=True):
        href = tag["href"]
        absolute = urljoin(base_url, href)
        parsed = urlparse(absolute)
        if parsed.scheme not in ("http", "https"):
            continue
        if _url_hash(absolute) in seen:
            continue
        seen.add(_url_hash(absolute))
        title = (tag.get_text(strip=True) or tag.get("title", "") or "(untitled)")[:200]
        if not title or title.lower() in ("read more", "link", "click here", "home"):
            continue
        # Only keep links whose text or URL looks relevant.
        combined = f"{title} {absolute}".lower()
        if not any(k in combined for k in KEYWORDS):
            continue
        entries.append({
            "title": title,
            "source": source_label,
            "year": date.today().year,
            "url": absolute,
            "summary": "",
        })
        if len(entries) >= max_entries:
            break
    return entries


def fetch_entries(max_pages: int = DEFAULT_MAX_PAGES, max_per_source: int = DEFAULT_MAX_PER_SOURCE) -> list[dict[str, Any]]:
    """Fetch and merge candidate entries from feeds and HTML sources.

    If optional network libraries are missing, returns an empty list and logs
    a warning. This function performs real network I/O when dependencies are
    installed.
    """
    if not _HAS_REQUESTS_BS4:
        logger.warning("Live crawling disabled: install requirements.txt dependencies.")
        return []

    collected: list[dict[str, Any]] = []

    # 1. Feeds
    for label, feed_url in FEEDS.items():
        logger.info("Fetching feed: %s", feed_url)
        entries = _parse_rss_feed(feed_url, label, max_per_source)
        collected.extend(entries)

    # 2. HTML pages
    pages_to_visit = list(SOURCES.values())[:max_pages]
    for source_label, page_url in zip(SOURCES.keys(), pages_to_visit):
        logger.info("Fetching page: %s", page_url)
        html = _http_get(page_url)
        if not html:
            continue
        entries = _parse_html_links(page_url, html, source_label, max_per_source)
        collected.extend(entries)

    # Deduplicate by URL hash, keep highest score.
    by_hash: dict[str, dict[str, Any]] = {}
    for entry in collected:
        h = _url_hash(entry.get("url", ""))
        if h not in by_hash or _score_entry(entry) > _score_entry(by_hash[h]):
            by_hash[h] = entry

    scored = sorted(by_hash.values(), key=_score_entry, reverse=True)
    logger.info("Collected %d unique candidate entries.", len(scored))
    return scored


def append_entries(entries: list[dict[str, Any]], brain_path: Path | None = None) -> int:
    """Append dated, deduplicated entries to SECOND-KNOWLEDGE-BRAIN.md."""
    brain = brain_path or BRAIN
    if not brain.exists():
        logger.error("Brain file not found: %s", brain)
        return 0

    text = brain.read_text(encoding="utf-8")
    seen = _existing_hashes(text)
    lines: list[str] = []
    added = 0

    for entry in entries:
        url = entry.get("url", "")
        if not url:
            continue
        h = _url_hash(url)
        if h in seen:
            continue
        title = entry.get("title", "(untitled)").replace("\n", " ")
        source = entry.get("source", "?")
        year = entry.get("year", "?")
        summary = entry.get("summary", "")
        line = f"- {date.today().isoformat()} — {title} ({source}, {year}) {url} <!--h:{h}-->"
        if summary:
            line += f"\n  - {summary}"
        lines.append(line)
        seen.add(h)
        added += 1

    if added:
        new_text = text.rstrip() + "\n" + "\n".join(lines) + "\n"
        brain.write_text(new_text, encoding="utf-8")
        logger.info("Appended %d entries to %s", added, brain.name)
    else:
        logger.info("No new entries to append.")
    return added


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update SECOND-KNOWLEDGE-BRAIN.md from patent-office sources.")
    parser.add_argument("--dry-run", action="store_true", help="Collect entries but do not write to brain file.")
    parser.add_argument("--brain", type=Path, default=BRAIN, help="Path to SECOND-KNOWLEDGE-BRAIN.md")
    parser.add_argument("--max-pages", type=int, default=DEFAULT_MAX_PAGES, help="Maximum HTML sources to visit")
    parser.add_argument("--max-per-source", type=int, default=DEFAULT_MAX_PER_SOURCE, help="Maximum entries per source")
    parser.add_argument("--output-json", action="store_true", help="Emit collected entries as JSON to stdout")
    parser.add_argument("--offline", action="store_true", help="Skip network calls; verify brain file and dependencies only")
    args = parser.parse_args(argv)

    if args.offline:
        logger.info("Offline mode: no network calls.")
        print(f"[212] offline check OK: brain={args.brain.exists()}, deps={_HAS_REQUESTS_BS4 and _HAS_FEEDPARSER}")
        return 0
    entries = fetch_entries(max_pages=args.max_pages, max_per_source=args.max_per_source)

    if args.output_json:
        print(json.dumps(entries, indent=2, default=str))
        return 0

    if args.dry_run:
        logger.info("Dry run: would append %d entries.", len(entries))
        for entry in entries[:10]:
            logger.info("  - %s", entry.get("title"))
        return 0

    appended = append_entries(entries, brain_path=args.brain)
    print(f"[212] appended {appended} entries to {args.brain.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
