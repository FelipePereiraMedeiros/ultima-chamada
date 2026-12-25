import { world, center, neighbors } from '../js/core/world.js';
import { AREAS } from '../js/core/data.js';
const t=performance.now(); const w=world(); console.log('ms',(performance.now()-t)|0,'props',w.props.length,'cols',w.cols.length,'boxes',w.boxes.length,'camps',w.camps.length,'bushes',w.bushes.length,'roads',w.roads.length);
for(let i=0;i<16;i++){const b=w.boxes.filter(b=>b.reg===i);let un=0;for(const x of [...b,...w.camps.filter(c=>c.reg===i)]){if(!w.nav.find(w.hubs[5].x,w.hubs[5].z,x.x,x.z))un++;}
console.log(i,AREAS[i].n,'hub',w.hubs[i].x,w.hubs[i].z,'boxes',b.length,'camps',w.camps.filter(c=>c.reg===i).length,'unreach',un);}
let s=performance.now();for(let k=0;k<50;k++)w.nav.find(-70,-70,60,60);console.log('A* longo ms',(performance.now()-s)/50);
if(process.argv[2]){const N=w.nav.N;for(let r=8;r<N-8;r+=3){let l='';for(let c=8;c<N-8;c+=2){const i=r*N+c;l+=w.nav.blocked[i]?'#':w.roadAt(w.nav.cx(i),w.nav.cz(i))<1.5?'.':' ';}console.log(l)}}
