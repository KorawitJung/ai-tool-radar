import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from radar import build, score, sources  # noqa: E402
from radar.offline import FixtureSession  # noqa: E402

TODAY = date(2026, 12, 9)


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(sources, "sleep", lambda s: None)


def make_fixture(folder: Path, *, newest=TODAY, missing=(), wiki_fail=False, trends=True, redirect=None):
    def day(n):
        return (newest - timedelta(days=n)).isoformat()
    links = [
        {"url": "u1", "title": "OpenAI updates ChatGPT", "date": day(0), "coverage": 3, "source": "A"},
        {"url": "u1", "title": "OpenAI updates ChatGPT", "date": day(0), "coverage": 3, "source": "A"},
        {"url": "u2", "title": "GitHub Copilot gets agents", "date": day(1), "coverage": 1, "source": "B"},
        {"url": "u3", "title": "Claude Code ships plugins", "date": day(2), "coverage": 1, "source": "C"},
        {"url": "u4", "title": "ChatGPT outage", "date": day(9), "coverage": 1, "source": "D"},
        {"url": "u5", "title": "Move the cursor faster", "date": day(1), "coverage": 1, "source": "E"},
    ]
    (folder / "links.json").write_text(json.dumps({"links": links}), encoding="utf-8")
    if trends:
        (folder / "rss_history.csv").write_text(
            '"fetched_at","rank","term","traffic_text","traffic","news_title","news_url"\n'
            f'"{day(1)}T09:00:00Z",1,"chatgpt","1000+",1e+03,"x","y"\n', encoding="utf-8")
    (folder / "wiki.json").write_text(json.dumps({"missing": list(missing), "fail": wiki_fail, "redirect": redirect or {},
                                                  "th": {"ChatGPT": "แชตจีพีที"}}), encoding="utf-8")
    (folder / "pageviews.json").write_text(json.dumps({"en:ChatGPT": 1000, "th:แชตจีพีที": 50,
                                                       "en:Claude Code": 100}), encoding="utf-8")
    return folder


def run(folder, tools=None):
    return build.build(FixtureSession(folder), tools or build.load_catalog(), TODAY)


def by_id(data):
    return {t["id"]: t for t in data["tools"]}


def test_catalog_loads_and_every_tool_has_review_drafts_in_both_languages():
    tools = build.load_catalog()
    assert len(tools) >= 20
    for t in tools:
        assert t["review"]["th"].strip() and t["review"]["en"].strip(), t["id"]


def test_mentions_dedupe_weight_by_coverage_and_respect_exclusions(tmp_path):
    tools = by_id(run(make_fixture(tmp_path)))
    assert tools["chatgpt"]["mentions_7d"] == 3          # duplicate URL counted once, coverage 3
    assert tools["chatgpt"]["mentions_prev_7d"] == 1
    assert tools["github-copilot"]["mentions_7d"] == 1
    assert tools["copilot"]["mentions_7d"] == 0          # "GitHub Copilot" is not Microsoft Copilot
    assert tools["claude-code"]["mentions_7d"] == 1
    assert tools["claude"]["mentions_7d"] == 0           # "Claude Code" is not Claude
    assert tools["cursor"]["mentions_7d"] == 0           # lowercase "cursor" is not the editor


def test_views_add_english_and_thai_and_thai_trends_match(tmp_path):
    t = by_id(run(make_fixture(tmp_path)))["chatgpt"]
    assert t["wiki_th"] == "แชตจีพีที"
    assert t["views_7d"] > 7 * 1000
    assert t["thai_trends"] == ["chatgpt"]
    assert t["rank"] == 1


def test_a_missing_wikipedia_article_is_a_warning_not_a_crash(tmp_path):
    data = run(make_fixture(tmp_path, missing=["Claude Code"]))
    assert any(w.startswith("claude-code:") for w in data["warnings"])
    assert by_id(data)["claude-code"]["views_7d"] == 0


