function analyze(csv){
const day=86400000;
let rows=csv.trim().split(/\r?\n/).slice(2).map(l=>{let [t,d,s,o,h,lo,c,v,q]=l.split(",");return {t:+t*1000,s,o:+o,h:+h,lo:+lo,c:+c,v:+v}}).sort((a,b)=>a.t-b.t);
if(rows.some(r=>r.s!=="BTC/USD"||![r.t,r.o,r.h,r.lo,r.c,r.v].every(Number.isFinite)||r.o<=0||r.c<=0||r.v<0||r.h<Math.max(r.o,r.c)||r.lo>Math.min(r.o,r.c)))throw Error("invalid rows");
let gaps=rows.slice(1).filter((r,i)=>r.t-rows[i].t!==day).length;
let events=[],last=-Infinity;
for(let i=20;i+5<rows.length;i++){let r=rows[i];if(r.t<Date.parse("2017-01-01")||r.t-last<7*day||rows[i+5].t>=Date.parse("2021-12-22")||rows[i+5].t-rows[i-20].t!==25*day)continue;
if(Math.abs(r.c/rows[i-1].c-1)>.01)continue;
let vs=rows.slice(i-20,i).map(x=>x.v).sort((a,b)=>a-b),med=(vs[9]+vs[10])/2;if(!med)continue;
let j=[i+1,i+2].find(k=>rows[k].c>r.h);
events.push({month:new Date(r.t).toISOString().slice(0,7),signal:r.v>=1.5*med,immediate:rows[i+3].c/rows[i+1].o-1,confirmed:j===undefined?null:rows[j+3].c/rows[j+1].o-1});last=r.t;}
function mean(a){return a.length?a.reduce((s,x)=>s+x,0)/a.length:null}
function metrics(es,k,cost){let a=es.filter(e=>e[k]!==null).map(e=>e[k]-cost),p=a.filter(x=>x>0),n=a.filter(x=>x<0);return {setups:es.length,trades:a.length,mean_trade:mean(a),mean_setup:es.length?a.reduce((s,x)=>s+x,0)/es.length:null,wins:p.length,pf:n.length?p.reduce((s,x)=>s+x,0)/-n.reduce((s,x)=>s+x,0):null}}
let out={rows:rows.length,gaps,first:new Date(rows[0].t).toISOString(),last:new Date(rows.at(-1).t).toISOString(),groups:{}};
for(let [name,es] of [["high_volume",events.filter(e=>e.signal)],["low_volume",events.filter(e=>!e.signal)]]){out.groups[name]=[.007,.015].map(cost=>{let diff=e=>(e.confirmed===null?0:e.confirmed-cost)-(e.immediate-cost);let months=[...new Set(es.map(e=>e.month))],blocks=months.map(m=>es.filter(e=>e.month===m));let seed=12345,boot=[];for(let b=0;b<2000&&blocks.length;b++){let a=[];for(let k=0;k<blocks.length;k++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;a.push(...blocks[Math.floor(seed/4294967296*blocks.length)])}boot.push(mean(a.map(diff)))}boot.sort((a,b)=>a-b);return {cost,immediate:metrics(es,"immediate",cost),confirmed:metrics(es,"confirmed",cost),paired_diff:mean(es.map(diff)),ci95:[boot[50],boot[1950]]}})}
return out;
}
import {readFileSync} from 'node:fs';
console.log(JSON.stringify(analyze(readFileSync(process.argv[2],'utf8')),null,2));
