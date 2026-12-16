CSS = r"""
:root{--bg:#f3f4f8;--fg:#1c1d22;--card:#fff;--line:#dfe2ea;--accent:#4c78a8;--ok:#2e9e5b;--warn:#e0a100;--bad:#d64545;--muted:#6b7080}
body[data-theme=dark]{--bg:#14151a;--fg:#e6e7ee;--card:#1e2027;--line:#343743;--accent:#6aa0d8;--muted:#9a9eb0}
@media(prefers-color-scheme:dark){body[data-theme=auto]{--bg:#14151a;--fg:#e6e7ee;--card:#1e2027;--line:#343743;--accent:#6aa0d8;--muted:#9a9eb0}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;padding:14px 20px;background:var(--card);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}
h1{font-size:20px;margin:0}.tools{display:flex;gap:8px;align-items:center;flex-wrap:wrap}#count{color:var(--muted);font-size:13px}
button{background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:8px;padding:6px 12px;cursor:pointer;font:inherit}button:hover{border-color:var(--accent)}
#slicers{display:flex;flex-wrap:wrap;gap:10px;padding:12px 20px}
.slicer{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:6px 10px;min-width:150px;position:relative}
.slicer summary{cursor:pointer;list-style:none;font-weight:600}.slicer .badge{font-weight:400;color:var(--accent);margin-left:6px}
.slicer .opts{position:absolute;left:0;top:100%;margin-top:4px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px;z-index:30;min-width:200px;box-shadow:0 8px 24px rgba(0,0,0,.2)}
.slicer .list{max-height:220px;overflow:auto;margin-top:6px}.slicer label{display:block;padding:2px 0;cursor:pointer}
.slicer input[type=search],.slicer input[type=number],.slicer input[type=date]{width:100%;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);margin-top:4px}
.slicer .lbl{font-weight:600}
#kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;padding:0 20px 8px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;border-left:5px solid var(--accent)}
.kpi.ok{border-left-color:var(--ok)}.kpi.warn{border-left-color:var(--warn)}.kpi.bad{border-left-color:var(--bad)}
.kpi .k{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em}.kpi .v{font-size:28px;font-weight:700;margin:2px 0}
.kpi .t{font-size:12px;color:var(--muted)}.kpi .bar{height:6px;background:var(--line);border-radius:3px;margin-top:4px;overflow:hidden}.kpi .bar i{display:block;height:100%;background:var(--accent)}
.kpi.ok .bar i{background:var(--ok)}.kpi.warn .bar i{background:var(--warn)}.kpi.bad .bar i{background:var(--bad)}
.kpi svg{width:100%;height:26px;margin-top:4px}
#grid{display:grid;grid-template-columns:repeat(12,1fr);gap:12px;padding:8px 20px 28px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;min-width:0}
.card .h{display:flex;justify-content:space-between;align-items:center;gap:8px;min-height:28px}.card .h b{font-size:14px}.card .h .crumb{color:var(--muted);font-size:12px}
.card .h button{padding:2px 8px;font-size:12px}.empty{color:var(--muted);padding:40px;text-align:center}
.tbl{overflow:auto;max-height:420px}table{border-collapse:collapse;width:100%}th,td{padding:5px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th:first-child,td:first-child,th.t,td.t{text-align:left}th{position:sticky;top:0;background:var(--card);cursor:pointer}tfoot td{font-weight:700}
@media(max-width:800px){#grid{grid-template-columns:1fr}.card{grid-column:1/-1!important}}

.sample-note{margin:0 20px 10px;padding:8px 12px;border:1px solid var(--warn);border-radius:8px;background:var(--card);color:var(--fg)}
@media print{header .tools,#slicers{display:none}body{background:#fff}}
"""

HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title>
<style>__CSS__</style></head><body data-theme="__THEME__">
<header><h1 id="title"></h1><div class="tools"><span id="count"></span>
<button id="reset">Reset filters</button><button id="csv">Export CSV</button>
<button id="themeBtn">Theme</button><button id="print">Print / PDF</button></div></header>
<section id="slicers"></section><section id="kpis"></section><main id="grid"></main>
<script id="spec" type="application/json">__SPEC__</script>
<script>__APP__</script>
<script>__PLOTLY__</script></body></html>"""

APP = r"""
window.addEventListener('DOMContentLoaded', function(){
'use strict';
const SPEC=JSON.parse(document.getElementById('spec').textContent);
const C=SPEC.columns,N=SPEC.n,PAL=SPEC.palette,LOC=SPEC.locale;
const state={slicers:{},xf:{},drill:{},tsort:{}};
const $=(s,e)=>(e||document).querySelector(s);
const el=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!==undefined)e.innerHTML=h;return e;};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pad=n=>String(n).padStart(2,'0');

function fmt(v,f,prefix,suffix){
  if(v===null||v===undefined||Number.isNaN(v)||!Number.isFinite(v))return '\u2013';
  const a=Math.abs(v);let s;
  switch(f){
    case 'int':s=Math.round(v).toLocaleString(LOC);break;
    case 'dec1':s=v.toLocaleString(LOC,{minimumFractionDigits:1,maximumFractionDigits:1});break;
    case 'dec2':s=v.toLocaleString(LOC,{minimumFractionDigits:2,maximumFractionDigits:2});break;
    case 'pct':s=(v*100).toLocaleString(LOC,{maximumFractionDigits:1})+'%';break;
    case 'compact':s=a>=1e9?(v/1e9).toFixed(2)+'B':a>=1e6?(v/1e6).toFixed(2)+'M':a>=1e3?(v/1e3).toFixed(1)+'K':v.toFixed(0);break;
    case 'inr':s=a>=1e7?(v/1e7).toFixed(2)+' Cr':a>=1e5?(v/1e5).toFixed(2)+' L':a>=1e3?(v/1e3).toFixed(1)+'K':v.toFixed(0);break;
    default:s=a>=1000?Math.round(v).toLocaleString(LOC):v.toLocaleString(LOC,{maximumFractionDigits:2});
  }
  return (prefix||'')+s+(suffix||'');
}
function bucket(ms,g){
  const d=new Date(ms),y=d.getUTCFullYear(),m=d.getUTCMonth()+1,dd=d.getUTCDate();
  if(g==='year')return String(y);
  if(g==='quarter')return y+'-Q'+Math.ceil(m/3);
  if(g==='day')return y+'-'+pad(m)+'-'+pad(dd);
  if(g==='week'){const t=new Date(Date.UTC(y,m-1,dd));t.setUTCDate(t.getUTCDate()-((t.getUTCDay()+6)%7));return t.getUTCFullYear()+'-'+pad(t.getUTCMonth()+1)+'-'+pad(t.getUTCDate());}
  return y+'-'+pad(m);
}
function catKey(col,i,grain){
  const v=C[col].values[i];
  if(C[col].type==='date')return v===null?'(blank)':bucket(v,grain||'month');
  return v===null||v===undefined?'(blank)':v;
}
function aggregate(kind,idx,col){
  if(kind==='count')return idx.length;
  const arr=C[col].values;
  if(kind==='distinct'){const s=new Set();for(const i of idx){const v=arr[i];if(v!==null&&v!==undefined)s.add(v);}return s.size;}
  let n=0,sum=0,mn=Infinity,mx=-Infinity;const vals=[];
  for(const i of idx){const v=arr[i];if(v===null||v===undefined||Number.isNaN(v))continue;n++;sum+=v;if(v<mn)mn=v;if(v>mx)mx=v;if(kind==='median')vals.push(v);}
  if(!n)return kind==='sum'?0:null;
  switch(kind){
    case 'sum':return sum;case 'mean':return sum/n;case 'min':return mn;case 'max':return mx;
    case 'median':vals.sort((a,b)=>a-b);return n%2?vals[(n-1)/2]:(vals[n/2-1]+vals[n/2])/2;
  }
  return null;
}
function groupBy(idx,keyFn){const m=new Map();for(const i of idx){const k=keyFn(i);let a=m.get(k);if(!a){a=[];m.set(k,a);}a.push(i);}return m;}

