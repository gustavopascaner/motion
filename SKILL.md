---
name: motion
description: Produce un video de motion graphics con voz en off a partir de un GUION (sin video de cámara): escenas animadas con la marca del usuario, locución IA argentina, subtítulos, música y SFX; entrega un MP4. Usar cuando el usuario escribe /motion con un guion (texto o archivo), o pide "hacé un video de motion graphics con este guion", "convertí este guion en video", "video animado con voz en off".
---

# /motion — guion → video con voz en off
Entrada: guion (texto o archivo). Salida: `<carpeta>/<NAME>_MOTION/` (MP4, `Assets/` solo si hay originales de Envato, `.work/`; **sin LEEME**). **No generar XML de Premiere ni SRT.** Español rioplatense (voseo); avisar el avance entre pasos largos.
**Autonomía:** `/motion` autoriza todos los pasos (voz, SFX, música, render, mezcla); tras el paso 0 no pedir confirmaciones. Frenar solo en: voz > 2 min, falla de ElevenLabs, marca nueva.
`SK` = carpeta de la skill (`~/.claude/skills/motion` o `~/.codex/skills/motion`). `PY` = `$SK/.venv/bin/python -I` (Windows `$SK\.venv\Scripts\python.exe -I`) para todos los `.py`. Si `doctor.py` marca ✗: `bash $SK/scripts/install.sh` (Windows: `install.ps1` con `powershell -ExecutionPolicy Bypass -File`).
**No leer `engine.html` ni `render.js`: todo lo necesario está en `reference/api.md`.** Catálogo de escenas y tokens de look: `reference/escenas.md` · estilos: `estilos.md` · ejemplo: `reference/ejemplo/` · recetas: leer el índice (`node $SK/scripts/receta.js`) y como mucho 3 (`receta.js R03 R07`).
**Oficio de animación (todos los modos): `reference/movimiento.md`** (tabla de movimiento, tiempos de entrada y salida, cámara, texto y revisión anti-presentación); leerlo antes del storyboard.
Leer solo si aplica: `marca-nueva.md` · `voces.md` (otra voz, ElevenLabs, `say`/`pause`) · `envato.md` · `sfx.md` (SFX literales) · `versiones.md` (v2) · `preferencias.md`.
**Cuatro motores** (conviven; uno por video, va en `config.json` → `"modo"`):
- **`placas`** = catálogo de escenas del motor (pasos 3b–5 de abajo).
- **`libre`** = el video se dibuja a mano en canvas, con un protagonista ilustrado y un mundo propio (`reference/libre.md`).
- **`bang`** = página animada con HTML + CSS + GSAP: cámara, tipografía cinética, interfaces, 3D; mueve como video y no como presentación (`reference/bang.md`).
- **`dibujo`** = ilustraciones pintadas con código en uno de 83 estilos (acuarela, collage, risograph, lápiz, gouache…) que se van pintando, con capas, variantes y cámara (`reference/dibujo.md`; estilos en `reference/dibujo-estilos.md`; va en `config.json` → `"estilo"`).

**Cuál usar:** el que pida el usuario para este video ("en modo placas", "con bang", "estilo acuarela"); si no dice, **el de la marca**: `$PY $SK/scripts/brand.py modo <slug>` (lee `brand.json` → `"motion": {"modo": …, "estilo": …}`, lo decide `/marca`; si la marca no lo fija, cae a `prefs.json` → `"modo"` y si falta, `placas`). Si la marca fija `estilo`, se respeta en todos sus videos (lo suele elegir el cliente mirando muestras). En `bang`, `estilo` es una dirección visual: mirar su muestra en `~/.claude/skills/marca/assets/presentacion/bang/<estilo>.html` y mantener el lenguaje (superficies, contornos, tipografía, movimiento) con un mundo propio. Fijarlo o cambiarlo: `brand.py modo <slug> <modo> [estilo]`. Leer solo la guía del motor elegido.
**Cada video tiene diseño propio** aunque sea la misma marca (la marca fija fuentes y colores): nunca reutilizar el look ni el concept de un video anterior.

