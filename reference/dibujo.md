# Modo dibujo: el video se pinta con los estilos de claude-drawing

En vez de placas o canvas, cada escena es una **ilustración pintada con código** (numpy + Pillow) con uno de los **83 estilos** de `vendor/claude-drawing/` (acuarela, risograph, collage de papel, gouache, lápiz de color, ukiyo-e…), partida en **capas** que después se animan: se van pintando sobre la frase, se balancean, cambian de variante y la cámara se mueve con paralaje. Voz, música, SFX, subtítulos, mezcla y QC son los de siempre. Punto de partida: `dibujo/plantilla.py` (lo copia `init`).

## Cuándo conviene
Explicativos con **metáforas de objetos y lugares** (plantas, casas, caminos, el cuerpo, objetos cotidianos) y un look de ilustración de verdad. **No anima personajes**: no hay caminar, hablar ni gestos; el movimiento sale de las capas. Las figuras humanas son lo más riesgoso: preferir objetos, manos, siluetas simples o el personaje de espaldas o a lo lejos.

## Pasos (reemplazan 3b–5 del modo placas)
1. **Historial y tratamiento** (`timing.py fase … "Historial y tratamiento"`): `$PY $SK/scripts/dibujo.py history <marca>` → no repetir mundo, metáfora ni estilo de los últimos videos. 3 ideas madre de una línea → la más audaz que se entienda. Va en `escenas.py` con `tratamiento(idea=…, mundo=…, estilo=…, huella='concepto / n escenas / cómo abre / cómo cierra')` (el kit escribe `tratamiento.json`).
2. **Elegir estilo**: `$PY $SK/scripts/dibujo.py estilos [filtro]` y `reference/dibujo-estilos.md`. Que se lleve con la paleta de la marca (los de paleta fija, como blueprint o delft, solo si la marca lo aguanta). Mirar la miniatura `vendor/claude-drawing/docs/thumbs/<ejemplo>.jpg` y leer su `examples/<ejemplo>.py` (referencia de calidad y de cómo se usa la API). Va en `config.json` → `"estilo"` (o `brand.json` → `motion.estilo`).
3. **Storyboard** (`storyboard.md`, fase *Storyboard y escenas*): 4–7 escenas de 4–12 s; por escena: qué se ve, capas (fondo / sujeto / detalle), qué cambia (etapas, variante, ciclo), rótulo (máx. 1–2) y transición. Continuidad: el mismo objeto reaparece y se transforma.
4. `$PY $SK/scripts/dibujo.py init "<work>" [--estilo=<slug>]` → `escenas.py` (plantilla comentada) y `<work>/dibujo/`. Imprime tamaño del lienzo, duración, la librería del estilo y sus ejemplos.
5. **Programar `escenas.py`**: primero los motivos como funciones (`planta(c, x, y, marchita=0)`), después cada escena con su fondo, sus capas y sus tiempos (`w('palabra')`).
6. `$PY $SK/scripts/dibujo.py pintar "<work>"` → pinta en paralelo y **con caché** (solo repinta las capas cuyo código cambió; si cambia un helper, repinta todo; `--solo=s2,s4`, `--todo`). Mirar `dibujo/ilustraciones/<escena>.png` (estado final), `<escena>_antes.png` (antes de una variante) y `<escena>_capas.jpg` (cada capa recortada sobre damero). **Mirada 1**: ¿se entiende la ilustración en chico?, ¿formas raras?, ¿colores fuera de marca?, ¿recortes con halo o basura? Corregir y repintar.
7. `timing.py fase … "Chequeo" && $PY $SK/scripts/dibujo.py stills "<work>"` → recorre todo (✗ errores y capas sin pintar o desactualizadas, salen con exit 1; ⚠️ casi quieto ≥ 2,5 s, texto fuera de cuadro, pegado al borde o < 30 px, mucho texto, bloque `Dirección:`) + `stills/NN.jpg` y `sheet.jpg` (un cuadro por beat y uno por transición, con lo que se dice). **Mirada 2.** Para ver un momento: `--at=12.4,13.1`.
8. **Revisión de director** igual que en libre (`direccion.md`, 1–5 en idea, vida y continuidad; rehacer las 2 peores; `movimiento.md` §7).
9. Cierre: `finish.sh` (con `"modo":"dibujo"`: `dibujo.py render` + `mix.py` + `qc.py` + `dibujo.py log`). Render ≈ 30 s para 38 s de video en 9:16 (8 procesos).

