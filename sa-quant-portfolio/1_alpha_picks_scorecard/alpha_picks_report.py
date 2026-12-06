#!/usr/bin/env python3
"""
Alpha Picks yearly scorecard
============================

Builds a 16:9 infographic (PNG), a per-pick CSV and a summary-stats CSV for
one calendar year of Seeking Alpha "Alpha Picks" recommendations, and compares
them with benchmark ETFs (default: QQQ, SMH, VOO).

Input
-----
A picks CSV with these columns (export / copy them from your Alpha Picks
"Current" and "Closed" pages):

    ticker,company,sector,rating,pick_date,close_date,sa_return_pct,status

* pick_date / close_date are YYYY-MM-DD; leave close_date empty for open picks.
* sa_return_pct is optional. When present, it is used as the headline return
  for each pick (it is what Seeking Alpha reports). When empty, the return is
  computed from Yahoo Finance prices.

Price data
----------
Online (default): prices are downloaded with yfinance (pip install yfinance).
Each pick's entry price is the adjusted close on its pick date (or the
previous trading day); exit is the close date for closed picks, else the
latest close. Every benchmark is measured over exactly the same window, so
"excess return" is like-for-like.

Offline: --snapshot-dir points at two CSVs produced earlier
(yahoo_snapshot_*.csv and benchmarks_ytd_weekly.csv), so the report can be
rebuilt without network access.

Examples
--------
    python alpha_picks_report.py --picks data/picks_2026.csv --year 2026
    python alpha_picks_report.py --picks data/picks_2026.csv --year 2026 \
        --ap-ytd 1.33 --spx-ytd 6.76 --out-dir out/
    python alpha_picks_report.py --picks data/picks_2026.csv --year 2026 \
        --snapshot-dir data/ --asof 2026-12-04

Requirements: pandas, numpy, matplotlib; scipy (optional, for p-values);
yfinance (online mode only).
"""
from __future__ import annotations

import argparse
import glob
import os
from datetime import date, timedelta

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

try:
    from scipy import stats as sps
except ImportError:  # p-values are skipped without scipy
    sps = None

# ----------------------------------------------------------------- styling --
INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
SURFACE = "#ffffff"
PANEL = "#f7f7f5"
PROFIT = "#008a17"
LOSS = "#ec4647"
BENCH_COLORS = {"QQQ": "#257de0", "SMH": "#f47230", "VOO": "#00b894",
                "SPY": "#6a4ce2", "S&P 500": "#6a4ce2"}
AP_COLOR = "#3d3d3d"

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"],
    "font.size": 11,
    "text.color": INK,
    "axes.edgecolor": GRID,
    "axes.labelcolor": INK2,
    "xtick.color": INK2,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


# ------------------------------------------------------------- data loading --
def load_picks(path: str, year: int) -> pd.DataFrame:
    df = pd.read_csv(path, dtype={"ticker": str})
    df["pick_date"] = pd.to_datetime(df["pick_date"])
    df["close_date"] = pd.to_datetime(df.get("close_date"), errors="coerce")
    df = df[df["pick_date"].dt.year == year].copy()
    if "sa_return_pct" not in df:
        df["sa_return_pct"] = np.nan
    if "status" not in df:
        df["status"] = np.where(df["close_date"].notna(), "Closed", "Open")
    return df.sort_values("pick_date").reset_index(drop=True)


def download_prices(tickers, start, end) -> pd.DataFrame:
    """Adjusted daily closes (dividends + splits) from Yahoo via yfinance."""
    import yfinance as yf  # imported lazily so offline mode needs no network lib
    data = yf.download(sorted(set(tickers)), start=start, end=end,
                       auto_adjust=True, progress=False)["Close"]
    if isinstance(data, pd.Series):
        data = data.to_frame(tickers[0])
    return data.sort_index()


def _px_on_or_before(series: pd.Series, when: pd.Timestamp) -> float:
    s = series.loc[:when].dropna()
    if s.empty:
        raise ValueError(f"no price for {series.name} on/before {when.date()}")
    return float(s.iloc[-1])


