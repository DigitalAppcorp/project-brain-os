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

### L-032 · 2026-11-26 · ERROR · UNIVERSAL · HYPOTHESIS
- Qué pasó: el usuario señaló que en la v05 "algunos textos no estan bien distribuidos y se ven mal hubicados", sin decir cuáles.
- Evidencia: su cita. En mis hojas de verificación, los elementos centrados (subtítulos, tarjetas, "al plato", cierre) están desplazados a un eje de x≈455 para esquivar la columna de TikTok, mientras el rótulo del chef, la receta y la dirección están alineados a la izquierda en x=120–140. En el panel final, que ocupa toda la pantalla, el logotipo queda visiblemente descentrado.
- Causa: HYPOTHESIS. Mezclar dos sistemas de alineación (centro desplazado y alineado a la izquierda) hace que lo "casi centrado" se vea mal ubicado. Falta confirmarlo con el usuario o con ejemplos concretos.
- Regla: (provisional) una sola retícula por pieza. En 9:16 para redes, alinear a la izquierda en un margen fijo (x=120) dentro de la columna segura; centrar solo lo que ocupa un panel propio de ancho completo, y entonces centrarlo de verdad. Pedir al usuario timecodes de los textos que ve mal ubicados.
- Aplicado en: solo documental hasta que se confirme.
