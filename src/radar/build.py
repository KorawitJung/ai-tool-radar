"""Build web/data/radar.json from live sources.

    python src/radar/build.py            # live, for the deploy
    python src/radar/build.py --offline FIXTURE_DIR   # tests and local previews

Any source failure stops the build before anything is written.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from radar import score, sources  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "catalog" / "tools.yaml"
OUT = ROOT / "web" / "data" / "radar.json"
SPAN = 28  # days of history drawn in each sparkline
BANGKOK = timezone(timedelta(hours=7))
CATEGORIES = {"chat", "image", "video", "audio", "code", "work"}


def load_catalog(path: Path = CATALOG) -> list[dict]:
    tools = yaml.safe_load(path.read_text(encoding="utf-8"))
    ids = set()
    for t in tools:
        for key in ("id", "name", "category", "match", "wiki", "website"):
            if not t.get(key):
                raise SystemExit(f"catalog: {t.get('id', '?')} is missing {key}")
        if t["id"] in ids:
            raise SystemExit(f"catalog: duplicate id {t['id']}")
        if t["category"] not in CATEGORIES:
            raise SystemExit(f"catalog: {t['id']} has unknown category {t['category']}")
        ids.add(t["id"])
        score.compile_matchers(t)
    return tools


def approved_review(tool: dict) -> dict | None:
    """Only reviews a person approved are published."""
    review = tool.get("review") or {}
    if review.get("approved_on") and review.get("th") and review.get("en"):
        return {"th": review["th"].strip(), "en": review["en"].strip(),
                "approved_on": str(review["approved_on"])}
    return None


def build(session, tools: list[dict], today: date) -> dict:
    headlines = sources.fetch_headlines(session, today)
    trends = sources.fetch_thai_trends(session)
    articles = sources.resolve_articles(session, [t["wiki"] for t in tools])

    news_end = max(date.fromisoformat(h["date"]) for h in headlines)
    views_end = today - timedelta(days=2)  # Wikimedia publishes a day's views about a day later
    news_days = sources.day_range(news_end, SPAN)
    view_days = sources.day_range(views_end, SPAN)
    trends_end = max(date.fromisoformat(t["date"]) for t in trends)
    trend_days = set(sources.day_range(trends_end, score.WEEK))

    warnings, rows, owner = [], [], {}
    for tool in tools:
        matchers = score.compile_matchers(tool)
        mentions, hits = score.daily_mentions(matchers, headlines, news_days)
        art = dict(articles[tool["wiki"]])
        views = [0] * SPAN
        if art["en"] is None:
            warnings.append(f"{tool['id']}: no English Wikipedia article named '{tool['wiki']}', views count as 0")
        elif art.get("section"):
            warnings.append(f"{tool['id']}: '{tool['wiki']}' is only a section of {art['section']}, views count as 0")
            art = {"en": None, "th": None}
        elif art["en"] in owner:
            warnings.append(f"{tool['id']}: '{tool['wiki']}' is the same article as {owner[art['en']]}'s, views count as 0")
            art = {"en": None, "th": None}
        else:
            owner[art["en"]] = tool["id"]
            for lang in ("en", "th"):
                if art[lang]:
                    got = sources.fetch_pageviews(session, lang, art[lang],
                                                  views_end - timedelta(days=SPAN - 1), views_end)
                    views = [v + got.get(d, 0) for v, d in zip(views, view_days)]
        rows.append({"tool": tool, "mentions": mentions, "views": views, "hits": hits,
                     "thai_trends": score.trending_terms(tool, trends, trend_days), "wiki": art})

    w = score.WEEK
    now = score.scores([sum(r["mentions"][-w:]) for r in rows], [sum(r["views"][-w:]) for r in rows])
    before = score.scores([sum(r["mentions"][-2 * w:-w]) for r in rows],
                          [sum(r["views"][-2 * w:-w]) for r in rows])
    rank_now, rank_before = score.ranks(now), score.ranks(before)

    out_tools = []
    for r, s, rk, rb in zip(rows, now, rank_now, rank_before):
        t = r["tool"]
        out_tools.append({
            "id": t["id"], "name": t["name"], "maker": t.get("maker", ""), "category": t["category"],
            "website": t["website"], "affiliate_url": t.get("affiliate_url") or "",
            "score": s, "rank": rk, "rank_change": rb - rk,
            "mentions_7d": sum(r["mentions"][-w:]), "mentions_prev_7d": sum(r["mentions"][-2 * w:-w]),
            "views_7d": sum(r["views"][-w:]), "views_prev_7d": sum(r["views"][-2 * w:-w]),
            "mentions_daily": r["mentions"], "views_daily": r["views"],
            "thai_trends": r["thai_trends"],
            "headlines": [{k: h[k] for k in ("title", "url", "source", "date")} for h in r["hits"][:3]],
            "wiki_en": r["wiki"]["en"], "wiki_th": r["wiki"]["th"],
            "review": approved_review(t),
        })
    out_tools.sort(key=lambda x: (x["rank"], -x["views_7d"], x["name"]))
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "news_days": news_days, "view_days": view_days,
        "sources": {"news_latest": news_end.isoformat(), "views_latest": views_end.isoformat(),
                    "thai_trends_latest": trends_end.isoformat()},
        "warnings": warnings,
        "tools": out_tools,
    }


def write(data: dict, path: Path = OUT) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", type=Path, help="read sources from this fixture folder instead")
    parser.add_argument("--today", type=date.fromisoformat, default=datetime.now(BANGKOK).date())
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    if args.offline:
        from radar.offline import FixtureSession
        session = FixtureSession(args.offline)
    else:
        import requests
        session = requests.Session()
    try:
        data = build(session, load_catalog(), args.today)
    except sources.SourceError as exc:
        print(f"::error::Source failed, nothing written: {exc}", file=sys.stderr)
        return 1
    for w in data["warnings"]:
        print(f"::warning::{w}")
    write(data, args.out)
    print(f"Wrote {args.out} with {len(data['tools'])} tools")
    return 0


if __name__ == "__main__":
    sys.exit(main())