## Coordenadas
El lienzo es más grande que el cuadro (margen de 5,5 % por lado: `CW×CH`, `MX`, `MY`) para que la cámara se pueda mover. Las funciones del estilo dibujan en coordenadas de **lienzo**: `px(x, y)` y `pts([...])` pasan de coordenadas de **cuadro** (`FW×FH`) a lienzo. Con editorial conviene una subclase que sume el margen sola (ver el ejemplo, clase `Ed`). Lo importante entre ~13 % y ~78 % del alto; los subtítulos van al 87 %. `U` = escala (1 en 1080 de ancho).

## API del kit (`from kit import *`)
- `lienzo()` (la definís vos): devuelve un lienzo nuevo del estilo de `CW×CH`, siempre con el mismo seed.
- `s = escena(nombre, inicio, fin=None, cam=((z0,dx0,dy0),(z1,dx1,dy1)), tr='push_up'|'push_down'|'push_left'|'push_right'|'wipe'|'fade'|'cut', tr_dur=.9, tono='light'|'dark'|'accent')`. `fin` = inicio de la siguiente. `cam` también acepta `[(t, zoom, dx, dy), …]` con tiempos absolutos. Zoom 1,03–1,06 por escena; `tono` decide el color de los subtítulos (`accent`/`dark` = texto claro).
- `@s.fondo` → función `(c)` que pinta el fondo completo. `c.stage('nombre')` (el del propio estilo) guarda etapas.
- `@s.capa(nombre, prof=1, pivote=(x,y), balanceo=(grados, período, fase), deriva=(dx,dy), modo='sobre'|'multiplicar', sobre=('otra',))` → función `(c)` que recibe el lienzo **con el fondo ya pintado** y pinta solo el elemento. El kit la recorta **por diferencia** con el fondo (alfa suave), así que sirve con cualquier estilo. `prof` < 1 se mueve menos (lejos), > 1 más (primer plano). `modo='multiplicar'` para tintas translúcidas (sombras, veladuras, tramas). `sobre=` la pinta encima de esas capas (para que tape bien lo que tiene detrás). Para lambdas: `s.capa('x', …)(lambda c: planta(c, …))`.
- Tiempos: `s.pintando(nombre|'fondo', desde, hasta)` reparte las etapas sobre la frase · `s.desde(nombre, t)` · `s.siempre(a, b…)` · `s.claves(nombre, [(t, etapa|'final'|-1)], fundido=.5)` · `s.variante('sana', 'marchita', t, dur=.9)` (fundido entre dos dibujos) · `s.ciclo(['gota0','gota1','gota2'], desde, periodo=.12)` (2–3 dibujos que se alternan: gotas, llama, parpadeo).
- `s.rotulo(texto, t, hasta=None, x=None, y=None, fuente='acento'|'display'|'body'|'bold'|'mono', size=110, col='accent', subrayado=None)` con las tipografías de la marca (`acento` = la itálica de acento si la marca la tiene; trae subrayado `accent2` que se dibuja). Entra subiendo y sale antes de la transición.
- Voz: `w('palabra', desde)` · `we(...)` fin · `B('b03').s/.e` · `TOTAL` `VOZ_FIN`. Sonido: `sfx('whoosh'|'pop'|'ding'|'click'|<id>, t, gain=…)` (máx. `sfx_max`, sin 'boom').
- `COL['light'|'dark'|'accent'|'accent2'|'mute']` (hex de la marca); los estilos piden hex o `hexc()` según la librería.

