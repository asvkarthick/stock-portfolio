import html, json

ASOF = "Dec 4, 2026 close (ratings read Dec 5, 2026)"
A = "https://seekingalpha.com/article/"

# fields: ticker, name, theme, weight, price, mcap, pe, perf6m, quant, sa, ws,
# grades (V,G,P,M,R now), rank_overall, ind_rank, days_below_45 (of 34), industry
S = [
 dict(t="NVDA", n="NVIDIA", th="AI compute", w=10, px=138.81, mc="3.35T", pe="14.9", p6="-36.5%", q=4.98, sa=3.70, ws=4.33,
      g="A- / A+ / A+ / C- / B", rk="14 of 4,292", ir="4 of 72 (Semis)", lo=6,
      why="The core AI accelerator holding. Its earnings growth and profitability grades are top-tier, and its valuation grade has improved from D- six months ago to A- now.",
      hl=["One author sees the stock at its lowest earnings multiple in about 10 years (under 10x), and says the market is pricing in more competitive damage than results justify.",
          "Management is still guiding to about 75% revenue growth for FY2028 despite China restrictions. GPU rental pricing remains firm even as Google TPUs and Amazon Trainium add competition.",
          "Risks named across recent articles: legal and congressional scrutiny, a delayed 10-Q filing, CEO testimony before a House committee on Dec 10, and a leadership shake-up.",
          "The Quant rating briefly fell to Hold (about 3.5) from Nov 19 to Nov 27 before returning to Strong Buy."],
      arts=[("Nvidia: Biggest Mispricing In The Past 10 Years Should Excite Us","BUY","JR Research","Dec 5",4975130),
            ("Nvidia: The Huang Handicap Is Now 9.2x","STRONG BUY","Rick Orford","Dec 4",4974826),
            ("Nvidia: A U.S. Government Stake Could Be Next","BUY","Uttam Dey","Dec 3",4974438),
            ("Nvidia: CEO Shake-Up Adds Risk, But Valuation And AI Opportunity Remain Compelling","BUY","Star Investments","Nov 30",4973246)]),
 dict(t="AMD", n="Advanced Micro Devices", th="AI compute", w=9, px=451.14, mc="747.2B", pe="96.4", p6="-13.8%", q=4.99, sa=3.86, ws=4.66,
      g="C+ / A / A+ / A+ / B-", rk="5 of 4,292", ir="2 of 72 (Semis)", lo=0,
      why="The second AI GPU and server-CPU supplier. Its Quant rating has stayed above 4.9 every day for the last 34 sessions.",
      hl=["Q3 revenue rose 45%, with Data Center up 97%. Q4 guidance implies about 66% revenue growth.",
          "One author puts it at about 14.7x 2029 earnings, with a forward PEG about 20% below the IT sector median.",
          "HPE's $1.2B order for AMD's Helios rack shows AMD gaining as an alternative AI-rack supplier.",
          "Risks: data-center regulation, tighter China export rules, and weak Client and Gaming demand. Its valuation grade is only C+."],
      arts=[("AMD Has Been Dead Money For Long Enough","BUY","—","Dec 4",4974978),
            ("AMD: New Era Starts Now","BUY","Bill Maurer","Dec 1",4973342),
            ("AMD After The Selloff: A 26x P/E With A Server Business Set To Double","STRONG BUY","Capital Minded","Nov 24",4971575)]),
 dict(t="AVGO", n="Broadcom", th="AI compute", w=8, px=317.18, mc="1.51T", pe="40.5", p6="-24.3%", q=4.74, sa=3.88, ws=4.72,
      g="C+ / A / A+ / C / C", rk="188 of 4,292", ir="16 of 72 (Semis)", lo=0,
      why="Custom AI chips (ASICs) and AI networking. It has the highest Wall Street score in this list, and its Quant rating has stayed above 4.5 every day.",
      hl=["Earnings for FQ4 2026 are due Dec 9, 2026, an event risk for this holding.",
          "With questions growing about how long AI spending can be funded, authors are focusing on cash flow, stock-based compensation, inventory and restructuring costs.",
          "Opinion is split: several earnings previews rate it Hold and call it fairly valued, while one upgrade to Buy argues that worries about Google cutting TPU orders are overdone.",
          "One author warns that its role could shift from 'toll booth' toward financing its customers."],
      arts=[("Broadcom Q4 Earnings Preview: Back To Cash Flow Basics","HOLD","Envision Research","Dec 4",4974890),
            ("Broadcom: The Risk Is The Shift From Toll Booth To Lender","HOLD","Luca Socci","Dec 4",4974685),
            ("Broadcom Q4 Preview: Ignore Google's TPU Cut Noise (Rating Upgrade)","BUY","Dustin Quasney","Dec 3",4974492)]),
 dict(t="MRVL", n="Marvell Technology", th="AI compute", w=4, px=151.91, mc="133.4B", pe="95.1", p6="-52.0%", q=4.91, sa=3.76, ws=4.54,
      g="C / A / A- / A- / B", rk="61 of 4,292", ir="6 of 72 (Semis)", lo=17,
      why="Custom silicon and electro-optics for AI data centers. It has a smaller weight because its Quant rating was below 4.5 on half of the last 34 sessions.",
      hl=["One author upgraded it to Buy after strong fiscal Q3 results and an outlook showing growth speeding up.",
          "The beat was thin (under 1% on earnings, 0.3% on revenue), which helps explain why the stock barely moved.",
          "Its Lumentum deal is debated: one author flags a cash-flow hurdle, while another sees about 16x earnings with a $3.2B open question.",
          "It is down about 52% over six months, and its valuation grade is C, up from F."],
      arts=[("Marvell: Growth Is Ramping Up, The Story Is Getting Better (Rating Upgrade)","BUY","Jonathan Weber","Dec 3",4974459),
            ("Marvell: The Hidden Cash Flow Hurdle Behind The Lumentum Deal","HOLD","Delta Analyst","Dec 3",4974388),
            ("Marvell After The Lumentum Scare: A 16x P/E With A $3.2B Question","BUY","Capital Minded","Dec 2",4974068)]),
 dict(t="ALAB", n="Astera Labs", th="AI compute", w=3, px=201.43, mc="35.2B", pe="79.5", p6="-43.7%", q=4.78, sa=3.76, ws=4.20,
      g="C- / A+ / A- / A- / B+", rk="155 of 4,292", ir="13 of 72 (Semis)", lo=18,
      why="Connectivity chips for AI servers (PCIe/CXL switches and retimers). It is the smallest position because of high volatility, an unstable Quant rating and reliance on a few customers.",
      hl=["Scorpio is its largest product family. Repeat orders from new cloud operators are the key test.",
          "One author's forecast: about $3B revenue in 2027 at a 44% adjusted operating margin, rising to about $4.5B in 2028.",
          "December's investor conference and Q1 2027 Orion deliveries are near-term milestones; missing them would weigh on forecasts.",
          "Its Quant rating was below 4.5 on 18 of the last 34 sessions."],
      arts=[("Astera Labs Needs A Second Major Scorpio Rollout","BUY","Quicksilver Analytics","Nov 25",4971717),
            ("Astera Labs Is Increasing Their Revenue Per Accelerator (Rating Upgrade)","BUY","Eric Sprague","Nov 9",4965106)]),
 dict(t="TSM", n="Taiwan Semiconductor (TSMC)", th="Foundry", w=9, px=358.41, mc="1.77T", pe="22.4", p6="-19.4%", q=4.91, sa=4.20, ws=4.61,
      g="C+ / A- / A+ / B- / C+", rk="64 of 4,292", ir="8 of 72 (Semis)", lo=0,
      why="Makes chips for almost every company in this list. Seeking Alpha authors rate it more highly than any other stock here (4.20), and its Quant rating has stayed above 4.8 every day.",
      hl=["Revenue growth is expected to rise from 51% in Q3 to about 66% in Q4 FY2026.",
          "Free-cash-flow margin is above 30% despite heavy capex, and it holds about NT$3 trillion in net cash.",
          "At about 21x forward earnings, one author argues some AI slowdown is already priced in; others point to margin upside as 2nm production scales.",
          "Main risks are geopolitics around Taiwan and the gross-margin cost of building overseas fabs."],
      arts=[("TSMC: Healthy Balance Sheet, 30%+ FCF Margin, And 20x P/E Make It A Buy","BUY","—","Dec 4",4974742),
            ("TSMC: Starting To Look Like A Buy Again (Rating Upgrade)","BUY","A.J. Button","Nov 27",4972639),
            ("TSMC: What A Textbook Growth Stock Should Look Like","STRONG BUY","Data Maverick","Nov 24",4971664)]),
 dict(t="MU", n="Micron Technology", th="Memory & storage", w=9, px=727.08, mc="825.2B", pe="9.8", p6="-27.0%", q=4.99, sa=3.95, ws=4.67,
      g="A+ / A+ / A+ / A+ / B-", rk="2 of 4,292", ir="1 of 72 (Semis)", lo=0,
      why="The largest memory holding, supplying DRAM and HBM for AI. It is ranked #2 of 4,292 stocks by Quant and has A+ in four of the five factor grades.",
      hl=["Earnings are due Dec 17. One author cites about 4.1x FY2027 earnings and a free-cash-flow yield of about 17%.",
          "About $150B in customer commitments and pricing bands support margins, but new industry capacity could pressure profitability from 2029.",
          "Not everyone is bullish: one Dec 2 article rates it Sell in the short term, citing negative AI sentiment, broken chart support and no exclusive HBM position.",
          "Memory is a cyclical business, and Micron is already an Alpha Picks holding (its Nov 2026 pick is down about 15%)."],
      arts=[("Micron: A 17% Cash Flow Yield, With Earnings Up Next","BUY","TQP Research","Dec 3",4974616),
            ("Micron: A P/E Of 4x And Strong Guidance Make It A Strong Buy","STRONG BUY","Akim Guerreiro","Dec 2",4974148),
            ("Why I Would Not Buy Micron Right Now","SELL","Naoto Sakakibara","Dec 2",4973965)]),
 dict(t="SNDK", n="Sandisk", th="Memory & storage", w=5, px=102.46, mc="116.6B", pe="6.6", p6="-53.4%", q=4.97, sa=3.79, ws=4.52,
      g="A+ / A+ / A+ / A / B-", rk="17 of 4,292", ir="2 of 30 (Hardware)", lo=0,
      why="NAND flash for AI inference storage. It has the best valuation grade in this list (A+), but it is very volatile, so it gets a medium weight.",
      hl=["The share price has roughly halved in six months as investors worry about a NAND downturn in 2027, even though results have held up.",
          "Long-term purchase agreements under its new business model are meant to reduce the usual memory boom-and-bust.",
          "Authors point to Amazon, Nvidia and Marvell developments as signs that flash storage is becoming critical for AI agents and inference.",
          "It was a 2026 Alpha Picks pick (Jun 1) and is down about 53% since. Most recent authors are bullish, rating it Buy or Strong Buy."],
      arts=[("Sandisk: A $94 Billion AI Reckoning Is Coming","BUY","Summit Research","Dec 3",4974486),
            ("Sandisk: Even A NAND Apocalypse Doesn't Justify This Price","STRONG BUY","James Foord","Dec 2",4974123),
            ("Sandisk: The 50% Drop Is Disconnected From Fundamentals (Rating Upgrade)","BUY","Cain Lee","Nov 30",4972957)]),
 dict(t="WDC", n="Western Digital", th="Memory & storage", w=6, px=315.64, mc="118.2B", pe="12.3", p6="-45.2%", q=4.88, sa=3.84, ws=4.50,
      g="A / A / A+ / B+ / B", rk="82 of 4,292", ir="6 of 30 (Hardware)", lo=4,
      why="Hard drives for AI data storage. Its valuation grade has improved from F six months ago to A now.",
      hl=["Tight hard-drive supply supports pricing, and new drives of up to 40TB could speed up revenue growth.",
          "Incremental gross margin was above 80% in Q1 FY2027, leaving room for overall margins to rise.",
          "Most revenue comes from cloud customers, so slower spending by hyperscalers is the main risk.",
          "It trades at about 10x forward earnings, about 18% below its long-term median."],
      arts=[("Western Digital: Why The Market Doesn't Like It Despite A Strong Growth Outlook","HOLD","Hunting Alphas","Nov 30",4973264),
            ("Western Digital: A Pile Of Spinning Disks Is The AI Trade I Want To Be In","STRONG BUY","Ryan Canady","Nov 11",4966382)]),
 dict(t="STX", n="Seagate Technology", th="Memory & storage", w=5, px=543.12, mc="124.7B", pe="28.5", p6="-41.4%", q=4.89, sa=3.50, ws=4.50,
      g="A / A+ / A+ / A- / B-", rk="79 of 4,292", ir="5 of 30 (Hardware)", lo=12,
      why="The other major hard-drive maker. Its weight is below WDC's because its Quant rating was below 4.5 on 12 of the last 34 sessions and recent authors have downgraded it to Hold.",
      hl=["Most of its nearline drive capacity is already allocated through 2028, which gives good visibility on shipments.",
          "Rising component costs slowed its cost cuts, so further margin gains depend on pricing.",
          "Toshiba adding capacity could bring the hard-drive market close to balance by 2028, so authors see the upswing as time-limited.",
          "It trades at about 11x forward earnings, about 15% below its peer average. Its SA author score (3.50) is the lowest in this list."],
      arts=[("Seagate Is Much Cheaper But The Upcycle Has A Timeline Now (Rating Downgrade)","HOLD","Hunting Alphas","Dec 1",4973368),
            ("Seagate's Solid Performance Is Stonewalled By Pending Price Negotiations (Rating Downgrade)","HOLD","Quicksilver Analytics","Nov 21",4970786)]),
 dict(t="DELL", n="Dell Technologies", th="AI servers", w=9, px=355.17, mc="225.8B", pe="15.0", p6="-15.9%", q=4.99, sa=3.77, ws=4.13,
      g="B+ / A / A+ / A+ / B", rk="3 of 4,292", ir="1 of 30 (Hardware)", lo=3,
      why="The leading AI-server builder, ranked #3 overall by Quant. It sells to 'neocloud' AI data-center operators and large enterprises.",
      hl=["Server and networking revenue grew about 202% year to date through Q3 FY2027. One author models about 79% average annual growth over the next three years.",
          "Nvidia's Vera Rubin platform, higher memory prices and companies deploying AI support both server prices and shipment volumes.",
          "Competing Vera Rubin servers from other makers could erode Dell's lead. One author calls it fairly valued because peak margins may not last.",
          "Its valuation grade has improved from F six months ago to B+."],
      arts=[("Dell: Strong Server Growth Outlook Ahead Supported By Neocloud And Enterprise Demand","STRONG BUY","Khaveen Investments","Dec 2",4973802),
            ("Dell: The Market Prices The AI Revenue Boom, But Not Peak Margins","HOLD","Delta Analyst","Nov 27",4972512)]),
 dict(t="HPE", n="Hewlett Packard Enterprise", th="AI servers", w=7, px=46.22, mc="60.8B", pe="15.1", p6="-13.9%", q=4.96, sa=4.08, ws=4.04,
      g="A- / B+ / A / A / A-", rk="23 of 4,292", ir="3 of 30 (Hardware)", lo=0,
      why="AI servers and networking. It has the most balanced factor grades in this list, and its Quant rating has stayed above 4.9 every day.",
      hl=["AI server shipments, including a $1.2B AMD Helios order and Oracle networking deployments, support guidance of about 31% revenue growth in FY2027.",
          "About 54% of FY2027 revenue is expected in the second half, so delays from scarce memory and components are a key risk.",
          "Opinion is split: one author calls it a steal at about 8.7x earnings, one rates it Hold at about 9x, and one rates it Sell over a $30B liability footnote.",
          "It is already an Alpha Picks holding (picked Dec 1, 2026)."],
      arts=[("Hewlett Packard: A Healthy Growth Outlook But The Stock Is Fairly Priced (Rating Downgrade)","HOLD","Hunting Alphas","Dec 2",4974065),
            ("Hewlett Packard Enterprise: Looks Cheap Until You Read The $30 Billion Footnote","SELL","Quicksilver Analytics","Dec 2",4973856),
            ("Why I'll Take Hewlett Packard Enterprise Over Dell","STRONG BUY","APAC Research","Nov 4",4962051)]),
 dict(t="AMZN", n="Amazon.com", th="Cloud & AI software", w=11, px=254.52, mc="—", pe="—", p6="—", q=4.88, sa=4.18, ws=4.67,
      g="D / A / A+ / B+ / C", rk="86 of 4,292", ir="1 of 28 (Broadline Retail)", lo=0,
      why="AWS and its in-house Trainium chips make it a large, diversified way to own AI. It is the largest weight because it is the least volatile stock here and its Quant rating is steady.",
      hl=["AWS revenue grew about 39% in Q3, and its backlog supports growth through FY2027.",
          "Heavy AI spending, negative free cash flow and rising interest costs are weighing on near-term earnings.",
          "Authors are split on market share: one notes AWS losing share despite 39% growth, while others expect AI spending to dip and then grow strongly again.",
          "Its valuation grade is D, the weakest point in its factor grades."],
      arts=[("Amazon: Strong AWS Momentum Could Drive A FY27 Rebound","BUY","Research Wise","Dec 4",4974813),
            ("Amazon's AI Spending May Slow, Then Grow Strongly Again (Rating Upgrade)","STRONG BUY","Oliver Rodzianko","Dec 2",4973814),
            ("Amazon's AWS Is Growing At 39% YoY, But It Is Losing Market Share (Rating Downgrade)","HOLD","Hunting Alphas","Dec 1",4973675)]),
 dict(t="ZETA", n="Zeta Global", th="Cloud & AI software", w=5, px=35.54, mc="9.1B", pe="225.6", p6="+53.5%", q=4.93, sa=4.00, ws=4.60,
      g="C- / A- / B- / A+ / A", rk="45 of 4,292", ir="2 of 167 (App Software)", lo=1,
      why="AI-driven marketing software. It is the only stock in this list that is up over six months, which adds some balance to the hardware-heavy holdings.",
      hl=["It has beaten estimates and raised guidance for 21 quarters in a row.",
          "It has already hit two of its 2028 targets, and authors expect management to set new long-term goals.",
          "AthenaOS is due for general release in Q1 2027 and will rebrand the platform.",
          "It trades at about 226x trailing earnings, though authors say it is still cheaper than peers on forward measures."],
      arts=[("Zeta Global: Way Ahead Of Schedule","BUY","Riyado Sofian","Nov 14",4968337),
            ("Zeta Q3: Just Let Your Winners Run","BUY","Amrita Roy","Nov 12",4967399),
            ("Zeta: The Palantir Playbook Enters Phase Two","BUY","James Foord","Nov 11",4966773)]),
]
assert sum(s["w"] for s in S) == 100

