---
name: sa-quant-portfolio
description: Build a themed stock portfolio report (AI, semiconductors, memory, tech or any sector) from the user's Seeking Alpha Premium account. Screens by Quant rating, collects factor grades, analyst ratings and recent author articles through Claude in Chrome, and exports a self-contained HTML report. Use when the user asks for a portfolio or watchlist of stocks with a high Seeking Alpha Quant rating, or to refresh such a report.
---

# Seeking Alpha Quant portfolio report

This skill produces one self-contained HTML file. It contains:
- a themed model portfolio, with summary figures and an allocation bar
- a table of every stock: Quant, SA Analyst and Wall Street scores, factor grades, Quant rank, how stable the rating has been, price, market cap, P/E and 6-month change
- one card per stock: why it was picked, paraphrased highlights from recent Seeking Alpha articles, and links to those articles with each author's rating
- how the stocks were chosen and the main risks

`assets/example_portfolio.json` is a complete worked example: the 14-stock AI, semiconductor and memory portfolio built on Dec 5, 2026.

## Inputs to confirm (use these defaults if the user doesn't say)

- **Themes:** AI compute, foundry, memory and storage, AI servers, cloud and AI software
- **Quant threshold:** above 4.5
- **Number of stocks:** 12–16
- **Largest single position:** 11%
- **Smallest companies to include:** about $5B market cap, unless the user wants small caps

## Requirements

- The user must be signed in to Seeking Alpha Premium in their own Chrome, with the Claude in Chrome extension connected. Load the `chrome-browser` skill and the Chrome tools first.
- Read the pages through the normal page view only. Don't call Seeking Alpha's `/api` endpoints from page JavaScript; that is blocked, and it is the wrong approach anyway.
- Python 3 (standard library only) for `scripts/build_report.py`.

## Procedure

1. **Set up the browser.** Call `tabs_context_mcp` with `createIfEmpty`, then open 3–4 new tabs so stocks can be collected in parallel.
2. **Screen.** Open https://seekingalpha.com/screeners and find the addresses for the matching preset screens, for example Top Technology Stocks, Top Semiconductor Stocks or Trending AI Stocks. Use snippet 1 in `references/extractors.md` to list every stock with Quant above the threshold, including its market cap, P/E and 6-month change. Note how many stocks passed out of the total; the report uses that count.
3. **Shortlist.** Pick about 1.5 times the target number of stocks, choosing those that clearly fit a theme and are large or mid-size. A stock that matters for a theme but sits in another sector (Amazon for AI cloud, for example) can come from the Trending AI screen.
4. **Collect details for each stock.** Run one `browser_batch` per stock: ratings page → snippet 2, analysis page → snippet 3, which opens the newest article automatically → snippet 4. If a page returns empty values, wait longer and run the snippet again. For a balanced view, also read a bearish article when the list shows a Hold or Sell rating: go to `/article/{id}` and run snippet 4.
5. **Decide the final list and weights.**
   - Drop any stock whose Quant score was at or below the threshold on more than half of the recent sessions, or that has a D or F profitability grade. Record each one under `excluded` with the reason.
   - Give lower weights to stocks that dropped below the threshold often (around 25–50% of sessions), small caps and the most volatile names.
   - Give higher weights to large, steady companies with the strongest scores.
   - Weights must add up to 100, and no stock may go above the maximum.
6. **Write the JSON** in the same structure as `assets/example_portfolio.json`. For each stock:
   - `why`: one sentence on its role in the portfolio
   - `highlights`: 4 bullets, mixing positive points with at least one risk or opposing view. Write every bullet in your own words. Never copy the article summary text; at most one short quote under 15 words in the whole report.
   - `articles`: 2–4 recent articles with title, author rating, author, date and id
   - Put dated events (earnings dates, testimony and so on) in `extra_risks`.
7. **Build the report:**
   `python scripts/build_report.py portfolio.json <Theme>_Quant_Portfolio_<YYYY-MM-DD>.html`
   The script stops with an error if the weights don't add to 100 or if any stock's Quant score isn't above the threshold.
8. **Check the result.** Render the page with Playwright if it's available, and look at the top of the page and one stock card. Spot-check two stocks' scores against the notes you took in step 4.
9. **Deliver.** Send the HTML file. Close the tabs you opened. Reply with a short summary: the theme weights, the stocks and their weights, the main risks, and a note that this is research, not personalized advice.

## Pitfalls seen before

- The Quant score is a single-day snapshot. NVDA was rated Hold (about 3.5) from Nov 19 to Nov 27, 2026, then Strong Buy again. Always report how many recent sessions each stock spent below the threshold.
- A Strong Buy rating didn't stop large losses: several picks were down 40–55% over six months. Point this out, and, if the user has an Alpha Picks scorecard, mention how their technology picks did.
- If the AVGO, STX, DELL or HPE pages first return `-`, the page was still loading. Waiting 9 seconds fixed it.
- Some article cards don't show an author rating. Leave the rating empty rather than guessing.
- When several stocks belong to one chip or memory theme, the portfolio is heavily concentrated in semiconductors. Show that percentage at the top of the report (`semis_weight` in the JSON can override the automatic calculation).

## Refreshing an existing report

Load the previous JSON. Run step 4 again for each stock already in it, then compare the old and new Quant scores. Flag any stock now at or below the threshold as a candidate to drop, and repeat steps 2–3 to find replacements. Keep each article highlight only if its article is still among the 4 newest; otherwise write new highlights.
