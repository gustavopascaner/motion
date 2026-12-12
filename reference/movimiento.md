# Movimiento: qué hace que se vea animado y no como una presentación

Vale para los dos modos (en placas, para el concept y las escenas a medida). Reúne lo trasladable de tres skills públicas con licencia MIT: *vox-explainer* (collage editorial), *claude-drawing-skill* (trazo y técnicas de dibujo) y *bang-motion* (cámara, ritmo y anti-presentación). No se copió código: son sus criterios, llevados a este motor.

## 1 · Antes de animar: técnica y huella
- **Una sola técnica por video** (`tratamiento.json` → `"tecnica"`): `plano` (formas planas de siempre) · `collage` (recortes de papel con borde blanco, sombra corrida, cinta, trama de puntos) · `trazo` (línea a mano que se dibuja, rayado de lápiz) · `tecnico` (cuadrícula, cotas, líneas finas). Mezclar técnicas debilita el mundo; se puede sumar **un** recurso de otra como acento.
- **Huella** (`"huella"`, una línea): `concepto / n.º de secciones / cómo abre / cómo cierra`. Contra el video anterior de la marca (`libre.js history`) tiene que cambiar el concepto o, si no, tres cosas de: técnica, estructura, fondo vivo, tipo de transición. `stills` avisa si técnica y huella son iguales.
- **Un foco por cuadro**: se decide dónde mira el ojo y dónde va el texto antes de decorar. Capas de lejos a cerca (fondo, medio, protagonista, primer plano). Probar la silueta en chico: si no se entiende en miniatura, simplificar. Dejar aire: 30–40 % del cuadro vacío.
- **Paleta**: papel o fondo claro, tinta oscura y **un** acento que no cambia en todo el video (el de la marca). El segundo acento, solo en poca superficie.

## 2 · Tabla de movimiento
| Hacer | No hacer |
|---|---|
| Acercamiento lento 2D de 3–5 % en toda la sección (`push`) | Zoom lento sobre algo quieto como único movimiento de todo el video |
| Paralaje: el fondo se mueve menos que el mundo (`par(c,.4)`) | Giros 3D, órbitas, cambios de perspectiva |
| **Un** elemento vivo por plano (humo, cola, hoja, pulso) | Todo moviéndose a la vez |
| Lo nuevo entra desde un borde y **se asienta** (`io`, `spr`, `eback`) | Aparecer de la nada por opacidad, o entrar y salir con el mismo ritmo |
| Cámara que respira ±1 % (`cam2`) | Temblor de cámara en mano, sacudidas sin motivo |
| Trazo que se dibuja a velocidad pareja (`sketch`, progreso lineal) | Trazo con aceleración de interfaz; líneas perfectas de vector en un mundo dibujado |
| Corte en seco cuando la idea cambia de golpe | La misma transición en todos los cortes; tres escenas seguidas por `fade` |

**Tiempos:** entrada 0,7–1,3 s y salida 0,35–0,55 s (la salida rápida se pisa con la entrada lenta de lo que sigue). Escalonado entre ítems 0,06–0,12 s (`stag`). El resaltado (marcador, píldora, subrayado) llega 0,4–0,6 s **después** de la palabra. Lo que se dibuja termina con un **respiro** de 1–2 s completo antes de irse. La acción principal de cada plano se entiende en 0,2 s.

## 3 · Cámara
- Un solo sistema de cámara por mundo: fondo y objetos dentro de `withCam`; subtítulos, rótulos fijos y grano afuera.
- Tres planos: **general** (comparar, ubicar), **medio** (el sujeto ocupa de un tercio a la mitad) y **primer plano** (llena casi todo). Cada movimiento de cámara significa énfasis, descubrimiento o comparación; si no, no se mueve.
- Patrón que rinde: primer plano de A → deslizar a B → volver al general. La vuelta termina ≥ 0,1 s antes de que aparezca el texto que explica.
- Nunca mostrar el borde del mundo: pasar su tamaño a `cam2(keys,t,{w,h})`.
- A lo sumo **un** gran empujón a través de algo (zoom a la pupila, iris) por video corto: ~0,5 s acelerando hacia el punto, corte tapado, ~0,95 s asentándose del otro lado.

