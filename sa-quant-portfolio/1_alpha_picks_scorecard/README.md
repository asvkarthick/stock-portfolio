# Alpha Picks yearly scorecard

`alpha_picks_report.py` turns a list of Alpha Picks recommendations into:

- `alpha_picks_<year>_asof_<date>.png`: a 1920×1080 (16:9) infographic
- `alpha_picks_<year>_asof_<date>.csv`: one row per pick, with its return, the QQQ/SMH/VOO return over the same period, the excess return and beat/miss flags
- `alpha_picks_<year>_asof_<date>_summary.csv`: win rate, mean, median, std. dev., best and worst pick, beat counts, t-test, Wilcoxon and binomial p-values, and YTD figures

## Setup

```bash
pip install pandas numpy matplotlib scipy yfinance
```

## Run

```bash
# Online: downloads prices from Yahoo Finance with yfinance
python alpha_picks_report.py --picks data/picks_2026.csv --year 2026 \
    --ap-ytd 1.33 --spx-ytd 6.76 --out-dir out

# Offline: rebuilds from saved snapshot CSVs (this is how the Dec 4, 2026 report was made)
python alpha_picks_report.py --picks data/picks_2026.csv --year 2026 \
    --snapshot-dir data --asof 2026-12-04 --ap-ytd 1.33 --spx-ytd 6.76 --out-dir out
```

| Option | Meaning |
|---|---|
| `--picks` | CSV with `ticker,company,sector,rating,pick_date,close_date,sa_return_pct,status` |
| `--year` | Calendar year of picks to include |
| `--asof` | End date (default: the latest close) |
| `--benchmarks` | Comma list (default `QQQ,SMH,VOO`) |
| `--ap-ytd`, `--spx-ytd` | Optional: Alpha Picks portfolio and S&P 500 YTD % from the YTD tab on Alpha Picks |
| `--snapshot-dir` | Offline mode |

If `sa_return_pct` is left blank, the script computes each pick's return from Yahoo adjusted closes instead.

## How the returns are measured

- **Per pick:** return from the pick date to today, or to the close date for closed picks. The headline number is Seeking Alpha's own figure. Yahoo prices are used as a cross-check: on Dec 4, 2026 the two sources were within 4 points on every pick, and the averages were −24.58% (Seeking Alpha) and −24.72% (Yahoo).
- **Benchmarks, same periods:** each ETF is "bought" on every pick date and held for the same window as that pick. This is the fair comparison.
- **YTD:** the whole Alpha Picks portfolio (all holdings, including older picks), as shown on Alpha Picks, compared with each ETF's total return since Dec 31.

## Running it every month

**Yes, the same analysis can run every month without prompting Claude.** One part still needs you.

1. **Prices and benchmarks are fully automatic.** Online mode fetches everything from Yahoo each time, so a monthly scheduled job is enough:
   - macOS/Linux `crontab -e`: `0 18 1 * * cd /path/to/alpha_picks && python alpha_picks_report.py --picks data/picks_2026.csv --year 2026 --out-dir out/$(date +\%Y-\%m)`
   - Windows: use Task Scheduler with the same command.
2. **New picks have to be added by you.** Alpha Picks is behind your subscriber login and has no public API, so the script doesn't scrape it. Scraping a paid site would also likely break its terms of use. Alpha Picks adds about two picks a month (on the 1st and the 15th). Add those rows to `picks_2026.csv` and mark any closed picks with their `close_date`. That takes about two minutes.
3. **YTD figures are optional.** `--ap-ytd` and `--spx-ytd` come from the YTD tab on the Alpha Picks site. If you leave them out, the chart shows only the ETFs in the YTD group.
4. **For a new year,** copy the CSV to `picks_2027.csv` and pass `--year 2027`.

**Hands-off option:** if you'd rather not edit the CSV, Claude can run this as a monthly scheduled task. It would open Alpha Picks in your Chrome through the Claude in Chrome extension, update the CSV, run this script and send you the new image and CSV. This needs your computer awake with Chrome open when the task runs.
