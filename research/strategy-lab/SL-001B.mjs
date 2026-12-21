function analyze(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>{let [d,o,h,lo,c,v,s]=l.split(",");return {d,t:Date.parse(d),o:+o,h:+h,lo:+lo,c:+c,v:+v,s}}).filter(r=>r.d<"2026-01-01");
const day=86400000;let gaps=0;for(let i=1;i<rows.length;i++)if(rows[i].t-rows[i-1].t!==day)gaps++;
let out={gaps,rows:rows.length,periods:{}};
for(const [name,start,end] of [["development","2021-01-01","2024-12-31"],["validation","2025-01-01","2025-12-31"]]){
let events=[],last=-Infinity;for(let i=20;i+4<rows.length;i++){let r=rows[i];if(r.d<start||rows[i+4].d>end||r.t-last<5*day||rows[i+4].t-rows[i-20].t!==24*day)continue;if(Math.abs(r.c/rows[i-1].c-1)>.01)continue;let v=rows.slice(i-20,i).map(x=>x.v).sort((a,b)=>a-b);let med=(v[9]+v[10])/2;if(!(med>0))continue;events.push({d:r.d,signal:r.v>=1.5*med,gross:rows[i+4].c/rows[i+2].o-1});last=r.t;}
function metrics(es,cost){let a=es.map(e=>e.gross-cost),pos=a.filter(x=>x>0),neg=a.filter(x=>x<0);let eq=1,peak=1,dd=0;for(let x of a){eq*=1+x;peak=Math.max(peak,eq);dd=Math.max(dd,1-eq/peak)}return {n:a.length,mean:a.reduce((s,x)=>s+x,0)/a.length,pf:pos.reduce((s,x)=>s+x,0)/-neg.reduce((s,x)=>s+x,0),wins:pos.length,full_notional_drawdown:dd}}
let months=[...new Set(events.map(e=>e.d.slice(0,7)))],groups=months.map(m=>events.filter(e=>e.d.startsWith(m)));let seed=12345;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}let boot=[];for(let b=0;b<2000;b++){let a=[];for(let j=0;j<groups.length;j++)a.push(...groups[Math.floor(rand()*groups.length)]);let s=a.filter(e=>e.signal),c=a.filter(e=>!e.signal);if(s.length&&c.length)boot.push(metrics(s,0).mean-metrics(c,0).mean)}boot.sort((a,b)=>a-b);out.periods[name]={signal:[.007,.015].map(c=>metrics(events.filter(e=>e.signal),c)),control:[.007,.015].map(c=>metrics(events.filter(e=>!e.signal),c)),difference_ci95:[boot[Math.floor(.025*boot.length)],boot[Math.floor(.975*boot.length)]],bootstrap_n:boot.length,months:months.length};}
return out;
}
import {readFileSync} from 'node:fs';
console.log(JSON.stringify(analyze(readFileSync(process.argv[2],'utf8')),null,2));