## 0 · Marca y preguntas
Leer el guion. Carpeta = la del guion o el directorio de trabajo. Salvo que el usuario ya dijo la marca: `$PY $SK/scripts/brand.py detect "<carpeta>"`. Si detecta, usarla sin preguntar y avisarlo en una línea. Si no (exit 2), preguntarla (`brand.py list` o *Marca nueva* → `marca-nueva.md`) y guardarla: `$PY $SK/scripts/brand.py remember "<carpeta>" <slug>` (también si el usuario corrige una detectada).
Preguntar **solo lo que falte, en una sola tanda**; si no falta nada, arrancar. **Música y formato: no preguntar** (formato 9:16 salvo pedido). **Voz:** la de `brand.json` → `voice` sin preguntar; si no hay, *Mujer* o *Hombre* argentina (`{"id":"mujer"}`/`{"id":"hombre"}`).
**Criterio de la marca:** si la carpeta de la marca (`~/.config/motion/brands/<slug>/`) tiene `IDENTIDAD.md` y/o `brand.json` trae `"notes"`, leerlos antes de diseñar y respetarlos en todo el video (rol de cada color, combinaciones, tono, qué evitar). Mandan sobre las preferencias del look; si chocan con un estilo curado, gana la marca.

## 1 · Preparación
`NAME` en MAYÚSCULAS_CON_GUIONES; `work=<carpeta>/<NAME>_MOTION/.work`. `$PY $SK/scripts/timing.py start "<work>"` y `$PY $SK/scripts/doctor.py`. `<work>/config.json`:
```json
{ "name": "NAME", "out_dir": "/abs/<carpeta>/NAME_MOTION", "edit_dir": "/abs/<carpeta>/NAME_MOTION",
  "format": "9:16", "fps": 30, "brand": "<slug>", "tail": 1.6, "keywords": ["palabra","clave"], "sfx_max": 6, "music": {}, "modo": "placas|libre|bang|dibujo" }
```
`keywords` = 3–6 palabras del guion resaltadas. Opcional: `"captions": false`.
**Cronómetro por etapa** (va a `timing.md`): al arrancar cada etapa propia, `$PY $SK/scripts/timing.py fase "<work>" "<etapa>"`, encadenado con el primer comando de esa etapa (`… && <comando>`). Etapas: `Guion y beats` · `Música` · `Tratamiento y look` (libre: `Historial y tratamiento`) · `Storyboard` (libre: `Storyboard y anim.js`) · `Chequeo` · `Revisión de director` · `Cierre`; cada vuelta extra de arreglos, `Corrección: <qué>` (p. ej. `Corrección: ✗ de --check`, `Corrección: QC`). Antes de preguntarle algo al usuario: `timing.py espera "<work>" "<qué>"`; con la respuesta, la `fase` que sigue cierra la espera.
**Logo: nunca va en el video por defecto.** El logo de la marca es solo referencia para sacar colores, estilo y tipografías. Solo si el usuario pide expresamente el logo en el video: `"logo": true`; si la marca lo fija (`brand.json` → `"logo_video": true`) va siempre, salvo `"logo": false` (y `"logo_corner": false` para que no quede en la esquina).

## 2 · Guion → beats → voz
**El guion es del usuario: no reescribir el contenido**, solo partirlo (beats de 1 frase, 2–6 s, ≈10–18 por minuto) y ajustar pronunciación (`say`, `pause`: `voces.md`). **Una sola voz por video**: mismo motor, modelo y ajustes; nunca mezclar ni completar con otra si ElevenLabs falla (frenar y avisar; `tts.py` lo hace cumplir con `voice.lock.json`; cambiar = `tts.py "<work>" --cambiar-voz`).
`<work>/script.json`: `{"voice":{"id":"mujer"},"lead":0.35,"beats":[{"id":"b01","text":"…"},…]}`. Luego `$PY $SK/scripts/tts.py "<work>"` → `voice.wav` + `words.json`. Guion completo, sin recortar ni acelerar; si la voz supera **2 min**, proponer recortes y esperar respuesta.

