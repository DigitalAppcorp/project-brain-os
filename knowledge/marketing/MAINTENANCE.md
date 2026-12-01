# Mantenimiento del brazo marketero

Creado: **2026-10-23**. Versión del módulo: `v0.1.0`. Owner de decisiones: Product Owner; editor responsable: AI Project Brain con herramientas disponibles.

## Cadencia propuesta
- **Mensual:** revisar *si hay cambios materiales* en Google Ads/conversiones, Meta Ads y CAPI, GA4, SEO/AI Search, TikTok Creative, FTC y California CPPA. Si no cambió nada relevante, registrar `NO_MATERIAL_CHANGE`; no editar documentos solo para subir fecha.
- **Por evento:** revisar inmediatamente antes de campaña en vivo, cambio de API/instrumentación, lanzamiento de producto, nueva legislación/política aplicable, anomalía comercial, nueva evidencia experimental o cambio significativo de fuente.
- **Trimestral:** revisar frameworks de contenido, economía unitaria, retención, playbooks y ejemplos para detectar obsolescencia.

## Procedimiento exacto
1. Auditar `main`, PRs y rama activa del repositorio.
2. Abrir fuentes oficiales y comprobar fecha real/versiones; guardar URL y alcance. Comparar recomendaciones con texto actual, no titular.
3. Clasificar cada hallazgo como `MATERIAL` (cambia una decisión o comprobación), `NO_MATERIAL` (evidencia sin impacto en el playbook), `DUPLICADO` (ya cubierto por baseline o PR identificado) o `UNVERIFIED` (evidencia insuficiente). Usar `NO_MATERIAL_CHANGE` para el ciclo solo si todas las áreas previstas se revisaron y ninguna arrojó cambios materiales nuevos ni quedan comprobaciones sin resolver.
4. Si material: redactar **qué cambió, quién se afecta, evidencia, acción, riesgo y fecha**.
5. Trabajar en rama Git de conocimiento con cambio mínimo; tocar solo documentos relevantes, con PR de revisión. No merge automático ni cambiar campañas/producción.
6. Añadir entrada de revisión a este archivo, y al CHANGELOG raíz solo si representa aprendizaje generalizable.
7. La implementación en un negocio requiere inspección de su repo/datos y autorización separada.
8. Evitar duplicar trabajos si hay PR abierto; verificar SHA/estado antes de editar.

## Registro de revisiones
| Fecha | Tipo | Resultado | Fuente/artefacto |
| --- | --- | --- | --- |
| 2026-10-23 | Baseline | Primer módulo transversal; material verificado en fuentes oficiales, ejemplos y checklists, sin campañas ni datos de negocios | `SOURCES.md`, todos los documentos del módulo |
| 2026-11-01 | MATERIAL (revisión oficial) | Google Ads v26.1, Google Search UGC, propuesta AI training 2027, Meta lifecycle/creativos, TikTok Smart+ y creatividades, California SB 923; sin cambios materiales verificables nuevos en GA4/CAPI/FTC | `SOURCES.md`, `PAID_MEDIA.md`, `SEO_ORGANIC.md`, `COMPLIANCE.md`; fuentes detalladas abajo |

