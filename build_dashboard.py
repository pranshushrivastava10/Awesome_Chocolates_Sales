"""Generate dashboard/index.html — interactive, plain-English, offline."""
import json
from pathlib import Path

ROOT = Path(__file__).parent
m = json.loads((ROOT / "outputs/metrics.json").read_text())
payload = json.dumps(m)

html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Awesome Chocolates Sales — Explained Simply</title>
<style>
:root{--bg:#1c1008;--card:#2b1a0e;--ink:#fff7ed;--mut:#d6b48c;--acc:#f59e0b;
--good:#34d399;--warn:#fbbf24}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
background:var(--bg);color:var(--ink);line-height:1.55}
.wrap{max-width:1080px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:clamp(26px,4vw,40px);margin:8px 0 4px}.sub{color:var(--mut);max-width:740px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:20px 0}
.card{background:var(--card);border:1px solid #57371c;border-radius:16px;padding:18px}
.card .label{color:var(--mut);font-size:13px;text-transform:uppercase;letter-spacing:.06em}
.card .big{font-size:32px;font-weight:700;margin:4px 0}
.card p{color:var(--mut);margin:4px 0 0;font-size:14px}
button{background:#57371c;color:var(--ink);border:0;border-radius:999px;
padding:8px 16px;cursor:pointer;font-size:14px;margin:0 8px 8px 0}
button.on{background:var(--acc);color:#451a03;font-weight:700}
canvas{width:100%;height:340px;display:block}
.bar-row{display:grid;grid-template-columns:180px 1fr 90px;gap:10px;align-items:center;margin:8px 0;font-size:14px}
.bar{height:16px;background:#57371c;border-radius:8px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--acc)}
.small{color:var(--mut);font-size:14px}.verdict{border-left:4px solid var(--warn)}
details{background:var(--card);border:1px solid #57371c;border-radius:12px;padding:12px 16px;margin:8px 0}
summary{cursor:pointer;font-weight:600}a{color:var(--acc)}
</style></head><body><div class="wrap">
<p class="small">SALES ANALYTICS · BY PRANSHU SHRIVASTAVA · POWER BI + PYTHON + SQL</p>
<h1>Awesome Chocolates sales, explained simply 🍫</h1>
<p class="sub">How much chocolate did we sell, where, which products and people
drove it, and where is money leaking? Fifteen months of shipments
(Jan 2021 – Mar 2022), in plain English.</p>
<div class="grid" id="cards"></div>

<div class="card"><h2>📈 Sales month by month</h2>
<p class="small">Dotted part = simple forecast for the next 6 months.
Watch out: Jan 2022 looks like a data glitch (shipments suddenly doubled),
so we flag it instead of celebrating it.</p>
<button id="toggleFc" class="on">Forecast: ON</button>
<canvas id="chart" width="1000" height="340"></canvas></div>

<div class="grid">
<div class="card"><h2>🏆 Who / what sells most?</h2>
<p><button data-view="by_product" class="on">Products</button>
<button data-view="by_country">Countries</button>
<button data-view="by_salesperson">Salespeople</button>
<button data-view="by_team">Teams</button></p>
<div id="bars"></div></div>

<div class="card"><h2>⚠️ Three things to fix</h2>
<p><strong>Almond Choco margin:</strong> sells well but keeps only ~38 cents
of profit per sales dollar vs ~78 average. Check its cost or price.</p>
<p><strong>Small shipments:</strong> about 1 in 10 shipments has under
50 boxes — delivery cost per box is likely eating profit there.</p>
<p><strong>Missing teams:</strong> 4 salespeople (about $6.9M of sales)
have no team recorded, so team league tables are incomplete.</p></div>
</div>

<div class="card verdict"><h2>🧭 The honest verdict</h2>
<p>The business is <strong>balanced</strong>: no single product, country or
salesperson dominates, which is healthy. Bars are half of sales.
The biggest wins are not "sell more" but <strong>fix Almond Choco economics,
reduce tiny shipments, and clean the data</strong> (Jan 2022 spike, missing
teams) before setting targets.</p></div>

<h2>📖 Words we used, translated</h2>
<details><summary>Margin %</summary><p>Of every $100 of sales, how many dollars
remain after paying for the chocolate itself. Rent, salaries and delivery
are not included here.</p></details>
<details><summary>Shipment</summary><p>One delivery/order record in the data —
7,617 of them over 15 months.</p></details>
<details><summary>Low-box shipment</summary><p>A small order under 50 boxes.
Small orders usually cost more to deliver per box.</p></details>
<details><summary>Forecast</summary><p>An educated guess from past trend and
season. The shaded band shows how wrong it could be.</p></details>

<p class="small">Built by Pranshu Shrivastava, Senior Data Analyst ·
<a href="https://github.com/pranshushrivastava10/Awesome_Chocolates_Sales">GitHub repo</a> ·
Power BI report, Python pipeline and SQL queries are in the repo.
Sample data: Chandoo.org Awesome Chocolates.</p>
</div>
<script>
const M=__PAYLOAD__, k=M.kpi;
const money=v=>'$'+(v/1e6).toFixed(2)+'M';
document.getElementById('cards').innerHTML=[
 ['Total sales',money(k.revenue),k.shipments.toLocaleString()+' shipments, '+(k.boxes/1e6).toFixed(2)+'M boxes.'],
 ['Profit after product cost',money(k.profit),k.margin_pct.toFixed(0)+'% margin (before rent, salaries, delivery).'],
 ['Average shipment','$'+Math.round(k.avg_shipment_value).toLocaleString(),
  'Revenue per box $'+k.revenue_per_box.toFixed(2)+'.'],
 ['Small shipments',k.low_box_share_pct.toFixed(1)+'%','Under 50 boxes — likely expensive to deliver.']
].map(c=>'<div class="card"><div class="label">'+c[0]+'</div><div class="big">'+c[1]+
 '</div><p>'+c[2]+'</p></div>').join('');

let showFc=true;
const cv=document.getElementById('chart'),ctx=cv.getContext('2d');
function draw(){
 const pts=M.monthly.map(x=>x.revenue/1e6);
 const fc=showFc?M.forecast_6m.map(x=>x.forecast_revenue/1e6):[];
 const lo=showFc?M.forecast_6m.map(x=>x.lower_95/1e6):[];
 const hi=showFc?M.forecast_6m.map(x=>x.upper_95/1e6):[];
 const all=pts.concat(fc,lo,hi);let mn=Math.min(...all),mx=Math.max(...all);
 const pad=(mx-mn)*.1;mn-=pad;mx+=pad;
 const W=cv.width,H=cv.height,L=50,R=14,T=14,B=34,n=pts.length+fc.length;
 const X=i=>L+(W-L-R)*i/(n-1),Y=v=>T+(H-T-B)*(1-(v-mn)/(mx-mn));
 ctx.clearRect(0,0,W,H);ctx.font='12px system-ui';ctx.fillStyle='#d6b48c';
 for(let g=0;g<=4;g++){const v=mn+(mx-mn)*g/4,y=Y(v);
  ctx.strokeStyle='#57371c';ctx.beginPath();ctx.moveTo(L,y);ctx.lineTo(W-R,y);ctx.stroke();
  ctx.fillText('$'+v.toFixed(1)+'M',4,y+4);}
 if(showFc){ctx.beginPath();
  M.forecast_6m.forEach((p,i)=>{const x=X(pts.length+i);
   i?ctx.lineTo(x,Y(p.upper_95/1e6)):ctx.moveTo(x,Y(p.upper_95/1e6));});
  [...M.forecast_6m].reverse().forEach((p,i)=>
   ctx.lineTo(X(pts.length+fc.length-1-i),Y(p.lower_95/1e6)));
  ctx.closePath();ctx.fillStyle='rgba(245,158,11,.18)';ctx.fill();}
 ctx.beginPath();pts.forEach((v,i)=>i?ctx.lineTo(X(i),Y(v)):ctx.moveTo(X(i),Y(v)));
 ctx.strokeStyle='#fff7ed';ctx.lineWidth=2;ctx.stroke();
 pts.forEach((v,i)=>{ctx.beginPath();ctx.arc(X(i),Y(v),3,0,7);
  ctx.fillStyle=M.monthly[i].Month.startsWith('2022-01')?'#f87171':'#f59e0b';ctx.fill();});
 const jan=M.monthly.findIndex(x=>x.Month.startsWith('2022-01'));
 ctx.fillStyle='#f87171';ctx.fillText('Jan 2022 spike?',X(jan)-34,Y(pts[jan])-12);
 if(showFc){ctx.beginPath();ctx.setLineDash([6,4]);
  ctx.moveTo(X(pts.length-1),Y(pts[pts.length-1]));
  fc.forEach((v,i)=>ctx.lineTo(X(pts.length+i),Y(v)));
  ctx.strokeStyle='#f59e0b';ctx.stroke();ctx.setLineDash([]);}
 ctx.fillStyle='#d6b48c';ctx.fillText('Jan 2021',L,H-8);
 ctx.fillText(showFc?'Sep 2022 (forecast)':'Mar 2022',W-R-120,H-8);
}
document.getElementById('toggleFc').onclick=e=>{showFc=!showFc;
 e.target.textContent='Forecast: '+(showFc?'ON':'OFF');
 e.target.classList.toggle('on',showFc);draw();};
draw();

const labelKey={by_product:'Product',by_country:'Geo',
 by_salesperson:'Salesperson',by_team:'Team'};
function bars(view){
 const rows=M[view].slice(0,10),max=Math.max(...rows.map(r=>r.revenue));
 document.getElementById('bars').innerHTML=rows.map(r=>
  '<div class="bar-row"><span>'+(r[labelKey[view]]||'(no team)')+
  '</span><div class="bar"><i style="width:'+(r.revenue/max*100)+
  '%"></i></div><span>'+money(r.revenue)+'</span></div>').join('');
}
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{
 document.querySelectorAll('[data-view]').forEach(x=>x.classList.remove('on'));
 b.classList.add('on');bars(b.dataset.view);});
bars('by_product');
</script></body></html>
"""
out = ROOT / "dashboard"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(html.replace("__PAYLOAD__", payload))
print("dashboard", (out / "index.html").stat().st_size)