themes = {}
for s in S:
    themes.setdefault(s["th"], 0)
    themes[s["th"]] += s["w"]
wq = sum(s["w"] * s["q"] for s in S) / 100
wsa = sum(s["w"] * s["sa"] for s in S) / 100
wws = sum(s["w"] * s["ws"] for s in S) / 100
semis = sum(s["w"] for s in S if s["t"] in ("NVDA", "AMD", "AVGO", "MRVL", "ALAB", "TSM", "MU"))
print("themes", themes, "wq", round(wq, 2), "wsa", round(wsa, 2), "wws", round(wws, 2), "semis", semis)

TH_COL = {"AI compute": "#257de0", "Foundry": "#6a4ce2", "Memory & storage": "#f47230",
          "AI servers": "#00b894", "Cloud & AI software": "#d28e05"}
e = html.escape

def rcls(r):
    r = r.upper()
    return "pos" if "BUY" in r else ("neg" if "SELL" in r else "neu")

bar = "".join(f'<div style="width:{w}%;background:{TH_COL[k]}" title="{e(k)} {w}%"></div>' for k, w in themes.items())
legend = "".join(f'<span><i style="background:{TH_COL[k]}"></i>{e(k)} <b>{w}%</b></span>' for k, w in themes.items())

rows = "".join(f"""<tr><td><b>{s['t']}</b><br><small>{e(s['n'])}</small></td><td><span class="tag" style="--c:{TH_COL[s['th']]}">{e(s['th'])}</span></td>
<td class="num"><b>{s['w']}%</b></td><td class="num"><b>{s['q']:.2f}</b></td><td class="num">{s['sa']:.2f}</td><td class="num">{s['ws']:.2f}</td>
<td>{s['g']}</td><td>{s['rk']}</td><td class="num">{s['lo']}/34</td><td class="num">${s['px']:,.2f}</td><td class="num">{s['mc']}</td><td class="num">{s['pe']}</td><td class="num">{s['p6']}</td></tr>""" for s in S)