function passes(i,skipXf){
  for(const col in state.slicers){
    const s=state.slicers[col],v=C[col].values[i];
    if(s.kind==='cat'){if(s.sel.size&&!s.sel.has(v===null||v===undefined?'(blank)':v))return false;}
    else{if(v===null||v===undefined)return false;if(s.lo!==null&&v<s.lo)return false;if(s.hi!==null&&v>s.hi)return false;}
  }
  for(const id in state.xf){
    if(id===skipXf)continue;
    const f=state.xf[id];
    if(!f.sel.has(catKey(f.col,i,f.grain)))return false;
  }
  return true;
}
function rows(skipXf){const out=[];for(let i=0;i<N;i++)if(passes(i,skipXf))out.push(i);return out;}

function xs(v){return Array.isArray(v.x)?v.x:[v.x];}
function level(v){
  const list=xs(v),d=state.drill[v.id]||[],lvl=Math.min(d.length,list.length-1);
  const p=list[lvl].split('@');
  return {col:p[0],grain:p[1]||v.grain||'month',last:lvl>=list.length-1,lvl:lvl};
}
function visualRows(v){
  let out=rows(v.id);const d=state.drill[v.id]||[],list=xs(v);
  if(d.length)out=out.filter(i=>d.every((val,k)=>{const p=list[k].split('@');return catKey(p[0],i,p[1]||v.grain||'month')===val;}));
  return out;
}
function pickCategory(v,L,cat){
  if(!L.last){state.drill[v.id]=(state.drill[v.id]||[]).concat([cat]);}
  else{
    let f=state.xf[v.id];
    if(f&&f.sel.has(cat)){f.sel.delete(cat);if(!f.sel.size)delete state.xf[v.id];}
    else{if(!f){f={col:L.col,grain:L.grain,sel:new Set()};state.xf[v.id]=f;}f.sel.add(cat);}
  }
  renderAll();
}

function baseLayout(){
  const cs=getComputedStyle(document.body),fg=cs.getPropertyValue('--fg').trim()||'#222',ln=cs.getPropertyValue('--line').trim()||'#ddd';
  return {paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{color:fg,size:12},margin:{l:55,r:15,t:8,b:50},colorway:PAL,
          xaxis:{gridcolor:ln,automargin:true},yaxis:{gridcolor:ln,automargin:true},legend:{orientation:'h',y:-0.25},height:SPEC.height};
}
function draw(div,data,layout,onClick,h){
  const lay=Object.assign(baseLayout(),layout||{});if(h)lay.height=h;
  Plotly.react(div,data,lay,{responsive:true,displaylogo:false});
  if(div.removeAllListeners)div.removeAllListeners('plotly_click');
  if(onClick&&div.on)div.on('plotly_click',e=>onClick(e.points[0]));
}
function noData(div,h){
  draw(div,[],{xaxis:{visible:false},yaxis:{visible:false},annotations:[{text:'No data for the current filters',showarrow:false,xref:'paper',yref:'paper',x:.5,y:.5}]},null,h);
}

