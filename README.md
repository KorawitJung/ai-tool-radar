# AI Tool Radar

A daily ranking of AI tools for curious beginners, in Thai and English. Each tool gets a score from 0 to 100 from two open sources, plus a short review written with AI help and approved by a person.

## How the score works

| Part | Weight | Source |
|---|---|---|
| News | 50% | Headlines that name the tool in the last 7 days, from the [AI Daily news archive](https://korawitjung.github.io/ai-news-archive-site/) (`api/links.json`). A story carried by several outlets counts once per outlet. |
| Interest | 50% | Human pageviews of the tool's English and Thai Wikipedia articles over 7 days, from the Wikimedia Pageviews API. No key needed. |

Both parts are scaled against the top tool on a log scale. The arrow next to a rank compares with the same score for the 7 days before. A 🔥 badge means the tool's name appeared in Thailand's Google trending searches that week, from [thai-trends-dashboard](https://github.com/KorawitJung/thai-trends-dashboard)'s `data/rss_history.csv`.

## Files

| Path | What it is |
|---|---|
| `catalog/tools.yaml` | The tools: name, headline patterns, Wikipedia article, website, affiliate link, review. Edit this to add a tool. |
| `src/radar/sources.py` | Fetches the three sources. Any failure raises `SourceError`. |
| `src/radar/score.py` | Mentions, scores and ranks. No network. |
| `src/radar/build.py` | Writes `web/data/radar.json`. |
| `src/radar/offline.py` | Fake sources for tests and local previews. Its numbers are not real. |
| `web/` | The static page: `index.html`, `app.js`, `style.css`. No framework. |
| `.github/workflows/daily.yml` | Runs the tests, builds the data from live sources and publishes `web/` to GitHub Pages, daily at 07:30 Bangkok and on every push to `main`. |

## Reviews need approval

Reviews are drafted by AI, so the site shows a review only once `approved_on` has a date in `catalog/tools.yaml`. A tool without an approved review still appears in the ranking, with "review awaiting editor check".

## Affiliate links

Put a link in `affiliate_url` once you join a tool's programme. The page then shows a "ลองใช้ / Try it" button marked as a partner link, with `rel="sponsored nofollow"`, and a disclosure at the bottom. Affiliate links never affect the score.

## Run it locally

```bash
pip install -r requirements-dev.txt
pytest -q tests
python src/radar/build.py          # needs internet
cd web && python -m http.server    # open http://localhost:8000
```

## Publishing

GitHub Pages on a free account needs a public repository. Until this repo is public, the daily workflow still builds and checks the data but skips the deploy. To go live: Settings → General → Change visibility → Public, then Settings → Pages → Source: GitHub Actions, then run **Daily radar** from the Actions tab.
