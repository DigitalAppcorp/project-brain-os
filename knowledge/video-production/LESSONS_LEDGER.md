# Video Production OS — Ledger de lecciones

Gobernado por [LEARNING_LOOP.md](LEARNING_LOOP.md) (regla L0). Las entradas más recientes van al final. Las de alcance PROJECT viven en el repositorio de cada proyecto.

## Reglas activas (resumen para leer al empezar)

| ID | Regla |
|---|---|
| L-001 | No diagnosticar desde una tira de fotogramas reducida: confirmar la causa con una medida antes de afirmarla |
| L-002 | En cortes con velocidad igualada, calcular por índice de fotograma y muestrear de forma simétrica alrededor del corte; ratio de velocidad 0,8–1,25 |
| L-003 | Todo check nuevo se valida con un caso que debe fallar y otro que debe pasar antes de confiar en él |
| L-004 | Verificar que una fixture de prueba tiene la propiedad que se quiere detectar antes de juzgar al detector |
| L-005 | Los tokens de los tests deben tolerar la tipografía del documento (− frente a -) |
| L-006 | Medir el movimiento fotograma a fotograma; no aprobarlo a ojo |
| L-007 | (escalada de L-002) En GSAP/HyperFrames, el tween de entrada empieza UN fotograma antes del corte; `motion_trace.py --cut` es obligatorio en cada corte |
| L-008 | `motion_trace.py`: umbral por defecto (justo sobre el fondo) y `--cut` explícito; subir el umbral crea falsos EMPTY |
| L-009 | En HyperFrames nunca animar autoAlpha/visibility en un `.clip`; animar un hijo. Ante un conflicto entre la doctrina escrita y el linter, gana el linter |
| L-010 | El fotograma 0 muestra el gancho (es la miniatura). La línea final dura en pantalla ≥ max(2 s, 0,5 s + 0,3 s/palabra) |
| L-012 | Ejecutar los checks del motor (`hyperframes lint` + `check`) antes de cada render |
| L-013 | Con material 4K/60 de móvil, detectar escenas solo en keyframes (`footage_review.py` por defecto); decodificar todo solo si hace falta precisión de fotograma |
| L-015 | FFmpeg: `crop` no anima w/h con `t` (se evalúa una vez); para push-in usar `zoompan` (`d=1`, z en función de `on`) |
| L-016 | Las tomas gancho y héroe se eligen con muestreo denso (≥ 5 fps) del rango, no con keyframes cada ~1 s |
| L-017 | Texto sobre material: veladura con degradado (PNG generado una vez y en loop), nunca una caja de borde duro; el texto del fotograma 0 con ≥ 85 % de opacidad |
| L-018 | (USER) El concepto "Del fuego al plato" (gancho de fuego, palabra = imagen, montaje de manos, cierre en el local) funcionó para este usuario; conservarlo como base |
| L-019 | Si el usuario pide "quitar silencios", el entregable lleva la VOZ del protagonista cortada por palabras (jump cuts estilo TikTok); un reel mudo no responde a ese pedido |
| L-020 | Al confirmar un nombre propio que salió de una transcripción, la primera opción es la forma literal que se escuchó; nunca "corregirla" a un apellido parecido |
| L-021 | Niveles por ventana: `asetnsamples=n=N,astats=reset=1`; en `astats`, `reset` cuenta bloques, no muestras. Todo medidor se valida con una fixture de encendido/apagado antes de usarlo |
| L-022 | Para cortar pausas, el umbral es relativo al suelo de ruido medido (p10 + ~4 dB), no un −35 dB absoluto; en cocinas ruidosas, combinar el nivel con la transcripción |
| L-023 | Ida y vuelta: retranscribir el audio cortado, por bloques de ≥ 6 s con contexto; detecta palabras perdidas o mordidas. Las frases aisladas cortas no son fiables (alucinaciones): marcarlas NEEDS_HUMAN_LISTENING |
| L-024 | Cada capa de texto declara a qué va ligada: un título, al PLANO; un subtítulo, al SONIDO. Nunca usar la duración de uno para el otro |
| L-025 | Para palabras sueltas en ruido (ingredientes), localizarlas con whisper en ventanas deslizantes de 3 s: la palabra está en la intersección de las ventanas que la oyen |
| L-027 | Una pieza de cliente con motion graphics NUNCA se entrega con `drawtext` + fundidos: primero un sistema visual (marca, tipografía, retícula, vocabulario de animación) y después se construye en un motor de diseño (HyperFrames/GSAP). `drawtext` solo sirve para prototipos internos |
| L-028 | (USER) Los jump cuts de voz por valles de nivel + ingredientes sincronizados funcionaron para este usuario: conservar el montaje y cambiar solo la capa gráfica |
| L-029 | En timelines que se renderizan buscando el tiempo de cada fotograma (HyperFrames/GSAP), los cambios de visibilidad en un corte se programan a MEDIO fotograma (T(cut) − 1/(2·fps)), nunca justo en la frontera; la entrada empieza 1 fotograma antes pero solo es visible desde el corte |
| L-030 | Al componer una capa WebM (base de tiempo de 1 ms) sobre un video a 30 fps, forzar ambos a la rejilla con `setpts=N/(30*TB)` antes de `overlay`; si no, se repiten o pierden fotogramas en los bordes |
| L-031 | (USER) El sistema de motion graphics de marca de Cantuccio v05 (paleta del cartel, Anton/Lobster/Montserrat, franjas tricolores, subtítulos karaoke, tarjetas cut-the-curve, sello final) es la base aprobada para las siguientes piezas de este cliente |
| L-032 | Una sola retícula por pieza: en 9:16, todo alineado a la izquierda en x≈120 dentro de la columna segura; centrado solo en paneles de ancho completo, y centrado de verdad |
| L-033 | (escalada de L-013) Para muestrear fotogramas de clips 4K/60, nunca `-vf fps=N`: decodifica todo el clip. Usar `scripts/filmstrip.py`, que busca cada instante |
| L-034 | GSAP en render por búsqueda de tiempo: la visibilidad se controla con `set` explícitos; un `fromTo` con una propiedad solo en el estado inicial no la anima, y el resultado depende del orden de búsqueda |
| L-035 | Antes de componer, el montaje base no debe tener cambios de parámetros entre segmentos (`ffmpeg -i base -f null -` sin "parameters changed"); los congelados se generan con `tpad=stop_mode=clone` sobre el propio segmento, nunca desde un PNG |
| L-036 | (USER) El texto nunca tapa al sujeto del plano: medir la caja del sujeto en cada plano y comprobarlo; gráficos compactos en los bordes seguros; si no hay hueco, reencuadrar en vez de tapar |
| L-037 | Antes de usar el sonido de un clip (aunque sea ambiente), transcribirlo: "uno dos / probando / prueba / test" marca una prueba o claqueta → EXCLUIR imagen y audio. Los clips cortos de objetos neutros (vasos, paredes) son sospechosos de ser pruebas |
| L-038 | Una cadena de producción se detiene si falla un paso: comprobar el éxito del render (y la versión y duración del artefacto) antes de medir o componer; nunca medir sobre un artefacto viejo |
| L-039 | (USER) "Día de apertura" v03 aprobada: reloj HUD compacto que se acomoda según el sujeto, retícula izquierda, rebobinado y ambiente real son base válida para este cliente |
| L-040 | (escalada de L-009) Ningún `transform` en el CSS de elementos que GSAP anima; en especial, nunca escala 0 combinada con otra función. Comprobar con `scripts/hf_transform_lint.py` (el lint de HyperFrames no ve los elementos creados por JS) |
| L-041 | Medir texto contra sujeto también detecta las placas y los márgenes que el ojo no ve; si entre el sujeto y la zona segura queda poco hueco, compactar (una línea, placa ceñida) en vez de invadir uno de los dos |
| L-042 | (USER) Estructura pregunta → respuesta con la voz real (gancho con la pregunta, el sujeto responde, el texto se "corrige" en pantalla) aprobada para este cliente |
| L-043 | Los tiempos por palabra de whisper pueden adelantarse ~0,4 s: el punto de corte de una palabra se fija por horquilla (ventanas largas que terminan en candidatos sucesivos; la palabra existe desde la primera ventana que la oye) y se corta en el valle de nivel siguiente; la transcripción final lo confirma |
| L-044 | Zona segura común 9:16 (la que mide `hyperframes check`): x 120–888, y 288–1248, y x ≤ 780 por debajo de y 840. Componer con esas cifras, no con estimaciones |
| L-045 | Sujeto en movimiento: anotar cajas por tramos (dónde está de verdad en cada parte del plano), no la unión de todo el recorrido; y la placa de un texto alineado a la derecha se ciñe al texto (anclada a la derecha), no al ancho de la columna |
| L-046 | El último tramo de voz no termina hasta comprobar qué contiene su cola: nunca cerrar sobre media frase de otra persona. En material de conversación se transcriben las dos partes, no solo al protagonista |
| L-047 | (USER) Al usuario le importa la información dada de forma conversacional (pregunta de un comensal → respuesta natural del chef) más que la información de anuncio; buscarla en el material y estructurarla como pregunta → respuesta (amplía L-042) |
| L-048 | (USER, regla del usuario) Una conversación nunca se corta a medias: el último tramo termina en un cierre real (una despedida, un agradecimiento, una respuesta acabada) y, si en medio hay material inservible, se salta con un corte hasta ese cierre. Comprobar con horquilla el final de cada tramo que no es el último: la cola del último tramo ya no tapa los finales recortados |
| L-049 | (USER) Retrato del cliente con su propia voz + conversación real con comensales cerrada en un final natural ("Casado con la cocina" v03, aprobada): formato que repetir con otros protagonistas |
| L-050 | (escalada de L-038) Render solo detrás de un `check` aprobado y encadenado con `&&` (`hyperframes check` devuelve 1 si falla; verificado). Nunca `;` entre comprobación y render |
| L-051 | Antes de preguntar al usuario por nombres (platos, productos), buscar en sus propias fotos un documento oficial (menú, cartel); usar esa forma literal (amplía L-020) |
| L-053 | (USER) Para la voz en off de títulos este usuario quiere ElevenLabs (voz Roger, la masculina de PAZO; Eleven v4, idioma Español) y solo el texto del título: nunca "número uno, número dos" ni números en las fichas. La voz clonada local fue rechazada |
| L-054 | Cuando se mezclan voces de distintas fuentes (directo y voz en off o IA), cada pieza se mide y se nivela a un objetivo común de diálogo antes de mezclar, y la voz en off entra DESPUÉS del compresor. Se verifica midiendo la sonoridad de cada frase en el máster |
| L-055 | (USER) "Qué pedir" aprobado (v04): avance de los platos → nombre del menú en ficha + voz de título ElevenLabs nivelada → sonido real (chef, camarero) → cierre con pregunta. Formato de guía de platos reutilizable |
| L-056 | El inicio de una palabra no se fija solo con whisper (al empezar una ventana reconstruye palabras cortas recortadas): `voice_tools.py bracket --side start` corta en el último hueco de silencio antes de la cota de whisper, y si no hay hueco no corta (`NO_QUIET_GAP`) |
| L-057 | Un medidor declara y comprueba su ventana real: en `voice_tools.levels`, `--win` equivale hoy a `win × 16000 / fs` (el filtro corre antes del `-ar 16000`); corregir en un cambio aparte y revalidar |
| L-058 | (USER) Para clientes que graban material nuevo, la "serie" es un MÉTODO, no una plantilla de diseño: se repiten la guía de grabación, la ingesta automática, las verificaciones y la identidad de marca; la estructura y el diseño nacen de cada material. Las marcas automáticas por palabra clave se contrastan con el contexto |
---