function sortedCats(groups,v,isDate,valueOf){
  let cats=[...groups.keys()];
  if(isDate||v.sort==='label')cats.sort();
  else{cats.sort((a,b)=>(valueOf(b)??-Infinity)-(valueOf(a)??-Infinity));if(v.sort==='asc')cats.reverse();}
  if(v.top&&!isDate)cats=cats.slice(0,v.top);
  return cats;
}
function renderXY(v,div){
  const L=level(v),idx=visualRows(v);if(!idx.length)return noData(div,v.height);
  const isDate=C[L.col].type==='date',groups=groupBy(idx,i=>catKey(L.col,i,L.grain));
  const cats=sortedCats(groups,v,isDate,k=>aggregate(v.agg,groups.get(k),v.y));
  const sel=(state.xf[v.id]||{}).sel;
  const op=cats.map(c=>sel&&!sel.has(c)?0.35:1);
  const series=v.color?[...new Set(idx.map(i=>C[v.color].values[i]))].sort():[null];
  const traces=series.map((s,k)=>{
    const y=cats.map(c=>{const sub=s===null?groups.get(c):groups.get(c).filter(i=>C[v.color].values[i]===s);return sub.length?aggregate(v.agg,sub,v.y):null;});
    const t={name:s===null?(v.ylabel||v.y||v.agg):String(s),hovertemplate:'%{x}<br>%{y:,.2f}<extra></extra>'};
    if(v.type==='bar'){
      t.type='bar';t.marker={opacity:op};
      if(v.horizontal){t.orientation='h';t.x=y;t.y=cats;t.hovertemplate='%{y}<br>%{x:,.2f}<extra></extra>';}else{t.x=cats;t.y=y;}
    }else{
      t.type='scatter';t.x=cats;t.y=y;t.mode='lines+markers';
      if(v.type==='area'){t.fill=v.color?'tonexty':'tozeroy';if(v.color)t.stackgroup='one';}
    }
    return t;
  });
  const lay={barmode:v.stack?'stack':'group',showlegend:!!v.color,
    xaxis:{type:'category',gridcolor:baseLayout().xaxis.gridcolor,automargin:true},
    yaxis:{title:{text:v.ylabel||''},gridcolor:baseLayout().yaxis.gridcolor,automargin:true}};
  if(v.horizontal){lay.yaxis={type:'category',autorange:'reversed',automargin:true};lay.xaxis={title:{text:v.ylabel||''},gridcolor:baseLayout().xaxis.gridcolor};}
  draw(div,traces,lay,p=>pickCategory(v,L,String(v.horizontal?p.y:p.x)),v.height);
}
function renderPie(v,div){
  const L=level(v),idx=visualRows(v);if(!idx.length)return noData(div,v.height);
  const groups=groupBy(idx,i=>catKey(L.col,i,L.grain));
  const cats=sortedCats(groups,v,false,k=>aggregate(v.agg,groups.get(k),v.y));
  const sel=(state.xf[v.id]||{}).sel;
  draw(div,[{type:'pie',labels:cats,values:cats.map(c=>aggregate(v.agg,groups.get(c),v.y)||0),hole:v.type==='donut'?0.5:0,
    marker:{colors:PAL},textinfo:'label+percent',pull:cats.map(c=>sel&&sel.has(c)?0.1:0)}],{showlegend:false,margin:{l:10,r:10,t:10,b:10}},
    p=>pickCategory(v,L,String(p.label)),v.height);
}
function renderTreemap(v,div){
  const idx=visualRows(v);if(!idx.length)return noData(div,v.height);
  const path=v.path,ids=[],labels=[],parents=[],values=[];
  const l1=groupBy(idx,i=>catKey(path[0].split('@')[0],i,path[0].split('@')[1]));
  for(const [k1,a1] of l1){
    ids.push(k1);labels.push(k1);parents.push('');values.push(path.length>1?0:aggregate(v.agg,a1,v.y));
    if(path.length>1){
      const c2=path[1].split('@')[0],g2=path[1].split('@')[1];
      for(const [k2,a2] of groupBy(a1,i=>catKey(c2,i,g2))){ids.push(k1+'|'+k2);labels.push(k2);parents.push(k1);values.push(aggregate(v.agg,a2,v.y)||0);}
    }
  }
  const L={col:path[0].split('@')[0],grain:path[0].split('@')[1]||'month',last:true};
  draw(div,[{type:'treemap',ids,labels,parents,values,branchvalues:'remainder',textinfo:'label+value',marker:{colors:undefined}}],
    {margin:{l:5,r:5,t:5,b:5}},p=>{if(!p.parent)pickCategory(v,L,String(p.label));},v.height);
}
function renderScatter(v,div){
  let idx=visualRows(v);if(!idx.length)return noData(div,v.height);
  if(idx.length>5000){const step=Math.ceil(idx.length/5000);idx=idx.filter((_,k)=>k%step===0);}
  const xv=C[v.x].values,yv=C[v.y].values;
  const series=v.color?[...new Set(idx.map(i=>C[v.color].values[i]))].sort():[null];
  const traces=series.map(s=>{
    const sub=s===null?idx:idx.filter(i=>C[v.color].values[i]===s);
    const t={type:'scatter',mode:'markers',name:s===null?'':String(s),x:sub.map(i=>xv[i]),y:sub.map(i=>yv[i]),marker:{opacity:.7}};
    if(v.size){const sz=C[v.size].values;const mx=Math.max(...sub.map(i=>Math.abs(sz[i]||0)))||1;t.marker.size=sub.map(i=>6+24*Math.abs(sz[i]||0)/mx);}
    return t;
  });
  draw(div,traces,{showlegend:!!v.color,xaxis:{title:{text:v.x}},yaxis:{title:{text:v.y}}},null,v.height);
}
function renderHist(v,div){
  const idx=visualRows(v);if(!idx.length)return noData(div,v.height);
  const xv=C[v.x].values;
  const series=v.color?[...new Set(idx.map(i=>C[v.color].values[i]))].sort():[null];
  const traces=series.map(s=>({type:'histogram',name:s===null?v.x:String(s),nbinsx:v.bins||20,opacity:v.color?0.65:1,
    x:(s===null?idx:idx.filter(i=>C[v.color].values[i]===s)).map(i=>xv[i]).filter(z=>z!==null)}));
  draw(div,traces,{barmode:'overlay',showlegend:!!v.color,xaxis:{title:{text:v.x}},yaxis:{title:{text:'Count'}}},null,v.height);
}
function renderBox(v,div){
  const L=level(v),idx=visualRows(v);if(!idx.length)return noData(div,v.height);
  const yv=C[v.y].values;
  draw(div,[{type:'box',x:idx.map(i=>catKey(L.col,i,L.grain)),y:idx.map(i=>yv[i]),boxpoints:'outliers'}],
    {showlegend:false,xaxis:{type:'category'},yaxis:{title:{text:v.y}}},null,v.height);
}
function renderHeat(v,div){
  const idx=visualRows(v);if(!idx.length)return noData(div,v.height);
  const px=v.x.split('@'),py=v.y.split('@');
  const g=groupBy(idx,i=>catKey(px[0],i,px[1])+'\u0001'+catKey(py[0],i,py[1]));
  const X=[...new Set(idx.map(i=>catKey(px[0],i,px[1])))].sort(),Y=[...new Set(idx.map(i=>catKey(py[0],i,py[1])))].sort();
  const z=Y.map(y=>X.map(x=>{const a=g.get(x+'\u0001'+y);return a?aggregate(v.agg,a,v.value):null;}));
  const L={col:px[0],grain:px[1]||'month',last:true};
  draw(div,[{type:'heatmap',x:X,y:Y,z:z,colorscale:'Blues',hoverongaps:false}],{xaxis:{type:'category'},yaxis:{type:'category'}},
    p=>pickCategory(v,L,String(p.x)),v.height);
}
function renderTable(v,div){
  const idx=rows(v.id);
  if(!idx.length){div.innerHTML='<div class="empty">No data for the current filters</div>';return;}
  const rc=v.rows.map(r=>r.split('@')),key=i=>rc.map(p=>catKey(p[0],i,p[1])).join('\u0001');
  const groups=groupBy(idx,key);
  const heads=v.rows.map(r=>r.split('@')[0]).concat(v.values.map(x=>x.label));
  let data=[...groups.entries()].map(([k,a])=>k.split('\u0001').concat(v.values.map(x=>aggregate(x.agg,a,x.col))));
  const ts=state.tsort[v.id]||{k:v.rows.length,dir:-1};
  data.sort((a,b)=>{const x=a[ts.k],y=b[ts.k];return (typeof x==='number'&&typeof y==='number'?(x??-Infinity)-(y??-Infinity):String(x).localeCompare(String(y)))*ts.dir;});
  data=data.slice(0,v.top||50);
  const mx=v.values.map((_,j)=>Math.max(...data.map(r=>Math.abs(r[v.rows.length+j]||0)))||1);
  let h='<table><thead><tr>'+heads.map((x,k)=>`<th data-k="${k}" class="${k<v.rows.length?'t':''}">${esc(x)}${ts.k===k?(ts.dir<0?' \u25BC':' \u25B2'):''}</th>`).join('')+'</tr></thead><tbody>';
  for(const r of data){
    h+='<tr>'+r.map((c,k)=>{
      if(k<v.rows.length)return `<td class="t">${esc(c)}</td>`;
      const j=k-v.rows.length,pc=Math.round(100*Math.abs(c||0)/mx[j]);
      return `<td style="background:linear-gradient(90deg,rgba(76,120,168,.28) ${pc}%,transparent ${pc}%)">${fmt(c,v.values[j].fmt)}</td>`;}).join('')+'</tr>';
  }
  h+='</tbody><tfoot><tr><td class="t" colspan="'+v.rows.length+'">Total</td>'+v.values.map(x=>`<td>${fmt(aggregate(x.agg,idx,x.col),x.fmt)}</td>`).join('')+'</tr></tfoot></table>';
  div.innerHTML='<div class="tbl">'+h+'</div>';
  div.querySelectorAll('th').forEach(th=>th.addEventListener('click',()=>{
    const k=Number(th.dataset.k);const cur=state.tsort[v.id];state.tsort[v.id]={k:k,dir:cur&&cur.k===k?-cur.dir:-1};renderTable(v,div);}));
}
const RENDER={bar:renderXY,line:renderXY,area:renderXY,pie:renderPie,donut:renderPie,treemap:renderTreemap,scatter:renderScatter,hist:renderHist,box:renderBox,heatmap:renderHeat,table:renderTable};

