# De la grabación al video aprobado (método por grabación)

Para clientes que graban material nuevo cada vez, lo que se repite es **el proceso, no el diseño**. El usuario lo pidió así para la serie de Cantuccio (L-058): "no pienso repetir la misma linea de diseño, solamente la metodologia ya que la creatividad sera diferente depende de los recursos que saque grabando". La identidad de marca (paleta, tipografías, firma) se mantiene; la estructura, el diseño y el movimiento se inventan para cada material.

Este método lo destilan 5 piezas aprobadas de Cantuccio Trattoria (A, C, E, F, D; 2026-11-26/27). Cada cliente tiene además su propia hoja de método con los datos fijos (por ejemplo, `cantuccio-reel/METODO.md`).

## 0. Guía de grabación para el cliente

- **Voz del protagonista** con micrófono de solapa: recetas, presentación de platos, su historia (L-019, L-028).
- **Conversaciones reales completas**, de la pregunta a la despedida (L-047, L-048).
- **Frases con postura** del equipo: dan la estructura pregunta → respuesta (L-042).
- **Primeros planos del proceso**, de 5–10 s quietos (fuego, vertidos, emplatado), y cada producto terminado, 5 s quieto (L-016).
- **Fotos de documentos** con datos oficiales: menú, carteles (L-051).
- **Prueba de sonido:** decir "prueba de sonido" al empezar, para que se detecte sola (L-037).
- **Permisos** de las personas en cuadro, anotados en el proyecto.

## 1. Ingesta automática

`python -I scripts/ingest_shoot.py --date <AAAAMMDD> --src <carpeta de cámara>` genera `shoots/<fecha>/`:
- tiras de 6 fotogramas por clip, obtenidas buscando cada instante (L-033);
- la transcripción de todo el audio (L-037);
- las marcas `PRUEBA_DE_SONIDO`, `SIN_VOZ`, `ALUCINACION` y `CHARLA`;
- las fotos HEIC convertidas;
- `INVENTARIO.md`, con todo lo anterior.

Las marcas son pistas, no veredictos. Se contrastan con el material, porque una palabra puede tener otro sentido: "probando" puede ser probar la comida (L-058).

## 2. La historia sale del material

Leer el inventario completo. Marcar los momentos con valor (voz, conversaciones, posturas, planos de fuego o de producto, documentos). Proponer 2–3 conceptos con su gancho de fotograma 0 (L-010), y que elija el usuario. Confirmar nombres y cifras (L-020). Las estructuras aprobadas son un punto de partida, no una plantilla (`REFERENCE_CASEBOOK.md`, `LESSONS_LEDGER.md` L-018, L-039, L-042, L-049 y L-055).

## 3–6. Producción y verificación

- **Montaje:** `FOOTAGE_EDITING_CRAFT.md`. Cortes por valle de nivel; `voice_tools.py bracket` para cortar junto a una palabra; conversaciones cerradas; ida y vuelta.
- **Motion graphics:** `MOTION_GRAPHICS_CRAFT.md`. Sujeto libre y medido; zona segura medida; `render_gated.py`.
- **Voz en off y sonido:** voz de títulos según la preferencia del usuario (L-053); cada voz nivelada antes de la mezcla (L-054); −14 LUFS / −1 dBTP.

## 7. Entrega y aprendizaje

Enviar una vista previa para el móvil, con lo que cambió y lo que conviene escuchar. Las correcciones se registran como ERROR y las aprobaciones como ACIERTO (L0). El commit de la habilidad se hace solo tras la aprobación.
