// Resolución de SFX compartida por los motores libre, bang y dibujo: de [[categoría|id, t, {gain,dur}]…] a la lista que usa mix.py.
// uso: const {resolveSfx}=require('./sfxres.js'); resolveSfx(WD, lista, max)
const fs=require('fs'),path=require('path'),os=require('os'),{spawnSync}=require('child_process');
const SK=path.resolve(__dirname,'..'),rj=f=>JSON.parse(fs.readFileSync(f,'utf8'));
// ---------- SFX: misma biblioteca y reglas que render.js (whoosh filtrados, sin nada antes de 0,5 s, máx. sfx_max) ----------
function sfxDir(){const c=[path.join(SK,'assets','sfx'),...['.claude','.codex'].map(d=>path.join(os.homedir(),d,'skills','edicion','assets','sfx'))];
  return c.find(d=>fs.existsSync(path.join(d,'catalog.json'))&&fs.readdirSync(d).some(x=>{try{return fs.readdirSync(path.join(d,x)).some(f=>f.endsWith('.wav'))}catch(e){return false}}))||c[0];}
function resolveSfx(WD,list,max){const SD=sfxDir(),CAT=rj(path.join(SK,'assets','sfx','catalog.json')),LSD=path.join(os.homedir(),'.config','motion','sfx'),LC=path.join(LSD,'catalog.json');
  if(fs.existsSync(LC)){const l=rj(LC);Object.assign(CAT.categories,l.categories||{});for(const[k,v]of Object.entries(l.sounds||{}))CAT.sounds[k]={...v,root:LSD};}
  const rot={},out=[],SOFT=new Set(['whoosh','build','zoom']);let lastId=null;
  if(list.length>max)console.warn(`⚠️  ${list.length} SFX y el máximo es ${max}: quedan los primeros ${max}`);
  for(const[spec,t,o={}]of list.slice().sort((a,b)=>a[1]-b[1]).slice(0,max)){
    let id=spec;const all=Object.keys(CAT.sounds).filter(k=>CAT.sounds[k].cat===spec&&CAT.sounds[k].rotate!==false&&fs.existsSync(path.join(CAT.sounds[k].root||SD,CAT.sounds[k].file)));   // solo los que están
    if(all.length){let k=(rot[spec]=(rot[spec]??-1)+1)%all.length;if(all.length>1&&all[k]===lastId)k=(k+1)%all.length;id=all[k];}
    const m=CAT.sounds[id];if(!m){console.warn(`⚠️  SFX "${spec}" no existe en el catálogo (ver sfx.py list)`);continue;}lastId=id;
    let file=path.join(m.root||SD,m.file);if(!fs.existsSync(file)){console.warn(`⚠️  falta el sonido ${file}`);continue;}
    if(SOFT.has(m.cat)){const f2=path.join(WD,'sfx_soft',id+'.wav');fs.mkdirSync(path.dirname(f2),{recursive:true});
      if(!fs.existsSync(f2))spawnSync('ffmpeg',['-v','error','-y','-i',file,'-af','highpass=f=220:poles=2,highpass=f=220:poles=2,lowpass=f=9000,afade=t=in:d=0.08',f2]);if(fs.existsSync(f2))file=f2;}
    if(t<.5){console.warn(`⚠️  SFX "${id}" en ${t.toFixed(2)} s: se omite (nada de sonidos al arrancar)`);continue;}
    let start=t-m.anchor,sin=0;if(start<0){sin=-start;start=0;}
    out.push({id,file,start:+start.toFixed(3),sin:+sin.toFixed(3),dur:+Math.min(o.dur||m.dur,m.dur-sin).toFixed(3),gain:+(o.gain??CAT.categories[m.cat].gain*(m.gain_adj||1)).toFixed(3),at:+t.toFixed(3),auto:false});}
  return out;}
module.exports={resolveSfx,sfxDir};
if(require.main===module){const [WD,f,max]=process.argv.slice(2);   // CLI: node sfxres.js <work> <lista.json> [max] → escribe <work>/sfx.json
  const out=resolveSfx(path.resolve(WD),rj(f),+(max||6));fs.writeFileSync(path.join(WD,'sfx.json'),JSON.stringify(out,null,1));console.log(`✓ ${out.length} SFX`);}
