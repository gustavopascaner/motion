// Kit del motor bang (HTML + CSS + SVG + GSAP, adaptado de la skill bang-motion). Lo genérico de cualquier video:
// datos y sincronía con la voz, colores y tipografías de la marca, timeline GSAP, cámara por tamaño de plano, texto con
// desenfoque direccional, subtítulos (iguales a los del modo libre), grano, SFX, seek determinista y modo ?debug=1.
// Lo propio de cada video va en <work>/bang/index.html (script inline que termina con GO()).
// Regla de oro: el cuadro depende SOLO del tiempo t (tl.time()). Nada de Math.random/Date.now ni estado acumulado:
// se renderiza en paralelo, con varias páginas y saltando a cualquier segundo.
'use strict';
const DATA=window.DATA,VW=DATA.W,VH=DATA.H,U=Math.min(VW,VH)/1080,TOTAL=DATA.total,FPS=DATA.fps,WORDS=DATA.words,BEATS=DATA.beats;
const BR=DATA.brand||{},BC=BR.colors||{};
const COL={light:BC.light||'#F7F4EE',dark:BC.dark||'#1E1E1E',accent:BC.accent||'#E85D3F',accent2:BC.accent2||BC.accent||'#F2C14E',mute:BC.mute||'#888888'};
const FF=BR.fonts||{},famOf=k=>(FF[k]||FF.body||{}).family||'sans-serif';
const FAM={display:famOf('display'),body:famOf('body'),mono:FF.mono?famOf('mono'):famOf('body'),accent:FF.accent?famOf('accent'):famOf('display')};
const UPPER=!!(FF.display||{}).upper,ACC_IT=!!(FF.accent||{}).italic,NS='http://www.w3.org/2000/svg';
const Q=new URLSearchParams(location.search);
window.OPENER0=window.OPENER&&window.OPENER.seek?window.OPENER:null;   // starter (--starter) que ya definió su OPENER: lo usa ATTACH()

// ---------- utilidades ----------
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
function svg(tag,attrs={},parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e;}
function svgText(txt,parent,attrs={}){const e=svg('text',attrs,parent);e.textContent=txt;return e;}
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
const ramp=(t,a,b)=>sm((t-a)/(b-a)),lerp=(a,b,u)=>a+(b-a)*u,mix2=(A,B,u)=>[lerp(A[0],B[0],u),lerp(A[1],B[1],u)];
const EZ={bo:gsap.parseEase('back.out(1.9)'),p3o:gsap.parseEase('power3.out'),p4o:gsap.parseEase('power4.out'),p2i:gsap.parseEase('power2.in'),
  p2io:gsap.parseEase('power2.inOut'),sio:gsap.parseEase('sine.inOut'),lin:x=>x};
const prog=(t,a,d,ease=EZ.p3o)=>ease(cl((t-a)/d));
const hex=h=>{h=String(h).replace('#','');if(h.length===3)h=[...h].map(c=>c+c).join('');return[0,2,4].map(i=>parseInt(h.slice(i,i+2),16));};
const hexMix=(a,b,u)=>{const A=hex(a),B=hex(b);return 'rgb('+A.map((v,i)=>Math.round(lerp(v,B[i],cl(u)))).join(',')+')';};
const rgba=(h,a)=>{const[r,g,b]=hex(h);return `rgba(${r},${g},${b},${a})`;};
function rng(seed){return()=>{seed|=0;seed=seed+0x6D2B79F5|0;let r=Math.imul(seed^seed>>>15,1|seed);r=r+Math.imul(r^r>>>7,61|r)^r;return((r^r>>>14)>>>0)/4294967296;};}
const pulse=(t,a,d)=>Math.sin(Math.PI*cl((t-a)/d));   // 0→1→0 entre a y a+d

