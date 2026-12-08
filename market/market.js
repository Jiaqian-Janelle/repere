/* Market section: renders the embedded snapshot first, then the latest data/market.json if it loads. */
{
const SNAP=window.REPERE_MARKET_SNAPSHOT||{cards:[]};
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const COL={blue:"var(--a1)",teal:"var(--g1)",violet:"var(--a3)",amber:"var(--a2)",acc:"var(--acc2)"};
const col=c=>COL[c]||"var(--soft)";
const ok=u=>/^https:\/\//.test(u||"");
const src=(u,t)=>!t?"":ok(u)?`<a class="src" href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`:`<span class="note">${esc(t)}</span>`;
const num=v=>Math.max(0,Math.min(100,Number(v)||0));
function spark(pts,c,aria){
  const v=(pts||[]).map(Number).filter(x=>isFinite(x));if(v.length<2)return"";
  const lo=Math.min(...v),hi=Math.max(...v),rg=(hi-lo)||1;
  const xy=v.map((x,i)=>[(i*240/(v.length-1)).toFixed(1),(46-(x-lo)/rg*40).toFixed(1)]);
  const last=xy[xy.length-1];
  return `<svg viewBox="0 0 240 50" preserveAspectRatio="none" role="img" aria-label="${esc(aria)}"><polyline points="${xy.map(p=>p.join(",")).join(" ")}" fill="none" stroke="${col(c)}" stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/><circle cx="${last[0]}" cy="${last[1]}" r="3.5" fill="${col(c)}"/></svg>`;
}
function viz(z,c){
  if(!z)return"";
  if(z.type==="spark")return `<div class="blk">${spark(z.points,c,z.aria)}<span class="lab">${esc(z.label)}</span>${src(z.url,z.source)}</div>`;
  if(z.type==="range")return `<div class="blk"><span class="lab">${esc(z.label)}</span><div class="rng"><b style="left:${num(z.from)}%;width:${Math.max(2,num(z.to)-num(z.from))}%;background:${col(c)}"></b></div><div class="rlab"><span>${esc(z.lo)}</span><span>${esc(z.hi)}</span></div>${z.note?`<span class="note">${esc(z.note)}</span>`:""}${src(z.url,z.source)}</div>`;
  if(z.type==="span")return `<div class="blk"><span class="lab">${esc(z.label)}</span><div class="mspan"><b>${esc(z.lo)}</b><i style="background:linear-gradient(90deg,${col(c)},var(--line2))"></i><b>${esc(z.hi)}</b></div>${src(z.url,z.source)}</div>`;
  if(z.type==="bars")return `<div class="blk">${(z.rows||[]).map(r=>`<div class="mbar"><span>${esc(r.k)}</span><div class="t"><div class="f" style="width:${num(r.pct)}%;${r.hi?`background:${col(c)}`:""}"></div></div><span${r.hi?' style="color:var(--ink)"':""}>${esc(r.v)}</span></div>`).join("")}${src(z.url,z.source)}</div>`;
  return"";
}
function card(d){
  const c=d.color,m=d.main||{};
  const foot=(d.foot||[]).map(f=>`<div class="r"><span>${ok(f.url)?`<a class="src" style="font-size:14px;color:var(--mute)" href="${esc(f.url)}" target="_blank" rel="noopener">${esc(f.k)}</a>`:esc(f.k)}</span><span class="${f.tone==="down"?"down":""}">${esc(f.v)}${f.estimate?'<span class="est">estimate</span>':""}</span></div>`).join("");
  const list=d.list?`<span class="note">${ok(d.list.url)?`<a class="src" style="color:var(--mute)" href="${esc(d.list.url)}" target="_blank" rel="noopener">${esc(d.list.title)}</a>`:esc(d.list.title)}</span>`+(d.list.rows||[]).map(r=>`<div class="r"><span style="color:var(--ink)">${esc(r.k)}</span><span style="color:var(--soft)">${esc(r.v)}</span></div>`).join(""):"";
  return `<article class="mc"><div class="top"><span class="k" style="color:${col(c)}">${esc(d.label)}</span><span>${esc(d.tag)}</span></div><div class="blk"><span class="big">${esc(m.value)}</span><span class="lab">${esc(m.label)}</span>${src(m.url,m.source)}</div>${viz(d.viz,c)}${foot||list?`<div class="ft">${foot}${list}</div>`:""}</article>`;
}
function render(d){
  if(!d||!Array.isArray(d.cards)||!d.cards.length)return false;
  const $=id=>document.getElementById(id);
  const t=new Date(String(d.updated)+"T12:00:00Z");
  $("mupd").textContent=isNaN(t)?"Updated daily":"Updated "+t.toLocaleDateString("en-GB",{day:"numeric",month:"short",year:"numeric",timeZone:"UTC"})+" · refreshed every morning";
  $("mhead").textContent=d.headline||"";
  $("mlead").textContent="Four numbers that decide what robot teams can afford to learn: the money coming in, what data and compute cost, and how many companies now sell robot data.";
  const all=[...d.cards,...((d.segment&&d.segment.cards)||[])],pick=k=>all.find(c=>c.key===k);
  CORE=["capital","seg-data","seg-compute"].map(pick).filter(Boolean);if(CORE.length<3)CORE=d.cards.slice(0,3);
  drawRow();
  $("msig").innerHTML=(d.signals||[]).slice(0,3).map(g=>`<div class="row"><span class="sec" style="color:${col(g.color)}">${esc(g.sector)}</span><span class="tx">${esc(g.text)}</span>${src(g.url,g.source)}</div>`).join("");
  $("mmethod").textContent=d.method||"";
  const g=d.segment,box=$("mseg");
  if(box&&!box.hasAttribute("data-off")){
    if(g&&Array.isArray(g.cards)&&g.cards.length){
      box.innerHTML=`<div class="h"><div><span class="k">${esc(g.label)}</span><h3>${esc(g.title)}</h3></div><p>${esc(g.lead)}</p></div><div class="mcards">${g.cards.slice(0,3).map(card).join("")}</div>`;
      box.hidden=false;
    }else{box.hidden=true;box.innerHTML="";}
  }
  return true;
}
let CORE=[],ATL=null;
function drawRow(){const el=document.getElementById("mcards");if(!el)return;el.innerHTML=[...CORE,...(ATL?[ATL]:[])].slice(0,4).map(card).join("");}
function renderAtlas(d){
  const c=d&&Array.isArray(d.cards)&&d.cards.find(x=>x.key==="atlas-data");if(c){ATL=c;drawRow();}
  return;
  const box=document.getElementById("matlas");if(!box)return;
  if(!d||!Array.isArray(d.cards)||!d.cards.length){box.hidden=true;return;}
  const link=ok(d.link)?d.link:"";
  box.innerHTML=`<div class="h"><div><span class="k">${esc(d.title)}</span><h3>Where the money and the data are moving</h3></div><p>${esc(d.lead)}</p></div><div class="mcards">${d.cards.slice(0,3).map(card).join("")}</div>${link?`<div class="acts"><a class="btn p" href="${esc(link)}" target="_blank" rel="noopener">${esc(d.link_label||"Open the Atlas")} ↗</a><span class="note">Full analysis, every company and investor, sources on each figure</span></div>`:""}`;
  box.hidden=false;
}
render(SNAP);
const ASNAP=window.REPERE_ATLAS_SNAPSHOT||null;renderAtlas(ASNAP);
const aget=u=>fetch(u,{cache:"no-cache"}).then(r=>r.ok?r.json():null).catch(()=>null);
const aok=d=>d&&d.schema===1&&Array.isArray(d.cards)&&d.cards.length&&(!ASNAP||d.updated>=ASNAP.updated);
aget("https://jiaqian-janelle.github.io/MARKET/data/atlas_summary.json").then(d=>aok(d)?d:aget("data/atlas_market.json")).then(d=>{if(aok(d))renderAtlas(d)});
fetch("data/market.json",{cache:"no-cache"}).then(r=>r.ok?r.json():null).then(d=>{if(d&&d.schema===1&&(!SNAP.updated||d.updated>=SNAP.updated))render(d)}).catch(()=>{});
}