def compute_from_prices(picks, prices, benches, year, asof):
    """Per-pick and benchmark returns over identical windows + weekly YTD."""
    asof = pd.Timestamp(asof)
    rows = []
    for _, p in picks.iterrows():
        end = p["close_date"] if pd.notna(p["close_date"]) else asof
        rec = {"ticker": p["ticker"], "end_date": end.date()}
        for t in [p["ticker"], *benches]:
            r = (_px_on_or_before(prices[t], end)
                 / _px_on_or_before(prices[t], p["pick_date"]) - 1) * 100
            key = "yahoo_total_return_pct" if t == p["ticker"] else f"{t}_same_period_pct"
            rec[key] = round(r, 2)
        rows.append(rec)
    per_pick = pd.DataFrame(rows)

    base = pd.Timestamp(f"{year - 1}-12-31")
    weekly = prices[list(benches)].loc[:asof].resample("W-FRI").last()
    base_px = {b: _px_on_or_before(prices[b], base) for b in benches}
    weekly = (weekly / pd.Series(base_px) - 1) * 100
    weekly = weekly[weekly.index > base]
    weekly.loc[base] = 0.0
    weekly = weekly.sort_index().round(2)
    weekly.index.name = "date"
    return per_pick, weekly


def load_snapshot(snapshot_dir):
    snap = sorted(glob.glob(os.path.join(snapshot_dir, "yahoo_snapshot_*.csv")))[-1]
    per_pick = pd.read_csv(snap, dtype={"ticker": str})
    weekly = pd.read_csv(os.path.join(snapshot_dir, "benchmarks_ytd_weekly.csv"),
                         parse_dates=["date"]).set_index("date")
    return per_pick, weekly


# ---------------------------------------------------------------- analysis --
def build_table(picks, per_pick, benches):
    df = picks.merge(per_pick, on="ticker", how="left", suffixes=("", "_y"))
    df["return_pct"] = df["sa_return_pct"].fillna(df["yahoo_total_return_pct"])
    df["result"] = np.where(df["return_pct"] > 0, "Profit", "Loss")
    end = pd.to_datetime(df["end_date"])
    df["days_held"] = (end - df["pick_date"]).dt.days
    for b in benches:
        df[f"excess_vs_{b}_pct"] = (df["return_pct"] - df[f"{b}_same_period_pct"]).round(2)
        df[f"beat_{b}"] = df[f"excess_vs_{b}_pct"] > 0
    return df


def summary_stats(df, benches):
    r = df["return_pct"]
    s = {
        "picks": len(df),
        "in_profit": int((r > 0).sum()),
        "in_loss": int((r <= 0).sum()),
        "win_rate_pct": round((r > 0).mean() * 100, 1),
        "mean_return_pct": round(r.mean(), 2),
        "median_return_pct": round(r.median(), 2),
        "std_return_pct": round(r.std(ddof=1), 2),
        "best": f"{df.loc[r.idxmax(), 'ticker']} {r.max():+.2f}%",
        "worst": f"{df.loc[r.idxmin(), 'ticker']} {r.min():+.2f}%",
        "avg_gain_of_winners_pct": round(r[r > 0].mean(), 2) if (r > 0).any() else np.nan,
        "avg_loss_of_losers_pct": round(r[r <= 0].mean(), 2) if (r <= 0).any() else np.nan,
        "corr_return_vs_days_held": round(r.corr(df["days_held"]), 2),
    }
    for b in benches:
        ex = df[f"excess_vs_{b}_pct"]
        s[f"{b}_same_period_mean_pct"] = round(df[f"{b}_same_period_pct"].mean(), 2)
        s[f"mean_excess_vs_{b}_pct"] = round(ex.mean(), 2)
        s[f"beat_{b}_count"] = int(df[f"beat_{b}"].sum())
        if sps is not None and len(ex) > 2:
            s[f"ttest_p_excess_vs_{b}"] = float(f"{sps.ttest_1samp(ex, 0).pvalue:.3g}")
            s[f"wilcoxon_p_excess_vs_{b}"] = float(f"{sps.wilcoxon(ex).pvalue:.3g}")
    if sps is not None and len(r) > 2:
        # one-sided binomial: is the share of picks beating VOO above a coin flip?
        k = int(df[f"beat_{benches[-1]}"].sum())
        s[f"binom_p_beat_{benches[-1]}_gt_50pct"] = round(
            float(sps.binomtest(k, len(df), 0.5, alternative="greater").pvalue), 4)
    return s


# ---------------------------------------------------------------- plotting --
def _panel(fig, rect, title=None, sub=None):
    x, y, w, h = rect
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.008",
                                      transform=fig.transFigure, fc=PANEL, ec="none", zorder=-5))
    if title:
        fig.text(x + 0.012, y + h - 0.012, title, fontsize=13.5, weight="bold", va="top")
    if sub:
        fig.text(x + 0.012, y + h - 0.040, sub, fontsize=10, color=INK2, va="top")


