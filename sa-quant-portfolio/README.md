# Seeking Alpha research kit (Dec 5, 2026)

Everything made in this session, in one place. Data comes from Seeking Alpha
(subscriber pages) and Yahoo Finance, with prices as of the Dec 4, 2026 close.

## 1_alpha_picks_scorecard: how this year's Alpha Picks performed

| File | What it is |
|---|---|
| `alpha_picks_2026_report.html` | The full report in one HTML file, with the image built in |
| `out/alpha_picks_2026_asof_2026-12-04.png` | The 16:9 scorecard image |
| `out/alpha_picks_2026_asof_2026-12-04.csv` | One row per pick: return, and the QQQ/SMH/VOO return over the same period |
| `out/alpha_picks_2026_asof_2026-12-04_summary.csv` | Win rate, mean, median, statistical tests and YTD figures |
| `alpha_picks_report.py` | Script that rebuilds the image and CSVs; it can run every month |
| `README.md` | How to run the script and set up monthly runs |
| `data/` | The picks list and saved price data (used for offline runs) |

To rebuild:

```bash
pip install pandas numpy matplotlib scipy yfinance
python alpha_picks_report.py --picks data/picks_2026.csv --year 2026 --out-dir out
```

## 2_ai_quant_portfolio: the 14-stock AI, semiconductor and memory portfolio

| File | What it is |
|---|---|
| `ai_semis_memory_portfolio.html` | The portfolio report: weights, ratings, factor grades, article highlights and risks |
| `portfolio_2026-12-05.json` | All the data behind the report (use it as the starting point for a refresh) |
| `build.py` | The one-off script that produced tonight's HTML |

## 3_skill_sa-quant-portfolio: a reusable skill for future portfolio reports

| File | What it is |
|---|---|
| `sa-quant-portfolio.skill` | The packaged skill, ready to upload or save |
| `sa-quant-portfolio/SKILL.md` | The step-by-step process |
| `sa-quant-portfolio/references/extractors.md` | Code for reading Seeking Alpha pages through Claude in Chrome |
| `sa-quant-portfolio/scripts/build_report.py` | Builds the HTML report from a portfolio JSON |
| `sa-quant-portfolio/assets/example_portfolio.json` | A worked example input |

Build a report from any portfolio JSON:

```bash
python sa-quant-portfolio/scripts/build_report.py portfolio.json report.html
```

---
This is research, not personalized investment advice. Ratings and returns
change, so check them before acting.
