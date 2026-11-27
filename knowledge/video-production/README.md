# Video Production OS — Brain OS

**v0.9.0 · 2026-11-26 · segunda pieza de cliente aprobada: texto fuera del sujeto, transcripción de todo el audio, robustez del render + regla L0**

Habilidad reutilizable de **dirección creativa, producción audiovisual, evaluación y aprendizaje**. No es una máquina de generar anuncios ni depende de una IA de video, una voz de pago o una estética concreta.

## Activación

> Activa Project Brain OS y `knowledge/video-production/SKILL.md`. Recupera las restricciones del producto, el material con derechos, las herramientas realmente disponibles y la evidencia de mercado. Propón historias y técnicas proporcionales a presupuesto y capacidad; produce solo cuando exista permiso y verifica el archivo renderizado.

## Orden de lectura, carga progresiva

0. **[LEARNING_LOOP.md](LEARNING_LOOP.md) (regla L0 irrompible) y [LESSONS_LEDGER.md](LESSONS_LEDGER.md): leer las reglas activas antes de cualquier trabajo.**
1. [SKILL.md](SKILL.md): autoridad, modos y criterios de actuación.
2. [INTENT_AND_STORY_STRATEGY.md](INTENT_AND_STORY_STRATEGY.md): intención, conflicto, función causal de la marca y G0.
3. [DIRECTORIAL_SCRIPT_TO_SCREEN.md](DIRECTORIAL_SCRIPT_TO_SCREEN.md): guion literario/técnico, casting, set, actuación, sonido, cámaras, final look y gates D0–D5.
4. [ELITE_STUDIO_WORKFLOW.md](ELITE_STUDIO_WORKFLOW.md): coordinación y flujo editorial de principio a fin.
5. [Expert Evidence Protocol](../../patterns/EXPERT_EVIDENCE_PROTOCOL.md): fuentes primarias, revisión independiente honesta y método.
6. [PRODUCTION_PLAYBOOK.md](PRODUCTION_PLAYBOOK.md): cuatro rutas y selección por factibilidad.
7. [CREATIVE_EVIDENCE_GATE.md](CREATIVE_EVIDENCE_GATE.md): calidad real demostrada y límites de promesas.
8. [EDITORIAL_INTELLIGENCE.md](EDITORIAL_INTELLIGENCE.md): actuación, emoción, cortes motivados, ritmo y sonido.
8a. [MOTION_GRAPHICS_CRAFT.md](MOTION_GRAPHICS_CRAFT.md): especialidad principal; doctrina de movimiento, motores y Motion Gate ([scripts/motion_trace.py](scripts/motion_trace.py)).
8c. Herramientas de voz [scripts/voice_tools.py](scripts/voice_tools.py) y transiciones [templates/hf_seam_helpers.js](templates/hf_seam_helpers.js) (v0.8).
8b. [FOOTAGE_EDITING_CRAFT.md](FOOTAGE_EDITING_CRAFT.md): oficio de edición sobre clips del usuario: triage, log, estructura, corte, sonido, color, subtítulos y export ([scripts/footage_review.py](scripts/footage_review.py), [templates/EDIT_LOG.md](templates/EDIT_LOG.md)).
9. [REFERENCE_CASEBOOK.md](REFERENCE_CASEBOOK.md): estudio crítico de tres videos del usuario sin reproducir sus activos.
10. [QUALITY_AND_RIGHTS.md](QUALITY_AND_RIGHTS.md): derechos, audiencia, técnica y publicidad.
11. [EXPERIMENTS_AND_MEASUREMENT.md](EXPERIMENTS_AND_MEASUREMENT.md): experimentos, métricas, sesgos.
12. [TOOLS_AND_EVIDENCE.md](TOOLS_AND_EVIDENCE.md): herramientas y capacidades verificadas.
13. [templates/](templates): brief, shotlist y evaluación de resultados.

**Ejemplo didáctico:** [El sofá no es tuyo](templates/EDITORIAL_WORKED_EXAMPLE.md), un storyboard con función de cada toma y corte. Es `STORYBOARD_ONLY`, no un anuncio producido.

## Integraciones intelectuales

- **Marketing Brain OS**: `../marketing/SKILL.md` para audiencia, promesa, creatividades, experimentos, atribución y regulación.
- **Design Intelligence OS**: `../ui-ux-frontend/SKILL.md` para jerarquía, coherencia de marca, legibilidad, diseño crítico y evaluación visual. Las reglas de UI no sustituyen el juicio cinematográfico.
- **Project Brain OS raíz**: `../../SKILL.md` para gates, autorizaciones, trazabilidad y entrega verificable.

## Frontera de proyectos

Este módulo contiene métodos y criterios generales. Guiones, claims, identidad visual, fotos, presupuesto, públicos, datos, métricas, campañas y decisiones de un producto pertenecen **solo a su repositorio**.

## Estado de capacidad

`FRAMEWORK_READY` no es `VIDEO_PRODUCTION_VALIDATED`. FFmpeg es un renderizador local comprobable cuando está presente; Blender requiere instalación, personajes, rig, tiempos de render y prueba real; los generadores de video pueden requerir planes o créditos. Ninguna ruta se declara viable con calidad profesional por la sola existencia de documentación o una demo anterior.

**Entrega mínima a otro agente:** brief → inventario/licencias → secuencias/guion → prueba técnica → MP4/audio/subtítulos → QA manual → medición → decisión; registrar en qué gate está cada pieza.