def _kpi(fig, x, y, w, h, value, label, color=INK):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.008",
                                      transform=fig.transFigure, fc=PANEL, ec="none", zorder=-5))
    fig.text(x + w / 2, y + h * 0.60, value, ha="center", va="center", fontsize=22,
             weight="bold", color=color)
    fig.text(x + w / 2, y + h * 0.22, label, ha="center", va="center", fontsize=10, color=INK2)


def make_figure(df, stats, weekly, benches, year, asof, ap_ytd=None, spx_ytd=None, out_png="out.png"):
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=SURFACE)
    n = len(df)
    first, last_pick = df["pick_date"].min(), df["pick_date"].max()

    # Header ---------------------------------------------------------------
    fig.text(0.03, 0.955, f"Alpha Picks {year}: How This Year's Recommendations Performed",
             fontsize=22, weight="bold", va="center")
    fig.text(0.03, 0.915,
             f"{n} picks made {first:%b %-d} – {last_pick:%b %-d, %Y}  ·  returns through "
             f"{pd.Timestamp(asof):%b %-d, %Y} close  ·  benchmarks measured over each pick's "
             f"own holding period", fontsize=11, color=INK2, va="center")

    # KPI row --------------------------------------------------------------
    vb = benches[-1]
    kpis = [
        (f"{n}", f"picks in {year}", INK),
        (f"{stats['in_profit']} / {stats['in_loss']}", "in profit / in loss", INK),
        (f"{stats['win_rate_pct']:.0f}%", "win rate", PROFIT if stats["win_rate_pct"] >= 50 else LOSS),
        (f"{stats['mean_return_pct']:+.1f}%", "average return per pick",
         PROFIT if stats["mean_return_pct"] > 0 else LOSS),
        (f"{stats['median_return_pct']:+.1f}%", "median return per pick",
         PROFIT if stats["median_return_pct"] > 0 else LOSS),
        (f"{stats[f'mean_excess_vs_{vb}_pct']:+.1f} pts", f"average vs {vb}, same periods",
         PROFIT if stats[f"mean_excess_vs_{vb}_pct"] > 0 else LOSS),
    ]
    kx, kw, gap = 0.03, (0.94 - 5 * 0.01) / 6, 0.01
    for i, (v, lab, c) in enumerate(kpis):
        _kpi(fig, kx + i * (kw + gap), 0.775, kw, 0.105, v, lab, c)

    # Left: every pick, profit vs loss -------------------------------------
    _panel(fig, (0.03, 0.065, 0.45, 0.69), "Every 2026 pick: return since recommended",
           f"Green = in profit ({stats['in_profit']}), red = in loss ({stats['in_loss']}).  "
           "Label shows pick date.")
    ax = fig.add_axes([0.115, 0.085, 0.34, 0.585])
    d = df.sort_values("return_pct")
    ylabels = [f"{t}  {pd.Timestamp(p):%m/%d}" + ("  (closed)" if s == "Closed" else "")
               for t, p, s in zip(d["ticker"], d["pick_date"], d["status"])]
    colors = [PROFIT if v > 0 else LOSS for v in d["return_pct"]]
    ax.barh(range(len(d)), d["return_pct"], color=colors, height=0.72, zorder=3)
    ax.set_yticks(range(len(d)), ylabels, fontsize=9.5)
    ax.axvline(0, color=INK2, lw=1, zorder=4)
    ax.grid(axis="x", color=GRID, zorder=0)
    ax.set_facecolor(PANEL)
    ax.tick_params(axis="y", length=0)
    lo = min(d["return_pct"].min(), 0)
    hi = max(d["return_pct"].max(), 0)
    ax.set_xlim(lo * 1.18 - 2, hi + max(10, (hi - lo) * 0.12))
    for i, v in enumerate(d["return_pct"]):
        ax.text(v + (1 if v > 0 else -1), i, f"{v:+.1f}%", va="center",
                ha="left" if v > 0 else "right", fontsize=8.8, color=INK)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:+.0f}%")
    for sp in ("left", "bottom"):
        ax.spines[sp].set_visible(False)

    # Right top: comparison vs benchmarks ----------------------------------
    _panel(fig, (0.50, 0.405, 0.47, 0.35), "Alpha Picks vs QQQ, SMH and VOO",
           "Left: average pick vs each ETF over the same holding periods.  Right: YTD total return.")
    ax2 = fig.add_axes([0.535, 0.44, 0.415, 0.225])
    groups = [f"{year} picks vs ETFs bought same day", f"Full portfolio, year to date {year}"]
    series = [("Alpha Picks", AP_COLOR, [stats["mean_return_pct"], ap_ytd])]
    if spx_ytd is not None:
        series.append(("S&P 500", BENCH_COLORS["S&P 500"], [None, spx_ytd]))
    ytd_last = weekly.iloc[-1]
    for b in benches:
        series.append((b, BENCH_COLORS.get(b, "#999999"),
                       [stats[f"{b}_same_period_mean_pct"], float(ytd_last[b])]))
    for g in range(2):
        present = [(name, col, vals[g]) for name, col, vals in series
                   if vals[g] is not None and not (isinstance(vals[g], float) and np.isnan(vals[g]))]
        width = 0.8 / max(len(present), 1)
        for j, (name, col, v) in enumerate(present):
            x = g + (j - (len(present) - 1) / 2) * width
            ax2.bar(x, v, width * 0.86, color=col, zorder=3)
            ax2.text(x, v + (0.8 if v >= 0 else -0.8), f"{v:+.1f}%", ha="center",
                     va="bottom" if v >= 0 else "top", fontsize=9)
    ax2.set_xticks(range(len(groups)), groups, fontsize=10.5)
    ax2.axhline(0, color=INK2, lw=1, zorder=4)
    ax2.grid(axis="y", color=GRID, zorder=0)
    ax2.set_facecolor(PANEL)
    ax2.yaxis.set_major_formatter(lambda x, _: f"{x:+.0f}%")
    ax2.tick_params(axis="x", length=0)
    for sp in ("left", "bottom"):
        ax2.spines[sp].set_visible(False)
    ymin = min(v for _, _, vals in series for v in vals if v is not None)
    ymax = max(v for _, _, vals in series for v in vals if v is not None)
    ax2.set_ylim(min(0, ymin) * 1.25 - 3, max(0, ymax) * 1.25 + 3)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c, _ in series]
    ax2.legend(handles, [s[0] for s in series], ncol=len(series), loc="upper center",
               bbox_to_anchor=(0.5, 1.14), frameon=False, fontsize=9.5, handlelength=1, columnspacing=1.2)

    # Right bottom-left: statistics ----------------------------------------
    _panel(fig, (0.50, 0.065, 0.23, 0.325), "Statistics")
    p = lambda k: stats.get(k)  # noqa: E731
    lines = [
        ("Std. dev. of returns", f"{p('std_return_pct'):.1f} pts"),
        ("Best pick", p("best")),
        ("Worst pick", p("worst")),
        ("Avg winner / avg loser", f"{p('avg_gain_of_winners_pct'):+.1f}% / {p('avg_loss_of_losers_pct'):+.1f}%"),
    ]
    for b in benches:
        lines.append((f"Beat {b} (same period)", f"{p(f'beat_{b}_count')} of {n}"))
    if f"ttest_p_excess_vs_{vb}" in stats:
        fmt = lambda v: "p < 0.0001" if v < 0.0001 else f"p = {v:.4f}"  # noqa: E731
        lines.append((f"t-test, excess vs {vb}", fmt(p(f"ttest_p_excess_vs_{vb}"))))
        lines.append((f"Wilcoxon, excess vs {vb}", fmt(p(f"wilcoxon_p_excess_vs_{vb}"))))
    lines.append(("Corr(return, days held)", f"{p('corr_return_vs_days_held'):+.2f}"))
    y0 = 0.338
    for lab, val in lines:
        fig.text(0.512, y0, lab, fontsize=9.6, color=INK2, va="center")
        fig.text(0.718, y0, val, fontsize=9.6, weight="bold", ha="right", va="center")
        y0 -= 0.0255

    # Right bottom-right: by sector -----------------------------------------
    _panel(fig, (0.74, 0.065, 0.23, 0.325), "Average return by sector", "(number of picks)")
    sec = df.groupby("sector")["return_pct"].agg(["mean", "count"]).sort_values("mean")
    ax3 = fig.add_axes([0.845, 0.085, 0.095, 0.235])
    ax3.barh(range(len(sec)), sec["mean"], color=[PROFIT if v > 0 else LOSS for v in sec["mean"]],
             height=0.65, zorder=3)
    short = {"Information Technology": "Info Tech", "Consumer Discretionary": "Cons. Disc.",
             "Communication Services": "Comm. Svcs", "Consumer Staples": "Cons. Staples"}
    ax3.set_yticks(range(len(sec)), [f"{short.get(s, s)} ({c})" for s, c in zip(sec.index, sec["count"])],
                   fontsize=9)
    ax3.axvline(0, color=INK2, lw=1, zorder=4)
    ax3.set_facecolor(PANEL)
    ax3.tick_params(axis="y", length=0)
    ax3.tick_params(axis="x", labelsize=8.5)
    ax3.xaxis.set_major_formatter(lambda x, _: f"{x:.0f}%")
    ax3.set_xlim(min(0, sec["mean"].min()) * 1.9, max(0, sec["mean"].max()) * 1.5 + 12)
    for i, v in enumerate(sec["mean"]):
        ax3.text(v + (0.8 if v > 0 else -0.8), i, f"{v:+.1f}%", va="center",
                 ha="left" if v > 0 else "right", fontsize=8.5)
    for sp in ("left", "bottom"):
        ax3.spines[sp].set_visible(False)

    # Footer --------------------------------------------------------------
    fig.text(0.03, 0.028,
             "Sources: Seeking Alpha Alpha Picks (pick dates and returns, subscriber pages); "
             "Yahoo Finance adjusted closes for QQQ, SMH and VOO. Closed picks use the close date. "
             "Past performance is not a guarantee of future results. Not investment advice.",
             fontsize=8.6, color=INK2)
    fig.savefig(out_png, dpi=120, facecolor=SURFACE)
    plt.close(fig)