### L-001 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en la prueba cut-the-curve v1 afirmé que había "un fotograma vacío en t=1,0 s por redondeo de coma flotante", basándome en una tira de 13 fotogramas reducida a 320 px.
- Evidencia: `signalstats` dio YMAX=70 en t=1,0 s (fondo ≈ 10): había contenido tenue, el texto entrante al 35 % de opacidad. El diagnóstico era falso.
- Causa: confirmada por medida. Un elemento tenue en una miniatura reducida parece ausente.
- Regla: lo que se ve en una tira se confirma con medida (`signalstats`, `motion_trace.py`) antes de diagnosticar o corregir.
- Aplicado en: MOTION_GRAPHICS_CRAFT §7.4; LEARNING_LOOP cláusula 4.

### L-002 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en la v1 la salida (`power4.in`) y la entrada (`power4.out`) eran fórmulas espejo, pero la entrada empezaba en p=0 en el primer fotograma del corte mientras la salida terminaba en p≈0,89.
- Evidencia: `motion_trace.py` midió salida −59 px/fotograma y entrada −87 (ratio 1,47). En la v2, con muestreo simétrico (salida n=21–29, entrada desde (n−29)/9), el ratio es 1,0.
- Causa: confirmada por medida en las dos versiones.
- Regla: posiciones calculadas por índice de fotograma, muestreo simétrico alrededor del corte y tolerancia de velocidad 0,8–1,25.
- Aplicado en: MOTION_GRAPHICS_CRAFT §7.2–7.3; `scripts/motion_trace.py` (la v1 falla con SPEED_MISMATCH y la v2 pasa).

### L-003 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: la primera versión de `motion_trace.py` dio PASS sobre el render v1, que era defectuoso, porque su tolerancia (0,67–1,5) admitía el ratio 1,47.
- Evidencia: salida `PASS_EVIDENCE` sobre `cut_the_curve.mp4` v1.
- Causa: confirmada. La herramienta no se había probado contra un caso que debía fallar.
- Regla: todo check nuevo se valida con una fixture que debe fallar y otra que debe pasar. Tras el ajuste: v1 → WARN:SPEED_MISMATCH, v2 → PASS y fixture con hueco → WARN:EMPTY_FRAMES.
- Aplicado en: LEARNING_LOOP cláusula 6.

### L-004 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: `footage_review.py` "no detectó HDR" en el clip de prueba.
- Evidencia: `ffprobe` mostró que el clip generado con libx264 y `-color_trc` no llevaba `color_transfer`. Regenerado con `-x265-params transfer=arib-std-b67`, se detectó HLG.
- Causa: confirmada. El fallo estaba en la fixture, no en el detector.
- Regla: antes de juzgar un detector, comprobar con `ffprobe` que la fixture tiene la propiedad a detectar.
- Aplicado en: LEARNING_LOOP cláusula 6 (fixtures).

### L-005 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: un test de contrato buscaba `-14 LUFS` (guion ASCII) y el documento decía `−14 LUFS` (signo menos tipográfico).
- Evidencia: fallo de `test_footage_editing_craft` (token '-14 LUFS').
- Causa: confirmada.
- Regla: los tokens de los tests evitan caracteres que la tipografía cambia, o los normalizan.
- Aplicado en: `scripts/test_contract.py` (token '14 LUFS').

### L-006 · 2026-11-26 · ACIERTO · UNIVERSAL · ACTIVE
- Qué pasó: medir la trayectoria fotograma a fotograma (`cropdetect` y `signalstats`) encontró el desfase de velocidad de L-002 y refutó el diagnóstico falso de L-001.
- Evidencia: valores numéricos de v1 y v2 registrados en L-001 y L-002. La revisión a ojo de la tira no detectó el desfase y llevó a un diagnóstico erróneo.
- Causa: confirmada por la comparación directa entre los dos métodos.
- Regla: el movimiento se mide; la tira sirve de apoyo, no de veredicto.
- Aplicado en: MOTION_GRAPHICS_CRAFT §7.3; `scripts/motion_trace.py`.

### L-007 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en la primera pieza de HyperFrames (`mg-demo` v01) el tween de entrada del corte 1 empezaba en el fotograma del corte (p=0). Es el mismo error de L-002, repetido en otro motor.
- Evidencia: `motion_trace.py --cut 2.2` dio en v01 salida −61 px/f, entrada −102 (ratio 1,67, SPEED_MISMATCH). En v02, con el tween empezando en `2.2 − 1/30`, dio −61 / −62 (ratio 1,02). Corte 2 (Z): 1,21 → 1,04.
- Causa: confirmada por medida en dos renders.
- Regla: el tween de entrada empieza un fotograma antes del corte. Como el error se repitió (cláusula 9), `motion_trace.py --cut` pasa a ser obligatorio en cada corte del Motion Gate.
- Aplicado en: MOTION_GRAPHICS_CRAFT §7.2–7.3; `index.html` de mg-demo (constante `F`).

### L-008 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: ejecuté `motion_trace.py` con `--threshold 60` y reportó fotogramas EMPTY en 2.167 s y 4.6 s. Además, la detección automática del corte eligió mal el corte del zoom con blur.
- Evidencia: `signalstats` dio YMAX 53 y 56 en esos fotogramas (fondo ≈ 11): eran fotogramas tenues, no vacíos. Con el umbral por defecto (25) y `--cut`, 0 EMPTY.
- Causa: confirmada. El umbral lo subí yo; el blur y el cambio de escala desplazan el bounding box.
- Regla: usar el umbral por defecto y pasar siempre `--cut`. Se añadió la opción `--cut` en segundos. Validado: v01 → WARN en el corte 1 y v02 → PASS en ambos cortes (cumple L-003).
- Aplicado en: `scripts/motion_trace.py`; MOTION_GRAPHICS_CRAFT §7.3.

### L-009 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: siguiendo la doctrina escrita de HyperFrames (`autoAlpha: 0` inicial en la escena entrante), animé `autoAlpha` sobre elementos `.clip`, y además dejé un `transform` en el CSS de un elemento que GSAP animaba.
- Evidencia: `hyperframes lint` v0.9.100 devolvió 4 errores (`gsap_animates_clip_element` ×3 y `gsap_css_transform_conflict`).
- Causa: confirmada. El framework gestiona la visibilidad de los clips según `data-start`/`data-duration`.
- Regla: animar un hijo del clip, nunca el clip; GSAP es dueño del transform completo. Si la doctrina en prosa y el linter ejecutable chocan, gana el linter.
- Aplicado en: MOTION_GRAPHICS_CRAFT §1 y §7.

### L-010 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: la v00 empezaba con el fotograma 0 vacío y la línea final se veía 1,6 s.
- Evidencia: `hyperframes check` (Craft) avisó `first_frame_empty` y `line_unread`.
- Causa: confirmada. Mi módulo no tenía estas reglas.
- Regla: el fotograma 0 ya muestra el gancho (es la miniatura en los reproductores sociales). La línea de cierre se ve al menos max(2 s, 0,5 s + 0,3 s por palabra).
- Aplicado en: MOTION_GRAPHICS_CRAFT §6.