// ---------- sincronía con la voz ----------
const norm=s=>String(s).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'');
function W(w,after=0){const n=norm(w),x=WORDS.find(o=>o.s>=after-.05&&(norm(o.w)===n||(o.d&&norm(o.d)===n)))||WORDS.find(o=>o.s>=after-.05&&(norm(o.w).startsWith(n)||(o.d&&norm(o.d).startsWith(n))));
  if(!x)throw new Error(`palabra "${w}" no encontrada después de ${after} s`);return x.s;}
const WE=(w,after=0)=>{const s=W(w,after);return WORDS.find(o=>o.s===s).e;};
const B=id=>{const b=BEATS.find(x=>x.id===id);if(!b)throw new Error('beat '+id);return b;};

// ---------- estilos base (marca → variables CSS) ----------
(()=>{const st=document.createElement('style');const base=window.OPENER0?'':`
:root{--light:${COL.light};--dark:${COL.dark};--accent:${COL.accent};--accent2:${COL.accent2};--mute:${COL.mute};
--f-display:"${FAM.display}";--f-body:"${FAM.body}";--f-mono:"${FAM.mono}";--f-accent:"${FAM.accent}";--U:${U}}
html,body{margin:0;height:100%;background:#0d0c0b;overflow:hidden}
#stage{position:absolute;left:50%;top:50%;width:${VW}px;height:${VH}px;overflow:hidden;background:var(--dark);color:var(--light)}
#world{position:absolute;left:0;top:0;width:${VW}px;height:${VH}px;transform-origin:0 0}
#world>svg{position:absolute;left:0;top:0;width:${VW}px;height:${VH}px;overflow:visible}
#hud{position:absolute;inset:0;pointer-events:none}
.h{position:absolute;left:${Math.round(40*U)}px;right:${Math.round(40*U)}px;text-align:center;opacity:0;white-space:nowrap}
.display{font-family:var(--f-display);font-weight:${(FF.display||{}).weight||400};line-height:${(FF.display||{}).leading||.92};letter-spacing:${(FF.display||{}).tracking||'0'};${UPPER?'text-transform:uppercase;':''}}
.body{font-family:var(--f-body);font-weight:700;line-height:1.1}
.accent{font-family:var(--f-accent);${ACC_IT?'font-style:italic;':''}line-height:1.08}
.mono{font-family:var(--f-mono)}
.ch,.wd{display:inline-block;transform-origin:50% 100%}`;st.textContent=base+`
#kgrain{position:absolute;left:-256px;top:-256px;width:${VW+512}px;height:${VH+512}px;pointer-events:none;mix-blend-mode:overlay}
#kcap{position:absolute;left:0;top:0;width:${VW}px;height:${VH}px;pointer-events:none}
#kdbg{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);display:flex;gap:10px;align-items:center;padding:8px 14px;border-radius:12px;background:rgba(14,16,22,.9);color:#ddd;font:13px system-ui;z-index:9}
#kdbg input{width:440px}#kdbg span{font-variant-numeric:tabular-nums;min-width:6ch}`;document.head.appendChild(st);})();
function fit(){const s=Math.min(innerWidth/VW,innerHeight/VH),el=$('#stage');if(el)el.style.transform=`translate(-50%,-50%) scale(${s})`;}
addEventListener('resize',fit);

// ---------- timeline y render por cuadro ----------
const tl=gsap.timeline({paused:true});
const RENDERS=[];function ON(fn){RENDERS.push(fn);}   // ON(t=>{…}): dibujo procedural, función pura de t (se llama en cada cuadro)

// ---------- cámara: tamaño de plano (general ↔ medio ↔ primer plano) sobre #world ----------
// CAM = punto del mundo que queda en el centro del cuadro (fx,fy) + zoom (s). shot() lo mueve en la timeline; CAMF() permite
// sumar un seguimiento calculado (p. ej. seguir a un objeto) — devolver {s,fx,fy} parciales.
const CAM={s:1,fx:VW/2,fy:VH/2},CAMOPT={breath:.006,drift:4};let camFn=null;
const camSet=o=>Object.assign(CAM,o);
const shot=(at,dur,o,ease='power2.inOut')=>tl.to(CAM,{...o,duration:dur,ease},at);
const cutTo=(at,o)=>tl.set(CAM,o,at);
const CAMF=fn=>{camFn=fn;};
function camAt(t){const c={s:CAM.s,fx:CAM.fx,fy:CAM.fy};if(camFn)Object.assign(c,camFn(t,c)||{});
  return {s:c.s*(1+CAMOPT.breath*Math.sin(t*.8)),fx:c.fx+CAMOPT.drift*.6*Math.sin(t*.41),fy:c.fy+CAMOPT.drift*Math.sin(t*.53)};}
