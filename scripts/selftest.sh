#!/bin/bash
# Prueba rápida de la skill, sin red ni claves: sintaxis, texto escrito vs. pronunciado, variantes del motor,
# plan de dirección y hoja de prueba del ejemplo (reference/ejemplo, con su words.json fijo).
# uso: bash scripts/selftest.sh        (sale con código 1 si algo falla)
SK="$(cd "$(dirname "$0")/.." && pwd)"
PY="$SK/.venv/bin/python"; [ -x "$PY" ] || PY=python3
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
fail=0; ok(){ printf "\033[32mOK\033[0m  %s\n" "$1"; }; bad(){ printf "\033[31mFALLA\033[0m %s\n" "$1"; fail=1; }

# 1 · sintaxis
for f in "$SK"/scripts/*.js; do node --check "$f" 2>/dev/null || bad "sintaxis $f"; done
for f in "$SK"/scripts/*.py; do "$PY" -I -c "import ast,sys;ast.parse(open(sys.argv[1],encoding='utf-8').read())" "$f" || bad "sintaxis $f"; done
for f in install.sh finish.sh; do bash -n "$SK/scripts/$f" || bad "sintaxis $f"; done
[ $fail = 0 ] && ok "sintaxis de scripts"

# 2 · subtítulos: lo escrito ("70 %", "OMS") sobre los tiempos de lo pronunciado
"$PY" -I - "$SK/scripts/tts.py" <<'EOF' && ok "texto escrito vs. pronunciado" || bad "texto escrito vs. pronunciado"
import importlib.util,sys
sp=importlib.util.spec_from_file_location('tts',sys.argv[1]);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
ws=[{'w':x,'s':i*.3,'e':i*.3+.25} for i,x in enumerate('El setenta por ciento según la o eme ese'.split())]
d=[w.get('d') for w in m.display('El 70 % según la OMS.',ws)]
assert d==['El','70 %','','','según','la','OMS','',''],d
ws=[{'w':x,'s':i*.3,'e':i*.3+.25} for i,x in enumerate('cuesta treinta segundos'.split())]
assert [w.get('d') for w in m.display('Cuesta 30 segundos',ws)]==['Cuesta','30','segundos']
EOF

# 3 · las variantes de design.js existen en el motor
node -e "
const fs=require('fs'),D=require('$SK/scripts/design.js'),src=fs.readFileSync('$SK/engine/engine.html','utf8');
const miss=[];for(const [t,vs] of Object.entries(D.VARIANTS))vs.slice(1).forEach(v=>{if(!src.includes(\"v==='\"+v+\"'\"))miss.push(t+':'+v)});
if(miss.length){console.error('variantes sin implementar en engine.html:',miss.join(', '));process.exit(1)}" && ok "variantes de design.js en el motor" || bad "variantes de design.js en el motor"

# 4 · plan y hoja de prueba del ejemplo (HOME aparte: sin historial de looks del usuario)
W="$T/work"; mkdir -p "$W" "$T/home"; cp "$SK"/reference/ejemplo/* "$W/"
printf '{"name":"SELFTEST","out_dir":"%s/out","edit_dir":"%s/out","format":"9:16","fps":30,"brand":"editorial","keywords":["vuelven"],"music":{}}' "$T" "$T" > "$W/config.json"
if HOME="$T/home" node "$SK/scripts/render.js" "$W" --plan > "$T/plan.txt" 2>&1; then
  grep -q '✗' "$T/plan.txt" && { bad "plan del ejemplo con errores de dirección"; grep '✗' "$T/plan.txt"; } || ok "plan del ejemplo ($(grep -c '^ *[0-9]* [a-z]' "$T/plan.txt") escenas)"
else bad "render.js --plan"; cat "$T/plan.txt"; fi
"$PY" -I -c "import json,sys;c=json.load(open(sys.argv[1]));assert any(w['w']=='70\u00a0%' for g in c for w in g['words'])" "$W/captions.json" && ok "subtítulos del ejemplo muestran \"70 %\"" || bad "subtítulos del ejemplo no muestran \"70 %\""
if HOME="$T/home" node "$SK/scripts/render.js" "$W" --test --at=end > "$T/test.txt" 2>&1 && [ -s "$W/sheet.jpg" ]; then ok "hoja de prueba ($(ls "$W"/test/*.jpg | wc -l | tr -d ' ') cuadros)"
else bad "render.js --test"; cat "$T/test.txt"; fi

# 5 · --check (plan + hoja en una corrida), hoja ≤ 1400 px, receta.js
if HOME="$T/home" node "$SK/scripts/render.js" "$W" --check --at=0.2,end > "$T/check.txt" 2>&1 && grep -q '^hoja:' "$T/check.txt" && grep -q 'Dirección' "$T/check.txt"; then
  sw=$(ffprobe -v error -show_entries stream=width -of csv=p=0 "$W/sheet.jpg" 2>/dev/null | head -1)
  [ -n "$sw" ] && [ "$sw" -le 1400 ] && ok "render.js --check (hoja ${sw} px de ancho)" || bad "hoja de --check más ancha que 1400 px ($sw)"
else bad "render.js --check"; cat "$T/check.txt"; fi
node "$SK/scripts/receta.js" | grep -q 'R03' && node "$SK/scripts/receta.js" R03 | head -1 | grep -q 'R03' && ! node "$SK/scripts/receta.js" R99 >/dev/null 2>&1 && ok "receta.js (índice y receta suelta)" || bad "receta.js"

# 6 · modo libre: plantilla e init/stills con el ejemplo; detecta textos fuera del cuadro
for f in "$SK"/libre/*.js "$SK"/reference/ejemplo-libre/anim.js; do node --check "$f" 2>/dev/null || bad "sintaxis $f"; done
L="$T/libre"; mkdir -p "$L"; cp "$W/words.json" "$L/"; sed 's/"brand":"editorial"/"brand":"editorial","modo":"libre"/' "$W/config.json" > "$L/config.json"
if HOME="$T/home" node "$SK/scripts/libre.js" init "$L" > "$T/li.txt" 2>&1 && HOME="$T/home" node "$SK/scripts/libre.js" stills "$L" --at=0.5,2 > "$T/ls.txt" 2>&1 && [ -s "$L/sheet.jpg" ] && ! grep -q '✗' "$T/ls.txt"; then ok "modo libre: init + stills con la plantilla"
else bad "modo libre: init/stills"; cat "$T/li.txt" "$T/ls.txt"; fi
printf "function S(T){bg(COL.light);txt('ESTE TÍTULO ES DEMASIADO LARGO PARA EL CUADRO',90,400,{size:140});}\nSEC(0,S);\n" > "$L/anim.js"
HOME="$T/home" node "$SK/scripts/libre.js" stills "$L" --at=1 > "$T/lw.txt" 2>&1; grep -q 'fuera del cuadro' "$T/lw.txt" && ok "modo libre: avisa textos fuera del cuadro" || { bad "modo libre: no avisó texto fuera del cuadro"; cat "$T/lw.txt"; }
# 7 · modo libre: papel, recortes, trazo y cámara nuevos dibujan sin error; stills avisa lo quieto y el texto chico
cat > "$L/anim.js" <<'JS'
function S1(T){paper(COL.light);const c=cam2([[0,FW/2,FH/2,1],[4,FW,FH/2,1.4]],T,{w:FW*2,h:FH});withCam(par(c,.4),()=>bgBlobs(T,[tint(COL.light,COL.accent,.2)]));
  withCam(c,()=>{cut(()=>{X.beginPath();X.rect(300,700,400,400);},{col:COL.accent});X.save();X.beginPath();X.rect(300,700,400,400);X.clip();halftone(300,700,400,400);hatch(300,700,400,400,P(T,1,2));X.restore();
    tape(500,700,200);sketch(curve([[200,1300],[600,1500],[1400,1300]]),P(T,.5,3),{boil:true,t:T});});const e=io(T,.3,5);label('48 horas',FW/2,300,e.p*(1-e.q));}
function S2(T){push(T,6,6,()=>{bg(COL.light);bgGrid(T);});txt('chica',90,300,{f:'body',size:20});}
function S3(T){bg(COL.light);X.fillStyle=COL.accent;X.fillRect(300,600,400,400);}
SEC(0,S1);SEC(6,S2,{tr:'cut'});SEC(12,S3,{tr:'cut'});
JS
HOME="$T/home" node "$SK/scripts/libre.js" stills "$L" --at=1,3,8 > "$T/l7.txt" 2>&1
if ! grep -q '✗' "$T/l7.txt" && grep -q 'casi quieto' "$T/l7.txt" && grep -q 'texto chico' "$T/l7.txt" && ! grep -q 'casi quieto.*de 0\.' "$T/l7.txt"; then ok "modo libre: kit de papel/trazo/cámara y avisos de dirección"
else bad "modo libre: kit nuevo o avisos de dirección"; cat "$T/l7.txt"; fi

# 8 · motor dibujo: lista de estilos, pintar con caché y stills con una escena mínima (estilo editorial)
for f in "$SK"/dibujo/*.py; do "$PY" -I -c "import ast,sys;ast.parse(open(sys.argv[1],encoding='utf-8').read().replace('<MODULO>','m').replace('<CLASE>','C'))" "$f" || bad "sintaxis $f"; done
[ "$("$PY" -I "$SK/scripts/dibujo.py" estilos | grep -c 'lib/')" = 83 ] && ok "motor dibujo: 83 estilos en el índice" || bad "motor dibujo: el índice no tiene 83 estilos"
D="$T/dibujo"; mkdir -p "$D"; cp "$W/words.json" "$D/"; sed 's/"brand":"editorial"/"brand":"editorial","modo":"dibujo","estilo":"editorial"/' "$W/config.json" > "$D/config.json"
cat > "$D/escenas.py" <<'PYE'
from kit import *
from editorial import Editorial
tratamiento(idea='prueba', mundo='un sol', estilo='editorial', huella='prueba / 1 escena')
def lienzo():
    return Editorial(CW, CH, seed=7, stock=COL['light'])
s1 = escena('s1', 0, cam=((1.0, 0, 10), (1.05, 0, -20)), tono='light')
@s1.fondo
def _(c):
    c.fill(c.rrect(*px(140, 1300), *px(940, 1500), 30), COL['dark'])
    c.stage('piso')
@s1.capa('sol', prof=1.1, pivote=(540, 800), balanceo=(1.2, 3.0, 0))
def _(c):
    m = c.circle(*px(540, 800), 220)
    c.fill(m, COL['accent']); c.stage('plano')
    c.halftone(m, COL['dark'])
s1.pintando('fondo', 0.0, 0.8)
s1.pintando('sol', B('b01').s, B('b01').e)
s1.rotulo('prueba', B('b02').s, y=330, fuente='display', size=120)
sfx('pop', B('b02').s)
PYE
if HOME="$T/home" "$PY" -I "$SK/scripts/dibujo.py" pintar "$D" > "$T/d1.txt" 2>&1 && HOME="$T/home" "$PY" -I "$SK/scripts/dibujo.py" stills "$D" --at=1,4 > "$T/d2.txt" 2>&1 && [ -s "$D/sheet.jpg" ] && ! grep -q '✗' "$T/d2.txt" \
   && HOME="$T/home" "$PY" -I "$SK/scripts/dibujo.py" pintar "$D" 2>&1 | grep -qi 'cach'; then ok "motor dibujo: pintar (con caché) y stills"
else bad "motor dibujo: pintar/stills"; cat "$T/d1.txt" "$T/d2.txt"; fi

# 9 · motor bang: plantilla + kit cargan sin error y stills arma la hoja
node --check "$SK/bang/kit.js" 2>/dev/null || bad "sintaxis bang/kit.js"
G="$T/bang"; mkdir -p "$G"; cp "$W/words.json" "$G/"; sed 's/"brand":"editorial"/"brand":"editorial","modo":"bang"/' "$W/config.json" > "$G/config.json"
if HOME="$T/home" node "$SK/scripts/bang.js" init "$G" > "$T/b1.txt" 2>&1 && HOME="$T/home" node "$SK/scripts/bang.js" stills "$G" --at=1,4 > "$T/b2.txt" 2>&1 && [ -s "$G/sheet.jpg" ] && ! grep -q '✗' "$T/b2.txt"; then ok "motor bang: init y stills"
else bad "motor bang: init/stills"; cat "$T/b1.txt" "$T/b2.txt"; fi

echo; [ $fail = 0 ] && echo "Todo bien ✓" || echo "Hay fallas ✗"; exit $fail