### L-011 · 2026-11-26 · ACIERTO · UNIVERSAL · HYPOTHESIS
- Qué pasó: usé como fuente de reserva una serif, a propósito, para que un fallo de carga de Segoe UI se notara en cualquier fotograma.
- Evidencia: los fotogramas clave muestran Segoe UI (sans). Todavía no se ha probado con un caso de fallo, así que no se sabe si la técnica detecta el problema (L-003).
- Causa: sin confirmar.
- Regla: pendiente. Para confirmarla, renderizar con un nombre de fuente inexistente y comprobar que aparece la serif.
- Aplicado en: solo documental.

### L-012 · 2026-11-26 · ACIERTO · UNIVERSAL · ACTIVE
- Qué pasó: los checks ejecutables de HyperFrames detectaron 4 errores y 2 problemas de oficio antes del primer render.
- Evidencia: salida de `lint` y `check` (v00: 4 errores y 2 avisos de oficio → v02: 0 errores, "Check passed").
- Causa: confirmada.
- Regla: antes de cada render se ejecutan `hyperframes lint` y `hyperframes check`, y se corrigen todos los errores.
- Aplicado en: MOTION_GRAPHICS_CRAFT §7.

### L-013 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: la revisión de 39 clips 4K/60 del restaurante Cantuccio iba a ~6× la duración real; un clip de 121 s tardó ~13 min, porque la detección de escenas decodificaba cada fotograma.
- Evidencia: marcas de tiempo de las carpetas de revisión (12 clips en ~35 min). Con `-skip_frame nokey`, un clip de 36 s tardó 8 s; los 27 restantes, ~35 s cada uno.
- Causa: confirmada por medida de tiempos.
- Regla: por defecto, escenas solo en keyframes (precisión ~1 s, suficiente para el log); `--full-scenes` solo cuando se necesite precisión de fotograma. `--resume` evita repetir clips ya revisados.
- Aplicado en: `scripts/footage_review.py`.

### L-014 · 2026-11-26 · ERROR · UNIVERSAL · RETIRED
- Qué pasó: el usuario quería "quitar los silencios como en TikTok", pero `silencedetect` no encontró ni un silencio en los 39 clips.
- Evidencia: RMS por medio segundo con un rango p10–p90 de solo 0,5–1,4 dB; LRA de 0–4,4 LU en todos los clips; un espectrograma con armónicos de voz sobre ruido de banda ancha constante; y −8 LUFS con picos > 0 dBFS. Es la compresión automática del teléfono más el ruido de las campanas de cocina.
- Causa: confirmada por medida (nivel, LRA, espectro).
- Regla: antes de prometer un corte de silencios, comprobar el rango dinámico. Con LRA < 5 LU y sin silencios, cortar por transcripción con tiempos por palabra. Ahora `footage_review.py` marca `FLAT_DYNAMICS`, validado con una fixture con pausas (sin marca), una de ruido rosa plano (marcada) y un clip real (marcado).
- Aplicado en: `scripts/footage_review.py`; FOOTAGE_EDITING_CRAFT §2.
- **RETIRADA (2026-11-26):** parte de la evidencia era falsa (L-021). El "rango p10–p90 de 0,5–1,4 dB" venía de un medidor defectuoso; medido bien, el audio tiene ~14 dB de dinámica. Siguen siendo válidos el LRA bajo y los 0 silencios a −35 dB. La causa real es un suelo de ruido alto (~−22 dB), no audio "plano". La sustituye L-022.

### L-015 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: el push-in de la pasta con burrata (Cantuccio v01) usaba `crop=w='iw/(1+0.12*t/2)'` y el render falló.
- Evidencia: `Error when evaluating the expression 'ih/(1+0.12*t/2)'` / `Failed to configure input pad`.
- Causa: confirmada. FFmpeg evalúa el w/h de `crop` al inicializar; solo x/y admiten `t` por fotograma.
- Regla: para zoom animado usar `zoompan=z='1+k*on/N':d=1:s=<origen>` y escalar después.
- Aplicado en: `cantuccio-reel/build_v0x.py`; solo documental en el módulo.

### L-016 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: elegí el rango de la llamarada (gancho) a partir de una tira de keyframes (~1 por segundo). En la v01, el último tercio del plano ya no tenía fuego (fotograma 53).
- Evidencia: hoja de verificación de la v01 (f2 sin llama). Con un muestreo a 6 fps se ve el pico entre 33,9 y 34,9 s y la caída a partir de 35,0; la v02 tiene llama en todo el plano.
- Causa: confirmada. El keyframe de 35,09 s mostraba fuego en otra sartén, y el corte cayó después del pico.
- Regla: la tira de keyframes sirve para localizar el material; el gancho y los planos héroe se recortan con un muestreo de ≥ 5 fps del rango elegido.
- Aplicado en: FOOTAGE_EDITING_CRAFT §3.

### L-017 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en la v01, la tarjeta final tenía una caja negra de borde duro (y=880), y el título del fotograma 0 estaba al 55 % de opacidad sobre el metal brillante, así que la miniatura no se leía.
- Evidencia: hoja de verificación de la v01 frente a la de la v02 (degradado `geq` + título al 85 % con veladura superior).
- Causa: confirmada por comparación visual de las dos versiones.
- Regla: las veladuras son degradados (PNG generado una vez y en `-loop 1`, no `geq` por fotograma); el texto del fotograma 0 va al ≥ 85 % de opacidad. La entrada "a mitad del movimiento" se hace con la posición, no con una opacidad baja.
- Aplicado en: MOTION_GRAPHICS_CRAFT §5–6.

### L-018 · 2026-11-26 · ACIERTO · USER · ACTIVE
- Qué pasó: el usuario revisó Cantuccio "Del fuego al plato" v02.
- Evidencia: cita del usuario: "Me gusto la idea, es un acierto".
- Causa: aprobación explícita del concepto; todavía no hay datos de audiencia (AUDIENCE_UNKNOWN).
- Regla: conservar la estructura del concepto (gancho de fuego con texto ligado a la imagen, montaje de manos y platos, cierre en el local) como base para las siguientes versiones de este usuario.
- Aplicado en: solo documental.

### L-019 · 2026-11-26 · ERROR · USER · ACTIVE
- Qué pasó: entregué la v02 sin audio, cuando el usuario había pedido desde el principio "quitar los momentos de silencio así como los típicos videos de TikTok".
- Evidencia: cita del usuario: "Oye y el audio?, hay algunos clips que el chef habla, a esos me referia con eliminar los silencios [...] silencios entre palabras".
- Causa: confirmada. Interpreté el pedido como un concepto opcional (la idea B) y no como un requisito de cualquier pieza con voz. No hice explícito en el brief que A iba sin voz para confirmarlo antes de montar.
- Regla: cuando el usuario mencione "quitar silencios", la pieza lleva la voz del protagonista cortada por palabras. Si un concepto propuesto la deja fuera, decirlo y confirmarlo antes de montar.
- Aplicado en: FOOTAGE_EDITING_CRAFT §1 (brief).

### L-020 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: la transcripción oyó "chef gaudo" y "chefgado", y al pedir confirmación ofrecí "Chef Delgado" y "Chef Hidalgo".
- Evidencia: cita del usuario: "Chef Gaudo, por logica estamos trabajando para el, como le vas a poner otro nombre".
- Causa: confirmada. Normalicé el nombre a apellidos frecuentes en vez de proponer lo que se escuchó.
- Regla: la opción por defecto es la forma literal transcrita ("Gaudo"); las alternativas van después. Los datos del cliente confirmados se guardan en el `project.md` del proyecto para no volver a preguntarlos.
- Aplicado en: solo documental; `cantuccio-reel/project.md`.

### L-021 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: medí el nivel por ventanas con `astats=metadata=1:reset=1600`, creyendo que eran 1600 muestras (0,1 s). Saqué conclusiones de un audio "plano" con rango de 1 dB, de pausas "más fuertes que la voz" y de que la limpieza de ruido "no cambiaba nada".
- Evidencia: una fixture de 1 s de tono y 1 s de silencio dio −21 → −24 dB con ese método, y −21,8 / −72,2 con `ebur128`. Con `asetnsamples=n=1600,astats=reset=1` dio 50,5 dB de rango. El audio real del chef, bien medido: 14 dB de rango.
- Causa: confirmada con la fixture. En `astats`, `reset` cuenta bloques de audio y promediaba varios segundos.
- Regla: medir por ventanas con `asetnsamples` + `reset=1`, y validar cualquier medidor nuevo con una fixture de encendido/apagado antes de usar sus números (L-003 aplicada a medidores).
- Aplicado en: solo documental (los scripts del módulo usan `ebur128` y `silencedetect`, que son correctos).