const toScreen=([x,y],t)=>{const c=camAt(t);return[VW/2+(x-c.fx)*c.s,VH/2+(y-c.fy)*c.s];};   // del mundo a la pantalla
function applyCam(t){const w=$('#world');if(!w)return;const c=camAt(t);w.style.transform=`translate(${(VW/2-c.fx*c.s).toFixed(2)}px,${(VH/2-c.fy*c.s).toFixed(2)}px) scale(${c.s.toFixed(4)})`;}

// ---------- texto: split por letra/palabra + desenfoque direccional (SVG feGaussianBlur) ----------
// <div class="h display" data-t="LÍNEA 1|LÍNEA 2" style="top:300px;font-size:160px"></div> → letras; class "words" o .accent/.body → palabras
let FXD=null,fid=0;
function blurFx(el){if(!FXD){const s=svg('svg',{width:0,height:0,style:'position:absolute'});document.body.appendChild(s);FXD=svg('defs',{},s);}
  const id='kb'+(fid++),f=svg('filter',{id,x:'-40%',y:'-80%',width:'180%',height:'260%'},FXD),g=svg('feGaussianBlur',{stdDeviation:'0'},f),st={x:0,y:0};
  return {st,apply(){if(st.x<.25&&st.y<.25){el.style.filter='none';return;}g.setAttribute('stdDeviation',`${st.x.toFixed(2)} ${st.y.toFixed(2)}`);el.style.filter=`url(#${id})`;}};}
function prepText(el){if(el._k)return el;const words=el.classList.contains('words')||el.classList.contains('accent')||el.classList.contains('body');
  const t=el.dataset.t??el.textContent;el.innerHTML=t.split('|').map(line=>words?line.split(' ').map(w=>`<span class="wd">${w}</span>`).join(' ')
    :[...line].map(c=>c===' '?' ':`<span class="ch">${c}</span>`).join('')).join('<br>');el._k=blurFx(el);return el;}
const _el=s=>typeof s==='string'?$(s):s;
const _blur=(el,at,to,dur,ease)=>tl.to(el._k.st,{...to,duration:dur,ease,onUpdate:el._k.apply,immediateRender:false},at);
// entrada lenta (0,7–1,3 s) que frena · salida rápida (0,35–0,55 s) que acelera · blur en el sentido del movimiento
function txtIn(sel,at,{dir='up',dur=.85,st}={}){const el=prepText(_el(sel)),ch=el.querySelectorAll('.ch,.wd');st=st??(ch[0]&&ch[0].classList.contains('wd')?.1:.03);
  tl.set(el,{opacity:1},at);const v=dir==='up'?{yPercent:75,scaleY:1.45}:dir==='down'?{yPercent:-75}:dir==='left'?{xPercent:-70}:dir==='right'?{xPercent:70}:{scale:.6};
  tl.fromTo(ch,{opacity:0,...v},{opacity:1,yPercent:0,xPercent:0,scaleY:1,scale:1,duration:dur,ease:'power4.out',stagger:st,immediateRender:false},at);
  const ax=dir==='left'||dir==='right';tl.set(el._k.st,ax?{x:40*U,y:0}:{x:0,y:26*U},at);_blur(el,at,{x:0,y:0},dur+st*ch.length*.7,'power3.out');return at+dur+st*ch.length;}
