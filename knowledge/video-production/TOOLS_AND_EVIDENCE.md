# Herramientas, capacidad comprobada y fuentes (2026-10-28)

**Principio:** gratis ≠ ilimitado, instalado ≠ apto, clip exportado ≠ publicidad de calidad. La capacidad real de producir cinematografía actuada, animación 3D con actuación y demostraciones de uso en movimiento **no está demostrada por el pipeline de montaje de imágenes/stock**. Auditar las afirmaciones conforme al [gate de evidencia creativa](CREATIVE_EVIDENCE_GATE.md) antes de prometerlas. Confirmar versiones, planes, licencias y permisos en cada producción.

## Stack por prioridad

| Rol | Opción | Licencia/coste base | Qué permite | Estado que se debe registrar |
|---|---|---|---|---|
| Edición, subtítulos, mezcla y formatos | **FFmpeg** | Software libre, ejecutable local sin créditos de generación | Cortar, unir, escalar, transiciones, audio, filtros, render a MP4 | Verificar `ffmpeg -version`, `ffprobe`, codecs y un archivo decodificado; no garantiza nivel cinematográfico |
| Personajes, rig y animación 3D | **Blender** | Gratuito, código abierto | Modelos, rigs, animación, luces, cámara, render; Python para automatizar | Verificar instalación, rig autorizado, export de 3–5 s y revisión de actuación. **La sola documentación no valida 3D** |
| Escenas humanas/mascotas naturales | Cámara real de móvil | Sin nueva suscripción; requiere permiso, tiempo y recursos | Actuación real creíble | Grabar original, revisar exposición/audio, cesión y localización |
| Video generado | Servicio opcional (Runway u otros) | Condiciones y créditos variables; **no dependencia** | Video sintético desde imagen o texto | Verificar precio actual, términos, artefactos, derechos; no gastar sin aprobación |
| Imagen de apoyo | Imagen propia / herramienta de imagen ya autorizada | Dependiente de plan y términos | Storyboard, ilustración o still | No confundir imagen animada con video 3D/narrativo |
| Narración/sonido | Grabación original y/o librería autorizada | Coste variable | Voces y música | Comprobar licencia de explotación comercial y medios; nunca inferir por ser «gratis» |

La conexión con una app, generador o almacenamiento de terceros **requiere autorización** y puede generar costes o compartir datos. No exportar información privada del producto a servicios externos sin permiso.

## Fuentes primarias consultadas

- Blender free/open source y pipeline: https://www.blender.org/features/
- Blender Python API oficial: https://docs.blender.org/api/main/index.html
- FFmpeg: https://ffmpeg.org/documentation.html
- FFmpeg filters (loudnorm, drawtext, etc.): https://ffmpeg.org/ffmpeg-filters.html
- TikTok creative: https://ads.tiktok.com/resources/help/article/creative-best-practices
- FTC publicidad veraz: https://www.ftc.gov/business-guidance/advertising-marketing
- FTC recomendaciones/testimonios: https://www.ftc.gov/news-events/topics/truth-advertising/advertisement-endorsements

Estas fuentes validan características y obligaciones generales, **no** los precios en una fecha concreta ni los resultados del usuario. Consultar primero la documentación oficial actual de cada plataforma antes de publicar, añadir audio de catálogo o contratar servicios.

## Matriz de verificación reproducible

`NOT_CHECKED`: no se intentó. `DOC_VERIFIED`: fuente primaria confirma que la tecnología existe. `TECHNICAL_SMOKE_PASS`: se renderizó/reprodujo un archivo y se inspeccionó su metadata. `VISUAL_QA_PASS`: pieza examinada con criterio. `RELEASE_READY`: derechos, claims, copy, formatos, aceptación y atribución revisados.