@pytest.mark.parametrize("kwargs", [{"wiki_fail": True}, {"trends": False}, {"newest": TODAY - timedelta(days=5)}])
def test_a_failing_or_stale_source_writes_nothing(tmp_path, kwargs):
    folder = tmp_path / "fx"
    folder.mkdir()
    make_fixture(folder, **kwargs)
    out = tmp_path / "radar.json"
    assert build.main(["--offline", str(folder), "--today", TODAY.isoformat(), "--out", str(out)]) == 1
    assert not out.exists()


def test_a_redirect_to_a_section_or_to_another_tools_article_counts_no_views(tmp_path):
    data = run(make_fixture(tmp_path, redirect={"Claude Code": "Claude (language model)#Claude Code",
                                                "Nano Banana": "Gemini (chatbot)"}))
    tools = by_id(data)
    assert tools["claude-code"]["views_7d"] == 0 and tools["claude-code"]["wiki_en"] is None
    assert tools["nano-banana"]["views_7d"] == 0 and tools["nano-banana"]["wiki_en"] is None
    assert any("section of Claude (language model)#Claude Code" in w for w in data["warnings"])
    assert any("same article as gemini" in w for w in data["warnings"])


def test_only_approved_reviews_are_published(tmp_path):
    tools = build.load_catalog()
    tools[0] = {**tools[0], "review": {**tools[0]["review"], "approved_on": "2026-12-10"}}
    published = {t["id"]: t["review"] for t in run(make_fixture(tmp_path), tools)["tools"]}
    assert published[tools[0]["id"]]["approved_on"] == "2026-12-10"
    assert all(published[t["id"]] is None for t in tools[1:] if not t["review"].get("approved_on"))


def test_equal_scores_share_a_rank():
    assert score.ranks([90, 50, 50, 10]) == [1, 2, 2, 4]


def test_scores_use_a_log_scale_against_the_top_tool():
    s = score.scores([100, 10, 0], [1_000_000, 10_000, 0])
    assert s[0] == 100 and 40 < s[1] < 70 and s[2] == 0


def test_offline_build_writes_the_shape_the_page_reads(tmp_path):
    out = tmp_path / "radar.json"
    assert build.main(["--offline", str(make_fixture(tmp_path)), "--today", TODAY.isoformat(), "--out", str(out)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert {"generated_at", "sources", "tools", "warnings"} <= data.keys()
    page_fields = {"id", "name", "maker", "category", "website", "affiliate_url", "score", "rank", "rank_change",
                   "mentions_7d", "mentions_prev_7d", "views_7d", "views_prev_7d", "mentions_daily",
                   "views_daily", "thai_trends", "headlines", "review", "wiki_en"}
    for t in data["tools"]:
        assert page_fields <= t.keys()
        assert len(t["views_daily"]) == len(t["mentions_daily"]) == build.SPAN
    app = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
    for field in page_fields - {"id", "name", "maker", "category", "website", "review"}:
        assert field in app, f"app.js never reads {field}"


class Flaky:
    """Answers 429 a few times, then 200."""
    def __init__(self, fails):
        self.fails, self.calls = fails, 0

    def get(self, url, params=None, headers=None, timeout=None):
        from radar.offline import _Response
        self.calls += 1
        if self.calls <= self.fails:
            r = _Response(429)
            r.headers = {"Retry-After": "1"}
            return r
        return _Response(200, json.dumps({"items": [{"timestamp": "2026120700", "views": 5}]}))


def test_rate_limits_are_retried_then_reported():
    ok = Flaky(fails=sources.RETRIES - 1)
    assert sources.fetch_pageviews(ok, "en", "X", TODAY, TODAY) == {"2026-12-07": 5}
    with pytest.raises(sources.SourceError, match="429"):
        sources.fetch_pageviews(Flaky(fails=sources.RETRIES), "en", "X", TODAY, TODAY)
