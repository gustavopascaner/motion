#!/usr/bin/env node
// Motor bang: el video se arma como página HTML + CSS + SVG + GSAP (<work>/bang/index.html + bang/kit.js), con la cámara, el
// oficio anti-presentación y los recursos de bang-motion (vendor/bang-motion; guía en reference/bang.md).
//   node bang.js init <work> [--starter=<nombre>] [--kit]  → <work>/bang/ (index.html si no existe, data.js, kit.js, gsap.min.js, fonts.css + fonts/)
//   node bang.js stills <work> [--at=1,5.2]                → recorre todo el video (errores, avisos) + cuadros clave en <work>/stills y <work>/sheet.jpg
//   node bang.js render <work> [--par=8]                   → <work>/video.mp4 + timeline.json + sfx.json (después: mix.py, qc.py; o todo con finish.sh)
//   node bang.js log <work>                                → guarda el tratamiento en ~/.config/motion/bang/<marca>.json (historial para no repetir)
//   node bang.js history <marca>                           → últimos tratamientos de la marca
// --starter parte de un starter de vendor/bang-motion/assets (opener, explainer, explainer-kartun, explainer-jurnalisme,
//   explainer-katalog, explainer-sketsa, explainer-panggung) adaptado: sin CDN, tamaño del formato y el kit como complemento.
// --kit vuelve a copiar el kit de la skill al work (por defecto cada video conserva el kit con el que se hizo).
const fs=require('fs'),path=require('path'),os=require('os'),{spawn,spawnSync}=require('child_process');
const {CHROME,fileURL,logTime}=require('./platform.js');
const SK=path.resolve(__dirname,'..'),ENG=path.join(SK,'engine'),VEND=path.join(SK,'vendor','bang-motion');
const FORMATS={'9:16':[1080,1920],'1:1':[1080,1080],'4:5':[1080,1350],'16:9':[1920,1080]};
const HIST=path.join(os.homedir(),'.config','motion','bang');
const rj=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const [cmd,WD0,...rest]=process.argv.slice(2);const opt=Object.fromEntries(rest.filter(a=>a.startsWith('--')).map(a=>{const[k,v]=a.slice(2).split('=');return[k,v??true];}));
if(!cmd||!WD0){console.log(fs.readFileSync(__filename,'utf8').split('\n').filter(l=>l.startsWith('//')).join('\n'));process.exit(cmd?1:0);}

function brandOf(slug){const dir=require('./design.js').brandDir(slug),f=path.join(dir,'brand.json');
  if(!fs.existsSync(f))throw new Error(`No existe la marca "${slug}" (${f})`);const b=rj(f),faces=[];
  for(const k in b.fonts||{})for(const x of b.fonts[k].files||[]){const p=path.isAbsolute(x.file)?x.file:path.join(dir,x.file);
    if(!fs.existsSync(p))throw new Error(`Falta la tipografía ${p}: correr brand.py setup ${slug}`);
    faces.push({family:b.fonts[k].family,weight:x.weight||'400',style:x.style||(b.fonts[k].italic&&k==='accent'?'italic':'normal'),src:p});}
  return {b,faces};}