### L-022 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: `silencedetect` a −35 dB no encontró pausas en los clips del chef y concluí que no se podían cortar por nivel.
- Evidencia: medido bien (L-021), el suelo de ruido de la cocina está en torno a −22/−20 dB y la voz llega a −8 dB. La línea de tiempo muestra valles claros entre frases.
- Causa: confirmada. El umbral absoluto quedaba por debajo del ruido de fondo.
- Regla: el umbral de pausa es relativo al ruido medido (p10 + ~4 dB, aquí −18 dB). Si hay sonido de cocina continuo, se recurre a la transcripción.
- Aplicado en: `cantuccio-reel/build_v04.py` (`jump_cut`, quiet=−18 dB); FOOTAGE_EDITING_CRAFT §2; flag `FLAT_DYNAMICS` de `footage_review.py`.

### L-023 · 2026-11-26 · ACIERTO · UNIVERSAL · ACTIVE
- Qué pasó: retranscribí el audio cortado de la v03 para comprobar los jump cuts.
- Evidencia: detectó el saludo perdido ("Hola, qué tal, Chef Gaudo en la cocina"), la "l" recortada de "los esperamos" y una frase no reconocida. En la v04 los bloques A, B, D y E se transcriben completos. También mostró su límite: con fragmentos de 2,4 s, whisper se inventó "¿qué voy a hacer? no es normal".
- Causa: confirmada por la comparación v03 / v04.
- Regla: la ida y vuelta por bloques de ≥ 6 s con contexto es obligatoria antes de entregar voz cortada. Las frases cortas aisladas se marcan NEEDS_HUMAN_LISTENING.
- Aplicado en: FOOTAGE_EDITING_CRAFT §10.

### L-024 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en la v03/v04, el título "Del fuego" se quedaba sobre la cara del chef, porque usaba la duración del saludo (3,45 s) y no la del plano de fuego (1,83 s). Además, los subtítulos mostraban palabras que ya no sonaban ("Trattoria solo Cantuccio"), porque usaban la duración de la imagen (2,8 s) y no la del audio (1,78 s).
- Evidencia: hojas de verificación de la v03 (fotograma 70) y de la v04 previa, y la vista previa de los subtítulos.
- Causa: confirmada. Mezclé la duración del plano con la del sonido en las capas de texto.
- Regla: cada capa de texto declara a qué va ligada (título → plano; subtítulo → sonido) y usa solo esa duración.
- Aplicado en: `cantuccio-reel/build_v04.py`; MOTION_GRAPHICS_CRAFT §6.

### L-025 · 2026-11-26 · ACIERTO · UNIVERSAL · ACTIVE
- Qué pasó: localicé siete ingredientes dichos sueltos sobre el ruido de la cocina, con ventanas de 3 s cada 0,5 s.
- Evidencia: zonas de 0,5–1,5 s por palabra; el bloque B de la ida y vuelta de la v04 dice "un poquito de ajo, camarones, sal, chilito, perejil, una hojita de basil, vino blanco". El zucchini se oyó en una sola ventana y se dejó fuera por baja confianza.
- Causa: confirmada por la ida y vuelta.
- Regla: palabras sueltas en ruido → ventanas deslizantes con intersección; se descarta lo que solo oye una ventana.
- Aplicado en: solo documental (método en `cantuccio-reel`).

### L-026 · 2026-11-26 · ERROR · UNIVERSAL · RETIRED
- Qué pasó: propuse detectar voz frente a ruido por planitud espectral y por la proporción de energía en la banda de voz.
- Evidencia: planitud de 0,075 en la "pausa" frente a 0,084 en el habla; diferencia de banda de 1,8 frente a 2,4 dB. Además, esas "pausas" estaban mal identificadas (L-021).
- Causa: hipótesis refutada. El ruido de la cocina es tonal y de banda ancha.
- Regla: ninguna. Queda como hipótesis descartada para no repetirla.
- Aplicado en: solo documental.

### L-027 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: entregué la v04 de Cantuccio con títulos, subtítulos y tarjetas hechos con `drawtext` de FFmpeg (texto plano, fundido y desplazamiento), cuando la especialidad declarada es motion graphics.
- Evidencia: cita del usuario: "Los titulos me parecen muy precarios, donde estan los motion grafics? necesito un editor de elite, parece un trabajo muy de bajo valor a nivel profesional".
- Causa: confirmada. Elegí el motor por comodidad (FFmpeg ya probado y HyperFrames borrado por espacio) y no por la tarea, en contra de MOTION_GRAPHICS_CRAFT §1. Tampoco definí un sistema visual de marca antes de animar.
- Regla: antes de animar una pieza de cliente, definir un sistema visual (paleta de la marca real, tipografías con licencia, retícula y zonas seguras, vocabulario de 3–5 animaciones con easing) y construirlo en HyperFrames/GSAP. `drawtext` solo sirve para prototipos internos, nunca para entregar.
- Aplicado en: MOTION_GRAPHICS_CRAFT §1 y §5; Cantuccio v05.

### L-028 · 2026-11-26 · ACIERTO · USER · ACTIVE
- Qué pasó: el usuario revisó la v04 (voz del chef con jump cuts y los ingredientes sincronizados con sus palabras).
- Evidencia: cita del usuario: "lo que si me gusto fueron los recortes, bien alli".
- Causa: aprobación explícita del montaje; la calidad gráfica se valora aparte (L-027).
- Regla: en la v05 se conserva intacto el montaje de la v04 (cortes, voz y tiempos) y solo se rehace la capa gráfica.
- Aplicado en: Cantuccio v05.

### L-029 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en la capa GSAP de Cantuccio v05, las transiciones entre tarjetas de ingredientes mostraban primero un fotograma con ambas tarjetas (solapamiento) y, tras corregirlo, 2 fotogramas vacíos en cada corte.
- Evidencia: `motion_trace.py --cut` en las 6 transiciones: DIRECTION_FLIP y ratios de 0,1 a 6,3; después, 2 fotogramas EMPTY confirmados en una tira fotograma a fotograma (9,033 y 9,067 s). Con los cambios a medio fotograma: 0 vacíos y ratio 1,00–1,03.
- Causa: confirmada por medida. (1) La entrada era visible en el fotograma previo al corte (opacidad 0,35). (2) Un `set` programado exactamente en T(cut) puede aplicarse un fotograma tarde al renderizar por búsqueda de tiempo (redondeo de decimales).
- Regla: los cambios de visibilidad en un corte van a T(cut) − 1/(2·fps). La salida llega a una opacidad residual en cut−1 y se apaga con un `set` a medio fotograma; la entrada mueve su posición desde cut−1 pero solo es visible desde el corte (cero solapamiento).
- Aplicado en: `cantuccio-reel/mg/index.html` (`ctcIn`/`ctcOut`/`ctcOutHard`); MOTION_GRAPHICS_CRAFT §7.

### L-030 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: al componer la capa WebM sobre el video, el corte mostraba fotogramas repetidos (x1 185 → 185) tanto en la prueba como en la v05 compuesta.
- Evidencia: con `setpts=N/(30*TB)` en la capa, las mismas 6 transiciones pasan con ratio 1,00–1,03 y posiciones continuas (246 → 185 → 254 → 192).
- Causa: confirmada. El WebM guarda tiempos en milisegundos (9033/9067 ms) y `overlay` los empareja con la rejilla de 1/30 s, repitiendo o saltando fotogramas en los bordes.
- Regla: antes de `overlay`, re-sellar los tiempos de la base y de la capa con `setpts=N/(fps*TB)`. Las pruebas de movimiento se hacen sobre la composición con esa misma rejilla.
- Aplicado en: composición de Cantuccio v05; MOTION_GRAPHICS_CRAFT §7.

### L-031 · 2026-11-26 · ACIERTO · USER · ACTIVE
- Qué pasó: el usuario revisó Cantuccio v05 (mismo montaje que la v04 más la capa de motion graphics de marca en HyperFrames).
- Evidencia: cita del usuario: "Me encanto, waoo. [...] para ser un primer video esta genial".
- Causa: aprobación explícita tras L-027 (sistema visual + motor de diseño en lugar de `drawtext`); todavía sin datos de audiencia (AUDIENCE_UNKNOWN).
- Regla: reutilizar el sistema visual de la v05 (`cantuccio-reel/mg`) como base de las siguientes piezas de Cantuccio, corrigiendo la retícula (L-032).
- Aplicado en: `cantuccio-reel/project.md`.

### L-032 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: el usuario señaló que en la v05 "algunos textos no estan bien distribuidos y se ven mal hubicados", sin decir cuáles.
- Evidencia: su cita. En mis hojas de verificación, los elementos centrados (subtítulos, tarjetas, "al plato", cierre) están desplazados a un eje de x≈455 para esquivar la columna de TikTok, mientras el rótulo del chef, la receta y la dirección están alineados a la izquierda en x=120–140. En el panel final, que ocupa toda la pantalla, el logotipo queda visiblemente descentrado.
- Causa: HYPOTHESIS. Mezclar dos sistemas de alineación (centro desplazado y alineado a la izquierda) hace que lo "casi centrado" se vea mal ubicado. Falta confirmarlo con el usuario o con ejemplos concretos.
- Regla: (provisional) una sola retícula por pieza. En 9:16 para redes, alinear a la izquierda en un margen fijo (x=120) dentro de la columna segura; centrar solo lo que ocupa un panel propio de ancho completo, y entonces centrarlo de verdad. Pedir al usuario timecodes de los textos que ve mal ubicados.
- Aplicado en: "Día de apertura" v01–v03 (retícula única en x=120). **Confirmada (2026-11-26):** el usuario aprobó la v03 ("Me gusto. Esta terminado"), que usa esa retícula junto con L-036 (texto fuera del sujeto). La causa principal de la crítica era L-036; la retícula única queda como regla por defecto. MOTION_GRAPHICS_CRAFT §1.

