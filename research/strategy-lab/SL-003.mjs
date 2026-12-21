function run(raw){
const day=86400;
const parse=s=>{let m=new Map();for(let l of s.trim().split(/\r?\n/).slice(2)){let a=l.split(','),t=Number(a[0]),o=Number(a[3]),c=Number(a[6]);if(!Number.isFinite(t)||!(o>0&&c>0)||m.has(t))throw Error('invalid row');m.set(t,{o,c})}return m};
let [e,b]=raw.map(parse),ts=[...e.keys()].filter(t=>b.has(t)).sort((a,b)=>a-b),groups={};
let last=-Infinity;
for(let t of ts){let y=new Date(t*1000).getUTCFullYear();if(y<2018||y>2025||t-last<5*day)continue;if(!Array.from({length:11},(_,i)=>t+(i-7)*day).every(k=>e.has(k)&&b.has(k)))continue;
let ret=e.get(t).c/e.get(t-day).c-1;if(Math.abs(ret)>.01)continue;last=t;
let rs=e.get(t).c/e.get(t-7*day).c-b.get(t).c/b.get(t-7*day).c;
let g=(y<=2020?'2018-2020':'2021')+'_'+(rs>=.03?'strong':'control');(groups[g]??=[]).push({t,r:e.get(t+3*day).c/e.get(t+day).o-1});}
let stats=(a,c)=>{let r=a.map(x=>x.r-c),w=r.filter(x=>x>0),l=r.filter(x=>x<0);return {n:r.length,mean:r.reduce((a,b)=>a+b,0)/r.length,wins:w.length,pf:w.reduce((a,b)=>a+b,0)/-l.reduce((a,b)=>a+b,0)}};
return {rows:[e.size,b.size],overlap:ts.length,first:new Date(ts[0]*1000).toISOString(),last:new Date(ts.at(-1)*1000).toISOString(),gaps:ts.slice(1).filter((t,i)=>t-ts[i]!==day).length,groups:Object.fromEntries(Object.entries(groups).map(([k,a])=>[k,{normal:stats(a,.007),stress:stats(a,.015)}]))};
}
const urls=["https://raw.githubusercontent.com/bryan-ortiz0/crypto-forecast-analysis/103e98e6b91f3340b466fc2dce141776efb44a0e/data/Bitstamp_ETHUSD_d.csv","https://raw.githubusercontent.com/moazim1993/PlotlyDataViz/main/Bitstamp_BTCUSD_d.csv"];
console.log(JSON.stringify(run(await Promise.all(urls.map(async u=>{let r=await fetch(u);if(!r.ok)throw Error(r.status);return r.text()}))),null,2));