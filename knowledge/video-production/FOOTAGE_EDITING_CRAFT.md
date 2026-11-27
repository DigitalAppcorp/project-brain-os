# Video Production OS v0.6 — Oficio de edición con material grabado (footage-first)

**Uso obligatorio** cuando el usuario entrega clips propios para editar (vlog, cabeza parlante, reels, evento, tutorial, testimonio, producto, montaje musical). Complementa a [EDITORIAL_INTELLIGENCE.md](EDITORIAL_INTELLIGENCE.md): allí está *por qué* se corta; aquí está *cómo trabaja un editor profesional sobre material que ya existe*, paso a paso, con FFmpeg.

Principio rector: **el material manda**. Un editor no impone la historia que imaginó; descubre la mejor historia que el material puede sostener y dice con honestidad qué falta.

## 0. Honestidad perceptiva del agente (leer primero)

El agente **no ve el video en movimiento ni escucha el audio**. Percibe a través de:

| Sentido sustituto | Cómo se obtiene | Qué NO detecta |
|---|---|---|
| Fotogramas muestreados / contact sheet | `scripts/footage_review.py`, extracción puntual con `-ss` | Movimiento, temblor fino, desenfoque de movimiento, lip-sync, fluidez de transiciones |
| Transcripción con tiempos | Whisper/faster-whisper local (si está instalado y autorizado) | Tono, ironía, energía de la voz, risas sutiles |
| Mapas medidos de audio | `ebur128`, `silencedetect`, `showwavespic`, `astats` | Si la voz *suena* bien, ruido tonal molesto, música que "no pega" |
| Detección de cortes/escenas | `scdet` / `select=gt(scene,x)` | Si un corte "se siente" bien |

Reglas:
1. **Nunca** afirmar "revisé el video" si solo se muestrearon fotogramas: decir cuántos y dónde.
2. Alrededor de **cada punto de corte** final, extraer fotogramas densos (±0,5 s, cada 2–4 frames) antes de declararlo limpio.
3. Marcar como `NEEDS_HUMAN_VIEWING` todo lo que depende de movimiento, sincronía, tono de voz o sensación musical, con timecodes concretos para que el usuario lo vea en minutos, no en horas.
4. Una medida (LUFS, picos) es evidencia técnica, no juicio estético.

## 1. Brief de edición (antes de tocar un clip)

Preguntar solo lo que no se pueda deducir; si el usuario no sabe, proponer un valor por defecto razonado.

- **Objetivo** y **audiencia** (G0 de [INTENT_AND_STORY_STRATEGY.md](INTENT_AND_STORY_STRATEGY.md) en versión ligera: ¿qué debe sentir/saber/hacer quien lo ve?).
- **Plataforma y formato**: 9:16 (Reels/TikTok/Shorts), 16:9 (YouTube), 1:1/4:5 (feed). Define encuadre, duración, zonas seguras y subtítulos.
- **Duración objetivo** (rango, no número mágico).
- **Tono y referencias** (2–3 videos que le gusten y *por qué*).
- **Imprescindibles / prohibidos**: momentos, personas, marcas, datos privados.
- **Música**: ¿tiene pista con licencia? Si no, `MUSIC_UNLICENSED`: no se inventa ni se usa música comercial.
- **Subtítulos**: quemados, SRT o ambos; idioma.
- **Voz**: si el usuario habla de "quitar silencios", la pieza lleva la voz del protagonista con jump cuts por palabra. Si un concepto la omite, confirmarlo antes de montar (L-019).
- **Marca**: logo, tipografía, colores, cierre/CTA.
- **Nombres propios y datos del cliente** (nombre del chef, dirección, platos): confirmar con el usuario ofreciendo primero la forma literal que se oyó en la transcripción, nunca un "parecido" (L-020). Guardarlos en el `project.md` del proyecto y no volver a preguntarlos.

## 2. Ingesta y triage técnico

- Ingesta automática de una grabación: `python -I scripts/ingest_shoot.py --date <AAAAMMDD> --src <carpeta>` → `shoots/<fecha>/INVENTARIO.md` (tiras, transcripciones, marcas, fotos). Método completo por grabación: [SHOOT_TO_APPROVAL.md](SHOOT_TO_APPROVAL.md) (L-058).