function kpiValue(k,idx){
  if(k.ratio){const a=aggregate(k.ratio[0][0],idx,k.ratio[0][1]),b=aggregate(k.ratio[1][0],idx,k.ratio[1][1]);return b?a/b:null;}
  return aggregate(k.agg,idx,k.col);
}
function renderKpis(idx){
  const box=$('#kpis');box.innerHTML='';
  SPEC.kpis.forEach(k=>{
    const val=kpiValue(k,idx),card=el('div','kpi');
    let cls='',tgt='';
    if(k.target!==null&&k.target!==undefined&&val!==null){
      const r=k.good==='low'?k.target/(val||1e-9):val/k.target;
      cls=r>=1?'ok':r>=0.8?'warn':'bad';
      tgt=`<div class="t">Target ${esc(fmt(k.target,k.fmt,k.prefix,k.suffix))} \u00B7 ${Math.round(100*val/k.target)}%</div><div class="bar"><i style="width:${Math.min(100,Math.max(0,100*(k.good==='low'?k.target/(val||1e-9):val/k.target)))}%"></i></div>`;
    }
    if(cls)card.classList.add(cls);
    let spark='';
    if(SPEC.dateCol&&k.spark!==false){
      const g=groupBy(idx,i=>catKey(SPEC.dateCol,i,'month')),keys=[...g.keys()].sort(),pts=keys.map(x=>kpiValue(k,g.get(x)));
      const ok=pts.filter(p=>p!==null);
      if(ok.length>1){const lo=Math.min(...ok),hi=Math.max(...ok),w=100/(pts.length-1);
        spark='<svg viewBox="0 0 100 26" preserveAspectRatio="none"><polyline fill="none" stroke="currentColor" stroke-width="1.5" opacity=".55" points="'+
          pts.map((p,j)=>(j*w).toFixed(1)+','+(p===null?13:(24-22*((p-lo)/((hi-lo)||1))).toFixed(1))).join(' ')+'"/></svg>';}
    }
    card.innerHTML=`<div class="k">${esc(k.label)}</div><div class="v">${esc(fmt(val,k.fmt,k.prefix,k.suffix))}</div>${tgt}${spark}`;
    box.append(card);
  });
}

