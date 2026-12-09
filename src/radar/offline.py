"""A stand-in for requests.Session that answers from a fixture folder. For tests and local previews only:
the deploy never uses it, and its numbers are not real.

Folder layout:
  links.json         the archive's api/links.json
  rss_history.csv    thai-trends-dashboard's data/rss_history.csv
  wiki.json          optional {"missing": [en titles], "th": {en title: th title},
                     "redirect": {title: "Target" or "Target#Section"}, "fail": bool}
  pageviews.json     optional {"en:Title": daily base views}; absent titles answer 404
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import unquote

from radar import sources


class _Response:
    def __init__(self, status: int, body: str = ""):
        self.status_code, self.text, self.headers = status, body, {}

    def json(self):
        return json.loads(self.text)


class FixtureSession:
    def __init__(self, folder: Path):
        self.folder = Path(folder)
        wiki = self.folder / "wiki.json"
        self.wiki = json.loads(wiki.read_text(encoding="utf-8")) if wiki.exists() else {}
        views = self.folder / "pageviews.json"
        self.views = json.loads(views.read_text(encoding="utf-8")) if views.exists() else {}

    def _file(self, name):
        path = self.folder / name
        return _Response(200, path.read_text(encoding="utf-8")) if path.exists() else _Response(503)

    def get(self, url, params=None, headers=None, timeout=None):
        if url == sources.ARCHIVE_URL:
            return self._file("links.json")
        if url == sources.TRENDS_URL:
            return self._file("rss_history.csv")
        if url.endswith("wikipedia.org/w/api.php"):
            if self.wiki.get("fail"):
                return _Response(500)
            pages, redirects = [], []
            for title in params["titles"].split("|"):
                if title in self.wiki.get("redirect", {}):
                    target, _, frag = self.wiki["redirect"][title].partition("#")
                    redirects.append({"from": title, "to": target, "tofragment": frag} if frag else {"from": title, "to": target})
                    title = target
                if title in self.wiki.get("missing", []):
                    pages.append({"title": title, "missing": True})
                    continue
                page = {"title": title}
                if title in self.wiki.get("th", {}):
                    page["langlinks"] = [{"lang": "th", "title": self.wiki["th"][title]}]
                pages.append(page)
            return _Response(200, json.dumps({"query": {"pages": pages, "redirects": redirects}}))
        if "/pageviews/per-article/" in url:
            parts = url.split("/")
            lang = parts[parts.index("per-article") + 1].split(".")[0]
            title = unquote(parts[parts.index("user") + 1]).replace("_", " ")
            base = self.views.get(f"{lang}:{title}")
            if base is None:
                return _Response(404)
            start = datetime.strptime(parts[-2], "%Y%m%d")
            end = datetime.strptime(parts[-1], "%Y%m%d")
            items, day, n = [], start, 0
            while day <= end:
                wobble = 1 + 0.25 * ((n * 7 + len(title)) % 5 - 2) / 2 + 0.02 * n
                items.append({"timestamp": day.strftime("%Y%m%d00"), "views": int(base * wobble)})
                day += timedelta(days=1)
                n += 1
            return _Response(200, json.dumps({"items": items}))
        raise AssertionError(f"offline session has no answer for {url}")