- Las fotos del cliente también se revisan (HEIC → PNG con ffmpeg, sin filtros): menús y carteles dan los nombres oficiales; se usa su forma literal (L-051).

Ejecutar `python -I scripts/footage_review.py <carpeta_o_archivos> --out <carpeta_revision>` (o equivalente). Revisar por clip:

| Riesgo típico de móvil | Síntoma | Corrección estándar |
|---|---|---|
| **VFR** (frame rate variable) | `r_frame_rate` ≠ `avg_frame_rate` | Normalizar a CFR al exportar (`-fps_mode cfr -r 30` o el fps del proyecto); desincronía si se ignora |
| **Rotación** por metadatos | `rotation` / displaymatrix | FFmpeg autorrota al decodificar; no rotar dos veces |
| **HDR (HLG/PQ)** de iPhone/Android | `color_transfer` = `arib-std-b67` o `smpte2084` | Tone-map a SDR bt709 antes de mezclar con clips SDR; si no, se ve lavado |
| fps mezclados (24/25/30/60) | distintos por clip | Elegir fps de proyecto (normalmente el del clip principal); 60→30 limpio; evitar 25↔30 sin necesidad |
| Audio mono en un canal | voz solo en L | `pan=mono|c0=c0` o duplicar a estéreo |
| Sin audio / audio de cámara inútil | stream ausente o ruido | Planear música/room tone/VO |
| Entrelazado | `field_order` ≠ progressive | `bwdif` |
| **Suelo de ruido alto** (cocina, local, AGC del móvil) | `FLAT_DYNAMICS`: LRA < 5 LU y ningún silencio a −35 dB | Medir el suelo (p10) y cortar pausas con un umbral relativo (~p10 + 4 dB); confirmar las palabras con la transcripción; verificar con ida y vuelta (L-022, L-023) |

Resolución del proyecto = destino, no la del clip más grande. Trabajar con proxies (720p) para revisión si el material es 4K largo; render final desde originales.

## 3. Visionado y log (lo que más diferencia a un profesional)

Un editor profesional **ve todo el material antes de cortar**. Para cada clip producir una fila de log:

`clip | duración | contenido (qué pasa) | calidad imagen (foco, exposición, estabilidad, encuadre) | calidad audio (LUFS, ruido, clipping) | momentos ★ con TC in–out | utilizable como A-roll / B-roll / descarte | notas`

- ★★★ = momento que puede sostener el video (gancho, remate, emoción, frase clave). Los ★★★ se recortan con un muestreo de ≥ 5 fps del rango; la tira de keyframes solo sirve para localizarlos (L-016). Las tiras se generan con [scripts/filmstrip.py](scripts/filmstrip.py), nunca con `-vf fps=` sobre 4K/60 (L-033).
- ★★ = sirve para construir. ★ = cobertura/emergencia. ✗ = inutilizable (y por qué).
- Para material hablado: transcripción → **paper edit** (seleccionar frases en texto, ordenarlas, luego cortar). Es el método más rápido y fiable para cabeza parlante, entrevistas y testimonios.
- **Pruebas de sonido y claquetas** (L-037): transcribir todo clip cuyo sonido se vaya a usar. "Uno dos", "probando" o "prueba" (a menudo sobre un objeto neutro, como vasos) marcan una prueba: EXCLUIR imagen y audio, y preguntar si hay duda.
- Detectar dónde **no hay** material: falta de B-roll para tapar un salto, falta de plano de reacción, falta de plano de cierre. Reportarlo antes de montar (`COVERAGE_GAP`).

Plantilla: [templates/EDIT_LOG.md](templates/EDIT_LOG.md).

