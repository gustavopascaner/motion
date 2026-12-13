# Los 83 estilos del modo dibujo

Índice de `vendor/claude-drawing/lib/` (verificado: 83 módulos de estilo + `core.py`, 83 filas en `docs/STYLES.md`). Mismo dato en `dibujo/estilos.json` y en `$PY $SK/scripts/dibujo.py estilos [filtro]`. Ejemplos en `vendor/claude-drawing/examples/`, miniaturas en `docs/thumbs/`.

Notas frecuentes: **paleta fija** = no se adapta a la marca · **cjk** = trae título/sello en chino (no llamarlo) · **lento** = minutos por capa · **animación propia** = sistema de movimiento propio.

| slug | módulo · clase | ejemplo(s) | qué es | sirve para | notas |
|---|---|---|---|---|---|
| `inkpaint` | `lib/inkpaint.py` · `Painting` | bawansiqian, moon_river | Tinta china sobre papel de arroz: aguadas con niebla, pincel seco, montañas, pinos y barcas | paisaje, calma, introspección, bienestar | títulos y sello en chino (cjk_font): no usar title/seal o pasar texto propio |
| `watercolor` | `lib/watercolor.py` · `Watercolor` | watercolor_autumn, watercolor_washes | Acuarela: veladuras transparentes, bordes húmedos, granulación y floraciones | salud, emociones, naturaleza, tono cálido | tiene título en chino (cjk_font): no llamarlo |
| `papercut` | `lib/papercut.py` · `Collage` | papercut_balloons | Collage de papel recortado/rasgado con borde fibroso, sombras y caritas | infancia, familia, explicativos amables | tiene título en chino (cjk_font); caritas pueden quedar infantiles |
| `colorpencil` | `lib/colorpencil.py` · `ColorPencil` | colorpencil_dessert | Lápiz de color estilo coreano: rayado corto, cera sobre el grano, pastel suave | postres, cuidado, bienestar, vida cotidiana | título en chino (cjk_font) |
| `anime` | `lib/anime.py` · `Anime` | anime_summer | Anime japonés: cielos degradé, cúmulos con sombra en medialuna, rayos de sol | juventud, verano, aspiracional |  |
| `editorial` | `lib/editorial.py` · `Editorial` | editorial_ideas | Editorial risograph: 4–5 tintas planas con grano, sobreimpresión, medio tono, línea temblorosa | salud, psicología, explicativos adultos, marcas sobrias | rápido; se adapta perfecto a la paleta de marca |
| `oilpaint` | `lib/oilpaint.py` · `OilPainting` | oil_wheatfield | Óleo empastado: miles de pinceladas que siguen un campo de flujo, relieve iluminado | arte, emoción intensa, paisajes | lento (miles de trazos) |
| `ukiyoe` | `lib/ukiyoe.py` · `Ukiyoe` | ukiyoe_fuji | Grabado ukiyo-e: tacos por color, bokashi, contorno negro, olas seigaiha | Japón, viajes, tradición | cartela y sello en chino/japonés: desactivar |
| `pixelart` | `lib/pixelart.py` · `PixelArt` | pixel_rainy_cafe | Pixel art 320×180 con paleta limitada y tramado Bayer, ampliado ×6 | tecnología, gaming, nostalgia | resolución fija baja (320×180): reescalar al formato |
| `clay` | `lib/clay.py` · `Clay` | clay_lighthouse | Plastilina stop-motion: mapa de alturas con huellas, iluminado como foto de set | infancia, humor, producto amigable | lento (iluminación de alturas) |
| `cyanotype` | `lib/cyanotype.py` · `Cyanotype` | cyanotype_botanicals | Cianotipia: siluetas botánicas en azul de Prusia por exposición solar | botánica, ciencia, calma | paleta fija azul |
| `stitch` | `lib/stitch.py` · `Stitch` | stitch_sampler | Punto cruz sobre tela Aida con pespunte, satén y nudos | hogar, artesanía, abuelas, calidez | grilla de puntadas: detalles chicos se pierden |
| `panel` | `lib/panel.py` · `Panel` | panel_radio | Frente de instrumento de los 60: teca, aluminio cepillado, perillas, diales | audio, tecnología retro, datos | lento-medio |
| `sticker` | `lib/sticker.py` · `Sticker` | sticker_market | Collage de stickers de vinilo troquelados, tickets térmicos y washi tape | listas, compras, juventud, marketing | muchos objetos chicos |
| `notebook` | `lib/notebook.py` · `Notebook` | notebook_brewing | Cuaderno de laboratorio: hoja cuadriculada, gráficos en lápiz, resaltador, post-its | ciencia, estudio, procesos, datos |  |
| `chalk` | `lib/chalk.py` · `Chalkboard` | chalk_lesson | Pizarrón verde con tiza, borrador y diagramas | educación, explicar conceptos, clases | paleta fija (pizarra verde) |
| `cyberpunk` | `lib/cyberpunk.py` · `Cyberpunk` | cyberpunk_neon_street | Calle cyberpunk nocturna con neones, hologramas y piso mojado | tecnología, futuro, nocturno | lento (render HDR con z-buffer); oscuro |
| `cartoon` | `lib/cartoon.py` · `Cartoon` | cartoon_toaster | Dibujo animado a mano: lápiz azul, tinta de pincel, color plano y sombra cel | humor, personajes, explicativos | trae "boil" de línea entre cuadros (animación propia de la tinta) |
| `isometric` | `lib/isometric.py` · `Isometric` | isometric_weather_island | Isométrico 2.5D: maquetas trazadas con un sol, tarjetas flotantes | procesos, sistemas, ciudades, datos | lento (trazado de rayos) |
| `lineart` | `lib/lineart.py` · `LineArt` | lineart_paper_plane | Dibujo de una sola línea continua con un color de acento | minimalismo, ideas, recorridos | título en chino (cjk_font) |
| `soft3d` | `lib/soft3d.py` · `Soft3D` | soft3d_rise | 3D suave: mar de bolitas color caramelo y letras infladas con profundidad de campo | producto, celebración, tecnología amable | lento (trazado de rayos) |
| `morph` | `lib/morph.py` · `Morph` | morph_water_cycle | Animación de formas: un contorno que se transforma en otro con estela | procesos, transformaciones, ciclos | animación propia (morph entre contornos) |
| `newscollage` | `lib/newscollage.py` · `NewsCollage` | newscollage_curiosity | Collage de diarios: kraft, papel de diario rasgado, fotos de medio tono, letras de rescate | opinión, noticias, curiosidad | texto de diario inventado (pseudo-texto) |
| `aurora` | `lib/aurora.py` · `Aurora` | aurora_morning | Glassmorphism: degradés difusos y tarjetas de vidrio esmerilado | apps, tecnología, planes | título en chino (cjk_font); interfaz más que ilustración |
| `bauhaus` | `lib/bauhaus.py` · `Bauhaus` | bauhaus_form_colour | Bauhaus: geometría en colores primarios, serigrafía | diseño, arte, estructura | paleta primaria fija |
| `synthwave` | `lib/synthwave.py` · `Synthwave` | synthwave_coastline | Synthwave 80s: sol cortado, grilla de neón, cromo, VHS | nostalgia, música, noche | oscuro |
| `perler` | `lib/perler.py` · `Perler` | perler_strawberry_coaster | Hama/perler: cuentas de plástico fundidas en tablero | manualidades, infancia, gaming | lento |
| `petroglyph` | `lib/petroglyph.py` · `Petroglyph` | petroglyph_migration | Petroglifo: figuras picadas en piedra con barniz de desierto | historia, origen, antropología | lento; paleta piedra |
| `tomb` | `lib/tomb.py` · `TombPainting` | tomb_harvest | Pintura de tumba egipcia: estuco, cuadrícula roja, frisos, jeroglíficos | historia, narración por etapas | lento; jeroglíficos decorativos |
| `mosaic` | `lib/mosaic.py` · `Mosaic` | mosaic_harbor | Mosaico romano de teselas que siguen el contorno | historia, arte clásico | lento |
| `stainedglass` | `lib/stainedglass.py` · `StainedGlass` | stainedglass_seasons | Vitral gótico con plomos, grisalla y luz transmitida | espiritualidad, celebración, luz | lento; detalles finos difíciles |
| `illuminated` | `lib/illuminated.py` · `Illuminated` | illuminated_starchart | Manuscrito iluminado: pergamino, gótica a pluma, iniciales de oro | historia, solemnidad | texto en latín/gótica; lento |
| `codex` | `lib/codex.py` · `Codex` | codex_ornithopter | Cuaderno de Da Vinci: tinta ferrogálica, rayado de zurdo, despieces | inventos, ingeniería, ideas | escritura espejo decorativa |
| `silhouette` | `lib/silhouette.py` · `Silhouette` | silhouette_family | Silueta de papel negro recortado con marco oval dorado | retratos, familia, vintage | paleta fija negro/dorado |
| `letterpress` | `lib/letterpress.py` · `Letterpress` | letterpress_circus | Afiche tipográfico de tipos de madera en rojo y negro con grabado | anuncios, eventos, retro | paleta fija rojo/negro |
| `constructivism` | `lib/constructivism.py` · `Constructivism` | constructivism_radio | Constructivismo soviético: rojo y negro, diagonales, fotomontaje | arengas, movilización, comunicación fuerte | paleta fija rojo/negro; tipografía cirílica decorativa |
| `artdeco` | `lib/artdeco.py` · `ArtDeco` | artdeco_express | Art Déco años 30: aerógrafo, rayos alternos, rascacielos escalonados, letra dorada | lujo, viajes, celebración |  |
| `comic` | `lib/comic.py` · `ComicCover` | comic_rocket | Cómic de la edad de oro: tinta de pincel, trama Ben-Day, cuatro tintas desfasadas | aventura, humor, acción |  |
| `popart` | `lib/popart.py` · `PopSilkscreen` | popart_cat_moods | Pop art serigrafiado: paneles de color plano y placa negra corrida | retratos, emociones, marketing | paneles en grilla |
| `lineprinter` | `lib/lineprinter.py` · `LinePrinter` | lineprinter_launch | Arte ASCII de impresora de líneas en papel continuo | tecnología retro, datos, humor geek | todo en caracteres |
| `lowpoly` | `lib/lowpoly.py` · `LowPoly` | lowpoly_canyon | Low poly 1999: facetas planas, niebla, tramado de 15 bits | gaming, tecnología, viajes | framebuffer fijo 384×216 |
| `stencil` | `lib/stencil.py` · `Stencil` | stencil_kite | Graffiti de esténcil sobre hormigón: capas de spray y chorreados | urbano, juventud, protesta |  |
| `patch` | `lib/patch.py` · `Patch` | patch_camping | Parche bordado sobre jean: relleno, satén y bordes | marcas, insignias, aventura |  |
| `blueprint` | `lib/blueprint.py` · `Blueprint` | blueprint_lighthouse | Plano técnico en blueprint: tinta blanca sobre azul, cotas | ingeniería, procesos, arquitectura | paleta fija azul; título en chino (cjk_font) |
| `crayon` | `lib/crayon.py` · `Crayon` | crayon_picnic | Dibujo infantil con crayones sobre papel rugoso | infancia, pediatría, ternura | se ve hecho por un chico; título en chino (cjk_font) |
| `crt` | `lib/crt.py` · `CRTTerminal` | crt_weather | Terminal CRT de fósforo verde con caracteres y barrido | tecnología, datos, hackers | grilla de caracteres 120×36; oscuro |
| `thermal` | `lib/thermal.py` · `Thermal` | thermal_kitchen | Cámara térmica: campo de temperaturas en falso color | salud, cuerpo, calor/frío, ciencia | paleta fija térmica |
| `delft` | `lib/delft.py` · `DelftTile` | delft_canal | Azulejos de Delft: azul cobalto pintado a mano sobre esmalte | tradición, hogar, Holanda | paleta fija azul |
| `cave` | `lib/cave.py` · `CavePainting` | cave_hunt | Pintura rupestre con ocre a la luz del fuego, manos sopladas | origen, historia, instinto | oscuro; lento |
| `macpaint` | `lib/macpaint.py` · `MacPaint` | macpaint_garden | Programa de dibujo de 1 bit (1984): blanco y negro con tramas 8×8 | tecnología retro, humor | 1 bit, pantalla fija 640×360 |
| `blackfigure` | `lib/blackfigure.py` · `BlackFigure` | blackfigure_games | Vaso griego de figuras negras: siluetas incisas y frisos | historia, mitos, deporte | paleta fija negro/terracota |
| `graphite` | `lib/graphite.py` · `Graphite` | graphite_bicycle | Grafito: rayado, difumino, borrador y bordes en línea | retratos, objetos, reflexión | monocromo |
| `xray` | `lib/xray.py` · `XRay` | xray_luggage | Radiografía/rayos X: contornos brillantes y falso color | salud, cuerpo, seguridad | paleta fija |
| `rubberhose` | `lib/rubberhose.py` · `RubberHose` | rubberhose_morning | Animación años 30 "rubber hose" en blanco y negro con guantes y ojos de pastel | humor, nostalgia | monocromo; personajes cartoon |
| `linocut` | `lib/linocut.py` · `Linocut` | linocut_snowy_village | Linograbado en blanco y negro (talla sustractiva, entintado irregular) | relatos, invierno, comunidad | solo negro/blanco (+ alguna tinta) |
| `vhs` | `lib/vhs.py` · `VHSCamcorder` | vhs_birthday | Video casero VHS: luz de tungsteno, sangrado de color, REC | recuerdos, familia, nostalgia | efecto de video (no ilustración pura) |
| `flatvector` | `lib/flatvector.py` · `FlatVector` | flatvector_night_camp | Vector plano: formas geométricas en capas, siete colores, sin contornos | explicativos, tecnología, paisajes simples | rápido; se adapta a la paleta de marca |
| `storybook` | `lib/storybook.py` · `Storybook` | storybook_acorn | Animación de cuento: personaje que se aplasta y estira, escenario que se dibuja solo | cuentos, infancia, narración | animación propia de personajes (muy infantil) |
| `ballpoint` | `lib/ballpoint.py` · `Ballpoint` | ballpoint_board_game | Garabato con birome azul y roja, manchas, lápiz de color, dibujos al margen | estudio, ideas, humor |  |
| `overlay` | `lib/overlay.py` · `Overlay` | overlay_city_map | Hojas de calco superpuestas sobre caja de luz | mapas, capas de información, procesos |  |
| `pastelui` | `lib/pastelui.py` · `PastelUI` | pastelui_packing | Interfaz pastel de película de producto: ventanas, chips, tildes | apps, checklists, producto | es interfaz, no ilustración |
| `grading` | `lib/grading.py` · `Grading` | grading_math_quiz | Hoja de examen corregida en rojo | educación, errores, evaluación | texto de formulario inventado |
| `shadowpuppet` | `lib/shadowpuppet.py` · `ShadowPuppet` | shadowpuppet_cuju | Teatro de sombras chino con cuero teñido a contraluz | narración, tradición, cuentos | título en chino (cjk_font); oscuro |
| `penwash` | `lib/penwash.py` · `PenWash` | penwash_neighbours | Lápiz y acuarela: tarjetas de croquis con trazo fino y aguada suelta | retratos, barrio, vida cotidiana | fotografía tarjetas sobre una mesa |
| `gouache` | `lib/gouache.py` · `GouachePortrait` | gouache_rainy_day | Gouache retro: retratos de personajes de libro ilustrado | personajes, cuentos, calidez | orientado a retratos de cuerpo medio |
| `bluebook` | `lib/bluebook.py` · `BlueBook` | bluebook_shared_umbrella | Libro ilustrado azul: tres azules, tinta negra y toques de coral | cuentos, ternura, lluvia | paleta fija (tres azules + acentos) |
| `jiangnan` | `lib/jiangnan.py` · `JiangnanGarden` | jiangnan_spring_water | Jardín de Jiangnan en gouache digital: agua, puentes, sauces | paisaje, calma, Asia | título en chino (cjk_font); lento-medio |
| `drybrush` | `lib/drybrush.py` · `DryBrushBlocks` | drybrush_noodle_counter | Bloques de pincel seco estilo afiche de mediados de siglo, paleta limitada | retratos, gastronomía, editorial | paleta fija (verdes, teal, crema) |
| `twilight` | `lib/twilight.py` · `TwilightStorybook` | twilight_paper_kite | Cuento al atardecer con miniaturas, cielo de seis tonos | cuentos, sueños, transición día/noche | formato propio 20:11 |
| `nocturne` | `lib/nocturne.py` · `Nocturne` | nocturne_lava_sea | Nocturno de trazos cortos direccionales (pastel/lápiz) | noche, calma, paisajes | oscuro |
| `obsidianui` | `lib/obsidianui.py` · `ObsidianUI` | obsidianui_reading_notes | Interfaz de app de notas oscura (estilo Obsidian) | productividad, notas, apps | es interfaz; oscuro |
| `canvasboard` | `lib/canvasboard.py` · `CanvasBoard` | canvasboard_moving_plan | Tablero de tarjetas de app de notas (vista canvas) | planificación, procesos, mapas mentales | es interfaz; oscuro |
| `flexoki` | `lib/flexoki.py` · `FlexokiPaper` | flexoki_pour_over | Hoja explicativa con paleta Flexoki: papel cálido, diagramas | explicativos técnicos, procesos | paleta fija Flexoki |
| `pencilbook` | `lib/pencilbook.py` · `PencilStorybook` | pencilbook_tortoise_crossing | Cuento en lápiz de color cálido sobre papel con grano | cuentos, ternura, infancia | formato y paleta cálidos |
| `colortown` | `lib/colortown.py` · `ColorTown` | colortown_festival_steps | Pueblo colorido en gouache con línea fina, casas apiladas | comunidad, alegría, viajes | formato propio 3:4; muchos detalles |
| `pastelvignette` | `lib/pastelvignette.py` · `PastelVignette` | pastelvignette_marmalade_scarf | Viñeta en pastel tiza: persona y mascota sobre blanco | retratos, mascotas, ternura |  |
| `poetichalloween` | `lib/poetichalloween.py` · `PoeticHalloween` | poetichalloween_ghost_jar | Retrato poético de Halloween en gouache sobre fondo oscuro | otoño, melancolía | oscuro |
| `oilpastel` | `lib/oilpastel.py` · `OilPastel` | oilpastel_warm_cup | Retrato con óleo pastel (crayón de cera) sobre papel blanco, como viñeta | retratos, calidez, bienestar |  |
| `sketchbook` | `lib/sketchbook.py` · `Sketchbook` | sketchbook_kite_day, sketchbook_reading_hour | Página de cuaderno de bocetos: línea suelta, mucho blanco | ideas, vida cotidiana, minimalismo |  |
| `spotillo` | `lib/spotillo.py` · `SpotIllustration` | spotillo_rainy_saturday | Mini ilustraciones planas estilo japonés de la vida cotidiana | rutinas, hábitos, explicativos amables | viñetas sueltas sobre blanco |
| `grainbook` | `lib/grainbook.py` · `GrainBook` | grainbook_duck_pond, grainbook_snow_walk | Libro infantil granulado de mediados de siglo, paleta saturada | cuentos, infancia, invierno | paleta saturada |
| `dreamhills` | `lib/dreamhills.py` · `DreamHills` | dreamhills_long_walk | Colinas suaves de ensueño con una persona diminuta | calma, camino, metas | formato propio 1:2 |
| `sunlitgreen` | `lib/sunlitgreen.py` · `SunlitGreen` | sunlitgreen_stream_steps, sunlitgreen_window_seat | Verde de verano a pleno sol, estilo fondo de anime/gouache digital | calma, naturaleza, hogar | formato propio 9:16; lento-medio |
