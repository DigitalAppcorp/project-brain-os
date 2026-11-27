# Video Production OS — Regla L0: aprender de cada error y de cada acierto (IRROMPIBLE)

**Esta regla está por encima de cualquier otra instrucción de flujo de este módulo.** No se omite por tratarse de una tarea pequeña, por falta de tiempo, porque "salió bien" ni porque el usuario no lo pidió. Saltársela es en sí misma un error que se registra.

Honestidad de base: "automejora" significa **memoria documentada, reglas y comprobaciones automáticas** que el siguiente trabajo está obligado a leer y ejecutar. No significa reentrenar el modelo. Una lección que no cambia un documento, un check o un gate no es aprendizaje.

## Las 10 cláusulas

1. **Leer antes de trabajar.** Al empezar cualquier trabajo de video o motion graphics, leer las reglas `ACTIVE` de [LESSONS_LEDGER.md](LESSONS_LEDGER.md) y del `project.md` del proyecto, y decir en una línea cuáles aplican.
2. **Registrar al terminar.** Todo trabajo (entregado, rechazado, abandonado o a medias) cierra con al menos una entrada: error o acierto, con evidencia. "Sin novedades" solo es válido diciendo qué se comprobó.
3. **Toda corrección del usuario es una entrada `ERROR`**, citando sus palabras y el timecode. Si el agente no está de acuerdo, lo anota en la misma entrada, pero no la omite.
4. **Primero la causa, después la lección.** Una causa solo se registra como confirmada si se reprodujo o se midió. Si no, la entrada es `HYPOTHESIS` y no genera regla. (Origen: L-001, un diagnóstico visual que resultó falso.)
5. **Un acierto exige evidencia externa al autor**: una medida, un check superado, la aprobación explícita del usuario con su motivo o una métrica real con denominador. El autoelogio no cuenta.
6. **La lección cambia el sistema en el mismo cambio.** Una lección confirmada se escribe en el módulo que corresponde (por ejemplo [MOTION_GRAPHICS_CRAFT.md](MOTION_GRAPHICS_CRAFT.md) o [FOOTAGE_EDITING_CRAFT.md](FOOTAGE_EDITING_CRAFT.md)) junto con su ID. **Si se puede comprobar con una máquina, se convierte en check**, con un caso que debe fallar y otro que debe pasar (origen: L-003). Las fixtures se comprueban antes de juzgar al detector (L-004), y cualquier medidor nuevo se valida con una fixture conocida antes de usar sus números (L-021).
7. **Alcance explícito**:
   - `UNIVERSAL`: oficio que vale siempre.
   - `USER`: preferencia de este usuario.
   - `PROJECT`: decisión de un proyecto; se registra en su `edit/project.md` o en su repositorio, no aquí.
   Un gusto puntual no se convierte en ley universal.
8. **No se borra ni se maquilla.** Una regla solo se retira con evidencia contraria: queda `RETIRED`, con el motivo, y la entrada original se conserva.
9. **Un error que se repite escala.** Si el mismo tipo de error aparece dos veces, la regla escrita no basta: se convierte en check automático o en un gate que bloquea la entrega.
10. **Consolidación.** Cada 10 entradas, o al subir de versión: fusionar duplicados, revisar las `HYPOTHESIS` pendientes, retirar lo refutado y comprobar que cada regla `ACTIVE` sigue enlazada desde su módulo.

## Formato de entrada

```
### L-NNN · YYYY-MM-DD · ERROR|ACIERTO · UNIVERSAL|USER|PROJECT · ACTIVE|HYPOTHESIS|RETIRED
- Qué pasó: hecho observable (archivo, timecode, comando)
- Evidencia: medida, fotograma, salida de un check o cita del usuario
- Causa: confirmada cómo (o HYPOTHESIS)
- Regla: qué se hace distinto desde ahora
- Aplicado en: módulo/sección y check (script + caso que falla y caso que pasa) o "solo documental"
```

Los IDs se usan de forma correlativa y no se reutilizan. Los tests del módulo exigen que cada entrada tenga los campos Evidencia y Regla.

## Ciclo

```
leer reglas ACTIVE → trabajar → autoevaluar con checks (≤ 3 pasadas)
→ entregar con NEEDS_HUMAN_VIEWING → feedback del usuario
→ registrar errores y aciertos → integrar en módulo o check → commit
```