## 3 · Música (sin preguntar)
Si el usuario dio una: `"music": {"path": "/abs/tema.mp3", "offset": 0}`. Si no, elegirla según tono, tema y público (mapa tono → mood/tempo en `envato.md`), siempre instrumental: `$PY $SK/scripts/envato.py search "<work>" music "<estilo en inglés>" --mood <mood> --tempo "<tempo>" [--genre <género>]`, elegir por tono y energía pareja, y `$PY $SK/scripts/envato.py use "<work>" music <búsqueda>#<n>`; `offset` = segundo donde entra la parte con energía. **`search` busca por defecto en la biblioteca local** (`~/Documents/Mister Robot/Biblioteca Envato`, ~310 temas ya licenciados): `use` copia el WAV a `Assets/Envato` y no hay nada que licenciar ni descargar; entre temas parecidos, el de menos `usos`. Solo si no hay nada que sirva y la suscripción de Envato sigue activa: `search … --envato` y licenciar y descargar la original (la preview tiene marca de agua): `envato.md` (si `prefs.json` → `envato.auto_license` es `true`, sin preguntar; nunca usuario/contraseña; si falla, seguir con la preview y avisar).
Después: `$PY $SK/scripts/beats.py "<work>"` → `beats.json` (los cortes caen en el golpe).

## Modos libre, bang y dibujo: 3b–5
Seguir la guía del motor: `reference/libre.md` (historial → `tratamiento.json` → `storyboard.md` → `libre.js init` → `anim.js` → `libre.js stills` + revisión de director → `finish.sh`), `reference/bang.md` (`bang.js`) o `reference/dibujo.md` (`dibujo.py`); los tres siguen el mismo recorrido y cierran con `finish.sh` y la respuesta del paso 5. Los pasos 3b–4 y 5.1–5.2 de abajo son solo del modo placas; 4b (sonido) y 5.3–5.4 valen para todos.

## 3b · Tratamiento (obligatorio, corto) — modo placas
Escribir **3 ideas madre de una línea** (metáfora visual que atraviese todo) y elegir la más audaz que se entienda. De ahí salen el **objeto héroe** (reaparece y se transforma en 3+ escenas), los **3–4 momentos fuertes** (gancho, giro, dato, remate: slam, punch, `layers`/`morph`, concept) y los match cut entre temas. Va en `look.json` → `"tratamiento"` (2–3 líneas); no mostrárselo al usuario.

## 3c · Dirección de arte (obligatorio) — modo placas
1. `node $SK/scripts/look.js new "<work>" --tono=<energico|calido|institucional|humor|sobrio> --estilo=<slug|auto>`: el estilo curado que sirva al tratamiento (`estilos.md`; `auto` = uno que la marca no usó en sus últimos 3 videos). Aplicar sus `estilo_reglas`.
2. Ajustarlo a mano según el guion (tokens en `escenas.md`). Escribir `"concepto"` (idea visual en una línea) y `"concept_idea"` (qué cuenta el concept sin texto). Respetar `IDENTIDAD.md` / `notes` de la marca (paso 0).
3. `node $SK/scripts/render.js "<work>" --look-preview` → `look.jpg`. **Mirada 1**: contraste, que se sienta distinto y adecuado al tema.

## 4 · Storyboard → `<work>/story.js` + `<work>/scenes.js` — modo placas
**Marca obligatoria antes de empezar:** `$PY $SK/scripts/timing.py fase "<work>" "Storyboard"` (sin ella, el storyboard se suma a *Tratamiento y look* en `timing.md`).
API en `reference/api.md`. `S(tipo, inicio, params)` por escena, en orden; `inicio` = id de beat o `w('palabra')`; tiempos internos también con `w()` (sincronizados con la voz).  Variantes `v`: la misma placa con la misma variante no más de 2 veces.
**A medida (obligatorio) en `scenes.js`:**
- **Concept SIEMPRE nuevo, desde cero**: motion graphic SIN TEXTO de 3–4 s con la idea del guion que más gane como imagen. `MOT.<nombre_propio>` y `S('concept', …, {motif:'<nombre_propio>', at: w('palabra clave')})`. Los motivos del motor son solo referencia: nunca usarlos ni copiarlos (`render.js` frena el render si es de biblioteca, repetido en la marca o falta; en videos < 30 s falta es solo aviso).
- **1–3 placas `SC.<nombre>`** para el objeto héroe y las ideas que el catálogo no cuenta. **Meta: ≥ 40 % del tiempo en escenas a medida** (concept + SC propias; una placa puede repetirse con otros params). Adaptar las recetas, no copiarlas.

