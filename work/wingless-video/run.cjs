const fs=require('fs'),vm=require('vm'),path=require('path');const view=process.argv[2],steps=Number(process.argv[3]||19200),stride=40;
const root=process.cwd(),geo=JSON.parse(fs.readFileSync('work/wingless-video/'+view+'-mask.json'));let result;
const self={postMessage:x=>result=x};new Function('self',fs.readFileSync('docs/side-flow-worker.js','utf8'))(self);
const out='work/wingless-video/fields/'+view;fs.mkdirSync(out,{recursive:true});const stats=[];const start=Date.now();
function save(frame){if(result.type==='error')throw Error(result.message);const a=new Float32Array(geo.nx*geo.ny*3);a.set(result.ux);a.set(result.uy,geo.nx*geo.ny);a.set(result.rho,geo.nx*geo.ny*2);fs.writeFileSync(path.join(out,String(frame).padStart(4,'0')+'.bin'),Buffer.from(a.buffer));const {ux,uy,rho,...r}=result;stats.push(r);}
self.onmessage({data:{type:'init',geometry:geo,re:1000,U:.03,steps:0}});save(0);
for(let t=0;t<steps;t+=stride){self.onmessage({data:{type:'advance',steps:Math.min(stride,steps-t)}});save(stats.length);if((t+stride)%2000===0)console.log(view,t+stride,'steps',((Date.now()-start)/1000).toFixed(1)+'s','Ma',result.maxMach.toFixed(3),'density',result.maxRhoError.toFixed(4));}
fs.writeFileSync('outputs/W11_WINGLESS_SIMULATION_VIDEOS/'+view.toUpperCase()+'_RUN_STATS.json',JSON.stringify({view,steps,stride,re:1000,U:.03,wall_seconds:(Date.now()-start)/1000,grid:[geo.nx,geo.ny],stats},null,2));console.log('COMPLETE',view,(Date.now()-start)/1000);
