# Modo bang: el video como página animada (HTML + SVG + GSAP)

Motor nacido de la skill pública **bang-motion** (MIT; copia íntegra en `vendor/bang-motion/`, no se edita). El video se programa en `<work>/bang/index.html` sobre `bang/kit.js`: un mundo SVG/HTML que recorre una **cámara**, texto con desenfoque direccional y una timeline GSAP. Voz, música, SFX, subtítulos, mezcla y QC son los de siempre (`"modo":"bang"`). Punto de partida: `bang/plantilla.html` (lo copia `init`).
**Cuándo conviene**: metáforas abstractas o de diagrama (luces, líneas, órbitas, registros, mapas, interfaces), tipografía cinética, explainers con cámara. Personajes ilustrados con muchas poses → `libre`.

## Leyes (condensadas de bang-motion)
1. **Video, no presentación.** Prohibido: 3+ escenas que se prenden y apagan por opacidad (`<section>` + `autoAlpha`). La escena cambia porque se mueve el **mundo o la cámara**, o un objeto se transforma en el siguiente.
2. **Hilo visual**: un protagonista presente > 60 % del video, o un mundo único que la cámara recorre. Una imagen + una frase por escena sigue siendo diapositiva: cada tramo suma 3–5 elementos que entran de a uno con la voz.
3. **Máximo dos niveles de texto** (palabra/frase grande + rótulo del mundo). Nada de antetítulo + título + cuerpo. Sellos, rótulos y fechas de ≤ 3 líneas cuentan como objetos.
4. **Movimiento siempre**, con un lenguaje de fondo elegido (`techniques.md` §7c: cámara que respira, degradé que migra, manchas, grano vivo, barrido de luz por tramo, forma que gira lento, partículas que suben, grilla que respira, texto fantasma, foto con paralaje). Ken Burns solo no alcanza; rayas que cruzan de costado solo si el tema es velocidad.
5. **Transiciones variadas y con motivo** (§4c): empuje a través (≤ 1), objeto con espesor por la lente, giro desde la profundidad, máscara con forma de marca, barrido de luz parcial, látigo con blur, cambio de foco, coreografía superpuesta. Nunca la misma en todos los cortes ni bloques planos que barren.
6. **Cámara por tamaño de plano** (§3b): general ↔ medio ↔ primer plano hacia lo que habla; el texto entra cuando la cámara llegó. La respiración (±1 %) es base, no "zoom". Nunca mostrar el borde del mundo.
7. **Determinismo**: todo es función de `tl.time()`; nada de `Math.random`, `Date.now` ni `pos += v*dt`.
8. **Ritmo asimétrico**: entra lento (0,7–1,3 s, `power4.out`), sale rápido (0,35–0,55 s, `power2.in`). Uno o dos **momentos especiales**.
9. **Texto vivo, fondo sumiso** (§1, §1b): bajo el texto, fondo ≤ 25 % u ≥ 80 % de luminancia; afuera, fondo rico de ≥ 2 capas (§7d). Brillo solo en objetos. Un solo tipo de énfasis, o ninguno.
10. **Estilo propio** (Ley #3): nace del tema y la marca, no del starter; de una referencia se toma el ritmo, no la piel. Contra el video anterior cambian ≥ 3 de: uso de paleta, acento tipográfico, fondo, gesto firma (`bang.js history`).
11. **Miniatura = diapositiva**: cosas del tamaño de un pulgar en un mundo enorme son error; planos del tamaño del cuadro.

## Qué NO aplica de la skill original (manda /motion)
- **Subtítulos sí** (el kit los dibuja igual que el modo libre); mayúsculas según la marca, no "sentence case" obligatorio; tipografías de la marca.
- Formato de `config.format` (9:16 por defecto), no 16:9. **No se pide aprobación** de brief ni escaleta: va en `tratamiento.json` y en el comentario de `index.html`.
- Voz de tts.py (no "guion de VO para que grabe el usuario"); todo local (sin CDN ni Google Fonts); sin player; MP4 siempre con `bang.js render`.
- Sin fotos de personas ni imágenes generadas salvo pedido; logo solo si se pide. Fondos claros predominan: si el concepto pide oscuridad, justificarlo en `direccion.md`.

## Pasos (reemplazan 3b–5 del modo placas)
1. **Historial**: `node $SK/scripts/bang.js history <marca>` (y `libre.js history`).
2. **Tratamiento** (`<work>/tratamiento.json`): 3 ideas madre → la más audaz que se entienda. `{"idea","estilo","starter","gesto","fondo","render","momento","huella"}`; `huella` = `concepto / n tramos / cómo abre / cómo cierra`.
3. **Storyboard** (`storyboard.md`): por beat, qué se VE, plano de cámara, texto (≤ 2 niveles), transición; 4–7 tramos.
4. `node $SK/scripts/bang.js init "<work>" [--starter=<nombre>]` → `<work>/bang/` (plantilla o starter adaptado, `data.js`, `kit.js`, `gsap.min.js`, `fonts.css` + `fonts/`).
5. **Programar `index.html`**: markup (`#stage > #bg, #world > svg, #hud`), objetos como funciones con estado, coreografía (`tl`, `shot`, `txtIn`), dibujo en `ON(t=>…)`, `TONE(t)`, `sfx()`, `GO()` al final. En vivo: `index.html?debug=1`.
6. `node $SK/scripts/bang.js stills "<work>"` → ✗ errores (exit 1); ⚠️ texto fuera de cuadro o < 30 px, casi quieto ≥ 2,5 s, mucho texto, fondo oscuro, tratamiento; `stills/NN.jpg` + `sheet.jpg` con lo dicho en cada cuadro. `--at=12.4,13.1` para momentos puntuales.
7. **Revisión de director** (`direccion.md`, `movimiento.md` §7) y otra pasada de `stills`.
8. Cierre: `finish.sh` → `bang.js render` + `mix.py` + `qc.py` + `bang.js log`.

## API del kit (`bang/kit.js`, globales)
- **Datos**: `DATA VW VH U TOTAL FPS WORDS BEATS` · `COL.light/dark/accent/accent2/mute` · `FAM.display/body/mono/accent` · `UPPER`. CSS: `var(--light…--mute)`, `var(--f-display|--f-body|--f-mono|--f-accent)`, clases `.display .body .accent .mono`.
- **Voz**: `W('palabra', desde)` · `WE()` · `B('b03')` → `{s,e,text}`.
- **Tiempo**: `tl` (GSAP, segundos absolutos) · `ramp(t,a,b)` · `prog(t,a,d,EZ.x)` · `pulse(t,a,d)` · `lerp mix2 cl sm` · `EZ.bo/p3o/p4o/p2i/p2io/sio/lin` · `rng(semilla)` · `hexMix rgba`.
- **Mundo**: `svg(tag,attrs,padre)` · `svgText(txt,padre,attrs)` · `$ $$` · `ON(t=>{…})` (función pura por cuadro).
- **Cámara** (`#world`): `camSet({s,fx,fy})` · `shot(at,dur,{s,fx,fy},ease)` · `cutTo(at,{…})` · `CAMF((t,c)=>({fx:…}))` seguimiento · `CAMOPT.breath/drift` · `camAt(t)` · `toScreen([x,y],t)`.
- **Texto**: `<div class="h display" data-t="LÍNEA|LÍNEA" style="top:…;font-size:…">` (`.display` por letra; `.accent/.body/.words` por palabra) · `txtIn(sel,at,{dir:'up'|'left'|'right'|'down'|'scale',dur,st})` · `txtOut(sel,at,{dir})` · `txtBack(sel,at)` (pasa a segundo plano).
- **Subtítulos**: automáticos (`brand.captions` size/upper, palabra actual resaltada, 87 % del alto en vertical, `CAPY`). `function TONE(t){return 'light'|'dark'|'accent'}` = fondo bajo ellos; `config.captions:false` los apaga.
- **Grano**: automático (`GRAIN.op`; tile fijo y quieto: `GRAIN.fps` hasta 12 lo hace saltar pero infla el MP4); se apaga con `brand.style.grain:false` o `config.grain:false`.
- **SFX**: `sfx('whoosh'|'pop'|'ding'|'wind'|…|<id>, t, {gain})` (máx. `sfx_max`, nunca 'boom'; `sfx.py list`).
- **Arranque**: `GO()`. `window.OPENER` = `{seek, check, tone, DURATION}` (lo usa bang.js). `?clean=1` sin autoplay, `?debug=1` barra; R reinicia, espacio pausa.

## Reglas técnicas
- Zona útil 8–83 % del alto (subtítulos al 87 %); márgenes ≥ 80 px; texto ≥ 30 px (lectura 44, rótulos 34, títulos ≥ 100).
- Estado inicial oculto en CSS (`.h{opacity:0}`) y tweens con `immediateRender:false`; no poner `opacity` en un selector más específico.
- Grupos SVG que escalan o rotan desde su origen: atributo `transform` escrito en `ON()`, no GSAP. Filtros de blur con `x/y/width/height` amplios. Ocultar quitando atributos, no con `visibility="visible"` en hijos.
- El render usa varias páginas y salta a cualquier segundo: nada depende del cuadro anterior (cachear medidas sí).

## Índice de `vendor/bang-motion`
- `SKILL.md`: leyes completas, prohibiciones estructurales, checklist y la tabla de 10 direcciones de arte (leerla al elegir estilo).
- `references/anti-ppt.md`: violación → arreglo, fallas de explainer, "¿podría ser una diapositiva?". Antes del storyboard.
- `references/explainer.md`: 6 estilos de explainer, 3–5 elementos por escena, entidades nombradas se muestran, cámara de collage, legibilidad móvil, formato social.
- `references/techniques.md`: tipografía viva y énfasis §1, contraste §1b, blur direccional §2, empuje §3, **tamaño de plano §3b**, paneo 3D por palabra §4, transiciones §4b–c, light leak §5, brillo §6, Three.js §7, fondos claros §7b, **fondo en movimiento §7c**, **superficies/grainy gradient §7d**, **render de objetos §7e**, UI §8, números vivos §9, video como capa §9b, trampas §10. Al construir.
- `references/architecture.md`: estructura, rig de cámara, WebGL por estado, determinismo, export. Si se toca el kit.
- `references/opener-konsep.md`: openers/promos: esqueleto, 19 conceptos, UI de apps/SaaS, fotos, transiciones llevadas por objetos, aperturas, cierres, huella. Videos de producto o marca.
- `references/kartun-panggung.md`: cartoon de escenario (un escenario por escena, zoom 1,08–1,95, articulaciones con transform manual, ≥ 10 cosas moviéndose, sin texto). Explainers con personajes.
- `references/ae-bridge-higgsfield.md`: armar el cartoon de escenario en After Effects con el MCP puente de Higgsfield. Solo si se pide AE y el puente está conectado.
- `references/roadmap.md`: lo probado, antipatrones, uso en otros agentes. Para evolucionar el motor.
- `assets/starter-opener.html` (opener/promo/tipografía cinética, Three.js por estado, 8 puertas de texto) · `starter-explainer.html` (acción continua + collage; base del rig del kit) · `-kartun` (papel crema + recortes) · `-jurnalisme` (negro, fotos, resaltador) · `-katalog` (blanco con grilla, recortes de foto) · `-sketsa` (sepia, grabados) · `-panggung` (cartoon de escenario, `J()`, `character()`). Con `--starter=<nombre>` quedan con GSAP local, sin Google Fonts, tamaño del formato y el kit como complemento (`kit-addon.js`); a mano: paleta, tipografías, `DUR`.
- `docs/gallery/*.jpg`: 13 cuadros de muestra de estilos; mirar 2–3 al elegir (ritmo, no piel).
- `scripts/`: `export-frames.mjs`, `snap.mjs` (reemplazados por `bang.js render/stills`) · `serve.py` (servidor sin caché; no hace falta con `file://`) · `vo-pauses.html` (pausas de VO; acá está `words.json`) · `kepala-ekspresi.py` (expresiones y parpadeo de cabezas raster; Pillow, numpy, opencv) · `ae/bridge/` (`aset-svg.py`, `svg2png.cjs`, `rig-tokoh.py`, `package.json`: assets y rig para el puente de AE).
- `README.md`, `CHANGELOG.md` (hasta 1.19.0), `LICENSE` (MIT), `icon.*`.