### L-033 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: para elegir planos de "Día de apertura" generé tiras con `-vf fps=…` sobre 6 clips 4K/60 (uno de 120 s). Más de 10 min sin terminar; hubo que detenerlo.
- Evidencia: el proceso seguía en marcha al agotar los 600 s. Con búsquedas por instante (`filmstrip.py`), 75 fotogramas en 7 min, con coste proporcional al número de muestras y no a la duración del clip.
- Causa: confirmada. Es el mismo patrón que L-013 (decodificar todo el 4K/60) en otra herramienta, así que es un error repetido.
- Regla: muestrear con `scripts/filmstrip.py` (`-ss` antes de `-i` para cada instante). Por la cláusula 9 se convierte en herramienta de la skill.
- Aplicado en: `scripts/filmstrip.py`; FOOTAGE_EDITING_CRAFT §3.

### L-034 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: las etiquetas de escena del reloj ("Preparando", "Fuego"…) salían en `hyperframes check` como visibles solo ~0,22 s, mientras que en instantáneas sueltas se veían durante toda la escena.
- Evidencia: en el JSON de `line_unread` para #lab2, la opacidad era nula entre 3,86 y 4,11 s y solo aparecía en la frontera de 4,23 s. Mi primera hipótesis (recorte de 2 px en la caja) quedó refutada: el aviso no cambió. Con `set` explícitos, 0 avisos.
- Causa: confirmada por la corrección. `fromTo` con `opacity` solo en el estado inicial no anima esa propiedad, y el resultado dependía del orden de búsqueda (sueltas frente a secuenciales). El render también busca por tiempo.
- Regla: en composiciones que se renderizan buscando el tiempo, la visibilidad va siempre con `tl.set` explícitos (entrada y salida); `fromTo` solo para propiedades presentes en ambos estados. Además, la etiqueta que sale debe terminar antes de que entre la siguiente.
- Aplicado en: `cantuccio-reel/mg_c/index.html`; MOTION_GRAPHICS_CRAFT §7.

### L-035 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: la composición de "Día de apertura" v01 salió con 758 de 878 fotogramas: faltaba la tarjeta final.
- Evidencia: al decodificar el montaje base aparecía "Reconfiguring filter graph because video parameters changed" en el fotograma 758. El congelado `hold.mp4`, generado desde un PNG, tenía `color_space=unknown` frente a `bt709` en el resto. Rehecho con `tpad`: 0 cambios de parámetros y 878 fotogramas.
- Causa: confirmada. El cambio de parámetros reinicia el grafo de filtros; el contador `N` de `setpts=N/(fps*TB)` (L-030) vuelve a 0 y la composición se corta.
- Regla: los congelados se generan con `tpad=stop_mode=clone` sobre el propio segmento. Antes de componer, comprobar que el montaje base decodificado no tenga ningún "parameters changed", y que los fotogramas de salida coincidan con los esperados.
- Aplicado en: `cantuccio-reel/build_c.py`; MOTION_GRAPHICS_CRAFT §7.

### L-036 · 2026-11-26 · ERROR · USER · ACTIVE
- Qué pasó: en "Día de apertura" v01 los textos (reloj, etiquetas, pregunta del gancho, subtítulos) quedaron en la franja central y tapaban la acción grabada.
- Evidencia: cita del usuario: "Los textos me gustan pero estan mal distribuidos, estan muy al enmedio y tapan el punto de atencion del centro que es lo que estamos mostrando [...] es incomodo que los textos tapen el contenido grabado".
- Causa: confirmada por la cita y por las hojas de verificación. Coloqué los textos según la retícula y las zonas seguras, sin medir dónde estaba el sujeto en cada plano. Las zonas seguras empujan el texto al centro, que es justo donde se graba la acción. Esto refina L-032: el problema no era solo el eje de alineación, sino que el texto tape al sujeto.
- Regla: antes de colocar texto sobre material, medir la caja del sujeto de cada plano y comprobar que ningún texto la tape. Gráficos compactos hacia los bordes seguros (HUD pequeño arriba, subtítulos de una línea abajo). Donde no haya hueco, reencuadrar el plano (el 4K da margen para mover o acercar) en vez de tapar la acción.
- Aplicado en: "Día de apertura" v02 (HUD compacto con placa suave, que se acomoda arriba o abajo según el sujeto de cada plano; reencuadre ×1,25 del chef con clientes; nombre y subtítulos de una línea abajo, lejos de la cara). Medido con `scripts/text_subject_check.py`: la v01 tapaba hasta el 63,4 % del sujeto (8 de 13 escenas FAIL); la v02, como máximo el 0,9 % (13/13 PASS). MOTION_GRAPHICS_CRAFT §5 y §7.

### L-037 · 2026-11-26 · ERROR · USER · ACTIVE
- Qué pasó: en "Día de apertura" v01 y v02 usé el clip `20261122_131842` (vasos) como la escena "1:18 PM Preparando", con su sonido como ambiente. Era la prueba de sonido del usuario.
- Evidencia: citas del usuario: "Hay un clip de prueba de audio que dice uno dos probando sonido [...] ese es un clip de prueba que yo hice, grabe para los vasos para que se sepa que es un clip de prieba de sonido, lo puedes identificar porque solo estoy enfocando vasos".
- Causa: confirmada. No transcribí el sonido de los clips que usaba como ambiente, y un clip corto de vasos sin acción no me hizo sospechar. En la revisión inicial (39 clips) solo transcribí los clips del chef.
- Regla: transcribir todo clip cuyo sonido se vaya a usar, también el ambiente. "Uno dos", "probando", "prueba" o "test" marcan una prueba o claqueta: excluir imagen y audio. Un clip corto de un objeto neutro es sospechoso, y se pregunta si hay duda. Además, transcribir el audio final completo antes de entregar.
- Aplicado en: v03 sin el clip (el reloj empieza en la 1:21); la transcripción del ambiente de la v03 solo da "música" y "motor", sin voces. `cantuccio-reel/project.md` (EXCLUIR SIEMPRE). Memoria `user-test-clips`. FOOTAGE_EDITING_CRAFT §3.

### L-038 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: al editar el reloj, un comentario `//` se tragó la definición de `frac`. `hyperframes check` dio "page_error: frac is not defined" y el render se bloqueó, pero mi cadena siguió: midió la cobertura del sujeto (3 FAIL, 35,7 %) y compuso una v03 con la capa gráfica de la versión anterior.
- Evidencia: salida de `check`/`render` con "sub_timeline_script_failure" seguida de una medición y una composición ejecutadas igualmente. Tras corregir: check superado, render de 1 m 46 s, 12/12 PASS (0,9 %) y v03 recompuesta.
- Causa: confirmada. Encadené pasos dependientes con `;` y `&&` dentro de un subshell que no detenía los pasos siguientes, y no comprobé que el artefacto fuera nuevo.
- Regla: cada paso de render/composición verifica el éxito del anterior (código de salida, "Render complete" y duración o número de fotogramas del artefacto nuevo) y se detiene si falla. Nunca medir sobre un artefacto que no se acaba de generar.
- Aplicado en: solo documental en este cambio; candidata a script de pipeline (cláusula 9 si se repite).

### L-039 · 2026-11-26 · ACIERTO · USER · ACTIVE
- Qué pasó: el usuario revisó "Día de apertura" v03 (HUD que se acomoda según el sujeto, texto fuera de la acción, sin la prueba de sonido, retícula izquierda).
- Evidencia: cita del usuario: "Me gusto. Esta terminado." Medidas de la v03: 12/12 escenas con ≤ 0,9 % del sujeto tapado, ambiente sin voces y voz del chef PASS 1,0.
- Causa: aprobación explícita tras corregir L-036 y L-037; todavía sin datos de audiencia (AUDIENCE_UNKNOWN).
- Regla: para Cantuccio, conservar como base el sistema de la v03 (HUD de reloj, rebobinado, ambiente real que crece, cierre del chef y polaroid del equipo), con las comprobaciones `text_subject_check.py` y la transcripción del ambiente.
- Aplicado en: `cantuccio-reel/project.md` (v03 = FINAL).

### L-040 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en "Servicio en mesa" v01, la línea roja que tacha "crema" (el chiste central) no aparecía. El CSS tenía `transform: scaleX(0) rotate(-4deg)` y GSAP animaba `scaleX`.
- Evidencia: recortes de los fotogramas 372–396 sin la línea. Tras quitar el transform del CSS y usar `gsap.set(scaleX:0, rotation:-4)`, el fotograma 392 muestra "crema," tachado. `hyperframes check` no lo marcó porque el elemento se crea desde una cadena de JS.
- Causa: confirmada. Una escala 0 combinada con una rotación da una matriz degenerada que GSAP no puede descomponer. Es la segunda vez (L-009) que rompo la regla de que GSAP controla todo el transform.
- Regla: no poner `transform` en el CSS de lo que anima GSAP; fijarlo con `gsap.set`. Como el error se repitió (cláusula 9), se crea `scripts/hf_transform_lint.py`, validado con una fixture mala (FAIL) y otra buena (PASS); las tres composiciones de Cantuccio dan PASS.
- Aplicado en: `scripts/hf_transform_lint.py`; MOTION_GRAPHICS_CRAFT §7.