**Voz con ruido (cocinas, locales, calle)** — usar [scripts/voice_tools.py](scripts/voice_tools.py):
- `levels`: nivel por ventanas con el método validado (`asetnsamples` + `astats reset=1`; L-021). Nunca usar números de un medidor que no se haya probado con la fixture de encendido/apagado.
- `jumpcut`: trozos de habla dentro de una frase, cortando valles más bajos que el suelo de ruido + ~4 dB (L-022).
- `locate`: palabras sueltas sobre ruido, con ventanas de 3 s cada 0,5 s y su intersección; lo que solo oye una ventana se descarta (L-025).
- Colas y conversaciones (L-046, L-048): el último tramo de voz se cierra en un final real (despedida, agradecimiento, respuesta acabada), nunca sobre la frase de otra persona; transcribir a las dos partes de la conversación y, cada vez que un tramo deja de ser el último, repetir la horquilla de su final.
- `bracket` — corte junto a una palabra (L-043, L-046, L-048): los tiempos por palabra de whisper pueden adelantarse ~0,4 s, así que **nunca se corta con ellos**. Horquilla con ventanas de ≥ 6 s que terminan en candidatos cada ~0,1 s (la palabra está completa desde la primera ventana que la oye, confirmada por la siguiente) y corte en el valle de nivel siguiente (ventanas de 20 ms). Desde la cláusula 9 se hace con la herramienta, no a mano:
  `python -I scripts/voice_tools.py bracket <clip> --word escribo --approx 99.6 [--from 99.7 --to 100.2 --anchor 93.0]` → JSON `{word, complete_at, cut_at, valley_dB, verdict}`.
  - `--side end` (por defecto): final de la palabra; el valle solo puede mover el corte **después** de `complete_at`.
  - `--side start`: inicio de la palabra (ventanas que empiezan en los candidatos y siguen después de la palabra); el valle solo mueve el corte **antes**. Sirve para quitar sílabas sueltas delante de una frase.
  - `verdict`: `COMPLETE` (se vio el paso de no oírla a oírla), `BOUND_ONLY` (ya se oía en el primer candidato: el corte es seguro pero puede sobrar audio; ampliar `--from`) y `NOT_FOUND` (código de salida 2; revisar `--aliases` o el rango).
  - Cada vez que un tramo deja de ser el último, se repite `bracket` en su final (L-048). La transcripción final con `roundtrip` sigue siendo la confirmación.
- `roundtrip`: retranscribe el audio cortado por bloques de ≥ 6 s y compara con el texto esperado (L-023). Las frases cortas aisladas → NEEDS_HUMAN_LISTENING.
Transcripción local: whisper.cpp + `ggml-small` (ver TOOLS_AND_EVIDENCE). Los tiempos de inicio de whisper suelen ser buenos, salvo tras una pausa (L-043: "me" en 100,19 empezaba en 101,02; usar `bracket --side start`); los de final se alargan hasta la palabra siguiente, y en ruido puede inventar frases.

## 4. Estructura según el tipo de pieza

No hay plantilla universal; elegir el motor del video:

| Tipo | Motor | Decisiones clave |
|---|---|---|
| Cabeza parlante / educativo | Claridad + promesa | Gancho = la promesa o la tensión en los primeros 1–3 s (no "hola, soy…"); quitar muletillas, repeticiones y respiraciones largas; jump cuts tapados con punch-in (zoom 10–20 %) o B-roll que *ilustra lo que se dice* |
| Vlog / historia personal | Arco de experiencia | Elegir 1 hilo; abrir in media res; alternar momento y respiro; cerrar con reflexión o payoff, no con "bueno, eso fue todo" |
| Montaje musical / recap de evento | Ritmo + emoción | Cortar en frases musicales (cada 2/4/8 compases), no en cada beat; acentos visuales en golpes fuertes; ordenar de lo general a lo íntimo, o en escalada de energía; el mejor plano no va primero ni último por defecto: va donde la música lo pide |
| Producto / demo | Problema → acción real → resultado | Mostrar la interacción real completa; nada de UI inventada; texto solo donde la imagen no basta |
| Testimonio | Credibilidad | No reordenar frases cambiando su sentido; no fabricar declaraciones; cortes visibles o tapados con B-roll, nunca "frankenbites" engañosos |
| Tutorial | Secuencia verificable | Cada paso visible; recortar esperas (cargas, renders) con corte o aceleración señalada |