function txtOut(sel,at,{dir='up',dur=.42,st=.012}={}){const el=prepText(_el(sel)),ch=el.querySelectorAll('.ch,.wd');
  const v=dir==='up'?{yPercent:-80}:dir==='down'?{yPercent:80}:dir==='left'?{xPercent:-80}:{xPercent:80};
  tl.to(ch,{opacity:0,...v,duration:dur,ease:'power2.in',stagger:st},at);_blur(el,at,dir==='up'||dir==='down'?{y:34*U}:{x:46*U},dur+st*ch.length,'power2.in');
  tl.set(el,{opacity:0},at+dur+st*ch.length+.02);return at+dur;}
// "segundo plano": el texto retrocede (achica, se apaga y desenfoca) sin irse
function txtBack(sel,at,{dur=.75,s=.84,a=.42,b=5}={}){const el=prepText(_el(sel));tl.to(el,{scale:s,opacity:a,duration:dur,ease:'power2.inOut'},at);_blur(el,at,{x:b*U,y:b*U},dur,'power2.inOut');}

// ---------- subtítulos (mismo dibujo que el modo libre: tipografía de lectura en negrita, tamaño de brand.captions) ----------
const CAP=Object.assign({on:true,size:62,upper:false},BR.captions||{},DATA.cfg.captions===false?{on:false}:{});
const CAPY=VH*(VH>VW?.871:.9);
const CHUNKS=(()=>{const ws=WORDS.map(w=>({...w,t:w.d!=null?w.d:w.w})).filter(w=>w.t!=='');const out=[];let cur=[];
  ws.forEach((w,i)=>{const pv=ws[i-1];if(cur.length&&(cur.length>=3||w.beat!==pv.beat||w.s-pv.e>.3||w.t.length>12||cur.some(y=>y.t.length>12))){out.push(cur);cur=[];}cur.push(w);});if(cur.length)out.push(cur);
  return out.map((c,k)=>({ws:c,s:c[0].s-.04,e:Math.min(c[c.length-1].e+.4,out[k+1]?out[k+1][0].s-.04:1e9)}));})();
// tono del fondo bajo los subtítulos: definir function TONE(t){return 'light'|'dark'|'accent'} en index.html (default: DATA.cfg.tone o 'light')
const toneAt=t=>typeof window.TONE==='function'?window.TONE(t):(DATA.cfg.tone||'light');
let CX=null;
function captions(t){const c=CX;c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,VW,VH);if(!CAP.on||window.QUIET)return;const k0=CHUNKS.find(k=>t>=k.s&&t<k.e);if(!k0)return;
  const tn=toneAt(t),onDark=tn==='dark'||tn==='accent',base=onDark?COL.light:COL.dark,act=onDark?COL.accent2:COL.accent;
  const ws=k0.ws.map(w=>{const s=w.t.replace(/[.,:;¿?¡!]+/g,'');return CAP.upper?s.toUpperCase():s;}),size=(CAP.size||62)*U;
  const font=s=>`${Math.max(700,(FF.body||{}).weight||700)} ${s}px "${FAM.body}"`;c.save();c.font=font(size);c.textBaseline='alphabetic';
  const sp=c.measureText(' ').width,wd=ws.map(s=>c.measureText(s).width),lw=(a,b)=>wd.slice(a,b).reduce((x,y)=>x+y,0)+sp*(b-a-1),fitW=VW*.84,tot=lw(0,ws.length);
  let cut=ws.length,k=Math.min(1,fitW/tot);
  if(k<.75&&ws.length>1){cut=1;for(let i=2;i<ws.length;i++)if(Math.max(lw(0,i),lw(i,ws.length))<Math.max(lw(0,cut),lw(cut,ws.length)))cut=i;k=Math.min(1,fitW/Math.max(lw(0,cut),lw(cut,ws.length)));}
  if(k<1)c.font=font(size*k);const lines=cut<ws.length?[[0,cut],[cut,ws.length]]:[[0,ws.length]];
  const p=EZ.p3o(cl((t-k0.s)/.18));c.translate(0,(1-p)*14*U);
  if(!onDark){c.shadowColor='transparent';}else{c.shadowColor='rgba(0,0,0,.45)';c.shadowBlur=18*U;c.shadowOffsetY=4*U;}
  lines.forEach(([a,b],j)=>{let x=VW/2-lw(a,b)*k/2;const y=CAPY-(lines.length-1-j)*size*k*1.1;
    for(let i=a;i<b;i++){const on=t>=k0.ws[i].s,cur=on&&(i===ws.length-1||t<k0.ws[i+1].s);c.fillStyle=cur?act:base;c.globalAlpha=p*(on?1:.55);c.fillText(ws[i],x,y);x+=(wd[i]+sp)*k;}});c.restore();}

