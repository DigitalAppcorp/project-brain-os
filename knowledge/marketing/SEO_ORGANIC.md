# SEO, búsqueda asistida por IA, crecimiento orgánico y local

## SEO fundamental y AI Search
Google Search Central indica que las prácticas SEO normales continúan aplicándose a AI Overviews / AI Mode, **sin requisitos especiales para aparecer allí**. Priorizar páginas técnicamente rastreables, estructura clara, contenido útil original, datos correctos de negocio y experiencia real; no vender "fórmulas secretas de GEO".
Contenido para personas: preguntas reales, evidencia propia, experiencia, comparaciones honestas, encabezados descriptivos y mantenimiento genuino. No cambiar fechas artificialmente ni generar cientos de páginas casi iguales por keywords.

## SEO técnico
Cobertura/indexabilidad, canonicals, redirecciones, status codes, sitemap, robots, hreflang si existe multidioma, datos estructurados elegibles y validación, imágenes, Core Web Vitals y móvil. Inspeccionar Search Console para problemas reales, no aplicar checklists sin diagnóstico.

## Novedades oficiales de Search (revisión 2026-11-01)

- **2026-10-26 — contenido generado por usuarios y páginas compartidas.** [Google Search Central](https://developers.google.com/search/docs/monitor-debug/prevent-abuse) recomienda decidir si una URL de contenido compartido debe descubrirse en buscadores o solo abrirse por enlace; aplicar `noindex` o bloqueo de rastreo según el caso, moderación y señales antispam, y vigilar anomalías de indexación en Search Console. En plataformas con perfiles, publicaciones o páginas compartibles, auditar la intención de indexación **antes de implementar cambios**. Evitar bloquear el rastreo de páginas donde se necesite que Google vea un `noindex`; elegir la técnica correcta por URL.
- **2026-10-30 — control compartido para entrenamiento IA.** [Google](https://developers.google.com/search/blog/2026/10/ai-training-control) anunció una propuesta de señal interoperable en `robots.txt` para preferencias de entrenamiento de IA, con soporte **previsto para 2027**. **No está desplegada como requisito actual**. El control `Google-Extended` continúa; una autorización explícita de Google-Extended puede afectar elegibilidad de aparición mediante grounding en Gemini Apps. Distinguir preferencias de entrenamiento, rastreo de búsqueda y visibilidad en respuestas de IA. No modificar robots.txt sin política editorial y revisión de estado de implementación.

## SEO comercial
Mapear búsqueda → intención → página → prueba → CTA. Agrupar por tema, no saturar términos. Aclarar ciudad/área de servicio real. Cada página debe responder y convertir sin prometer ubicaciones inexistentes.

## Presencia local
Si es aplicable: Google Business Profile con categoría, servicio, área, horarios, fotografías reales, información consistente, reseñas auténticas y respuestas. Cumplir elegibilidad del proveedor; no inventar sucursales ni pagar por reseñas positivas. Considerar alianzas y directorios con reputación/legitimidad.

## Contenido y comunidad
- Diseñar pilares: problemas, demostraciones, prueba, educación, comparaciones, cultura y experiencia del cliente.
- Elegir canal según hábitos de audiencia; ritmo sostenible > volumen no mantenible.
- Reusar conceptos adaptados a formatos; evitar copia ciega entre plataformas.
- Construir distribución: partners, newsletters consentidas, referidos, comunidad local, branded search.
- Separar señales de comunidad (participación, retorno) de compras o nuevos usuarios externos.

## Métricas
Consultas no marcarias, páginas indexadas útiles, tráfico orgánico calificado, clics en negocio/perfil, llamadas válidas, leads calificados, conversiones y coste operacional del contenido. Evitar valorar solo rankings o tráfico bruto.

## Fuentes a revisar
[Google SEO Starter](https://developers.google.com/search/docs/fundamentals/seo-starter-guide), [Helpful Content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content), [AI Features](https://developers.google.com/search/docs/appearance/ai-features).

## Medición de búsqueda generativa — 2026-12-01
Fuente oficial: https://developers.google.com/search/blog/2026/12/search-generative-ai-insights (publicación y consulta 2026-12-01). Antes: recomendaciones SEO generales y medición sin desglose de IA explícito en el playbook. Ahora: cuando esté disponible en Search Console, registrar clics, impresiones y CTR de superficies generativas; analizar grupos semánticos y cuota de impresiones por intervalos, no como valores exactos. Revisar propiedades sociales/video y grupos de propiedades elegibles. No sumar métricas solapadas ni inferir ventas, causalidad o disponibilidad por cuenta; contrastar con conversiones propias. No modificar sitios ni campañas. La documentación del 24 y 27 de noviembre queda como referencia técnica para controles de IA y tratamiento de 404/sitemaps: https://developers.google.com/search/updates; no implica por sí sola un cambio de ranking.