const cards={};
function buildGrid(){
  const g=$('#grid');
  SPEC.visuals.forEach(v=>{
    const card=el('div','card');card.style.gridColumn='span '+(v.span||6);
    const head=el('div','h'),body=el('div','body');card.append(head,body);g.append(card);cards[v.id]={head:head,body:body};
  });
}
function renderVisual(v){
  const c=cards[v.id],d=state.drill[v.id]||[],f=state.xf[v.id];
  c.head.innerHTML='';
  const t=el('b','',esc(v.title||''));c.head.append(t);
  const right=el('span');
  if(d.length||f){
    const cr=el('span','crumb',esc(d.concat(f?[...f.sel]:[]).join(' \u203A ')+' '));right.append(cr);
  }
  if(d.length){const b=el('button','','\u2191 Up');b.onclick=()=>{state.drill[v.id]=d.slice(0,-1);renderAll();};right.append(b);}
  if(f){const b=el('button','','Clear');b.onclick=()=>{delete state.xf[v.id];renderAll();};right.append(b);}
  c.head.append(right);
  RENDER[v.type](v,c.body);
}
function renderAll(){
  const idx=rows();
  $('#count').textContent=idx.length.toLocaleString()+' of '+N.toLocaleString()+' rows';
  renderKpis(idx);
  SPEC.visuals.forEach(renderVisual);
}

