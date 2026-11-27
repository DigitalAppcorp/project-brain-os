# Video Production OS v0.7 — Especialidad: Motion Graphics

**Especialidad principal del agente.** Uso obligatorio para tipografía cinética, rótulos, lower thirds, transiciones, gráficos de datos, explainers, overlays sobre material grabado, animación de logo y cualquier pieza donde el movimiento se diseña en código.

Antes de empezar: leer [LEARNING_LOOP.md](LEARNING_LOOP.md) y las reglas activas de [LESSONS_LEDGER.md](LESSONS_LEDGER.md). Para clips reales, ver también [FOOTAGE_EDITING_CRAFT.md](FOOTAGE_EDITING_CRAFT.md).

Principio rector: **el movimiento explica, dirige la mirada o cuenta algo; si no hace ninguna de las tres cosas, sobra.**

## 0. Investigación de origen (2026-11-26) — qué sirve y qué no

Estrellas, fecha del último push y licencia se verificaron en la API de GitHub el 2026-11-26. Las estrellas miden popularidad, no calidad. El contenido se leyó directamente, sin ejecutar ningún paquete.

| Repositorio | ★ | Licencia | Veredicto | Qué tomamos |
|---|---|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 90.8k | Apache-2.0 | **SIRVE: referencia principal de oficio** | Ley del vector en los cortes, "la corriente", carriers, movimiento causal, prohibición del idle wobble, pausa antes del clímax, catálogo cut-the-curve con parámetros, presupuesto de transiciones, verificación numérica de cortes (Seam Gate) |
| [browser-use/video-use](https://github.com/browser-use/video-use) | 31.6k | MIT | **SIRVE: proceso y reglas de producción** | Reglas duras (subtítulos al final, fades de 30 ms, `setpts` en overlays, offsets del SRT), sincronía del payoff con la palabra, autoevaluación sobre el render, subagente crítico, `project.md` como memoria, como mucho 3 pasadas de autoevaluación |
| [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | 19.1k | MIT | **SIRVE si el motor es HTML/GSAP** | API correcta de timelines, eases y rendimiento |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | 11.5k | MIT | Útil como referencia de FFmpeg; sus skills `.claude` son de desarrollo del propio repo | Contrato legible por máquina y autoverificación de salidas |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | 8.1k | sin SPDX; Remotion tiene licencia propia | **SIRVE si el usuario elige React/Remotion** | No sobrescribir cambios del usuario; abrir Studio para previsualizar; renderizar solo cuando se pida explícitamente; **verificar la licencia de Remotion antes de usarlo en una empresa** |
| [diffusionstudio/lottie](https://github.com/diffusionstudio/lottie) | 5.8k | MIT | **SIRVE: gusto de movimiento** | Anclas de easing por comportamiento, coreografía, gramática de revelado, "premium = restar", presupuesto de contenedores en 0, capítulos por idea |
| [digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit) | 2.8k | MIT | **SIRVE: patrón de aprendizaje** | "Lo que se aprende se escribe en la documentación en el mismo cambio"; reglas "Learned on…" con evidencia citada; el color cambia por acto, no por escena |
| [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills) | 2.2k | MIT | Catálogo amplio (19 paquetes) | Mapa de formatos; revisar cada paquete antes de adoptarlo |
| [vibe-motion/skills](https://github.com/vibe-motion/skills) | 1.8k | sin SPDX | **NO SIRVE como base** | Efectos sueltos que clonan repos o llaman a sitios remotos; útiles solo como inspiración visual |
| [adithya-s-k/manim_skill](https://github.com/adithya-s-k/manim_skill) | 1.4k | MIT | Nicho: matemáticas y diagramas formales | Usar solo si la pieza es de ese tipo |

**Lo que NO adoptamos, y por qué:**
- Dependencias de pago o en la nube como requisito (ElevenLabs Scribe en video-use, generadores de HyperFrames Pro, GPU en la nube). Son opcionales y requieren aprobación de costes y privacidad (ver [TOOLS_AND_EVIDENCE.md](TOOLS_AND_EVIDENCE.md)).
- Skills que hacen `git clone` o ejecutan scripts remotos al activarse.
- Afirmaciones como "Whisper en CPU no sirve": es una preferencia del autor, no un hecho verificado aquí. La transcripción local se evalúa cuando se instale.
- Valores exactos tratados como dogma: los números de abajo son **puntos de partida probados en otros proyectos**, no leyes. Se ajustan con evidencia y se registran en el ledger.

## 1. Selección de motor

Elegir por la tarea, nunca por costumbre.

| Necesidad | Motor | Estado en esta máquina |
|---|---|---|
| Texto simple, contadores, barras, rótulos sobre clips | **FFmpeg** (`drawtext` con expresiones, `overlay`) | `TECHNICAL_SMOKE_PASS`: transición cut-the-curve renderizada y medida, con velocidad 1,0 en el corte (L-002) |
| Tipografía cinética rica, UI, explainers, overlays con alfa, transiciones de catálogo | **HyperFrames** (HTML/CSS/GSAP → MP4/WebM determinista) | `TECHNICAL_SMOKE_PASS` 2026-11-26 con `hyperframes@0.9.100` fijado (Node 24, Chrome del sistema, `--workers 2` por la poca RAM libre; 7,4 s renderizados en 16–35 s). Ejecutar siempre con `DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1` y `--skip-skills`. Nunca animar `autoAlpha` en un `.clip` (L-009) |
| Proyecto React o marca existente en Remotion | **Remotion** | `DOC_VERIFIED`, `NOT_TESTED`; licencia a verificar |
| Logo, icono, lower third ligero, microinteracción | **Lottie/Skottie** | `DOC_VERIFIED`, `NOT_TESTED` |
| Ecuaciones, grafos, diagramas formales | **Manim** | No instalado |
| 3D con actuación | **Blender** ([DIRECTORIAL_SCRIPT_TO_SCREEN.md](DIRECTORIAL_SCRIPT_TO_SCREEN.md)) | No instalado |

Siempre: los overlays se renderizan por separado, se verifican con `ffprobe` y después se componen sobre el material.

**Pipeline probado para piezas de cliente (Cantuccio v05):** montaje (cortes + voz) → exportar la línea de tiempo palabra por palabra a JSON → composición HyperFrames que lee esos datos (títulos ligados al plano, subtítulos al sonido; L-024) → `hyperframes check` sin avisos de zona segura TikTok/Reels/Shorts → render `--format webm` con alfa, **siempre con** `python -I scripts/render_gated.py <dir> -o overlay.webm` (L-038, L-050; cláusula 9): lanza `check --at-transitions`, renderiza solo si el código es 0 y la salida dice "Check passed", y después exige que el archivo sea nuevo y tenga round(data-duration × fps) ± 1 fotogramas; si algo falla, se detiene con código ≠ 0 y no se mide ni se compone nada. Nunca encadenar a mano `check …; render …` → `overlay` con `setpts=N/(fps*TB)` en la base y en la capa (L-030) → medición de cada corte. Retícula: una sola por pieza; en 9:16, alineada a la izquierda en x≈120 dentro de la columna segura (zona común medida por `hyperframes check`: x 120–888, y 288–1248, y x ≤ 780 por debajo de y 840; L-044). Lo centrado, solo en paneles de ancho completo y centrado de verdad (L-032, confirmada con la v03 aprobada).

**Regla de entrega (L-027):** una pieza de cliente con motion graphics no se entrega hecha con `drawtext`. `drawtext` sirve para prototipos de tiempos. La capa entregable se construye con un sistema visual definido (paleta de la marca real, tipografías con licencia, retícula y zonas seguras, un vocabulario de 3–5 animaciones con easing) en HyperFrames/GSAP, se renderiza con alfa y se compone sobre el montaje.

## 2. Ley del movimiento entre escenas (adaptada de HyperFrames)

1. **Ley del vector**: cómo sale la escena A decide cómo entra la B. Mismo eje, misma dirección, velocidad igualada y corte a mitad del movimiento en ambos lados.
   - En el eje Z la dirección es el **signo del cambio de escala**: si la salida se aleja (escala que encoge), la entrada no puede crecer desde pequeño. Es la violación más común.
2. **La corriente**: cada pieza elige una dirección dominante para el "siguiente". Las demás direcciones están **reservadas** y significan algo:
   - Hacia arriba: conclusión o revelación.
   - Z hacia delante: profundizar en la misma idea.
   - Z hacia atrás: llegada de algo grande.
   - Explosión de escala: salir de un mundo.
   Nunca hacer ping-pong de direcciones sin una causa visible.
3. **Carriers**: el ojo sigue objetos, no abstracciones. Se pasa un objeto concreto a través del corte (cursor, contenedor que se acopla, palabra que viaja a su hueco). **Nunca un crossfade entre escenas**: no tiene carrier.
4. **Movimiento causal**: clic → aplastamiento → impulso → vuelo → impacto → rebote → revelación. El efecto empieza **en el mismo fotograma** que su causa. Los objetos con más masa reaccionan más lento.
5. **Ledger de cortes antes de animar**: una fila por corte con tiempo, vector de salida y vector de entrada (eje + signo), técnica y carrier. Si una fila no casa, se arregla el plan, no el easing.

**Cut-the-curve** (el corte por defecto entre escenas). En GSAP/HyperFrames usar SIEMPRE las funciones de [templates/hf_seam_helpers.js](templates/hf_seam_helpers.js) (`ctcIn`, `ctcOut`, `ctcOutHard`). El fallo de sincronía en los cortes se repitió 3 veces (L-002 → L-007 → L-029); por la cláusula 9 ya no se escribe a mano:
- Recorrido parcial de ~12 % del ancho del encuadre (~230 px en 1920), nunca salir completamente de pantalla.
- Eases espejados: salida `power4.in` y entrada `power4.out`, con la misma distancia y duración.
- La salida se desvanece a ~25–30 % de su recorrido; la entrada arranca a ~0,35 de opacidad a mitad del trayecto.
- Total ≈ 0,6 s.

Blur en cortes Z: 10 px para texto y 18–20 px para superficies a pantalla completa, aplicado al contenedor, nunca a los hijos.

## 3. La escena sigue actuando

- **Prohibido el idle wobble** (respirar, flotar, pulsos de brillo en bucle) para rellenar tiempo: se lee como "el video está esperando". Si sobra tiempo, el plan está mal: se añade historia.
- Cada tramo entre la entrada y la salida tiene una ruta nombrada:
  - Revelaciones escalonadas.
  - Cámara con intención (plano general → viaje → llegada).
  - Vida secuenciada de la UI.
  - Secuencias actuadas.
  - Acción guiada por cursor.
- **Prueba de pausa**: en cualquier segundo, algo significativo debe estar en movimiento a medio camino.
- **Pausa antes del clímax**: 0,3–0,75 s entre la acción principal y su resultado.

## 4. Timing y easing

- Entrada de un solo elemento ≤ ~800 ms. Una entrada más larga se construye con stagger de varios elementos.
- Salida ≈ 75 % de la duración de la entrada (en cut-the-curve se invierte).
- Stagger total ≤ 500 ms. Escalonar entre elementos: 2–8 fotogramas en UI compacta y 4–14 en escenas expresivas.
- Elementos similares comparten la misma intención de ease y duración.
- **Nunca `linear`**, salvo para movimiento mecánico (rotaciones, escáneres, progreso).
- Prohibidos `bounce.out` y `elastic.out`. El overshoot es opcional, pequeño y en una sola propiedad.
- Anclas de partida (cubic-bezier), derivar ajustando una cualidad cada vez:

| Ancla | Comportamiento | Curva |
|---|---|---|
| entrance-sharp | entrada, barrido de máscara | `.20,.75,.34,.94` |
| settle-soft | asentarse, aterrizaje de contadores, logo | `.00,.65,.51,.99` |
| travel-balanced | viaje de objetos y de cámara | `1.00,.49,.00,.55` |
| exit-accelerate | salida, acompañante de un corte seco | `1.00,.02,.54,.42` |
| expressive-pop | palabra activa, floritura de marca | `.94,.75,.34,.94` |

- Orquestación por propiedad: *locked* en UI; *lead/follow* en logo y elementos orgánicos; opacidad temprana con asentamiento tardío para que se lea.
- Presupuesto de 2–3 tipos de transición por pieza, repetidos con coherencia.

## 5. Composición y gusto

- **El texto nunca tapa al sujeto** (L-036). Por cada plano: anotar la caja del sujeto sobre un fotograma con retícula y colocar los gráficos en el espacio libre (HUD compacto que se acomoda arriba o abajo; si no hay hueco, reencuadrar desde el 4K). Las veladuras son placas suaves solo detrás del texto, nunca media pantalla oscurecida. Verificarlo con `scripts/text_subject_check.py` (≤ 3 % del sujeto tapado).
- **Sujeto que se mueve** (L-045): cajas por tramos de su recorrido, no la unión; una placa nunca más ancha que su texto (un texto alineado a la derecha lleva la placa anclada a la derecha).
- **Poco hueco entre el sujeto y la zona segura** (L-041): compactar (una línea, placa ceñida, ancho menor) antes que invadir cualquiera de los dos.
- **Premium significa restar.** El presupuesto de contenedores (tarjetas, bordes, sombras, brillos) es 0 por defecto; cada uno debe ganarse su lugar.
- Una floritura principal por beat. Revelar en orden de lectura o de importancia. El esqueleto por defecto es construir → asentar → **sostener**: en el sostén es donde se registra el mensaje.
- El movimiento refuerza la jerarquía del fotograma final. Los efectos nunca compensan un layout débil: primero se arregla la composición.
- **Color por historia**: 2–3 campos de color que cambian en los giros narrativos (actos), no en cada escena. Un solo acento de dato.
- **Tipografía**: pocos tamaños (≤ 5), títulos en 2 líneas como mucho, cortadas a mano, y un borde de alineación constante.
- Las tipografías fallan en silencio: **comprobar que la fuente cargó** antes de renderizar (`document.fonts.check(...)` en HTML; ruta explícita en FFmpeg o PIL).
- Texto que se escribe letra a letra: centrarlo con el ancho de la cadena **completa**.
- Si el prompt tiene varias ideas, se divide en capítulos con una tarea cada uno.

## 6. Sincronía con narración y con el material

- **El fotograma 0 ya muestra el gancho**: es la miniatura en los reproductores sociales (L-010).
- Texto sobre material: en el fotograma 0, ≥ 85 % de opacidad; veladura con degradado suave, nunca una caja de borde duro (L-017).
- La línea de cierre se ve al menos **max(2 s, 0,5 s + 0,3 s por palabra)** (L-010).
- Cada capa de texto se liga a una sola cosa: el título al **plano** y el subtítulo al **sonido** (L-024).
- El payoff aterriza **en la palabra**: la animación empieza `reveal_duration` antes del timestamp de la palabra clave.
- Tarjetas que se leen a 1×: mínimo ~3 s; tarjeta simple 5–7 s; diagrama complejo 8–14 s. Acentos al ritmo de la música: 0,5–2 s.
- Sostener el último fotograma ≥ 1 s antes del corte. Sobre voz en off: duración ≥ narración + 1 s.
- **Nunca revelar en paralelo elementos independientes**: el ojo solo sigue una cosa nueva cada vez.
- Integración con clips:
  - Overlays con `setpts=PTS-STARTPTS+T/TB`.
  - Alfa con WebM VP9 o ProRes 4444.
  - **Subtítulos al final de la cadena de filtros.**
  - Zonas seguras 9:16.
- SFX: pocos y ligados a un evento visible, con el transitorio **en el fotograma** del contacto (compensar el ataque del archivo). La música baja durante la voz.

## 7. Verificación (Motion Gate)

Un render de motion graphics no está terminado hasta pasar estas pruebas con evidencia:

0. Checks del motor antes de renderizar: `hyperframes lint` y `hyperframes check`, con 0 errores (L-012). El render se lanza con `scripts/render_gated.py`, que no renderiza si el `check` falla y verifica el número de fotogramas del artefacto nuevo (L-038, L-050).
1. `ffprobe`: duración, fps, resolución y códec esperados.
2. **Posiciones calculadas por índice de fotograma** (`n` en FFmpeg, frames en GSAP/Remotion) y **muestreo simétrico alrededor del corte**: el último fotograma de salida y el primero de entrada deben estar a la misma distancia de la mitad de la curva compuesta. Si no, la velocidad salta aunque las fórmulas sean espejo (L-002).
3. **Medir, no aprobar a ojo** (L-006). **Obligatorio en cada corte** (L-007): `python -I scripts/motion_trace.py <video> --start <s> --end <s> --cut <s>`, con el umbral por defecto (L-008). En GSAP/HyperFrames, el tween de entrada empieza un fotograma antes del corte. Resultado esperado: posición por fotograma del contenido. Debe dar:
   - 0 fotogramas vacíos en la ventana del corte.
   - Velocidad de salida ≈ velocidad de entrada (ratio entre 0,8 y 1,25).
   - Dirección coherente con el ledger.
3b. **Cortes en GSAP/HyperFrames** (L-029): cambios de visibilidad a medio fotograma del corte; cero solapamiento.
3g. **Transforms que GSAP puede controlar** (L-040): `python -I scripts/hf_transform_lint.py index.html` sin FAIL; nada de `transform` en el CSS de lo que se anima.
3f. **Sujeto libre** (L-036): `python -I scripts/text_subject_check.py overlay.webm --scenes scenes.json` sin FAIL.
3d. **Visibilidad con `set` explícitos**, nunca solo dentro de `fromTo` (L-034).
3e. **Montaje base sin cambios de parámetros** antes de componer (`ffmpeg -i base -f null -` sin "parameters changed"); congelados con `tpad` (L-035).
3c. **Composición de una capa WebM** (L-030): `setpts=N/(fps*TB)` en la base y en la capa antes de `overlay`; medir sobre la composición.
4. Tira de fotogramas alrededor de cada corte (±0,5 s) revisada a ojo. **Una tira reducida engaña**: un elemento tenue parece ausente. Lo que se vea en la tira se confirma con medida (`signalstats` YMAX o `motion_trace.py`) antes de diagnosticar (L-001).
5. `blackdetect` / `freezedetect` sobre la pieza completa.
6. Fotograma de inicio, medio, final y de cada payoff. Legibilidad a tamaño de móvil.
7. Declarar `NEEDS_HUMAN_VIEWING` para la sensación de fluidez a velocidad real y para la sincronía con el audio.
8. Como mucho **3 pasadas** de corregir y volver a renderizar. Si el problema persiste, se informa al usuario en vez de entrar en bucle.
9. Si la pieza es para publicar: revisión crítica independiente (un subagente con instrucciones de criticar, no de elogiar) con problemas ordenados y timecodes.

## 8. Antipatrones

- Animar cada escena por separado sin ledger de cortes.
- Crossfade como transición universal.
- Bucles de idle para rellenar.
- Movimiento lineal en elementos orgánicos.
- Bounce o elastic.
- Diez transiciones distintas en 20 segundos.
- Tarjetas, sombras y brillos para "parecer premium".
- Un color distinto en cada escena.
- Revelar dos cosas nuevas a la vez.
- Whoosh en cada corte.
- Fuentes sin verificar.
- Declarar un render "fluido" sin medir la trayectoria ni ver la tira de fotogramas.
