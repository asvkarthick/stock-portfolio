# Page-reading snippets for Seeking Alpha (Claude in Chrome)

Run each snippet with `javascript_tool` on a page that has finished loading.
These snippets only read the visible page. Never call Seeking Alpha's internal
`/api/...` endpoints from page JavaScript; that kind of call is blocked.

Seeking Alpha pages often take 6–9 seconds to load. If a snippet returns
empty values or `-`, wait a few more seconds and run it again. Don't move on
with the empty data.

`javascript_tool` cuts off output after about 1–2 KB. For long lists, store
the result in a `window._x` variable first, then read it in slices with
`.slice(a, b)`.

## 1. Screener table (for example /screeners/9679329f-Top-Technology-Stocks)

Screen addresses can be found from https://seekingalpha.com/screeners by
reading the `a` links. Useful presets: Top Technology Stocks, Top
Semiconductor Stocks, Trending AI Stocks, Top Growth Stocks.

```js
const h=[...document.querySelectorAll('table thead th')].map(t=>t.innerText.replace(/\s+/g,' ').trim());
const rs=[...document.querySelectorAll('table tbody tr')].map(tr=>[...tr.querySelectorAll('td,th')].map(td=>td.innerText.replace(/\s+/g,' ').trim()));
const qi=h.findIndex(x=>/Quant/.test(x));
const q=r=>parseFloat((r[qi].match(/([\d.]+)$/)||[])[1]);
window._f=rs.filter(r=>q(r)>4.5).map(r=>[r[1],r[2].slice(0,24),q(r),r[6].slice(0,22),r[7],r[8],r[12]].join('|'));
window._f.length
```
Then read it in parts with `window._f.slice(0,14).join('\n')`. The columns are
symbol | company | quant | industry | market cap | P/E TTM | 6-month change.
Check the header order with `h.join('|')` if the screen layout looks different.

## 2. Quant ratings page: /symbol/{T}/ratings/quant-ratings

```js
const raw=document.querySelector('main').innerText; const t=raw.split(/[\n\t]/).map(s=>s.trim()).filter(Boolean); const fg=t.indexOf('FACTOR GRADES'); const g=(k)=>{const i=t.indexOf(k,fg);return i<0?'-':t.slice(i+1,i+4).join('/')}; const sc=(k)=>{const i=t.lastIndexOf(k);return i<0?'-':t[i+3]}; const hist=[];for(let i=0;i<t.length;i++){if(/^\d\d\/\d\d\/\d{4}$/.test(t[i])){for(let k=i+1;k<i+6;k++){if(/^\d\.\d\d$/.test(t[k])){hist.push(+t[k]);break}}}} const price=t.find(s=>/^\$[\d,.]+$/.test(s)); const rank=['Ranked Overall','Ranked in Industry'].map(k=>{const i=t.indexOf(k);return i<0?'-':t[i+1]}).join(' / '); const ind=t[t.indexOf('Industry',t.indexOf('QUANT RANKING'))+1]; [t[0],price,ind,'Q '+sc('Quant'),'SA '+sc('SA Analysts'),'WS '+sc('Wall Street'),'V '+g('Valuation'),'G '+g('Growth'),'P '+g('Profitability'),'M '+g('Momentum'),'R '+g('Revisions'),'rank '+rank,'hist min '+Math.min(...hist).toFixed(2)+' n<4.5:'+hist.filter(x=>x<4.5).length+'/'+hist.length].join(' | ')
```
Output: `T | $price | industry | Q 4.98 | SA 3.70 | WS 4.33 | V A-/D+/D- | G ... | rank 14 out of 4292 / 4 out of 72 | hist min 3.47 n<4.5:6/34`.
Each factor grade shows Now/3M/6M; use the first value ("Now") in the JSON.
`n<4.5:x/34` counts how many of the last ~34 sessions the Quant score was below
4.5. If the line shows `hist min Infinity`, the history table hadn't loaded
yet, so run it again.

## 3. Analysis list: /symbol/{T}/analysis (opens the newest article automatically)

```js
const arts=[...document.querySelectorAll('article')].slice(0,5).map(a=>{const l=a.querySelector('a[href*="/article/"]');const tx=a.innerText.replace(/\s+/g,' ');const m=tx.match(/Author's rating: ([A-Z ]+?) ([A-Z][^ ]+ [^ ]+?) (Today|Yesterday|[A-Z][a-z]{2}, [A-Z][a-z]{2} \d\d)/);return {t:l?l.innerText.trim():'',r:m?m[1]:'',au:m?m[2]:'',d:m?m[3]:'',h:l?l.getAttribute('href').split('?')[0].split('#')[0]:''}}); const f=arts.find(x=>x.h); if(f) setTimeout(()=>location.href=f.h,50); arts.map(x=>[x.t,x.r,x.au,x.d,x.h.split('/')[2]?.slice(0,7)].join(' | ')).join('\n')
```
Output: one line per article in the form title | author rating | author | date | article id.
Some cards don't show an author rating, so those fields come back empty;
that's fine. The snippet then opens the newest article. Wait about 6 seconds,
then run snippet 4.
To read a specific article instead, go to `https://seekingalpha.com/article/{id}`.

## 4. Article summary bullets

```js
const h=[...document.querySelectorAll('h2,h3,div,span')].find(e=>e.children.length===0&&/^Summary$/i.test(e.textContent.trim())); let ul=null; if(h){let n=h; for(let k=0;k<6&&!ul;k++){n=n.parentElement; ul=n.querySelector('ul');}} document.title.slice(0,90)+'\n'+(ul?[...ul.querySelectorAll('li')].slice(0,4).map(li=>'- '+li.innerText.trim().slice(0,260)).join('\n'):'no summary')
```
These bullets are the author's own words. Use them as notes only and rewrite
them in your own words for the report.

## One browser_batch per stock

Steps: navigate to the ratings page → wait 6–9 s → run snippet 2 → navigate
to the analysis page → wait 6–9 s → run snippet 3 → wait 6 s → run snippet 4.
Batches for different stocks can run in parallel on separate tabs (open 3–4
with `tabs_create_mcp`). Each batch must use only its own tab id.
