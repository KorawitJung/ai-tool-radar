"""Turn raw mentions and pageviews into the ranking. Pure functions, no network."""

from __future__ import annotations

import math
import re

WEEK = 7


def compile_matchers(tool: dict) -> list[re.Pattern]:
    flags = re.IGNORECASE if tool.get("match_ignore_case") else 0
    return [re.compile(p, flags) for p in tool["match"]]


def matches(matchers, text: str) -> bool:
    return any(m.search(text) for m in matchers)


def daily_mentions(matchers, headlines: list[dict], days: list[str]) -> tuple[list[int], list[dict]]:
    """Coverage-weighted headline count per day, and the matching headlines newest first."""
    wanted = set(days)
    per_day = dict.fromkeys(days, 0)
    hits = []
    for h in headlines:
        if h["date"] in wanted and matches(matchers, h["title"]):
            per_day[h["date"]] += h["coverage"]
            hits.append(h)
    hits.sort(key=lambda h: h["date"], reverse=True)
    return [per_day[d] for d in days], hits


def _share(value: float, top: float) -> float:
    return math.log1p(value) / math.log1p(top) if top > 0 else 0.0


def scores(mentions: list[float], views: list[float]) -> list[int]:
    """0-100: half from news mentions, half from Wikipedia views, both on a log scale
    against the busiest tool, so one giant doesn't flatten everyone else."""
    top_m, top_v = max(mentions, default=0), max(views, default=0)
    return [round(100 * (0.5 * _share(m, top_m) + 0.5 * _share(v, top_v)))
            for m, v in zip(mentions, views)]


def ranks(values: list[int]) -> list[int]:
    """Competition ranking: equal scores share a place (1, 2, 2, 4)."""
    return [1 + sum(other > v for other in values) for v in values]


def trending_terms(tool: dict, trends: list[dict], days: set[str]) -> list[str]:
    """Search terms are typed in lowercase, so these always ignore case."""
    loose = [re.compile(p, re.IGNORECASE) for p in tool["match"]]
    terms = {t["term"] for t in trends if t["date"] in days and matches(loose, t["term"])}
    return sorted(terms)