### L-041 · 2026-11-26 · ACIERTO · UNIVERSAL · ACTIVE
- Qué pasó: en "Servicio en mesa", `text_subject_check.py` marcó 3 solapes que en las hojas de fotogramas no se veían: la placa del gancho sobre la sartén (5,5 %), la placa del subtítulo sobre la cabeza del camarero (8,9 %) y la tercera línea del subtítulo sobre la pareja (5,9 %).
- Evidencia: primera medición con 3 FAIL; tras ceñir las placas, pasar el gancho a una línea y estrechar el subtítulo a dos líneas, 9/9 PASS (0,0 %) y 0 avisos de zona segura.
- Causa: confirmada por la comparación. El hueco libre entre el sujeto (la sartén, hasta y=1130) y el borde inferior seguro (≈1250) era de unos 120 px.
- Regla: con poco hueco, compactar (una línea, placa ceñida, ancho menor) antes que invadir el sujeto o la zona segura; medir siempre con la herramienta, no a ojo.
- Aplicado en: `cantuccio-reel/servicio/mg/index.html`; MOTION_GRAPHICS_CRAFT §5.

### L-042 · 2026-11-26 · ACIERTO · USER · ACTIVE
- Qué pasó: el usuario revisó "Servicio en mesa" v01 ("¿Carbonara con crema?" → la respuesta del camarero con "crema" tachado → "¡Provecho!" → cierre de marca).
- Evidencia: cita del usuario: "listo, terminado, el siguiente." Medidas: sujeto 9/9 al 0,0 %, 0 avisos de zona segura y −14,0 LUFS. El "¿Permiso?" marcado NEEDS_HUMAN_LISTENING no recibió objeciones.
- Causa: aprobación explícita; sin datos de audiencia (AUDIENCE_UNKNOWN).
- Regla: cuando el material tiene una frase con postura u opinión ("una auténtica carbonara no lleva crema"), construir la pieza como pregunta → respuesta: la pregunta en el gancho y la respuesta en la voz real, con un gesto gráfico sobre el subtítulo (tachar o corregir) en lugar de añadir más gráficos.
- Aplicado en: `cantuccio-reel/project.md` (E = FINAL).

### L-043 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en "Casado con la cocina" v01 corté "yo no lo escribo" en 99,74 s, fiándome de los tiempos por palabra de whisper (`escribo` en 99,60). La transcripción del audio final (L-037) no oía la frase: el corte se comía el final de "escribo". En la misma frase, "me" figuraba en 100,19 y empezaba de verdad en 101,02, tras una pausa medida.
- Evidencia: horquilla con ventanas largas que empiezan en 93,0 s: si acaba en 99,74 → no aparece la frase; en 99,80 → "yo no lo lo lo"; en 99,90 → "…yo no lo escribo". Valle de nivel siguiente: 99,97. Con el corte en 99,97 la transcripción final oye "Yo no lo escribo, me imagino las cosas y le empiezo a trabajar", y la ida y vuelta da 1,0 / 1,0 / 0,95.
- Causa: confirmada. Whisper no da bien los finales de palabra ni los inicios tras una pausa, y además omite la última palabra si la ventana la corta.
- Regla: para cortar junto a una palabra, primero la horquilla (ventanas de ≥ 6 s con contexto que terminan en candidatos cada ~0,1 s; la palabra está completa desde la primera ventana que la oye) y después el valle de nivel a 10–40 ms. Lo mismo para los inicios: la sílaba suelta en 13,54–13,62 que se oía como "acá" se quitó así. Si se repite el error, se convierte en el subcomando `voice_tools.py bracket` (cláusula 9).
- Aplicado en: `cantuccio-reel/clientes/build_f.py` (cortes 98,62 | 99,97, 101,00 | 101,96, 102,80); FOOTAGE_EDITING_CRAFT §corte. Escalada (cláusula 9, 2026-11-27): `scripts/voice_tools.py bracket`.

### L-044 · 2026-11-26 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: coloqué el rótulo "GAUDO", la primera frase y la tarjeta "Hecho en casa" hasta x≈1000–1020, usando mis cifras de memoria ("la columna de iconos ocupa x>800 en y 650–1450").
- Evidencia: primer `hyperframes check`: 8 avisos `outside_safe_zone` (borde derecho de TikTok, Reels y Shorts). El paquete documenta la zona común: x 120–888, y 288–1248, y x ≤ 780 por debajo de y 840. Tras recolocar (rótulo alineado a la derecha en 560–880, tarjeta en 620–888, primera frase en 296), solo queda el aviso de la salida intencionada del gancho.
- Causa: confirmada. Mi cifra describía solo la columna de iconos de TikTok; el borde derecho de Shorts empieza antes (≈888) en toda la altura.
- Regla: diseñar sobre la rejilla de la zona común medida (x 120–888, y 288–1248, x ≤ 780 bajo y 840); cualquier texto a la derecha va alineado a x=888.
- Aplicado en: MOTION_GRAPHICS_CRAFT (pipeline probado); `cantuccio-reel/clientes/mg/index.html`.

### L-045 · 2026-11-26 · ACIERTO · UNIVERSAL · ACTIVE
- Qué pasó: `text_subject_check.py` dio FAIL (8,4 %) para la frase sobre el primer plano del chef. A ojo, el texto no tocaba la cabeza.
- Evidencia: el canal alfa mostró que lo que solapaba era la placa: el texto estaba alineado a la derecha, pero la placa ocupaba toda la columna, con su degradado más oscuro a la izquierda, sobre la cabeza. Además, la caja era la unión del recorrido de la cabeza. Con cajas por tramos (126–137, 137–171), placa ceñida y anclada a la derecha y la frase subida a y 296: 0,0 % y 0,6 %. Resultado final: 24/24 PASS, peor caso 2,9 %.
- Causa: confirmada por el canal alfa.
- Regla: para sujetos que se mueven, una caja por tramo de su recorrido; una placa nunca más ancha que su texto; ante un FAIL que no se ve a ojo, mirar el alfa antes de mover nada.
- Aplicado en: `cantuccio-reel/clientes/mg/scenes.json` e `index.html`; MOTION_GRAPHICS_CRAFT §5.

### L-046 · 2026-11-27 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: "Casado con la cocina" v01 cerraba con el tramo 14,50–18,45 del clip `163454`, y el panel final cortaba a la comensal a mitad de "¿De los raviolis, qué tiene?". El usuario: "el outro final justo se corta cuando la comensal pregunta riabiolis de que tiene, alli el chef da infomacion muy valiosa que sale natural".
- Evidencia: la horquilla (L-043) muestra que "…todos los hacemos nosotros" ya está completo en 17,10; los tiempos por palabra que usé ponían "nosotros" en 18,0. La voz de la comensal (17,1–18,5) es tan baja que whisper no la transcribe, así que la ida y vuelta no podía detectarlo.
- Causa: confirmada. Dos fallos: (1) fijé el final del tramo con tiempos por palabra sin horquilla; (2) solo revisé las frases del chef y no lo que se dice alrededor.
- Regla: antes de cerrar un tramo, transcribir y escuchar la cola, con horquilla para el final de la última palabra; en conversaciones, transcribir las dos partes y marcar las intervenciones de otras personas; nunca terminar sobre la frase de otra persona.
- Aplicado en: `cantuccio-reel/clientes/build_f2.py` (cierre en 17,10 y la conversación como tramos nuevos).

### L-047 · 2026-11-27 · ACIERTO · USER · ACTIVE
- Qué pasó: el usuario vio "Casado con la cocina" v01: "Waoooo, quede muy impresionado… pienso que este video esta muy bueno". Pidió alargarlo con la conversación: "es informacion pero dada de manera conversacional".
- Evidencia: citas del usuario. La v02 suma la pregunta de la comensal → "Tenemos ravioli en el menú: de langosta, de espinaca y un tortelloni de pumpkin" → "el de espinaca está relleno de queso, el de pumpkin lleva calabaza y queso". Medidas: 30,7 s, ida y vuelta 1,0 en 5/5 bloques, sujeto 37/37 PASS (máx. 2,9 %), −14,0 LUFS.
- Causa: aprobación explícita del retrato con voz propia y de la información conversacional; sin datos de audiencia (AUDIENCE_UNKNOWN).
- Regla: en material con clientes, buscar las preguntas reales de los comensales y montarlas como pregunta → respuesta. A la persona que pregunta se le da un rótulo de quién habla ("Pregunta una comensal") y su pregunta se mantiene en pantalla mientras empieza la respuesta. Se dejan fuera los planes futuros o las palabras que no se entienden (L-020), aunque suenen bien.
- Aplicado en: `cantuccio-reel/clientes/mg2/index.html`.