| 2026-12-01 | MATERIAL (revisión oficial) | Actualizaciones de Google Ads, Meta Marketing API, GA4, Search Console y TikTok. Verificación de CAPI y seguimiento regulatorio de FTC y CalPrivacy | [PR #27](https://github.com/DigitalAppcorp/project-brain-os/pull/27), acta de diciembre abajo |

## Acta de revisión oficial — 2026-11-01

**Comparación:** `SOURCES.md` y `MAINTENANCE.md` de main, baseline 2026-10-23, más `PAID_MEDIA.md`, `SEO_ORGANIC.md` y `COMPLIANCE.md`. Se inspeccionaron todos los PRs abiertos del repositorio antes de crear esta rama: ninguno trata el módulo de marketing; no se duplicó trabajo. La revisión solo actualiza documentación.

| Evidencia primaria / fecha | Anterior → nuevo | Alcance y decisión recomendada | Riesgo / estado |
| --- | --- | --- | --- |
| [Google Ads API v26.1](https://developers.google.com/google-ads/api/docs/release-notes), 2026-10-28 | Sin control descrito → priorización de redes y límites por canal en presupuestos elegibles | Auditar elegibilidad/configuración en integraciones Google Ads API; no aplicar cambios automáticos | MATERIAL; depende de tipo de campaña/cuenta; sin breaking changes |
| [Google Search Central UGC](https://developers.google.com/search/updates), 2026-10-26 | SEO genérico → guía específica para URLs compartidas, `noindex` y vigilancia antispam | Plataformas con contenido generado por usuarios: revisar intención de indexación y Search Console | MATERIAL; no aplicar bloqueos indiscriminados |
| [Google AI training control](https://developers.google.com/search/blog/2026/10/ai-training-control), 2026-10-30 | Google-Extended sin propuesta compartida → token común propuesto en robots.txt | Documentar decisión editorial; reevaluar en 2027 antes de usar señal nueva | MATERIAL para planificación; **no disponible todavía** |
| [Meta Advertising Week](https://about.fb.com/ltam/news/2026/10/advertising-week-new-york-2026-nuevas-capacidades-de-ia-para-guiar-campanas-y-llegar-a-los-clientes/), 2026-10-06 | Advantage+ genérico → lifecycle acquisition y video desde imagen; funciones IA con estados distintos | Verificar exclusiones, permisos, revisión de creativos y disponibilidad por cuenta | MATERIAL; omisión del baseline, no anuncio posterior al 23/10 |
| [TikTok Smart+](https://ads.tiktok.com/resources/help/article/how-to-create-a-campaign-in-the-upgraded-smart-experience) y [Recommended Creatives](https://ads.tiktok.com/resources/help/article/about-recommended-creatives-in-tiktok-ads-manager), actualizadas octubre 2026 | Guía creativa 2025 → flujo Smart+ unificado y autorización de refresco de anuncios en la pestaña para web y leads | Verificar cuenta, automatización elegida y consentimiento de cambios antes de publicar | MATERIAL; día exacto y despliegue universal no verificados |
| [CalPrivacy SB 923](https://privacy.ca.gov/2026/09/california-expands-privacy-protections-by-strengthening-deletion-rights/), 2026-09-27, vigencia 2027-01-01 | Checklist CCPA 2026 genérico → supresión ampliada y método online de solicitudes para entidades cubiertas | Revisar aplicabilidad legal y flujos antes de 2027, sin afirmar cobertura de empresas pequeñas | MATERIAL; omisión del baseline, requiere asesoría jurídica si aplica |

**Sin cambio material verificable en esta revisión:** GA4 (eventos/Measurement Protocol), Meta Conversions API (integración/deduplicación) y FTC (publicidad y reseñas). Las fuentes oficiales existentes se mantienen; no se infiere que no existan cambios fuera de lo consultado. Google Ads [migración de conversiones offline a Data Manager API](https://support.google.com/google-ads/answer/14274408) ya figuraba en el baseline y no se vuelve a registrar como novedad.

**Qué NO se verificó:** configuración de cuentas Meta/Google/TikTok, elegibilidad individual de funciones, métricas de campañas, repositorios de negocios, estado de indexación, aplicación jurídica de SB 923 a una empresa concreta, disponibilidad futura del token de IA o auditoría exhaustiva de todos los changelogs. **Acción y límite:** revisión por Product Owner del PR; sin merge, sin modificaciones de campañas, datos personales ni producción.

## Cambios que disparan revisión urgente
- políticas de anuncios/discriminación/consentimiento o nueva obligación legal;
- deprecación API, definición de evento, pérdida de tracking o cumplimiento de datos;
- alteración de campañas automáticas que afecte costes o acceso;
- nuevos hallazgos de retención o de incremento comercial verificables.

## Estándar de calidad del update
Toda actualización debe indicar fuente primaria, fecha, cambio, impacto, decisión recomendada, límites de verificación, riesgos, ruta Git/PR y autorización del Product Owner si aplica. Antes de cerrar una ejecución programada, leer el estado del PR o el commit desde GitHub y comprobar el alcance documental. Si una novedad ya está en un PR abierto o en `main`, referenciarla sin duplicarla. Registrar un bloqueo concreto cuando falte acceso a una fuente o escritura indispensable.

## Acta de revisión oficial — 2026-12-01

**Corte:** 1 de diciembre de 2026. Se compararon los 14 documentos del módulo y sus plantillas, el [baseline inicial](https://github.com/DigitalAppcorp/project-brain-os/tree/9460d58ca1be196e697992a5c6881594f782fc48/knowledge/marketing) y el [PR #26](https://github.com/DigitalAppcorp/project-brain-os/pull/26). Al inicio había siete PRs abiertos. Se verificó por ruta que #4, #6, #11, #12 y #25 no afectaban `knowledge/marketing/`. Se completó el borrador [#27](https://github.com/DigitalAppcorp/project-brain-os/pull/27) sobre el resultado de noviembre. El Product Owner autorizó ambas fusiones sujetas a QA.

| Área y evidencia primaria | Clasificación | Cambio y decisión |
| --- | --- | --- |
| [Google Ads API v26.2](https://developers.google.com/google-ads/api/docs/release-notes), 11 nov. | MATERIAL | La versión menor añade control de texto superpuesto para nuevos anuncios de video adaptables Demand Gen y ajustes estacionales en beta. Revisar automatización creativa y alcance de la beta al evaluar integraciones. |
| [Demand Gen: control de Display](https://developers.google.com/ads/blog/posts/2026/11/display-targeting-changes-in-demand-gen), 9 nov. | MATERIAL | Desde la semana del 1 dic., la selección de Display pasa al grupo de anuncios. Comprobar campos de creación y actualización para integraciones afectadas. |
| [Performance Max: extracción de imágenes](https://developers.google.com/ads/blog/posts/2026/10/upcoming-changes-to-image-extraction-in), 21 oct. | MATERIAL | Omisión previa. Desde el 4 dic., las nuevas campañas permiten extracción por defecto incluso con la opción de cuenta desactivada. Revisar elección explícita y licencias antes de crear campañas. |
| [Google Ads: aprobaciones multipartitas](https://developers.google.com/ads/blog/posts/2026/11/upcoming-changes-to-multi-party), nov. | MATERIAL | La revisión v26.2 añade error específico para solicitudes obsoletas. Google pide revisar integraciones afectadas antes del 7 dic. Conservar la aprobación humana. |
| [Google Data Manager API](https://developers.google.com/ads/blog/posts/2026/11/data-manager-api-now-supports-google), 4 nov. | MATERIAL | A la migración ya registrada se suman conversiones de llamadas y diagnósticos por registro. Verificar resultados por fila después de la recepción del lote. |
| [Meta Marketing API v27.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog/version27.0), 4 nov. | MATERIAL | Cambian campos de Lookalike y catálogos, automatización por dispositivo y de creativos, y opciones de verificación de teléfono para Lead Ads. Añadir preflight de versión y elegibilidad. |
| [Meta Conversions API y deduplicación](https://developers.facebook.com/documentation/ads-commerce/conversions-api/deduplicate-pixel-and-server-events), consultada 1 dic. | MATERIAL (precisión de QA) | Se documenta la equivalencia de IDs y nombres de eventos, y la necesidad de comprobar deduplicación además de recepción. El changelog de Marketing API v27.0 no enumera un cambio de contrato de deduplicación. La página de CAPI consultada no fecha la redirección ni acredita un lanzamiento en noviembre. |
| [GA4: Data Manager y diagnóstico UPD](https://support.google.com/analytics/answer/9164320), 6 y 11 nov. | MATERIAL | Nuevo panel beta y avisos en Administrar y Flujos de datos. Añadir QA cuando la propiedad tenga el diagnóstico o use datos proporcionados por usuarios. |
| [GA4: herramientas para agentes en Firebase](https://support.google.com/analytics/answer/9164320), 18 nov. | NO_MATERIAL | Integración inicial y registro de pantallas para iOS/Android. La taxonomía web y los controles de consentimiento del módulo siguen vigentes. |
| [Search Console: informes generativos](https://developers.google.com/search/blog/2026/12/search-generative-ai-insights), 1 dic. | MATERIAL | Métricas de clics y CTR en Search y Discover, grupos semánticos, cuota de impresiones y vistas de propiedades verificadas. Alinear KPI con cada informe y su disponibilidad. |
| [Search Analytics API](https://developers.google.com/search/blog/2026/11/search-analytics-api-update), 16 nov. | MATERIAL | Filtro de marca para propiedades elegibles, datos multimodales y filtros multi-país/dispositivo en API. Documentar filtros y cobertura al comparar periodos. |
| [Controles de IA en Search](https://developers.google.com/search/docs/fundamentals/gen-ai-controls), 24 nov. | MATERIAL (precisión) | Separar control de visibilidad generativa en Search Console, Google-Extended y rastreo/indexación general. Mantener la señal interoperable como propuesta de 2027. |
| [Search Central: consolidación 404/sitemaps y otros avisos](https://developers.google.com/search/updates), 24 nov.–1 dic. | NO_MATERIAL | La consolidación 404/sitemaps, la sección de ranking y la marca Favorites no cambian los controles del playbook. El parámetro `googsrc=ai-uk` se documenta para tráfico de Reino Unido, fuera de la referencia general del módulo. La [guía de migración CDN](https://developers.google.com/search/blog/2026/11/crawling-cdn) amplía una comprobación técnica ya cubierta. |
| [TikTok: Creative Selection](https://ads.tiktok.com/resources/help/article/about-unified-flow-for-creative-selection), actualizado nov. | MATERIAL | El flujo global de Smart+ permite elegir revisión previa, incorporación automática o desactivación por grupo recomendado. Documentar selección explícita antes de publicar y distinguir la pestaña de octubre de #26. |
| [TikTok: Conversion Insights](https://ads.tiktok.com/resources/help/article/about-attribution-analytics) y [Attribution Source Optimization](https://ads.tiktok.com/resources/help/article/about-attribution-source-optimization?lang=en), actualizados nov. | MATERIAL | Documentar ventanas de atribución y distinguir la fuente de informes de la señal de optimización en apps elegibles. Las comparativas y los controles dependen de disponibilidad. |
| [TikTok Smart+: tráfico pagado y orgánico](https://ads.tiktok.com/resources/blog/new-to-smart-campaign-optimization-for-paid-and-organic-traffic), jun. 2025 | NO_MATERIAL | El centro de ayuda lo destaca de nuevo. El artículo primario lo fecha en junio de 2025, fuera del corte de novedades. |
| [FTC: petición de verificación de anunciantes](https://www.ftc.gov/legal-library/browse/rules/petition-rulemaking-companies-sell-or-distribute-paid-advertising), 18 nov. | NO_MATERIAL | Petición ciudadana sobre distribuidores de publicidad pagada. Mantener en seguimiento regulatorio. La revisión de publicidad, reseñas y testimonios se contrastó con el registro y el eCFR vigente. |
| [CalPrivacy: auditorías DROP](https://privacy.ca.gov/laws-and-regulations/drop-audits/), 13 nov., y [señales de opt-out (OOPS)](https://privacy.ca.gov/laws-and-regulations/oops/), consultada 1 dic. | NO_MATERIAL | DROP está en consulta formal para data brokers hasta el 6 ene. 2027 a las 17:00 del Pacífico. CalPrivacy lista OOPS como actividad preliminar. Ambos expedientes se siguen sin incorporarlos al checklist de obligaciones vigentes. |
| [California SB 923](https://privacy.ca.gov/2026/09/california-expands-privacy-protections-by-strengthening-deletion-rights/), 27 sep., y [Meta Advertising Week](https://about.fb.com/ltam/news/2026/10/advertising-week-new-york-2026-nuevas-capacidades-de-ia-para-guiar-campanas-y-llegar-a-los-clientes/), 6 oct. | DUPLICADO | Ya cubiertos en el PR #26. Se precisó ahí el alcance de SB 923. |
| Anuncios y opciones dependientes de sesión, cuenta o mercado | UNVERIFIED (aplicabilidad) | Se contrastó con documentación pública y changelogs. Quedan fuera de certificación la disponibilidad por cuenta, el efecto sobre campañas reales, la deduplicación en producción y la aplicabilidad jurídica a un negocio concreto. |

La revisión programada de diciembre había terminado con cobertura parcial. Esta acta cierra la revisión documental de las ocho áreas del módulo. Las comprobaciones operativas se documentan como pasos para futuras implementaciones autorizadas.