cards = ""
for s in S:
    gl = s["g"].split(" / ")
    grades = "".join(f'<div class="g"><span>{lab}</span><b class="gr gr{v[0]}">{v}</b></div>' for lab, v in zip(["Valuation", "Growth", "Profitability", "Momentum", "Revisions"], gl))
    hl = "".join(f"<li>{e(h)}</li>" for h in s["hl"])
    arts = "".join(f'<li><a href="{A}{aid}" target="_blank" rel="noopener">{e(ti)}</a> <span class="r {rcls(r)}">{e(r)}</span> <small>{e(au)} · {e(d)}</small></li>' for ti, r, au, d, aid in s["arts"])
    cards += f"""
<section class="card" id="{s['t']}">
  <header><div><h3>{s['t']} <span>{e(s['n'])}</span></h3><span class="tag" style="--c:{TH_COL[s['th']]}">{e(s['th'])}</span></div>
  <div class="wt">{s['w']}%<small>model weight</small></div></header>
  <div class="scores">
    <div class="sc main"><span>Quant</span><b>{s['q']:.2f}</b><small>Strong Buy</small></div>
    <div class="sc"><span>SA Analysts</span><b>{s['sa']:.2f}</b></div>
    <div class="sc"><span>Wall Street</span><b>{s['ws']:.2f}</b></div>
    <div class="sc"><span>Quant rank</span><b class="sm">{s['rk']}</b><small>{e(s['ir'])}</small></div>
    <div class="sc"><span>Days below 4.5</span><b>{s['lo']}<small>/34</small></b><small>last 34 sessions</small></div>
  </div>
  <div class="grades">{grades}</div>
  <p class="why"><b>Why it's in the portfolio:</b> {e(s['why'])}</p>
  <h4>Highlights from recent Seeking Alpha articles</h4><ul class="hl">{hl}</ul>
  <h4>Recent articles and author ratings</h4><ul class="arts">{arts}</ul>
</section>"""

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI, Semiconductor, Memory and Tech Portfolio: Quant Rating above 4.5</title>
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
.tag{{display:inline-block;font-size:12px;padding:2px 8px;border-radius:999px;border:1px solid var(--c);color:var(--ink);white-space:nowrap}}
.tag::before{{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--c);margin-right:5px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(560px,1fr));gap:16px}}
@media(max-width:640px){{.cards{{grid-template-columns:1fr}}}}
.card{{border:1px solid var(--line);border-radius:12px;padding:18px}}
.card header{{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}}
.card h3{{margin:0 0 6px;font-size:22px}}.card h3 span{{font-size:15px;color:var(--ink2);font-weight:500}}
.wt{{font-size:26px;font-weight:700;text-align:right}}.wt small{{display:block;font-size:11px;color:var(--ink2);font-weight:400}}
.scores{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin:14px 0 10px}}
.sc{{background:var(--panel);border-radius:8px;padding:8px;text-align:center}}.sc span{{display:block;font-size:11.5px;color:var(--ink2)}}
.sc b{{font-size:20px}}.sc b.sm{{font-size:13px}}.sc small{{display:block;font-size:11px;color:var(--ink2)}}.sc.main b{{color:var(--pos)}}
.grades{{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}}.g{{display:flex;justify-content:space-between;border:1px solid var(--line);border-radius:6px;padding:4px 8px;font-size:12.5px}}
.g span{{color:var(--ink2)}}.grA{{color:var(--pos)}}.grB{{color:#2f6f3a}}.grC{{color:var(--neu)}}.grD,.grF{{color:var(--neg)}}
.why{{font-size:14px;margin:12px 0 0}}
ul.hl{{margin:0;padding-left:18px;font-size:14px}}ul.hl li{{margin:3px 0}}
ul.arts{{list-style:none;padding:0;margin:0;font-size:13.5px}}ul.arts li{{margin:5px 0}}ul.arts a{{color:#1b64be;text-decoration:none}}ul.arts a:hover{{text-decoration:underline}}
ul.arts small{{color:var(--ink2)}}.r{{font-size:11px;font-weight:700;padding:1px 6px;border-radius:4px;margin-left:4px}}
.r.pos{{background:#e6f4e8;color:var(--pos)}}.r.neg{{background:#fdeaea;color:var(--neg)}}.r.neu{{background:#fbf3d9;color:var(--neu)}}
.note{{background:#fff7e6;border-radius:10px;padding:14px 16px;font-size:14px}}
ul.plain{{padding-left:20px}}ul.plain li{{margin:5px 0}}
footer{{color:var(--ink2);font-size:12.5px;margin-top:44px;border-top:1px solid var(--line);padding-top:12px}}
</style></head><body><main>
<h1>AI, Semiconductor, Memory and Tech Portfolio: Seeking Alpha Quant Rating above 4.5</h1>
<p class="sub">A 14-stock model portfolio · Seeking Alpha Quant, SA Analyst and Wall Street ratings and recent articles · prices as of {ASOF}</p>

<div class="kpis">
<div class="kpi"><b>14</b><span>stocks, all rated Quant Strong Buy</span></div>
<div class="kpi"><b>{wq:.2f}</b><span>weighted average Quant score</span></div>
<div class="kpi"><b>{wsa:.2f}</b><span>weighted average SA Analyst score</span></div>
<div class="kpi"><b>{wws:.2f}</b><span>weighted average Wall Street score</span></div>
<div class="kpi"><b>{semis}%</b><span>in semiconductor stocks</span></div>
</div>

<h2>Allocation by theme</h2>
<div class="alloc">{bar}</div><div class="leg">{legend}</div>

<h2>How the stocks were picked</h2>
<ul class="plain">
<li><b>Universe:</b> Seeking Alpha's Top Technology Stocks screen (59 of its 101 stocks have a Quant score above 4.5) and its Trending AI Stocks screen (which added Amazon).</li>
<li><b>Filter:</b> a current Quant score above 4.5, a clear link to AI, semiconductors, memory and storage, or AI software, and a large or mid-size company. Micro-caps were left out.</li>
<li><b>Rating stability:</b> Quant ratings can change quickly. Nvidia, for example, was rated Hold from Nov 19 to Nov 27. So I counted how many of the last 34 trading sessions each stock spent below 4.5 and gave lower weights to stocks that dropped below often (MRVL, ALAB, STX). Coherent (Quant 4.71) was left out because it was below 4.5 on 23 of the 34 sessions and has a D+ profitability grade.</li>
<li><b>Weights:</b> larger positions go to bigger, steadier companies with the strongest scores; no stock is above 11%. Smaller, more volatile names get 3–5%.</li>
<li><b>Not included:</b> large tech names whose Quant score is currently 4.5 or lower (for example Microsoft, Oracle and Salesforce at 3.89), and Communication Services stocks such as Alphabet and Meta, which aren't in the technology screen. Their scores weren't checked one by one.</li>
</ul>

<h2>Portfolio at a glance</h2>
<p class="sub">Factor grades are shown in the order Valuation / Growth / Profitability / Momentum / Revisions. "Days below 4.5" counts how many of the last 34 trading sessions the Quant score was below 4.5.</p>
<div class="scroll"><table>
<tr><th>Stock</th><th>Theme</th><th>Weight</th><th>Quant</th><th>SA Analysts</th><th>Wall St.</th><th>Factor grades</th><th>Quant rank</th><th>Days below 4.5</th><th>Price</th><th>Mkt cap</th><th>P/E (TTM)</th><th>6-month change</th></tr>
{rows}
</table></div>

<h2>Stock details</h2>
<div class="cards">{cards}</div>

<h2>Risks to know before using this portfolio</h2>
<div class="note"><ul class="plain" style="margin:0">
<li><b>It is highly concentrated.</b> {semis}% is in semiconductor stocks and almost everything depends on the same AI-spending cycle, so these stocks tend to fall together. It fits better as a themed part of a portfolio than as the whole thing.</li>
<li><b>High Quant scores have not been protecting these stocks recently.</b> Most of the names are down 15–55% over six months while still rated Strong Buy. Your own 2026 Alpha Picks scorecard showed the same pattern: technology picks averaged −36.7%. MU, SNDK and HPE in this list are also current Alpha Picks holdings.</li>
<li><b>Memory and hard-drive stocks are cyclical.</b> Several authors expect a NAND oversupply in 2027 and hard-drive supply to catch up with demand by 2028. Valuation grades look strong partly because earnings are near the top of the cycle.</li>
<li><b>There are events coming soon.</b> Broadcom reports earnings on Dec 9. Nvidia's CEO testifies before a House committee on Dec 10. Micron reports on Dec 17.</li>
<li><b>The ratings are a snapshot.</b> The Quant scores were read on Dec 5, 2026. Several of these stocks have moved between Hold and Strong Buy within a few weeks, so check the ratings again before acting.</li>
</ul></div>

<footer>Sources: Seeking Alpha (Top Technology Stocks and Trending AI Stocks screens, each stock's Quant Ratings page, and the articles linked above; subscriber access), as of Dec 5, 2026. Author highlights are paraphrased; open the articles for the full arguments. Model weights are illustrative and were set by the method described above. This is research, not personalized investment advice. I am not a licensed financial advisor. Past performance and ratings do not guarantee future results.</footer>
</main></body></html>"""
open("/home/claude/ai_portfolio/ai_semis_memory_portfolio.html", "w").write(page)
print("ok", len(page))
