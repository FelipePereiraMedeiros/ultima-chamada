import { createMatch, resumeMatch } from '../js/core/sim.js';
import { HEROES } from '../js/core/kits.js';
import { ITEMS, SLOTS } from '../js/core/data.js';
const n=+(process.argv[2]||20), wins={}, ranks={}, dur=[]; let t0=performance.now(), tiers=[0,0,0,0,0], lvls=[], causes={mist:0,champ:0,mon:0}, arm=0, bad=0, alive={};
for(let s=1;s<=n;s++){
  const m=createMatch({seed:s*7919,allBots:true}); let S=m.S, steps=0, dts=1/30; let pos={};
  while(!S.over&&S.now<1500){m.step(dts);steps++;
    if(steps%300===0){for(const id of S.champs){const u=S.units[id];if(!u.alive)continue;if(!isFinite(u.x+u.z+u.hp)){console.log('NaN',u.name,S.now);process.exit(1)}
      const p=pos[id];if(p&&Math.hypot(p.x-u.x,p.z-u.z)<0.3&&!u.rest&&!u.act&&S.now-u.fightAt>6)bad++;pos[id]={x:u.x,z:u.z};}
      const k=Math.round(S.now/60);(alive[k]=alive[k]||[]).push(m.champs().length);}
    for(const e of m.drain())if(e.t==='death'&&!e.mon)causes[e.by?(S.units[e.by].kind==='c'?'champ':'mon'):'mist']++;}
  dur.push(S.now); if(!S.over)console.log('sem fim',s);
  for(const id of S.champs){const u=S.units[id];tiers[ITEMS[u.equip.arma].r]++;lvls.push(u.level);arm+=SLOTS.filter(k=>k!=='arma'&&u.equip[k]).length;const h=HEROES[u.hero].s;(ranks[h]=ranks[h]||[]).push(u.rank);if(u.rank===1)wins[h]=(wins[h]||0)+1;}
}
const av=a=>(a.reduce((x,y)=>x+y,0)/a.length).toFixed(1);
console.log('partidas',n,'s/partida',((performance.now()-t0)/n/1000).toFixed(2),'duração',av(dur),Math.min(...dur)|0,Math.max(...dur)|0);
console.log('mortes',causes,'parados',bad); console.log('arma por degrau',tiers.map(x=>(x/n).toFixed(1)).join(' '),'nível',av(lvls),'peças',(arm/n/10).toFixed(1));
console.log('vivos por minuto',Object.entries(alive).map(([k,a])=>k+':'+av(a)).join(' '));
console.log(Object.keys(ranks).map(h=>`${h} pos ${av(ranks[h])} v ${wins[h]||0}`).join(' | '));
if(!process.argv[3]){ // salvar e retomar tem de dar o mesmo resultado
  const a=createMatch({seed:5,allBots:true});for(let i=0;i<3000;i++)a.step(1/30);const b=resumeMatch(JSON.parse(JSON.stringify(a.S)));for(let i=0;i<3000;i++){a.step(1/30);b.step(1/30);}
  const f=x=>x.S.champs.map(i=>x.U(i).hp.toFixed(3)).join();console.log('retomada idêntica:',f(a)===f(b));}