// ---------- grano: tile fijo con semilla, quieto por defecto (GRAIN.fps>0 lo hace saltar, máx. 12): ruido que cambia infla el MP4 ----------
const GRAIN={op:.12,fps:0};let GR=null;
function grain(t){if(!GR)return;if(window.QUIET||(BR.style||{}).grain===false||DATA.cfg.grain===false||GRAIN.op<=0){GR.style.display='none';return;}
  GR.style.display='block';GR.style.opacity=GRAIN.op;const f=GRAIN.fps>0?Math.floor(t*Math.min(12,GRAIN.fps)):0;GR.style.transform=`translate(${(f*97)%256}px,${(f*57)%256}px)`;}
function makeGrain(){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),im=g.createImageData(256,256),r=rng(7);
  for(let i=0;i<im.data.length;i+=4){const v=Math.floor(r()*255);im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255;}g.putImageData(im,0,0);
  GR=document.createElement('div');GR.id='kgrain';GR.style.backgroundImage=`url(${c.toDataURL()})`;return GR;}

// ---------- SFX (máx. config.sfx_max; suaves, nada de 'boom') ----------
window.SFX=window.SFX||[];const sfx=(spec,t,o={})=>{window.SFX.push([spec,+(+t).toFixed(3),o]);};

// ---------- chequeos para bang.js stills: texto fuera de cuadro o chico, palabras en pantalla ----------
function visibleOp(el){let a=1;for(let n=el;n&&n.nodeType===1&&n.id!=='stage';n=n.parentNode){const cs=getComputedStyle(n);if(cs.display==='none'||cs.visibility==='hidden')return 0;
  a*=+cs.opacity;const at=n.getAttribute&&n.getAttribute('opacity');if(at!=null)a*=+at;if(a<.05)return 0;}return a;}
function KITCHECK(){const st=$('#stage').getBoundingClientRect(),out=[],small=[];let words=0;const min=30*U,seen=new Set();
  const els=[...$$('#stage [data-t]'),...$$('#stage svg text'),...$$('#stage *').filter(e=>e.namespaceURI!==NS&&!e.closest('[data-t]')&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))];
  for(const el of els){if(seen.has(el))continue;seen.add(el);const txt=(el.dataset&&el.dataset.t||el.textContent||'').replace(/\|/g,' ').trim();if(!txt)continue;
    const a=visibleOp(el);if(a<.3)continue;const r=el.getBoundingClientRect();if(r.width<1||r.height<1)continue;
    words+=txt.split(/\s+/).length;const lab=txt.slice(0,32);
    if(r.left<st.left-6||r.right>st.right+6||r.top<st.top-6||r.bottom>st.bottom+6)out.push(lab);
    let px;if(el.namespaceURI===NS){const m=el.getScreenCTM();px=parseFloat(getComputedStyle(el).fontSize)*(m?Math.hypot(m.a,m.b):1);}
    else{const sc=el.offsetWidth?r.width/el.offsetWidth:1;px=parseFloat(getComputedStyle(el).fontSize)*sc;}
    if(px<min-.5)small.push(`${lab} (${Math.round(px)} px)`);}
  return {out,small,words};}