# -------------------------------------------------------------------- main --
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--picks", required=True)
    ap.add_argument("--year", type=int, default=date.today().year)
    ap.add_argument("--asof", default=None, help="YYYY-MM-DD (default: latest close)")
    ap.add_argument("--benchmarks", default="QQQ,SMH,VOO")
    ap.add_argument("--snapshot-dir", default=None, help="offline mode: folder with snapshot CSVs")
    ap.add_argument("--ap-ytd", type=float, default=None, help="Alpha Picks portfolio YTD %% (from SA YTD tab)")
    ap.add_argument("--spx-ytd", type=float, default=None, help="S&P 500 YTD %% as shown on SA")
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args(argv)

    benches = [b.strip().upper() for b in a.benchmarks.split(",") if b.strip()]
    picks = load_picks(a.picks, a.year)
    if picks.empty:
        raise SystemExit(f"No picks dated {a.year} in {a.picks}")

    if a.snapshot_dir:
        per_pick, weekly = load_snapshot(a.snapshot_dir)
        asof = a.asof or str(weekly.index.max().date())
    else:
        start = (pd.Timestamp(f"{a.year - 1}-12-20")).date()
        end = (pd.Timestamp(a.asof) if a.asof else pd.Timestamp.today()) + timedelta(days=1)
        prices = download_prices([*picks["ticker"], *benches], start, end.date())
        asof = a.asof or str(prices.index.max().date())
        per_pick, weekly = compute_from_prices(picks, prices, benches, a.year, asof)

    df = build_table(picks, per_pick, benches)
    stats = summary_stats(df, benches)

    os.makedirs(a.out_dir, exist_ok=True)
    tag = f"{a.year}_asof_{asof}"
    cols = ["ticker", "company", "sector", "rating", "status", "pick_date", "close_date", "end_date",
            "days_held", "return_pct", "sa_return_pct", "yahoo_total_return_pct", "result",
            *[f"{b}_same_period_pct" for b in benches],
            *[f"excess_vs_{b}_pct" for b in benches], *[f"beat_{b}" for b in benches]]
    out = df[[c for c in cols if c in df.columns]].copy()
    out["pick_date"] = out["pick_date"].dt.date
    out["close_date"] = out["close_date"].dt.date
    out.sort_values("pick_date").to_csv(os.path.join(a.out_dir, f"alpha_picks_{tag}.csv"), index=False)

    srows = list(stats.items())
    if a.ap_ytd is not None:
        srows.append(("alpha_picks_portfolio_ytd_pct", a.ap_ytd))
    if a.spx_ytd is not None:
        srows.append(("sp500_ytd_pct_per_seeking_alpha", a.spx_ytd))
    srows += [(f"{b}_ytd_pct", float(weekly.iloc[-1][b])) for b in benches]
    pd.DataFrame(srows, columns=["metric", "value"]).to_csv(
        os.path.join(a.out_dir, f"alpha_picks_{tag}_summary.csv"), index=False)

    make_figure(df, stats, weekly, benches, a.year, asof, a.ap_ytd, a.spx_ytd,
                os.path.join(a.out_dir, f"alpha_picks_{tag}.png"))
    print(f"Wrote outputs to {a.out_dir}/ ({len(df)} picks, as of {asof})")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