**Gancho:** el primer segundo debe contener movimiento, rostro, tensión o promesa clara. Probar 2–3 aperturas alternativas a partir del mismo material antes de fijar la estructura.

## 5. Oficio del corte (técnica)

- **Entra tarde, sal temprano**: cortar el arranque (setup de la toma, "ok, grabando") y salir apenas la idea queda clara.
- **Nunca cortar a mitad de palabra**; dejar 2–6 frames de aire antes/después de la sílaba según ritmo deseado. En cortes de diálogo, cortar en la consonante/pausa, no en la vocal sostenida. El punto exacto junto a una palabra se fija con `voice_tools.py bracket` (§3), nunca con los tiempos por palabra de whisper (L-043).
- **Micro-fundido de audio de 10–20 ms en cada corte** (`afade` o `acrossfade`) para evitar clics. Siempre.
- **Room tone**: rellenar huecos con el ruido ambiente del mismo clip, nunca con silencio digital absoluto en material hablado.
- **J/L cuts** para que el audio guíe y la imagen siga; especialmente al entrar a B-roll.
- **Cut on action**: si alguien gira, se levanta o abre algo, cortar durante el movimiento.
- **Jump cut**: aceptable y moderno en cabeza parlante si es *intencional*; alternar encuadre (plano normal ↔ punch-in) para que no parezca error.
- **Ritmo variable**: curva de energía, no metrónomo. Acelerar en información conocida, sostener en emoción/revelación.
- **Velocidad**: rampas o cámara lenta solo si el material tiene fps suficiente (60/120 → 30); no ralentizar 30 fps sin interpolar y avisar.
- **Transiciones**: el corte seco es la opción por defecto. Fundido = paso de tiempo o cierre. Transiciones decorativas (giros, zooms de plantilla) solo si el estilo lo pide explícitamente.
- **Push-in / zoom animado** sobre material: `zoompan=z='1+k*on/N':d=1:s=<origen>` y escalar después; el w/h de `crop` no admite `t` (L-015).
- **Estabilización**: `vidstabdetect`/`vidstabtransform` en tomas con temblor molesto; implica recorte (zoom ~5–10 %); no estabilizar movimiento intencional.

## 6. Sonido (la mitad del video)

- Voces de fuentes distintas (directo + voz en off o IA): cada pieza se mide y se nivela a un objetivo común de diálogo antes de mezclar, y la voz en off entra después del compresor; se verifica midiendo cada frase en el máster, con un margen de ±1 dB (L-054).

Orden de trabajo: **limpieza → nivelación → mezcla → loudness final**.

1. Diálogo: `highpass=f=80` (voz) → reducción de ruido suave `afftdn=nf=-25` (más agresivo = voz robótica) → `deesser` si hay sibilancia → compresión suave (`acompressor` ratio 2–3:1).
2. Música: debajo de la voz **−18 a −24 dB relativo**, o con ducking (`sidechaincompress` con la voz como sidechain); entra/sale en frase musical, no cortada a mitad de compás; el final de la canción coincide con el final del video (editar la música, no cortarla en seco).
3. SFX: solo ligados a una acción visible o a un énfasis intencional.
4. **Loudness de entrega**: redes sociales y YouTube ≈ **−14 LUFS integrados**, **true peak ≤ −1 dBTP** (`loudnorm=I=-14:TP=-1:LRA=11`, idealmente en dos pasadas). Broadcast EBU R128 = −23 LUFS.
5. Verificar con `ebur128` sobre el export final. Declarar `AUDIO_TONE_NOT_HEARD`: el usuario debe escuchar la mezcla con auriculares y altavoz de móvil.

## 7. Color e imagen

1. **Corrección** antes que **look**: exposición, balance de blancos, contraste, igualar clips entre sí (misma escena = misma apariencia).
2. Tonos de piel naturales son la prioridad; no saturar por defecto.
3. Herramientas: `eq` (brillo/contraste/saturación/gamma), `colortemperature`, `curves`, `lut3d` (solo LUTs con licencia y del espacio de color correcto). Revisar con `signalstats` (YAVG, SATAVG) para igualar clips numéricamente y en el contact sheet lado a lado.
4. HDR → SDR antes de cualquier ajuste (ver §2).
5. **Reencuadre 16:9 → 9:16**: el sujeto manda; seguir la cara/acción por tramos (crop con `x` por segmento), no un crop central ciego. Si la acción ocupa todo el ancho, considerar layout dividido o fondo desenfocado, y decir el compromiso.