// ---------- render, seek, arranque ----------
function render(t){applyCam(t);for(const f of RENDERS)f(t);if(CX)captions(t);grain(t);}
window.ERR=null;window.onerror=(m,src,line)=>{window.ERR=`${m} (${(src||'').split('/').pop()}:${line})`;};
window.OPENER={W:VW,H:VH,DURATION:TOTAL,FPS,tl,ready:false,seek(t){tl.pause(t,false);render(t);},render,check:KITCHECK,tone:toneAt};
// GO(): va al final del script de index.html. Arma capas (subtítulos, grano), espera las tipografías y deja la página lista.
// Sin ?clean=1 reproduce con la voz (../voice.wav) y repite; ?debug=1 = barra para recorrer el video.
function GO(){tl.to({},{duration:.001},TOTAL);const stage=$('#stage');if(!stage)throw new Error('falta <div id="stage">');
  stage.appendChild(makeGrain());const cv=document.createElement('canvas');cv.id='kcap';cv.width=VW;cv.height=VH;stage.appendChild(cv);CX=cv.getContext('2d');fit();
  const fonts=[`400 80px "${FAM.display}"`,`700 40px "${FAM.body}"`,`400 40px "${FAM.mono}"`,`${ACC_IT?'italic ':''}400 60px "${FAM.accent}"`];
  Promise.all(fonts.map(f=>document.fonts.load(f).catch(()=>{}))).then(()=>document.fonts.ready).then(()=>{
    try{window.OPENER.seek(0);window.OPENER.ready=true;window.READY=true;}catch(e){window.ERR=String(e.stack||e);return;}
    if(Q.has('clean'))return;const vo=new Audio('../voice.wav');let on=false;
    gsap.ticker.add(()=>{if(!tl.paused()){render(tl.time());if(on&&Math.abs(vo.currentTime-tl.time())>.12)vo.currentTime=tl.time();}});
    const start=()=>{tl.play(0);vo.currentTime=0;vo.play().then(()=>on=true).catch(()=>{});};tl.eventCallback('onComplete',start);
    addEventListener('keydown',e=>{if(/^[rR]$/.test(e.key))start();if(e.code==='Space'){e.preventDefault();if(tl.paused()){tl.play();vo.play().catch(()=>{});}else{tl.pause();vo.pause();}}});
    if(Q.has('debug')){const d=document.createElement('div');d.id='kdbg';d.innerHTML='<button>Play</button><input type="range" min="0" max="1000" value="0"><span>0.00s</span>';document.body.appendChild(d);
      const [bt,sc,ck]=d.children;let drag=false;gsap.ticker.add(()=>{if(!drag)sc.value=String(tl.time()/TOTAL*1000);ck.textContent=tl.time().toFixed(2)+'s';bt.textContent=tl.paused()?'Play':'Pause';});
      sc.addEventListener('pointerdown',()=>{drag=true;tl.pause();vo.pause();});addEventListener('pointerup',()=>drag=false);
      sc.addEventListener('input',()=>{window.OPENER.seek(sc.value/1000*TOTAL);});bt.onclick=()=>{if(tl.paused()){tl.play();vo.play().catch(()=>{});}else{tl.pause();vo.pause();}};return;}
    vo.play().then(()=>{on=true;vo.currentTime=0;tl.play(0);}).catch(()=>{const go=()=>{removeEventListener('pointerdown',go);removeEventListener('keydown',go);start();};addEventListener('pointerdown',go);addEventListener('keydown',go);});});}

// ---------- modo complemento (index.html armado desde un starter de vendor/bang-motion con --starter) ----------
// El starter trae su propia timeline y su window.OPENER; el kit le suma subtítulos, grano, SFX y chequeos, y fija DURATION = total.
function ATTACH(){const o=window.OPENER0;if(!o)return GO();const stage=$('#stage');
  stage.appendChild(makeGrain());const cv=document.createElement('canvas');cv.id='kcap';cv.width=VW;cv.height=VH;stage.appendChild(cv);CX=cv.getContext('2d');
  const seek0=o.seek.bind(o);window.OPENER=Object.assign(o,{W:VW,H:VH,DURATION:TOTAL,FPS,check:KITCHECK,tone:toneAt,seek(t){seek0(Math.min(t,(o.tl&&o.tl.duration())||t));captions(t);grain(t);}});}
