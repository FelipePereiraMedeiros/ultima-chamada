import { serve, launch } from './shot.mjs'; const s=await serve(),b=await launch();const jobs=process.argv.slice(2);
for(const j of jobs){const [url,out,w,h]=j.split('|');const p=await b.newPage({viewport:{width:+w,height:+h}});p.on('pageerror',e=>console.log('ERRO',e.message.slice(0,300)));p.on('console',m=>{if(m.type()==='error'&&!m.text().includes('404'))console.log(m.text().slice(0,500))});await p.goto(`http://localhost:${s.address().port}/${url}`);await p.waitForFunction('window.ok',null,{timeout:120000});await p.screenshot({path:out});await p.close();}
await b.close();s.close();