function buildSlicers(){
  const box=$('#slicers');box.innerHTML='';
  SPEC.slicers.forEach(s=>{
    const col=C[s.col],wrap=el('div','slicer');
    if(col.type==='cat'){
      const vals=[...new Set(col.values.map(x=>x===null?'(blank)':x))].sort();
      const d=el('details'),sm=el('summary','',esc(s.label)+' <span class="badge">All</span>'),opts=el('div','opts');
      const search=el('input');search.type='search';search.placeholder='Search\u2026';
      const list=el('div','list');
      vals.slice(0,300).forEach(v=>{const lab=el('label'),cb=el('input');cb.type='checkbox';cb.value=v;lab.append(cb,document.createTextNode(' '+v));list.append(lab);});
      opts.append(search,list);d.append(sm,opts);wrap.append(d);
      list.addEventListener('change',()=>{
        const sel=new Set([...list.querySelectorAll('input:checked')].map(x=>x.value));
        if(sel.size)state.slicers[s.col]={kind:'cat',sel:sel};else delete state.slicers[s.col];
        $('.badge',sm).textContent=sel.size?(sel.size===1?[...sel][0]:sel.size+' selected'):'All';renderAll();});
      search.addEventListener('input',()=>{const q=search.value.toLowerCase();list.querySelectorAll('label').forEach(l=>{l.style.display=l.textContent.toLowerCase().includes(q)?'':'none';});});
    }else{
      wrap.append(el('div','lbl',esc(s.label)));
      const lo=el('input'),hi=el('input'),isD=col.type==='date';
      lo.type=hi.type=isD?'date':'number';if(!isD)lo.step=hi.step='any';
      lo.placeholder='min';hi.placeholder='max';
      const upd=()=>{
        const parse=x=>x===''?null:(isD?Date.parse(x):Number(x));
        const a=parse(lo.value);let b=parse(hi.value);if(b!==null&&isD)b+=86399999;
        if(a===null&&b===null)delete state.slicers[s.col];else state.slicers[s.col]={kind:'range',lo:a,hi:b};renderAll();};
      lo.addEventListener('change',upd);hi.addEventListener('change',upd);wrap.append(lo,hi);
    }
    box.append(wrap);
  });
}
// Text cells that start with = + - @ (or a tab/CR) would run as formulas in a spreadsheet: prefix a quote.
function csvCell(x){
  let s=String(x===null||x===undefined?'':x);
  if(typeof x==='string'&&/^[=+\-@\t\r]/.test(s))s="'"+s;
  return /[",\n\r]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;
}
function exportCsv(){
  const names=Object.keys(C),idx=rows(),q=csvCell;
  const lines=[names.join(',')];
  idx.forEach(i=>lines.push(names.map(n=>{const v=C[n].values[i];return q(C[n].type==='date'&&v!==null?new Date(v).toISOString().slice(0,10):v);}).join(',')));
  const a=el('a');a.href=URL.createObjectURL(new Blob([lines.join('\n')],{type:'text/csv'}));a.download='filtered_data.csv';a.click();
}
$('#title').textContent=SPEC.title;
if(SPEC.sampled){const b=el('div','sample-note');
  b.textContent='Showing a random sample of '+SPEC.sampled.used.toLocaleString()+' of '+SPEC.sampled.total.toLocaleString()+' rows: totals and counts describe the sample, not the full data.';
  $('#kpis').parentNode.insertBefore(b,$('#kpis'));}
$('#reset').onclick=()=>{state.slicers={};state.xf={};state.drill={};buildSlicers();renderAll();};
$('#csv').onclick=exportCsv;
$('#print').onclick=()=>window.print();
$('#themeBtn').onclick=()=>{const b=document.body;b.dataset.theme=b.dataset.theme==='dark'?'light':'dark';renderAll();};
buildSlicers();buildGrid();renderAll();
window.__qp={csvCell:csvCell,state:state,rows:rows,renderAll:renderAll,fmt:fmt,aggregate:aggregate,SPEC:SPEC};
});
"""
