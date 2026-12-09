"""Fetch the three live sources. Every failure raises SourceError; nothing falls back to old or sample data."""

from __future__ import annotations

import csv
import io
import time
from datetime import date, timedelta
from urllib.parse import quote

import requests

ARCHIVE_URL = "https://korawitjung.github.io/ai-news-archive-site/api/links.json"
TRENDS_URL = "https://raw.githubusercontent.com/KorawitJung/thai-trends-dashboard/main/data/rss_history.csv"
WIKI_API = "https://{lang}.wikipedia.org/w/api.php"
PAGEVIEWS = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
             "{lang}.wikipedia/all-access/user/{title}/daily/{start}/{end}")
HEADERS = {"User-Agent": "ai-tool-radar/1.0 (static dashboard built by GitHub Actions)"}
TIMEOUT = 30
MAX_ARCHIVE_AGE_DAYS = 3
RETRIES = 4          # Wikimedia answers 429 when a client asks too fast
PAUSE = 0.5          # seconds between Wikimedia calls
sleep = time.sleep   # tests replace this


class SourceError(RuntimeError):
    pass


def _get(session, url, **params):
    """GET with retries on 429 and 5xx. The last answer is returned whatever its status."""
    for attempt in range(RETRIES):
        try:
            response = session.get(url, params=params or None, headers=HEADERS, timeout=TIMEOUT)
        except requests.RequestException as exc:
            if attempt == RETRIES - 1:
                raise SourceError(f"{url}: {exc}") from exc
            sleep(2 ** attempt)
            continue
        if response.status_code != 429 and response.status_code < 500:
            return response
        if attempt < RETRIES - 1:
            wait = getattr(response, "headers", {}).get("Retry-After", "")
            sleep(min(int(wait), 60) if wait.isdigit() else 2 ** (attempt + 1))
    return response


def _json(session, url, **params):
    response = _get(session, url, **params)
    if response.status_code != 200:
        raise SourceError(f"{url} answered HTTP {response.status_code}")
    try:
        return response.json()
    except ValueError as exc:
        raise SourceError(f"{url} did not return JSON") from exc


def fetch_headlines(session, today: date) -> list[dict]:
    """Every headline the news archive kept, deduplicated by URL."""
    links = _json(session, ARCHIVE_URL).get("links")
    if not links:
        raise SourceError("The news archive returned no headlines.")
    seen, out = set(), []
    for link in links:
        url, title, day = link.get("url"), link.get("title"), link.get("date")
        if not (url and title and day) or url in seen:
            continue
        seen.add(url)
        out.append({"url": url, "title": title, "date": day, "source": link.get("source") or "",
                    "coverage": max(int(link.get("coverage") or 1), 1)})
    newest = max(date.fromisoformat(h["date"]) for h in out)
    if (today - newest).days > MAX_ARCHIVE_AGE_DAYS:
        raise SourceError(f"The news archive's newest day is {newest}, more than "
                          f"{MAX_ARCHIVE_AGE_DAYS} days old. Not publishing stale mentions.")
    return out


def resolve_articles(session, titles: list[str]) -> dict[str, dict]:
    """Map each English article title to its canonical title and its Thai article, if any.

    Missing articles map to {"en": None, "th": None}. A redirect to a section of another
    article (Wikipedia's way of saying "no article of its own") sets "section" to that target.
    """
    result: dict[str, dict] = {}
    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        data = _json(session, WIKI_API.format(lang="en"), action="query", format="json",
                     formatversion="2", redirects="1", prop="langlinks", lllang="th",
                     lllimit="max", titles="|".join(batch))
        query = data.get("query", {})
        rename, fragment = {}, {}
        for step in query.get("normalized", []) + query.get("redirects", []):
            rename[step["from"]] = step["to"]
            if step.get("tofragment"):
                fragment[step["from"]] = f'{step["to"]}#{step["tofragment"]}'
        
        pages = {p["title"]: p for p in query.get("pages", [])}
        for title in batch:
            final, section = title, None
            for _ in range(5):
                if final not in rename:
                    break
                section = section or fragment.get(final)
                final = rename[final]
            page = pages.get(final)
            if not page or page.get("missing") or page.get("invalid"):
                result[title] = {"en": None, "th": None}
                continue
            th = next((l["title"] for l in page.get("langlinks", []) if l.get("lang") == "th"), None)
            result[title] = {"en": page["title"], "th": th, "section": section}
    return result


def fetch_pageviews(session, lang: str, title: str, start: date, end: date) -> dict[str, int]:
    """Daily human pageviews. A 404 means the article had no recorded views, so it counts as zero."""
    sleep(PAUSE)
    url = PAGEVIEWS.format(lang=lang, title=quote(title.replace(" ", "_"), safe=""),
                           start=start.strftime("%Y%m%d"), end=end.strftime("%Y%m%d"))
    response = _get(session, url)
    if response.status_code == 404:
        return {}
    if response.status_code != 200:
        raise SourceError(f"Wikipedia pageviews for {lang}:{title} answered HTTP {response.status_code}")
    views = {}
    for item in response.json().get("items", []):
        ts = item["timestamp"]
        views[f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"] = int(item["views"])
    return views


def fetch_thai_trends(session) -> list[dict]:
    """Thailand's Google trending searches, as saved by thai-trends-dashboard."""
    response = _get(session, TRENDS_URL)
    if response.status_code != 200:
        raise SourceError(f"{TRENDS_URL} answered HTTP {response.status_code}")
    rows = []
    for row in csv.DictReader(io.StringIO(response.text)):
        if row.get("term") and row.get("fetched_at"):
            rows.append({"date": row["fetched_at"][:10], "term": row["term"],
                         "traffic": int(float(row.get("traffic") or 0))})
    if not rows:
        raise SourceError("The Thai trends file has no rows.")
    return rows


def day_range(end: date, days: int) -> list[str]:
    return [(end - timedelta(days=n)).isoformat() for n in range(days - 1, -1, -1)]