### L-048 · 2026-11-27 · ERROR · USER · ACTIVE
- Qué pasó: la v02 de "Casado con la cocina" acababa en "…lleva calabaza y queso" mientras el chef seguía hablando. El usuario: "No cortes la conversasion sin dejarla terminada no la dejes inconclusa […] si la vas cortar que sea en un momento donde no se quede a medias."
- Evidencia: lo que sigue (38–101 s) se entiende mal o es un desliz (la espinaca olvidada); la conversación termina en 103,78–104,42 con "Vamos, muchas gracias" y el chef inclinando la cabeza con las manos juntas. La v03 salta hasta ahí con un corte. Al moverlo, la transcripción del audio final mostró que el tramo anterior perdía "y queso" (completo solo desde 38,47, y había cortado en 38,34). En la v02 no se notaba porque el último tramo lleva cola de audio. Corregido a 38,62, en el valle. v03: 32,4 s, ida y vuelta 1,0 en 4/5 bloques y 0,9 en la unión ("Vamos" está en el audio, a −13 dB, pero whisper no lo oye al empezar la ventana), sujeto 39/39 PASS, −14,0 LUFS.
- Causa: confirmada. Cerré la pieza en el final de la información y no en el final de la conversación. Además, el final real de la palabra estaba tapado por la cola del último tramo.
- Regla: en material de conversación, el corte final cae en un cierre real (despedida, agradecimiento o respuesta terminada), aunque haya que saltar con un corte el material intermedio. Cada vez que un tramo deja de ser el último, repetir la horquilla de su final (L-043).
- Aplicado en: `cantuccio-reel/clientes/build_f3.py`, `mg3/`.

### L-049 · 2026-11-27 · ACIERTO · USER · ACTIVE
- Qué pasó: el usuario aprobó "Casado con la cocina" v03 (32,4 s): retrato del Chef Gaudo con su propia voz → hecho en casa → pregunta de la comensal → menú de raviolis y rellenos → "Vamos, muchas gracias" → cierre de marca con el horario.
- Evidencia: cita del usuario: "Aprobada". Antes, sobre la v01: "Waoooo, quede muy impresionado". Medidas de la v03: sujeto 39/39 PASS (máx. 2,9 %), −14,0 LUFS / −1,0 dBTP, ida y vuelta 1,0 en 4/5 bloques. Los puntos marcados NEEDS_HUMAN_LISTENING no recibieron objeciones.
- Causa: aprobación explícita; sin datos de audiencia (AUDIENCE_UNKNOWN).
- Regla: para piezas de persona, usar la estructura voz propia → prueba visual → pregunta real de un cliente → respuesta natural → cierre real de la conversación → panel de marca. Aplicar L-043 (horquilla), L-046 y L-048 (colas y cierres) en cada tramo.
- Aplicado en: `cantuccio-reel/project.md` (F = FINAL, v03).

### L-050 · 2026-11-27 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en "Qué pedir" v01 encadené `check …; render …`. La comprobación falló (`text_occluded`: la placa del subtítulo del chef tapaba la descripción de la ficha 01) y el render se ejecutó de todos modos.
- Evidencia: el log muestra "Check failed" y, a continuación, "render exit 0". Prueba con una copia en la que reintroduje el solape: `hyperframes check` devuelve el código 1 y escribe "Check failed". Tras corregirlo (subtítulo a y 482, 38 px), el `check` pasa y el render va encadenado con `&&`.
- Causa: confirmada. Usé `;`, que no tiene en cuenta el código de salida. Es una recaída en L-038.
- Regla: comprobación y render, siempre con `&&` (o comprobar "Check passed"); el render no se lanza en el mismo comando que algo que pueda fallar sin cortar la cadena. Si vuelve a pasar, crear un script `render_gated` (cláusula 9).
- Aplicado en: `cantuccio-reel/que_pedir/` (cadena de render). Escalada (cláusula 9, 2026-11-27): `scripts/render_gated.py`.

### L-051 · 2026-11-27 · ACIERTO · UNIVERSAL · ACTIVE
- Qué pasó: D "Qué pedir" estaba parado desde hacía tiempo por "faltan los nombres de los platos". Entre las 21 fotos HEIC del usuario, dos eran las páginas del menú impreso (142726 y 142741), con nombres, descripciones y precios.
- Evidencia: emparejé 4 platos del material con sus nombres literales (Mezzelune all'Aragosta, Pacheri all'Alishero, Spaghetti alla Carbonara, Salmone alla Griglia) sin hacer preguntas de identificación. Dejé fuera los de identificación dudosa (una carne en tabla y una pizza).
- Causa: confirmada; las fotos no se habían revisado durante el triaje inicial.
- Regla: en el triaje, revisar también las fotos (HEIC → `ffmpeg -i x.heic full.png`, sin filtros: el HEIF va en mosaico por un filtergraph complejo), buscando documentos con datos oficiales; se publica su forma literal, sin corregir erratas. Los precios se omiten salvo que el usuario los pida.
- Aplicado en: `cantuccio-reel/que_pedir/` (fichas y panel final).

### L-052 · 2026-11-27 · ACIERTO · UNIVERSAL · RETIRED
- Qué pasó: el usuario pidió voz de IA para los títulos ("quiza usar la voz del chef") y eligió clonar la voz del Chef Gaudo; confirmó en el chat que el chef dio su permiso, y quedó anotado en project.md.
- Montaje local, solo con CPU (7,3 GB de RAM y 8 GB libres en disco), ~1,5 GB en total:
  - OpenVoice V2 (MIT) y MeloTTS-Spanish (MIT), licencias verificadas en el LICENSE y en Hugging Face;
  - BETO (la voz base): sus autores declaran la intención de CC BY 4.0, con una advertencia sobre los datos;
  - descartados: XTTS v2 (no comercial) y VoxCPM2 (no cabe en esta RAM).
- Evidencia: huella de timbre (extract_se) medida por similitud de coseno:
  - un fragmento real del chef no usado en la referencia: 0,93;
  - la voz base: 0,27;
  - los clones: 0,64–0,77 en el primer intento y 0,76–0,82 en el tercero.
- Inteligibilidad medida con whisper:
  - "Pakeri" → /pax/: el lector del texto convierte la "k" en "j"; con "Páqueri" sale /k/;
  - "Espagueti" se transcribe como "Espadete" en todas las variantes; se sustituyó por "La carbonara";
  - las frases cortas ("¿Cuál pides primero?") salen ininteligibles; alargadas funcionan.
- Fallo del proceso: el script generado para la v02 dejó una ruta antigua y el paso final de ganancia leía el audio de la v01. Lo vi en la salida de la versión anterior; ninguna comprobación lo habría detectado.
- Causa: pendiente de la opinión del usuario sobre cómo suena (HYPOTHESIS).
- Regla:
  - comprobar el permiso del dueño de la voz antes de nada;
  - usar la voz clonada solo para texto de marca;
  - medir el parecido con un control real y un control base, y la inteligibilidad con transcripción;
  - revisar los fonemas del lector cuando falla una palabra;
  - frases de más de 2 s;
  - al derivar un script de otro, buscar las rutas de la versión anterior que hayan quedado (`grep` del nombre viejo; el resultado debe ser 0).
- Aplicado en: `cantuccio-reel/voz_ia/synth.py`, `que_pedir/build_d2.py`, `que_pedir/mg2/`.
- **Retirada 2026-11-27:** el usuario rechazó el resultado ("No suena nada bien"); la reemplaza L-053. Se conserva la parte de proceso: permiso del dueño de la voz confirmado en el chat y anotado, licencias verificadas y medición con control.

### L-053 · 2026-11-27 · ERROR · USER · ACTIVE
- Qué pasó: el usuario rechazó la voz clonada de la v02 ("No suena nada bien") y la numeración ("deja de decir numero uno, numero dos y asi, solo di el nombre del plato y el titulo no numeros"). Pidió una voz masculina de las de PAZO y, a continuación, "usa elevenlabs".
- Evidencia: en ElevenLabs (cuenta del usuario, Chrome) con la voz Roger, Eleven v4 e idioma Español: 1 generación de 169 caracteres, sin compras; se descargó solo la primera toma, con su permiso. Cortada por sus pausas, las 6 frases se entienden en la transcripción, incluidos los nombres italianos ("Spaghetti alla Carbonara", que con MeloTTS y con Kokoro salía "Espadete"). v03: 25,4 s, −14,1 LUFS, sujeto 25/25 PASS (la composición de Kokoro se reutilizó, porque la línea de tiempo es idéntica).
- Causa: confirmada por el usuario. La clonación local en CPU (0,76–0,82 de parecido) no basta para su oído, y los números sobraban.
- Regla: voz en off de títulos con ElevenLabs (Roger, v4, Español), todas las frases en una sola generación separadas por saltos de línea y cortadas por los silencios (menos créditos y una sola descarga). Antes de descargar se pide permiso. Solo el texto del título, sin numerar. L-052 queda como guía de permiso y medición, no como método recomendado.
- Aplicado en: `cantuccio-reel/voz_ia/elevenlabs/` (VOICE-MANIFEST.json), `que_pedir/build_d4.py`, `que_pedir/mg3/`.

### L-054 · 2026-11-27 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: en "Qué pedir" v03, el usuario: "la voz de ia no tiene tanto volumen como la voz del chef, se oye muy bajita la voz con ia".
- Evidencia:
  - Medida por frase en el máster v03: IA de −12,4 a −15,7 LUFS; voces reales de −11,4 a −12,4. La IA iba entre 1 y 4 dB por debajo y desigual entre frases.
  - Al nivelar cada pieza a −16 LUFS, las voces reales necesitaron −8 a −9 dB y la IA +6 a +8 dB.
  - Primer intento: la IA entraba junto a las voces reales antes del compresor (umbral −20 dB, ratio 2,5), que se comía la subida: +1,5 dB de entrada salían ~0 dB.
  - Con la IA sumada después del compresor: IA de media −13,3 frente a −13,7 de las voces reales (+0,4 dB), máster −14,7 LUFS / −1,4 dBTP.