- FFmpeg: utilizar [scripts/render_smoke.py](scripts/render_smoke.py) con un still autorizado; probar MP4 y decodificación. El resultado es **una prueba de pipeline de montaje**, no una película 3D ni un anuncio evaluado.
- Revisión de material: [scripts/footage_review.py](scripts/footage_review.py) genera triage ffprobe, contact sheet, forma de onda, escenas, silencios y loudness. Es evidencia para decidir, **no** visionado: movimiento, lip-sync y tono de voz siguen siendo `NEEDS_HUMAN_VIEWING`. Filtros comprobados en FFmpeg 9.0.1 essentials (2026-11-26): zscale/tonemap, vidstab, subtitles/ass, drawtext, loudnorm, ebur128, afftdn, deesser, sidechaincompress, scdet, lut3d.
- Motion graphics: [scripts/motion_trace.py](scripts/motion_trace.py) mide la trayectoria por fotograma alrededor de un corte (fotogramas vacíos, ratio de velocidad y dirección). Validado con 3 fixtures el 2026-11-26 (L-003). HyperFrames 0.9.100: `TECHNICAL_SMOKE_PASS` (2026-11-26, instalado con permiso del usuario mediante npx, telemetría desactivada por variable de entorno). Remotion y Lottie: `DOC_VERIFIED`, `NOT_TESTED`.
- Transcripción: whisper.cpp `b5907` (`whisper-bin-x64.zip`, ggml-org) + `ggml-small.bin` con SHA-256 verificado (`1be3a9b2…987b`), en `%LOCALAPPDATA%\whisper.cpp`. `TECHNICAL_SMOKE_PASS` 2026-11-26 (12 s por un clip de 25 s, CPU). Los tiempos de final de palabra no son fiables y en ruido inventa frases: usar `voice_tools.py` (`locate`, `roundtrip`).
- `voice_tools.py`: `levels`/`jumpcut` validados con fixtures (rango 50,5 dB frente a 0,1 dB; 4 ráfagas sobre ruido rosa, error < 20 ms; clip real = trozos de la v04). `locate` y `roundtrip` validados en Cantuccio (positivo y negativo).
- HyperFrames 0.9.100 `check`: detecta zonas seguras de TikTok/Reels/Shorts por elemento y tiempo. La columna de iconos de TikTok invade x>800 en y≈650–1450.
- `text_subject_check.py`: mide, sobre la capa gráfica renderizada (alfa), qué porcentaje de la caja anotada del sujeto queda tapado. Validado 2026-11-26: "Día de apertura" v01 FAIL (63,4 %) frente a v02 PASS (0,9 %). Las cajas de sujeto son anotaciones humanas; no detecta sujetos.
- `hf_transform_lint.py`: detecta en el CSS/JS de una composición los `transform` que GSAP no puede descomponer (escala 0 + otra función). Validado 2026-11-26 con una fixture mala (FAIL) y otra buena (PASS).
- Voz de títulos (2026-11-27, L-053): ElevenLabs en la cuenta del usuario (Chrome), voz Roger, Eleven v4, idioma Español.
  - Todas las frases en una sola generación y cortadas por los silencios.
  - Descargar solo con permiso; nunca comprar.
- Voz clonada local (RETIRADA, L-052; con permiso del dueño de la voz): OpenVoice V2 + MeloTTS-Spanish (MIT) en `%LOCALAPPDATA%/voiceclone` (Python 3.11 vía uv, PyTorch para CPU).
  - Parches locales: MeloTTS solo en español; ToneColorConverter con `enable_watermark`.
  - ~1,5 min para 6 frases.
  - Similitud de timbre de 0,76–0,82 frente a un control real de 0,93.
  - Script: `cantuccio-reel/voz_ia/synth.py`.
- Blender: instalar y ejecutar prueba original cuando se decida la ruta B; no marcar PASS antes.
- Escenas humanas: prueba real de grabación/consentimiento antes de afirmar credibilidad.
- Demo de producto: captura real y permisos verificados; ninguna captura ilustrativa debe venderse como producto.
- Analítica: datos observados con fecha, denominador y alcance; cero observaciones no demuestra rechazo de audiencia.

## Archivo de evidencia por proyecto

Guardar bajo el repo del producto `production-evidence/<id>` o ruta equivalente: herramientas/versiones, licencias y manifiesto de materiales; guion/shotlist; comandos render; checksum del MP4; ffprobe; capturas inicio/medio/final; revisión de sonido y safe areas; estado de publicación y métricas reales cuando existan. Nunca incluir secretos o personas privadas.
