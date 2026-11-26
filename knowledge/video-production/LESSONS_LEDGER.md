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
- Aplicado en: solo documental.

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

**Pendiente:** todavía no hay ninguna entrada basada en feedback del usuario sobre un video real. La primera edición que el usuario revise debe generar entradas según la cláusula 3.