## Tamaño del archivo y grano
El grano propio de cada estilo, movido por la cámara, cambia en cada cuadro y dispara el bitrate (la primera prueba pesó 224 MB a crf 16). El kit suaviza las capas 0,8 px al componer (`config.json` → `"suavizar"`) y **no** pone grano de pantalla: medido en 5 s, 0 px → 15,8 MB; 0,8 px → 4,7 MB; un grano fijo encima → ~10–16 MB, porque la imagen se mueve debajo. Si una marca lo pide: `"grain": "estatico"` o `12` (cambia 12 veces por segundo, nunca en cada cuadro). El ejemplo de 38 s queda en ~42 MB.

## Principios de dibujo (de `docs/PRINCIPLES.md`, condensado)
- **Lejos a cerca**: fondo, medio, sujeto, primer plano; cada capa tapa lo de atrás. Formas grandes primero, detalle solo donde importa.
- **Pocas tintas** a propósito (editorial: 4–5 con grano y desregistro; acuarela: máx. 3 veladuras en un lugar, bordes húmedos de un solo lado; collage: papeles planos o kraft, crayón solo de acento, borde blanco rasgado de 5–8 px en parte del borde, sombra corrida desde una luz).
- **Un foco por cuadro** y 30–40 % de aire. Probar la silueta en miniatura (`_capas.jpg`).
- Objetos opacos donde se superponen (sino se ven las líneas a través); trazos con `spline`, nunca zigzags rectos.
- Errores típicos del README: hojas que parecen plástico, sombras en diana, todo con la misma textura, líneas perfectas de vector en un mundo pintado. Ante la duda, buscar el estilo en `docs/PRINCIPLES.md` (`grep -n "^- \*\*<Estilo>"`).

## Límites y trampas
- **Títulos en chino**: varios estilos traen `title`, `title_vertical`, `seal` o `text` con `cjk_font()` (inkpaint, watercolor, papercut, colorpencil, crayon, ukiyoe, lineart, blueprint, aurora, jiangnan, shadowpuppet). No llamarlos: el texto lo ponen los rótulos del kit. Los ejemplos tienen docstrings en chino: es documentación, no se copia al video.
- **Fuentes**: rótulos y subtítulos usan solo las de `brand.json`; no usar fuentes del sistema dentro del dibujo.
- **Lentos**: los que trazan rayos o pintan miles de trazos (oilpaint, clay, isometric, soft3d, cyberpunk, perler, mosaic, stainedglass, tomb, cave) pueden tardar minutos por capa: pocas capas, variantes chicas.
- **Formatos propios**: pixelart, lowpoly, macpaint y crt pintan a baja resolución fija; dreamhills, sunlitgreen, colortown y twilight tienen formato de origen: adaptar el encuadre.
- **Animación propia**: `storybook` (personajes que se aplastan y estiran) y `morph` (contornos que se transforman) traen su propio sistema; usarlos solo si hace falta y como capas renderizadas aparte. `cartoon` hace "boil" de la línea.
- La capa por diferencia necesita que el estilo sea determinista con el mismo seed y que el elemento cambie el fondo de forma visible; si queda halo o basura: subir `umbral=(0.05, 0.14)` en `@s.capa`, o pintar el elemento opaco.
- Escenas.py debe ser **puro**: el render compone en desorden y en paralelo.

## Documentación original sin cargarla entera
- `vendor/claude-drawing/SKILL.md` pesa 740 KB y está en chino: **no leerlo entero**. `grep -n "<estilo>\|<método>" SKILL.md` y leer con offset; la sección de animación empieza en "四、做成动画".
- `docs/STYLES.md` (inglés): `grep -n "^| \*\*" docs/STYLES.md` da la tabla; el detalle de cada estilo, por sección.
- `docs/PRINCIPLES.md` (inglés): una viñeta por estilo, más tablas de errores frecuentes.
- `lib/<modulo>.py`: el docstring de arriba resume la API; `grep -n "    def " lib/<modulo>.py` lista los métodos.
- `examples/<ejemplo>.py`: la mejor referencia de calidad y orden de pintado.
