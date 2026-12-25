/* node tests/shot.mjs url saida [w] [h] [espera] — servidor estático embutido */
import { createServer } from 'http'; import { readFileSync, existsSync } from 'fs'; import { extname, join } from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire('/opt/npm-tools/node_modules/')('playwright');
const T={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.png':'image/png','.woff2':'font/woff2'};
export function serve(){return new Promise(r=>{const s=createServer((q,a)=>{const p=join(process.cwd(),decodeURIComponent(q.url.split('?')[0]));if(!existsSync(p)||p.endsWith('/')){a.writeHead(404);return a.end()}a.writeHead(200,{'content-type':T[extname(p)]||'application/octet-stream'});a.end(readFileSync(p))}).listen(0,()=>r(s))})}
export const launch=()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
if(process.argv[1].endsWith('shot.mjs')){const [,,url,out,w=1400,h=900,wait=0]=process.argv;const s=await serve(),b=await launch(),p=await b.newPage({viewport:{width:+w,height:+h}});p.on('console',m=>console.log('>',m.text().slice(0,400)));p.on('pageerror',e=>console.log('ERRO',e.message.slice(0,600)));
await p.goto(`http://localhost:${s.address().port}/${url}`);await p.waitForFunction('window.ok',null,{timeout:90000}).catch(()=>console.log('timeout'));if(+wait)await p.waitForTimeout(+wait);await p.screenshot({path:out});await b.close();s.close();}