**Criterio de dirección:**
- **Fondos: predominan los CLAROS (`light`), con `accent` de vez en cuando y `dark` solo eventualmente (≈ 1 de cada 4–5 escenas).** No encadenar escenas oscuras ni repetir el mismo fondo dos veces seguidas; si ponés `bg` a mano en una placa, respetá esa proporción (`bg:'dark'` solo para un remate puntual). El motor ya rota así según `look.palette`; no forzar `palette:'dark'` salvo pedido expreso.
- **Tipografías: solo 3** (títulos, lectura, etiquetas). No hay tipografía de acento: los subtítulos de las placas usan la de lectura.
- **Gancho en los primeros 2 s** (`question`, `bigword`, `kinetic` o `title` fuerte, `bg` accent); primer cambio antes de 3–4 s.
- **Ritmo**: una escena cada 3–5 s, cortes en el golpe, 1–2 respiros entre escenas secas. Nada quieto > ~5 s: que se vaya armando con ítems sincronizados.
- **Variedad**: no repetir tipo seguido; máx. 2 `kinetic` seguidas; alternar texto y gráficas.
- **Mostrar, no repetir**: en pantalla palabras clave, datos y estructura (salvo `kinetic`/`quote`). Datos → `stat`/`bars`/`donut`; enumeraciones → `list`/`steps`/`icons`; contrastes → `compare`; preguntas → `question`; mensajes → `phone`; remates → `bigword`; fotos del usuario → `image`.
- **Cierre con `cta`** sincronizado con el guion. **Nunca un usuario de redes (@…) en ninguna escena**, salvo que el usuario lo pida y diga cuál (no inventarlo ni sacarlo de la marca). Textos cortos: títulos de 1–3 palabras por línea, ítems ≤ 6. **Nunca partir una palabra con guion entre renglones** (`"INTELI-"` / `"GENCIA"`): si no entra, cambiar la palabra o repartir el texto de otra forma; `render.js` frena el render si lo detecta.

## 4b · Sonido
Automático (whoosh suave, ding/pop/click); el video arranca sin SFX. **Prohibido el 'boom'**: golpes graves, hits, bass drops, impactos (tampoco generados con ElevenLabs). Máximo `config.sfx_max` (6) contando los manuales. Literales (1–2 por video, solo si algo suena de verdad): `sfx.md`.

## 5 · Chequeo, director y entrega
1. `$PY $SK/scripts/timing.py fase "<work>" "Chequeo" && node $SK/scripts/render.js "<work>" --check` → plan (escenas, SFX, avisos de **Dirección**) + `sheet.jpg` (5 cuadros por escena; los primeros muestran cómo ENTRA). Corregir todos los ✗ (frenan el render) y ⚠️, textos achicados ("se achicó al N %"), superposiciones con subtítulos, poco contraste y escenas vacías a la mitad. **Mirada 2.**
2. **Revisión de director (una sola ronda, máx. 2 escenas rehechas):** primero `$PY $SK/scripts/timing.py fase "<work>" "Revisión de director"` (el `--check` de la Mirada 3 queda dentro de esta etapa: no marcar otro `Chequeo`). Puntuar cada escena 1–5 en *potencia* (movimiento con intención), *idea* (cuenta algo o decora) y *continuidad* (objeto héroe / estilo); pasarles las 7 preguntas anti-presentación de `movimiento.md` §7 a las más flojas y rehacer las **2 peores** (más movimiento, otra receta, otra transición) sin iterar más; puntajes en `<work>/direccion.md` (una línea por escena). Correr de nuevo `--check` y mirar la hoja: **Mirada 3** (solo 3 miradas por video).
3. **Cierre** (en segundo plano): `$PY $SK/scripts/timing.py fase "<work>" "Cierre" && bash $SK/scripts/finish.sh "<work>"` (Windows: `finish.ps1`). Hace render (`render.js`, `libre.js render`, `bang.js render` o `dibujo.py render` según el modo) + `mix.py` + `qc.py` (duración vs. voz, audio, cuadros negros/congelados) + historial (`look.js log` o el `log` del motor) + `timing.py report`; detalle en `<work>/finish.log`. Si el QC avisa algo, corregir y repetir el paso afectado. No mirar cuadros del MP4.
4. Responder corto (no se genera `LEEME.md`): ruta del MP4, duración, voz y música (una línea de por qué y "música licenciada: <tema> de <autor>" más el aviso de Claim Clear si corresponde; o que quedó la preview y por qué), escenas destacadas, tiempo total.

## Versiones (v2, ajustes)
Reusar `.work` y repetir desde el paso que cambia (música → `mix.py`; visual → render + mix; texto → tts + todo): `versiones.md`.