## 8. Texto y subtítulos

- Subtítulos desde transcripción revisada; **1–2 líneas, ~32–42 caracteres por línea**, 1–3 s por bloque, cortes de línea por unidad de sentido (no separar artículo de sustantivo).
- Español: tildes, signos de apertura (¿¡), nombres propios verificados con el usuario.
- **Zonas seguras 9:16**: dejar libre ~14 % superior, ~20–25 % inferior y la franja derecha de iconos; texto clave en el tercio central.
- Tipografía legible, contraste suficiente (contorno o caja), tamaño pensado para móvil. Texto en pantalla no repite literalmente lo que ya se dice y se ve, salvo subtítulos.
- Formato: `.srt`/`.ass` + quemado con `subtitles=` (libass) cuando la plataforma lo requiera.

## 9. Exportación (especificación por defecto)

`-c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p -fps_mode cfr -r <fps> -c:a aac -b:a 192k -ar 48000 -movflags +faststart`

- 9:16 → 1080×1920; 16:9 → 1920×1080 (o 3840×2160 si todo el material es 4K); 4:5 → 1080×1350.
- Aceleración por GPU (`h264_nvenc`/`h264_qsv`/`h264_amf`) solo para borradores; el final con `libx264` salvo que se compare calidad.
- Nombrar versiones: `<proyecto>_<formato>_v01.mp4`, `v02`… Nunca sobrescribir una versión entregada.
- Verificar el export: `ffprobe` (duración, fps, resolución, códecs), `ebur128`, fotogramas de inicio/medio/final y de cada corte crítico.

## 10. Revisión y entrega (watch-down)

Antes de entregar, pasar por esta lista con evidencia:

- [ ] Gancho: ¿qué pasa en el segundo 0–1? (fotograma adjunto)
- [ ] Ningún corte a mitad de palabra; micro-fundidos aplicados
- [ ] Ningún fotograma negro/verde/congelado no intencional (`blackdetect`, `freezedetect`)
- [ ] Sincronía de audio en VFR comprobada en 3 puntos (`NEEDS_HUMAN_VIEWING` si es dudoso)
- [ ] Loudness y true peak dentro de especificación
- [ ] Voz cortada: ida y vuelta por bloques de ≥ 6 s con contexto; las frases aisladas, NEEDS_HUMAN_LISTENING (L-023)
- [ ] Subtítulos: ortografía, sincronía, zonas seguras
- [ ] Color igualado entre clips de la misma escena
- [ ] Final: ¿termina con intención o simplemente se acaba el material?
- [ ] Autocrítica §7 de [EDITORIAL_INTELLIGENCE.md](EDITORIAL_INTELLIGENCE.md): el argumento más fuerte para recortar 20 % más

Entrega al usuario: archivo + **notas de edición con timecodes** (qué se eligió, qué se descartó y por qué, `COVERAGE_GAP`, `NEEDS_HUMAN_VIEWING`, preguntas abiertas) + una propuesta concreta de alternativa (corte A/B) cuando la decisión sea discutible. Pedir feedback con timecodes ("en 0:12 se siente lento"), no "¿te gusta?".

## 11. Antipatrones que un editor profesional no comete

- Usar todo el material "porque está ahí". Lo normal es descartar 70–95 %.
- Música genérica tapando un audio flojo o una historia débil.
- Zoom/transiciones/efectos para "darle ritmo" a falta de contenido.
- Subtítulos con errores o tapados por la interfaz de la plataforma.
- Cambiar el sentido de lo que dijo alguien mediante cortes.
- Entregar sin haber medido loudness ni revisado los puntos de corte.
- Prometer "calidad cinematográfica" de material de móvil mal iluminado: se mejora, se dice el límite.