function starterHtml(name,W,H){const f=[name,'starter-'+name,'starter-'+name+'.html',name+'.html'].map(n=>path.join(VEND,'assets',n)).find(p=>fs.existsSync(p)&&fs.statSync(p).isFile());
  if(!f)throw new Error(`no existe el starter "${name}" (ver ${path.join(VEND,'assets')})`);let s=fs.readFileSync(f,'utf8');
  s=s.replace(/<link[^>]*fonts\.(googleapis|gstatic)\.com[^>]*>\s*/g,'').replace(/@import\s+url\([^)]*fonts\.googleapis[^)]*\);?/g,'')
     .replace(/<script\s+src="https:\/\/[^"]*gsap[^"]*"><\/script>/,'<script src="data.js"></script>\n<script src="gsap.min.js"></script>')
     .replace(/(<head[^>]*>)/,`$1\n<link rel="stylesheet" href="fonts.css">`)
     .replace(/width:1920px;height:1080px/g,`width:${W}px;height:${H}px`).replace(/const W=1920,H=1080/g,`const W=${W},H=${H}`).replace(/viewBox="0 0 1920 1080"/g,`viewBox="0 0 ${W} ${H}"`)
     .replace(/<\/body>/,'<script src="kit-addon.js"></script>\n</body>');
  const left=[...new Set((s.match(/https:\/\/(?!github\.com|youtube\.com)[^"' )]+/g)||[]))];
  return {html:`<!-- Starter "${path.basename(f)}" de bang-motion adaptado por bang.js: GSAP local, sin Google Fonts (usar var(--f-display) etc. de fonts.css),
     tamaño ${W}×${H} donde se pudo, kit como complemento (subtítulos, grano, SFX, chequeos; DURATION = total de la voz).
     Pendiente a mano: paleta y tipografías placeholder → marca, DUR = DATA.total, recomponer para el formato, y el contenido. -->\n`+s,left};}

function prepare(WD,{kit=false,starter=null}={}){
  const cfg=rj(path.join(WD,'config.json'));if(!fs.existsSync(path.join(WD,'words.json')))throw new Error('Falta words.json: correr tts.py primero');
  const vo=rj(path.join(WD,'words.json')),[W,H]=FORMATS[cfg.format||'9:16']||cfg.size,fps=cfg.fps||30,total=+(vo.voice_end+(cfg.tail??1.6)).toFixed(3);
  const {b,faces}=brandOf(cfg.brand||'editorial'),BD=path.join(WD,'bang'),FD=path.join(BD,'fonts');fs.mkdirSync(FD,{recursive:true});
  const idx=path.join(BD,'index.html');let warn=[];
  if(!fs.existsSync(idx)){if(starter){const r=starterHtml(String(starter),W,H);fs.writeFileSync(idx,r.html);warn=r.left.map(u=>`el starter todavía pide ${u}: sin red no carga`);}
    else fs.writeFileSync(idx,fs.readFileSync(path.join(SK,'bang','plantilla.html'),'utf8').replace(/<NAME>/g,cfg.name||'VIDEO'));}
  const kitSrc=path.join(SK,'bang','kit.js');
  if(kit||!fs.existsSync(path.join(BD,'kit.js')))fs.copyFileSync(kitSrc,path.join(BD,'kit.js'));
  if(/kit-addon\.js/.test(fs.readFileSync(idx,'utf8')))fs.writeFileSync(path.join(BD,'kit-addon.js'),'(function(){\n'+fs.readFileSync(path.join(BD,'kit.js'),'utf8')+'\nATTACH();})();\n');
  const gs=path.join(ENG,'node_modules','gsap','dist','gsap.min.js');if(!fs.existsSync(gs))throw new Error(`Falta GSAP (${gs}): correr install.sh`);
  fs.copyFileSync(gs,path.join(BD,'gsap.min.js'));
  const css=faces.map(f=>{const n=path.basename(f.src);fs.copyFileSync(f.src,path.join(FD,n));return `@font-face{font-family:"${f.family}";src:url("fonts/${encodeURIComponent(n)}");font-weight:${f.weight};font-style:${f.style}}`;}).join('\n');
  fs.writeFileSync(path.join(BD,'fonts.css'),css+'\n');
  const data={W,H,fps,total,voice_end:vo.voice_end,words:vo.words.map(w=>({w:w.w,s:w.s,e:w.e,beat:w.beat,...(w.d!=null?{d:w.d}:{})})),
    beats:vo.beats.map(x=>({id:x.id,text:x.text,s:x.s,e:x.e})),brand:{colors:b.colors,fonts:b.fonts,captions:b.captions,style:b.style,name:b.name},
    cfg:{name:cfg.name,keywords:cfg.keywords||[],captions:cfg.captions,grain:cfg.grain,tone:cfg.tone}};
  fs.writeFileSync(path.join(BD,'data.js'),'window.DATA='+JSON.stringify(data)+';\n');
  return {cfg,vo,W,H,fps,total,BD,idx,warn};}

async function browser(){const puppeteer=require(path.join(ENG,'node_modules','puppeteer-core'));
  return puppeteer.launch({executablePath:CHROME,headless:true,protocolTimeout:0,args:['--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--allow-file-access-from-files','--force-device-scale-factor=1','--hide-scrollbars','--force-color-profile=srgb','--mute-audio']});}
async function page(br,P,errs){const p=await br.newPage();p.on('pageerror',e=>errs&&errs.push(String(e.message||e).split('\n')[0]));
  await p.setViewport({width:P.W,height:P.H});await p.goto(fileURL(P.idx)+'?clean=1');
  await p.waitForFunction('(window.OPENER&&window.OPENER.ready===true)||!!window.ERR',{timeout:60000}).catch(()=>{});
  const e=await p.evaluate('window.ERR||(window.OPENER&&window.OPENER.ready?null:"la página no quedó lista (¿falta GO() al final del script?)")');if(e)throw new Error('index.html: '+e);return p;}
async function seek(p,t){const r=await p.evaluate(async t=>{try{window.OPENER.seek(t);}catch(e){return String(e.message||e);}
  return null;},t);if(r)throw new Error(`en ${t.toFixed(2)} s: ${r}`);}
const shotOf=(p,P,q=92,scale=1)=>p.screenshot({type:'jpeg',quality:q,clip:{x:0,y:0,width:P.W,height:P.H,scale},optimizeForSpeed:true});

const {resolveSfx}=require('./sfxres.js');

async function stills(WD){const P=prepare(WD);P.warn.forEach(w=>console.log('⚠️  '+w));const errs=[],br=await browser();try{const p=await page(br,P,errs);
  // recorrido completo a 6 cuadros por segundo: errores, textos fuera de cuadro o chicos (≥ 5 muestras ≈ 0,8 s: las entradas no cuentan),
  // palabras en pantalla y movimiento (miniaturas sin subtítulos ni grano)
  const dt=1/6,tw=54,th=Math.round(54*P.H/P.W),thumbs=[],cnt=new Map(),first=new Map(),busy=[],e2=[];let dark=0,n=0,bn=0,ba=0,bm=0;
  for(let t=0;t<=P.total+1e-6;t+=dt){try{await seek(p,t);}catch(x){e2.push(x.message);if(e2.length>5)break;continue;}
    const c=await p.evaluate(()=>{window.QUIET=true;window.OPENER.seek(window.OPENER.tl?window.OPENER.tl.time():0);const r=window.OPENER.check?window.OPENER.check():{out:[],small:[],words:0};
      return {...r,tone:window.OPENER.tone?window.OPENER.tone(window.OPENER.tl.time()):'light'};});
    thumbs.push(await shotOf(p,P,80,tw/P.W));await p.evaluate(()=>{window.QUIET=false;});
    for(const k of [...c.out.map(x=>'texto fuera de cuadro: "'+x+'"'),...c.small.map(x=>'texto chico (< 30 px): "'+x+'"')]){cnt.set(k,(cnt.get(k)||0)+1);if(!first.has(k))first.set(k,t);}
    if(c.words>14){if(!bn)ba=t;bn++;bm=Math.max(bm,c.words);}else{if(bn>=6)busy.push([ba,t,bm]);bn=0;bm=0;}
    if(c.tone==='dark')dark++;n++;}
  if(bn>=6)busy.push([ba,P.total,bm]);
  // movimiento: miniaturas en gris (ffmpeg) y diferencia media entre muestras seguidas
  const raw=spawnSync('ffmpeg',['-v','error','-f','image2pipe','-c:v','mjpeg','-i','-','-vf',`scale=${tw}:${th}`,'-f','rawvideo','-pix_fmt','gray','-'],{input:Buffer.concat(thumbs),maxBuffer:1<<28}).stdout||Buffer.alloc(0);
  const fsz=tw*th,quiet=[];let st=0,sa=0;const endQ=t=>{if(st>=15&&sa<P.vo.voice_end-.5)quiet.push([sa,Math.min(t,P.vo.voice_end)]);st=0;};
  for(let i=1;i*fsz+fsz<=raw.length;i++){let s=0;for(let j=0;j<fsz;j++)s+=Math.abs(raw[i*fsz+j]-raw[(i-1)*fsz+j]);const t=i*dt;
    if(s/fsz<.35){if(!st)sa=t-dt;st++;}else endQ(t-dt);}endQ(P.total);
  const dir=[],f1=x=>x.toFixed(1);
  quiet.forEach(([a,b])=>dir.push(`casi quieto ${f1(b-a)} s (de ${f1(a)} a ${f1(b)} s): que algo viva (cámara, fondo, protagonista) o se vaya armando`));
  busy.forEach(([a,b,m])=>dir.push(`mucho texto en pantalla (${m} palabras, de ${f1(a)} a ${f1(b)} s): dejar solo la palabra clave`));
  if(n&&dark/n>.35)dir.push(`fondo oscuro el ${Math.round(dark/n*100)} % del video (según TONE): en /motion predominan los claros; si el concepto lo pide, justificarlo en direccion.md`);
  const trf=path.join(WD,'tratamiento.json');
  if(!fs.existsSync(trf))dir.push('falta tratamiento.json (idea, estilo, starter, huella)');
  else{const t=rj(trf),h=path.join(HIST,(P.cfg.brand||'editorial')+'.json'),prev=fs.existsSync(h)?rj(h).filter(x=>x.work!==WD).slice(-1)[0]:null;
    if(!t.estilo||!t.huella)dir.push('tratamiento.json sin "estilo" o "huella" (ver reference/bang.md)');
    else if(prev&&prev.estilo===t.estilo&&prev.huella===t.huella)dir.push(`mismo estilo y huella que el video bang anterior de la marca (${prev.name}): cambiar el concepto o la estructura`);}
  // cuadros clave: 60 % de cada beat + final (o --at)
  let ts=opt.at&&opt.at!==true?String(opt.at).split(',').map(Number):[...P.vo.beats.map(b=>b.s+(b.e-b.s)*.6),P.total-.2];
  ts=[...new Set(ts.map(t=>+Math.max(0,Math.min(P.total-.04,t)).toFixed(2)))].sort((a,b)=>a-b);
  const SD=path.join(WD,'stills');fs.rmSync(SD,{recursive:true,force:true});fs.mkdirSync(SD);
  for(const[i,t]of ts.entries()){await seek(p,t);fs.writeFileSync(path.join(SD,`${String(i+1).padStart(2,'0')}.jpg`),await shotOf(p,P,85));}
  const port=P.H>P.W,cols=port?8:5,cw=port?170:270;
  spawnSync('ffmpeg',['-v','error','-y','-i',path.join(SD,'%02d.jpg'),'-vf',`scale=${cw}:-1,tile=${cols}x${Math.ceil(ts.length/cols)}:padding=4:color=black`,'-frames:v','1',path.join(WD,'sheet.jpg')]);
  const said=t=>P.vo.words.filter(w=>w.s<=t+.4&&w.e>=t-.8).map(w=>w.w).join(' ');
  console.log(`${P.vo.beats.length} beats · ${P.total.toFixed(1)} s · ${P.W}×${P.H}`);
  ts.forEach((t,i)=>console.log(`${String(i+1).padStart(2)}  ${t.toFixed(2).padStart(6)} s  ${said(t)}`));
  const allErr=[...new Set([...errs,...e2])];allErr.forEach(e=>console.log('✗ '+e));
  [...cnt].filter(([k,c])=>c>=5).forEach(([k])=>console.log(`⚠️  ${k} (desde ${first.get(k).toFixed(1)} s)`));
  if(dir.length){console.log('Dirección:');dir.forEach(d=>console.log('⚠️  '+d));}
  console.log(`hoja: ${path.join(WD,'sheet.jpg')} (${ts.length} cuadros, en orden; ${cols} por fila)`);if(allErr.length)process.exitCode=1;}finally{await br.close();}}

async function render(WD){const t0=Date.now(),P=prepare(WD),N=Math.ceil(P.total*P.fps-1e-9),K=Math.max(1,Math.min(+(opt.par||8),os.cpus().length));
  const per=Math.ceil(N/K),dir=path.join(WD,'bang','chunks');fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
  const errs=[],br=await browser();let list=[];
  try{await Promise.all(Array.from({length:K},async(_,k)=>{const a=k*per,b=Math.min(N,a+per);if(a>=b)return;const p=await page(br,P,errs),out=path.join(dir,`c${String(k).padStart(2,'0')}.mp4`);
    const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(P.fps),'-c:v','mjpeg','-i','-','-vf','scale=in_range=full:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-color_range','tv','-r',String(P.fps),out],{stdio:['pipe','inherit','inherit']});
    for(let f=a;f<b;f++){await seek(p,f/P.fps);const buf=await shotOf(p,P,93);if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
    ff.stdin.end();await new Promise(r=>ff.on('close',r));
    if(k===0)list=await p.evaluate(()=>window.SFX||[]);}));}finally{await br.close();}
  if(errs.length)throw new Error('errores en la página: '+[...new Set(errs)].join(' | '));
  const chunks=fs.readdirSync(dir).filter(f=>f.endsWith('.mp4')).sort(),lf=path.join(dir,'list.txt');fs.writeFileSync(lf,chunks.map(f=>`file '${f}'`).join('\n'));
  const r=spawnSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',lf,'-c','copy',path.join(WD,'video.mp4')]);if(r.status)throw new Error('falló la unión de segmentos');
  fs.rmSync(dir,{recursive:true,force:true});
  const sfx=resolveSfx(WD,list,P.cfg.sfx_max??6);
  fs.writeFileSync(path.join(WD,'sfx.json'),JSON.stringify(sfx,null,1));
  fs.writeFileSync(path.join(WD,'timeline.json'),JSON.stringify({modo:'bang',total:P.total,W:P.W,H:P.H,fps:P.fps,frames:N},null,1));
  const s=(Date.now()-t0)/1000;logTime(WD,'Render (modo bang)',s);
  console.log(`✓ ${path.join(WD,'video.mp4')} · ${N} cuadros · ${sfx.length} SFX · ${K} páginas · ${s.toFixed(0)} s`);}

function log(WD){const cfg=rj(path.join(WD,'config.json')),f=path.join(WD,'tratamiento.json');if(!fs.existsSync(f)){console.warn('⚠️  sin tratamiento.json: no se guarda historial');return;}
  const h=path.join(HIST,(cfg.brand||'editorial')+'.json');fs.mkdirSync(HIST,{recursive:true});const all=fs.existsSync(h)?rj(h):[];
  const e={name:cfg.name,work:WD,date:new Date().toISOString().slice(0,10),...rj(f)};const i=all.findIndex(x=>x.work===WD);i>=0?all[i]=e:all.push(e);
  fs.writeFileSync(h,JSON.stringify(all,null,1));console.log(`✓ historial bang de ${cfg.brand}: ${all.length} video(s)`);}
function history(slug){const h=path.join(HIST,slug+'.json');if(!fs.existsSync(h)){console.log(`(sin videos en modo bang para ${slug})`);return;}
  rj(h).slice(-5).forEach(x=>console.log(`- ${x.date} ${x.name}: ${x.idea||''}${x.estilo?' · estilo: '+x.estilo:''}${x.starter?' · starter: '+x.starter:''}${x.huella?' · huella: '+x.huella:''}`));}

const WD=cmd==='history'?null:path.resolve(WD0);
({init:async()=>{const P=prepare(WD,{kit:!!opt.kit,starter:opt.starter&&opt.starter!==true?opt.starter:null});P.warn.forEach(w=>console.log('⚠️  '+w));
    console.log(`✓ ${P.idx} · ${P.W}×${P.H} · ${P.total.toFixed(1)} s · kit en ${P.BD}`);},
  stills:()=>stills(WD),render:()=>render(WD),log:async()=>log(WD),history:async()=>history(WD0)}[cmd]||(async()=>{console.error('comando desconocido: '+cmd);process.exit(1);}))()
  .catch(e=>{console.error('✗ '+(e.message||e));process.exit(1);});
