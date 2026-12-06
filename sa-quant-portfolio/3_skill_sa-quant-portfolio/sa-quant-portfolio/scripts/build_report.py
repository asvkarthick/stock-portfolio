#!/usr/bin/env python3
"""Build the Seeking Alpha Quant portfolio HTML report from a portfolio JSON.

Usage:
    python build_report.py portfolio.json output.html

The JSON schema is shown in assets/example_portfolio.json. Required per stock:
ticker, name, theme, weight (%, all weights sum to 100), quant, sa_analysts,
wall_street, grades [Valuation, Growth, Profitability, Momentum, Revisions],
quant_rank, industry_rank, days_below_min, price, market_cap, pe_ttm, perf_6m,
why, highlights [...], articles [{title, rating, author, date, id}].
Only the Python standard library is needed.
"""
import html
import json
import sys

ART = "https://seekingalpha.com/article/"
PALETTE = ["#257de0", "#f47230", "#00b894", "#6a4ce2", "#d28e05", "#ee7fac", "#008a17", "#ec4647"]
SEMI_HINTS = ("semi", "compute", "foundry", "memory", "chip")


def rcls(r):
    r = (r or "").upper()
    return "pos" if "BUY" in r else ("neg" if "SELL" in r else "neu")


def build(d):
    e = html.escape
    S = d["stocks"]
    tot = sum(s["weight"] for s in S)
    if abs(tot - 100) > 0.01:
        raise SystemExit(f"weights sum to {tot}, expected 100")
    qmin = d.get("quant_min", 4.5)
    hd = d.get("history_days", 34)
    bad = [s["ticker"] for s in S if s["quant"] <= qmin]
    if bad:
        raise SystemExit(f"Quant not above {qmin}: {bad}")

    themes = {}
    for s in S:
        themes[s["theme"]] = themes.get(s["theme"], 0) + s["weight"]
    col = {k: PALETTE[i % len(PALETTE)] for i, k in enumerate(themes)}
    w = lambda k: sum(s["weight"] * s[k] for s in S) / 100  # noqa: E731
    semis = d.get("semis_weight")
    if semis is None:
        semis = sum(s["weight"] for s in S if any(h in s["theme"].lower() for h in SEMI_HINTS))

    bar = "".join(f'<div style="width:{v}%;background:{col[k]}" title="{e(k)} {v}%"></div>' for k, v in themes.items())
    legend = "".join(f'<span><i style="background:{col[k]}"></i>{e(k)} <b>{v}%</b></span>' for k, v in themes.items())

    rows = "".join(f"""<tr><td><b>{e(s['ticker'])}</b><br><small>{e(s['name'])}</small></td><td><span class="tag" style="--c:{col[s['theme']]}">{e(s['theme'])}</span></td>
<td class="num"><b>{s['weight']}%</b></td><td class="num"><b>{s['quant']:.2f}</b></td><td class="num">{s['sa_analysts']:.2f}</td><td class="num">{s['wall_street']:.2f}</td>
<td>{' / '.join(map(e, s['grades']))}</td><td>{e(s['quant_rank'])}</td><td class="num">{s['days_below_min']}/{hd}</td><td class="num">{'$' + format(s['price'], ',.2f') if isinstance(s['price'], (int, float)) else e(str(s['price']))}</td>
<td class="num">{e(str(s['market_cap']))}</td><td class="num">{e(str(s['pe_ttm']))}</td><td class="num">{e(str(s['perf_6m']))}</td></tr>""" for s in sorted(S, key=lambda x: (list(themes).index(x['theme']), -x['weight'])))

    cards = ""
    for s in sorted(S, key=lambda x: (list(themes).index(x['theme']), -x['weight'])):
        grades = "".join(f'<div class="g"><span>{lab}</span><b class="gr gr{v[0]}">{e(v)}</b></div>'
                         for lab, v in zip(["Valuation", "Growth", "Profitability", "Momentum", "Revisions"], s["grades"]))
        hl = "".join(f"<li>{e(h)}</li>" for h in s["highlights"])
        arts = "".join(f'<li><a href="{ART}{a["id"]}" target="_blank" rel="noopener">{e(a["title"])}</a>'
                       + (f' <span class="r {rcls(a.get("rating"))}">{e(a["rating"])}</span>' if a.get("rating") else "")
                       + f' <small>{e(a.get("author") or "—")} · {e(a.get("date", ""))}</small></li>' for a in s["articles"])
        cards += f"""
<section class="card" id="{e(s['ticker'])}">
  <header><div><h3>{e(s['ticker'])} <span>{e(s['name'])}</span></h3><span class="tag" style="--c:{col[s['theme']]}">{e(s['theme'])}</span></div>
  <div class="wt">{s['weight']}%<small>model weight</small></div></header>
  <div class="scores">
    <div class="sc main"><span>Quant</span><b>{s['quant']:.2f}</b><small>Strong Buy</small></div>
    <div class="sc"><span>SA Analysts</span><b>{s['sa_analysts']:.2f}</b></div>
    <div class="sc"><span>Wall Street</span><b>{s['wall_street']:.2f}</b></div>
    <div class="sc"><span>Quant rank</span><b class="sm">{e(s['quant_rank'])}</b><small>{e(s['industry_rank'])}</small></div>
    <div class="sc"><span>Days below {qmin}</span><b>{s['days_below_min']}<small>/{hd}</small></b><small>last {hd} sessions</small></div>
  </div>
  <div class="grades">{grades}</div>
  <p class="why"><b>Why it's in the portfolio:</b> {e(s['why'])}</p>
  <h4>Highlights from recent Seeking Alpha articles</h4><ul class="hl">{hl}</ul>
  <h4>Recent articles and author ratings</h4><ul class="arts">{arts}</ul>
</section>"""

    excl = "".join(f"<li><b>{e(x['ticker'])}</b>: {e(x['reason'])}</li>" for x in d.get("excluded", []))
    uni = "; ".join(map(e, d.get("universe", [])))
    extra = "".join(f"<li>{e(r)}</li>" for r in d.get("extra_risks", []))

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(d['title'])}</title>
<style>
:root{{--ink:#191919;--ink2:#666;--panel:#f7f7f5;--line:#e6e6e6;--pos:#008a17;--neg:#d63b3c;--neu:#8a6d00}}
*{{box-sizing:border-box}}body{{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:#fff;line-height:1.5}}
main{{max-width:1240px;margin:0 auto;padding:32px 24px 64px}}
h1{{font-size:30px;margin:0 0 6px;line-height:1.2}}h2{{font-size:21px;margin:40px 0 12px}}h4{{margin:16px 0 6px;font-size:14px}}
.sub{{color:var(--ink2);margin:0 0 16px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:22px 0}}
.kpi{{background:var(--panel);border-radius:10px;padding:14px;text-align:center}}.kpi b{{display:block;font-size:26px}}.kpi span{{color:var(--ink2);font-size:13px}}
.alloc{{display:flex;height:22px;border-radius:6px;overflow:hidden;gap:2px;margin:10px 0}}
.leg{{display:flex;flex-wrap:wrap;gap:14px;font-size:14px}}.leg i{{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px;vertical-align:-1px}}
.scroll{{overflow-x:auto;border:1px solid var(--line);border-radius:10px}}
table{{border-collapse:collapse;width:100%;font-size:13.5px}}th,td{{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
th{{background:var(--panel);font-weight:600;white-space:nowrap}}td.num{{text-align:right;white-space:nowrap}}td small{{color:var(--ink2)}}
.tag{{display:inline-block;font-size:12px;padding:2px 8px;border-radius:999px;border:1px solid var(--c);white-space:nowrap}}
.tag::before{{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--c);margin-right:5px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(560px,1fr));gap:16px}}
@media(max-width:640px){{.cards{{grid-template-columns:1fr}}.scores,.grades{{grid-template-columns:repeat(2,1fr)!important}}}}
.card{{border:1px solid var(--line);border-radius:12px;padding:18px}}
.card header{{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}}
.card h3{{margin:0 0 6px;font-size:22px}}.card h3 span{{font-size:15px;color:var(--ink2);font-weight:500}}
.wt{{font-size:26px;font-weight:700;text-align:right}}.wt small{{display:block;font-size:11px;color:var(--ink2);font-weight:400}}
.scores{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin:14px 0 10px}}
.sc{{background:var(--panel);border-radius:8px;padding:8px;text-align:center}}.sc span{{display:block;font-size:11.5px;color:var(--ink2)}}
.sc b{{font-size:20px}}.sc b.sm{{font-size:13px}}.sc small{{display:block;font-size:11px;color:var(--ink2)}}.sc.main b{{color:var(--pos)}}
.grades{{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}}.g{{display:flex;justify-content:space-between;border:1px solid var(--line);border-radius:6px;padding:4px 8px;font-size:12.5px}}
.g span{{color:var(--ink2)}}.grA{{color:var(--pos)}}.grB{{color:#2f6f3a}}.grC{{color:var(--neu)}}.grD,.grF{{color:var(--neg)}}
.why{{font-size:14px;margin:12px 0 0}}ul.hl{{margin:0;padding-left:18px;font-size:14px}}ul.hl li{{margin:3px 0}}
ul.arts{{list-style:none;padding:0;margin:0;font-size:13.5px}}ul.arts li{{margin:5px 0}}ul.arts a{{color:#1b64be;text-decoration:none}}ul.arts a:hover{{text-decoration:underline}}
ul.arts small{{color:var(--ink2)}}.r{{font-size:11px;font-weight:700;padding:1px 6px;border-radius:4px;margin-left:4px}}
.r.pos{{background:#e6f4e8;color:var(--pos)}}.r.neg{{background:#fdeaea;color:var(--neg)}}.r.neu{{background:#fbf3d9;color:var(--neu)}}
.note{{background:#fff7e6;border-radius:10px;padding:14px 16px;font-size:14px}}ul.plain{{padding-left:20px}}ul.plain li{{margin:5px 0}}
footer{{color:var(--ink2);font-size:12.5px;margin-top:44px;border-top:1px solid var(--line);padding-top:12px}}
</style></head><body><main>
<h1>{e(d['title'])}</h1>
<p class="sub">A {len(S)}-stock model portfolio · Seeking Alpha Quant, SA Analyst and Wall Street ratings and recent articles · {e(d['asof'])}</p>
<div class="kpis">
<div class="kpi"><b>{len(S)}</b><span>stocks, all with Quant above {qmin}</span></div>
<div class="kpi"><b>{w('quant'):.2f}</b><span>weighted average Quant score</span></div>
<div class="kpi"><b>{w('sa_analysts'):.2f}</b><span>weighted average SA Analyst score</span></div>
<div class="kpi"><b>{w('wall_street'):.2f}</b><span>weighted average Wall Street score</span></div>
<div class="kpi"><b>{semis}%</b><span>in semiconductor stocks</span></div>
</div>
<h2>Allocation by theme</h2><div class="alloc">{bar}</div><div class="leg">{legend}</div>
<h2>How the stocks were picked</h2>
<ul class="plain">
<li><b>Universe:</b> {uni}.</li>
<li><b>Filter:</b> a current Quant score above {qmin}, a clear fit with the requested themes, and a large or mid-size company. Micro-caps were left out.</li>
<li><b>Rating stability:</b> I counted how many of the last {hd} trading sessions each stock's Quant score was at or below {qmin}. Stocks that dropped below often got lower weights.</li>
<li><b>Weights:</b> larger positions go to bigger, steadier companies with the strongest scores; smaller, more volatile names get small weights.</li>
{f'<li><b>Left out:</b><ul>{excl}</ul></li>' if excl else ''}
</ul>
<h2>Portfolio at a glance</h2>
<p class="sub">Factor grades are shown in the order Valuation / Growth / Profitability / Momentum / Revisions.</p>
<div class="scroll"><table>
<tr><th>Stock</th><th>Theme</th><th>Weight</th><th>Quant</th><th>SA Analysts</th><th>Wall St.</th><th>Factor grades</th><th>Quant rank</th><th>Days below {qmin}</th><th>Price</th><th>Mkt cap</th><th>P/E (TTM)</th><th>6-month change</th></tr>
{rows}</table></div>
<h2>Stock details</h2><div class="cards">{cards}</div>
<h2>Risks to know before using this portfolio</h2>
<div class="note"><ul class="plain" style="margin:0">
<li><b>It is concentrated.</b> {semis}% is in semiconductor stocks, and holdings tied to the same AI-spending cycle tend to fall together.</li>
<li><b>The ratings are a snapshot.</b> Quant scores can move between Hold and Strong Buy within a few weeks, so check them again before acting.</li>
<li><b>Memory and storage stocks are cyclical.</b> Strong valuation grades can partly reflect earnings near the top of the cycle.</li>
{extra}
</ul></div>
<footer>Sources: Seeking Alpha screens, each stock's Quant Ratings page and the linked articles (subscriber access), {e(d['asof'])}. Author highlights are paraphrased. Model weights are illustrative. This is research, not personalized investment advice. Past performance and ratings do not guarantee future results.</footer>
</main></body></html>"""


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    data = json.load(open(sys.argv[1]))
    open(sys.argv[2], "w").write(build(data))
    print(f"wrote {sys.argv[2]} ({len(data['stocks'])} stocks)")