- Causa: confirmada. El loudnorm de la mezcla iguala el total, no las fuentes. Las tomas de ElevenLabs llegan ~15 dB por debajo del audio del móvil con micrófono de solapa, y el compresor común aplasta las correcciones de ganancia.
- Regla:
  - medir la sonoridad integrada de cada pieza de voz (directo y voz en off) y darle la ganancia hacia un objetivo común antes de mezclar;
  - la voz en off se suma después de la compresión del diálogo y el ambiente;
  - verificar midiendo la sonoridad de cada frase en el máster (IA respecto a voces reales en ±1 dB).
- Aplicado en: `cantuccio-reel/que_pedir/build_d5.py` (DIALOG_LUFS, VO_BOOST_DB, la voz en off después del compresor).

### L-055 · 2026-11-27 · ACIERTO · USER · ACTIVE
- Qué pasó: el usuario aprobó "Qué pedir" v04 ("Aprobada"). Estructura: avance de 4 platos con "¿Primera vez en Cantuccio? Pide esto", cada plato con su nombre literal del menú impreso (L-051) en una ficha que respeta al sujeto, la voz de título de ElevenLabs Roger diciendo solo el nombre (L-053) y nivelada con el diálogo (L-054), el sonido real (el chef sobre las mezzelune, el camarero sobre la carbonara) y un cierre con la pregunta "¿Y tú, cuál vas a pedir primero?", horario y dirección.
- Evidencia: cita del usuario: "Aprobada". Máster: 25,4 s, −14,7 LUFS / −1,4 dBTP, sujeto 25/25 PASS, IA a +0,4 dB de las voces reales.
- Causa: aprobación explícita tras tres correcciones (voz, números, volumen); sin datos de audiencia (AUDIENCE_UNKNOWN).
- Regla: guía de platos = nombres oficiales + voz de título nivelada + una frase real por plato cuando exista + cierre con pregunta al espectador; sin precios salvo que se pidan.
- Aplicado en: `cantuccio-reel/project.md` (D = FINAL, v04).

### L-056 · 2026-11-27 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: al validar `voice_tools.py bracket --side start` en el clip `20261122_163215` con "me" (empieza de verdad en 101,02, tras una pausa medida en L-043), la primera versión, que se fiaba solo de whisper, dio 101,20: las ventanas que empiezan en 101,1 y 101,2 seguían oyendo "Me imagino las cosas…". El corte habría comido ~0,18 s del arranque de la palabra.
- Evidencia: transcripciones de las ventanas 100,6…101,3 → 107,3 (oye "Me" hasta 101,2; en 101,3, "Y te empiezo a trabajar"). Niveles en ventanas de 20 ms: pausa entre −18 y −26 dB hasta 101,01 y voz desde 101,02 (−9 dB). El "valle" que eligió la primera versión estaba a −11,9 dB, en plena voz.
- Causa: confirmada. Al principio de una ventana, whisper reconstruye una palabra corta recortada a partir del contexto que viene después (el mismo sesgo que en L-048 hacía que no oyera "Vamos" al empezar la ventana, pero al revés). La horquilla de inicio por ASR solo da una cota superior.
- Regla: el inicio de una palabra se fija por el hueco de silencio. `bracket --side start` usa el resultado de whisper como cota y corta en la última ventana por debajo del umbral de silencio (p10 + 35 % del rango p10–p90, como `jumpcut`) a ≤ 0,6 s antes de ella. Si no hay hueco, devuelve `NO_QUIET_GAP` y no corta. Con la versión corregida, la prueba real da `cut_at` 101,013 (−18,2 dB, umbral −16,8 dB), justo antes del arranque medido (101,02).
- Aplicado en: `scripts/voice_tools.py` (`bracket`), fixtures `test_start_side_asr_fill_in_is_corrected_by_levels` (whisper solo → 101,20, falla; con el hueco → 101,01, pasa) y `test_start_side_without_quiet_gap_refuses_to_cut`; FOOTAGE_EDITING_CRAFT §3.

### L-057 · 2026-11-27 · ERROR · UNIVERSAL · ACTIVE
- Qué pasó: al revisar los niveles de `bracket`, `voice_tools.levels(clip, 0.02, …)` devolvió ventanas separadas ~6,7 ms, no 20 ms.
- Evidencia: el clip `20261122_163215` tiene audio a 48 000 Hz (ffprobe). `asetnsamples=n=320` (0,02 × 16 000) a 48 kHz son 6,7 ms; los `pts_time` lo confirman (100,50, 100,51, 100,51, 100,52…).
- Causa: confirmada. En `ffmpeg … -af … -ar 16000`, el filtro corre a la frecuencia del origen y el remuestreo a 16 kHz llega después, así que `n` se calcula para 16 kHz pero se aplica a 44,1 o 48 kHz. Las marcas de tiempo son correctas; lo que cambia es el tamaño de la ventana (y, con él, el ruido de cada medida). Las fixtures de `test_voice_tools.py` pasan igual porque son a 44,1 kHz y miden rangos, no tamaños de ventana.
- Regla: un medidor declara y comprueba su ventana real. Mientras no se corrija, `--win` de `levels`, `jumpcut` y `bracket` equivale a `win × 16000 / fs`. La corrección (remuestrear con `aresample=16000` antes de `asetnsamples` y volver a validar las fixtures y el umbral de `jumpcut`, L-021/L-022) va en un cambio aparte, porque mueve números ya validados.
- Aplicado en: solo documental (TOOLS_AND_EVIDENCE, límite conocido de `voice_tools.py`); corrección pendiente como tarea propia.

## Consolidación 2026-11-27 (cláusula 10, L-041..L-055)
- **Duplicados con la misma causa:**
  - L-043 + L-046 + L-048: límites de corte y colas fijados con tiempos por palabra de whisper. Se mantienen separadas por su ámbito (corte / cola / conversación), pero el error se repitió → **cláusula 9: escalar a herramienta** `voice_tools.py bracket` (busca el final o el inicio de una palabra con ventanas de horquilla y el valle de nivel). **HECHO 2026-11-27:** [scripts/voice_tools.py](scripts/voice_tools.py) `bracket --side end|start`, con fixtures en [scripts/test_voice_tools.py](scripts/test_voice_tools.py) (clase `Bracket`, transcriptor simulado) y caso real reproducido ("escribo": completo desde 99,90, corte 99,97). Al validarlo apareció L-056.
  - L-038 + L-050: render lanzado tras una comprobación fallida, dos veces → **cláusula 9: escalar** a un script `render_gated` (`check` → `render` solo si "Check passed" y código 0 → conteo de fotogramas). **HECHO 2026-11-27:** [scripts/render_gated.py](scripts/render_gated.py), con [scripts/test_render_gated.py](scripts/test_render_gated.py) (subprocesos simulados) y prueba real (composición rota → código 1 sin render; composición buena → 60/60 fotogramas).
- **HYPOTHESIS revisadas:** L-052 → RETIRED (refutada por el usuario, la reemplaza L-053). L-011 sigue en HYPOTHESIS (sin datos nuevos).
- **Enlaces:** L-046, L-048, L-051, L-054 enlazadas desde FOOTAGE_EDITING_CRAFT; L-050 desde MOTION_GRAPHICS_CRAFT; L-053 desde TOOLS_AND_EVIDENCE.

### L-058 · 2026-11-27 · ACIERTO · USER · ACTIVE
- Qué pasó: al empezar G ("plantilla de serie"), propuse tres formatos fijos. El usuario corrigió el enfoque: "no pienso repetir la misma linea de diseño, solamente la metodologia ya que la creatividad sera diferente depende de los recursos que saque grabando en el retaurante".
- Evidencia:
  - Entregados `cantuccio-reel/METODO.md` (la ruta del cliente) y `tools/ingest_shoot.py`.
  - Llevados a la habilidad como `SHOOT_TO_APPROVAL.md` y `scripts/ingest_shoot.py`.
  - La ingesta del 22-nov procesó 38 clips y 21 fotos con 0 errores.
  - Al contrastar las marcas con el material conocido salió un falso positivo: `163215` aparecía como PRUEBA_DE_SONIDO por "para que vayan probando" (probar la comida).
  - Corregido con reglas fuertes y débiles (las palabras débiles solo cuentan en los primeros 6 s de un clip de ≤ 15 s), con fixtures que deben y que no deben marcar.
- Causa: confirmada por el usuario; el valor está en el proceso repetible, no en el estilo repetido. El falso positivo vino de una regla por palabra clave sin contexto.
- Regla: en clientes con grabaciones nuevas, entregar método + guía de grabación + ingesta automática, nunca una plantilla visual cerrada. Toda marca automática por palabra clave se valida con un caso real que no debe marcar (L-003).
- Aplicado en: `SHOOT_TO_APPROVAL.md`, `scripts/ingest_shoot.py`, `scripts/test_ingest_shoot.py`, `cantuccio-reel/METODO.md`.