## 4 · Texto
- En 1080 de ancho: lectura ≥ 44 px, etiquetas ≥ 34, mínimo absoluto 30 (`stills` avisa "texto chico"). Títulos ~100.
- **Un solo tipo de énfasis por video** (marcador *o* píldora *o* subrayado *o* cambio de color), y no en cada frase.
- Máximo dos niveles de texto por cuadro y ≤ 14 palabras a la vez (`stills` avisa). Si se borra el texto, la imagen todavía tiene que decir algo.
- Datos y nombres exactos van como rótulo (`label`, hasta 5 palabras, torcido 2–3°), no dibujados dentro de la ilustración.
- Variar entre secciones vecinas el tamaño, la posición y por dónde entra el texto. Nada de todos los titulares centrados con el mismo escalonado.
- Texto claro solo sobre fondo oscuro de verdad (luminancia ≤ 25 %) y texto oscuro sobre claro (≥ 80 %); en el medio, ponerle una tira o panel.

## 5 · Papel, recortes y trazo
- **Recorte** (`cut`): forma grande y opaca, borde blanco de 3–6 px, sombra corrida abajo y afuera desde **una luz compartida** (no cambiar `luz` entre piezas). Pocas capas, poca profundidad.
- **Papel** (`paper`): fibras fijas; el grano salta 12 veces por segundo, nunca distinto en cada cuadro.
- **Trama de puntos** (`halftone`) como sombra o acento dentro de un recorte; **cinta** (`tape`) en esquinas, torcida; una o dos formas planas del acento por cuadro, asimétricas.
- **Trazo** (`sketch`): se dibuja en el orden en que lo haría la mano, el recorrido en tono más claro y **un** acento para el resultado, que aparece recién cuando el trazo terminó. Con `boil` la línea vibra; el color y el papel quedan fijos.
- **Rayado** (`hatch`): siguiendo la forma (recortar con `clip`), cambiando el ángulo en cada pasada; más denso = más presión. Sombras frías sobre papel cálido.
- Cada pasada conserva lo anterior (se va armando); una pluma, un sello o un recorte se anima solo si ese movimiento significa algo.

## 6 · Fondo vivo (uno solo por video, suave)
Cuadrícula que respira 1→1,04 en 6–10 s (`bgGrid`, técnico) · 2–4 manchas que derivan ~60 px (`bgBlobs`, amigable) · papel con fibras (`paper`, editorial). Partículas sobre la zona de texto: opacidad ≤ 0,35. Brillos solo en objetos, nunca en el texto.

## 7 · Revisión anti-presentación (en la revisión de director, por sección)
1. ¿La acción principal se entiende en 0,2 s?
2. ¿Algo (protagonista, objeto, motivo) cruza el corte hacia la sección que sigue? La salida de una y la entrada de la otra tienen que leerse como **una** acción.
3. ¿Cada dato nuevo provoca una respuesta visual (algo crece, cae, se marca)?
4. ¿Sin el texto todavía cuenta algo?
5. ¿El movimiento de cámara tiene motivo?
6. ¿Entrada y salida tienen ritmos distintos?
7. ¿Se repite el mismo recurso (zoom, giro, destello, píldora) que en el corte anterior?

Si una sección falla 3 o más, es una de las dos a rehacer. Corregir siempre donde nació el problema (el dibujo, el tiempo, la idea), no taparlo con un efecto encima.

## Fallas típicas
Escenas enteras que cambian solo por opacidad · todo oscuro con partículas · titulares centrados en mayúsculas con el mismo escalonado · píldora y destello en cada frase · paneo que deja ver el borde del mundo · mapa ancho con cosas diminutas (partirlo en planos del tamaño del cuadro) · repetir la estructura o los colores del video anterior.
