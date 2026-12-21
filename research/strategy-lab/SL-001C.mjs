function analyze(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>{let [d,o,h,lo,c,v,s]=l.split(",");return {d,t:Date.parse(d),o:+o,h:+h,lo:+lo,c:+c,v:+v,s}}).filter(r=>r.d<"2026-01-01");
const day=86400000;let gaps=0;for(let i=1;i<rows.length;i++)if(rows[i].t-rows[i-1].t!==day)gaps++;
if(gaps||rows.some(r=>!Number.isFinite(r.o)||!Number.isFinite(r.c)||!Number.isFinite(r.v)||r.o<=0||r.c<=0||r.v<0))throw Error("invalid data");
let out={rows:rows.length,gaps,periods:{}};
function mean(a){return a.length?a.reduce((s,x)=>s+x,0)/a.length:null}
function metrics(es,k,cost){let a=es.map(e=>e[k]-cost),p=a.filter(x=>x>0),n=a.filter(x=>x<0);return {n:a.length,mean:mean(a),wins:p.length,pf:n.length?p.reduce((s,x)=>s+x,0)/-n.reduce((s,x)=>s+x,0):null}}
for(const [name,start,end] of [["development","2021-01-01","2024-12-31"],["validation","2025-01-01","2025-12-31"]]){
let events=[],last=-Infinity;for(let i=20;i+4<rows.length;i++){let r=rows[i];if(r.d<start||rows[i+4].d>end||r.t-last<6*day)continue;if(Math.abs(r.c/rows[i-1].c-1)>.01)continue;let v=rows.slice(i-20,i).map(x=>x.v).sort((a,b)=>a-b),med=(v[9]+v[10])/2;if(!(med>0))continue;events.push({d:r.d,signal:r.v>=1.5*med,early:rows[i+3].c/rows[i+1].o-1,late:rows[i+4].c/rows[i+2].o-1});last=r.t;}
let s=events.filter(e=>e.signal),c=events.filter(e=>!e.signal),months=[...new Set(s.map(e=>e.d.slice(0,7)))],groups=months.map(m=>s.filter(e=>e.d.startsWith(m)));let seed=12345,boot=[];function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}for(let b=0;b<2000;b++){let a=[];for(let j=0;j<groups.length;j++)a.push(...groups[Math.floor(rand()*groups.length)]);if(a.length)boot.push(mean(a.map(e=>e.early-e.late)))}boot.sort((a,b)=>a-b);
out.periods[name]={signal:[.007,.015].map(cost=>({cost,early:metrics(s,"early",cost),late:metrics(s,"late",cost)})),control:[.007,.015].map(cost=>({cost,early:metrics(c,"early",cost),late:metrics(c,"late",cost)})),paired_difference:mean(s.map(e=>e.early-e.late)),ci95:[boot[Math.floor(.025*boot.length)],boot[Math.floor(.975*boot.length)]],months:months.length,bootstrap_n:boot.length};}
return out;
}
import {readFileSync} from 'node:fs';
console.log(JSON.stringify(analyze(readFileSync(process.argv[2],'utf8')),null,2));
