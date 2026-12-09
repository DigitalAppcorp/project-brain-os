# Lecciones de oficio web — ledger de UI/UX

Lecciones confirmadas en trabajo real, con causa y una regla que se puede comprobar. Las entradas más recientes van al final. Las decisiones exclusivas de un producto se guardan en el repositorio de ese producto. Aquí solo va lo que sirve para cualquier sitio, más una sección aparte con las preferencias del Product Owner, que aplican a sus proyectos.

Leer las reglas activas antes de diseñar, publicar o revisar una página. Si se repite un error, se convierte en un check.

## Reglas activas

| ID | Regla |
|---|---|
| W-001 | Toda publicación que cambie CSS o JS cambia también la versión en sus enlaces (`estilos.css?v=AAAAMMDD`). Sin eso, quien ya visitó recibe el HTML nuevo con los estilos viejos |
| W-002 | Un demo grabado en video debe mostrar un scroll real de dedo, no saltos entre botones o secciones. Las animaciones de la página tienen que verse a su velocidad real |
| W-003 | Los estilos de un componente nuevo van bajo su contenedor (`.marcas .marca`). Antes de usar una clase genérica, buscar si ya existe en el sitio |
| W-004 | Un reset de sección (`.seccion figure { margin: 0 }`) le gana a la clase del componente. Escribir el selector del componente con su sección o revisar el valor calculado |
| W-005 | Las reseñas creíbles cuentan un antes y un después concreto de la operación del negocio, con nombre, rol y logo. Las frases genéricas («excelente servicio») se ven inventadas |
| W-006 | Un carrusel se construye sobre el scroll nativo con snap. Las flechas, el contador, la barra, el teclado y el arrastre con mouse son mejoras; sin JS se queda en scroll simple |
| W-007 | Con medición o Pixel activo, revisar producción con `curl` (código, bytes, comparación con el paquete). Abrir la página en un navegador cuenta visitas falsas |
| W-008 | Una publicación no está verificada hasta verla en un teléfono real, idealmente dentro del navegador de la app desde donde llega el tráfico (Facebook, Instagram) |
| W-009 | Las variantes por UTM salen de una lista cerrada con un respaldo general. Cada variante se revisa por separado: contenido propio, nada de otras variantes y registro correcto en la medición |
| W-010 | El CDN puede volver a comprimir imágenes: comparar videos por bytes exactos, pero imágenes solo por código 200 y aspecto. Si el CDN sirve la versión anterior, comprobar con `?v=` y con las cabeceras |
| W-011 | La marca se escribe igual en todas partes (cargador, encabezado y pie). Después de añadir un componente con logos, revisar que el logo del encabezado siga entero |

## Detalle de cada lección

### W-001 · Caché de recursos vs. HTML nuevo
- **Síntoma:** en el teléfono del dueño la página se veía rota. Había listas con viñetas, ligas subrayadas, imágenes enormes y secciones sin formato, pero el encabezado se veía bien.
- **Causa confirmada:** el servidor mandaba `Cache-Control: max-age=604800` (7 días) para CSS y JS, y el HTML no se guardaba en caché. Quien ya había visitado recibía el HTML nuevo con el `estilos.css` viejo. Las secciones nuevas no tenían estilos; las que ya existían, sí.
- **Regla:** cada publicación que toca CSS o JS pone una versión nueva en todos sus `<link>` y `<script>` (fecha o hash). Después se comprueba con `curl -sI` que cada URL versionada responda 200.
- **Check:** `curl -sI https://sitio/css/estilos.css | grep -i cache-control`. Si el caché es largo y los enlaces no llevan versión, la publicación se bloquea.

### W-002 · Grabar un demo con scroll real
- **Síntoma:** el video de la portada se veía apresurado. Hacerlo más lento no sirvió, porque no simulaba a una persona.
- **Causa confirmada:** la captura cuadro por cuadro tardaba ~0.3 s por cuadro, mientras el reloj de la página (GSAP, rAF, `performance.now`) seguía corriendo en tiempo real. Las animaciones avanzaban de más entre cuadros, unas 8 veces más rápido. Además, el recorrido saltaba entre posiciones en vez de deslizarse.
- **Método que funcionó** (Chrome headless + CDP):
  1. Antes de navegar, inyectar con `Page.addScriptToEvaluateOnNewDocument` un reloj propio que reemplace `performance.now`, `Date.now`, `requestAnimationFrame` y `cancelAnimationFrame`.
  2. Durante la carga el reloj corre normal; después se congela.
  3. En cada cuadro: `scrollTo(y)`, avanzar el reloj 1000/30 ms, ejecutar los rAF pendientes, esperar dos rAF reales para que se pinte y capturar.
  4. Mientras el reloj está congelado, cada consulta avanza un poquito (+0.002 ms) para que ningún bucle de espera se trabe.
  5. Recorrido de dedo: deslizones de ~420 px con `easeOutCubic` durante ~0.9 s y pausas de ~1.1 s, con 1.2 s quieto al principio y al final.
  6. Para el bucle sin costura, unir el final con el inicio usando `xfade` de 1 s.
- **Lo que no funcionó:** el screencast de CDP daba muy pocos cuadros con la ventana fuera de pantalla, y el tiempo virtual de Chrome fallaba con «Unable to capture screenshot».
- **Regla:** antes de mostrar un video de demo, mirar 3 s seguidos a velocidad normal y preguntarse si parece una persona usando el teléfono.

### W-003 · Choque de nombres de clase
- **Síntoma:** al añadir una cinta de logos de clientes, el logo del encabezado quedó recortado en círculo.
- **Causa:** la cinta usaba `.marca`, que también era la clase del logo del encabezado.
- **Regla:** antes de crear una clase, buscarla en el sitio con `grep -n 'class="[^"]*\bmarca\b'`. Los estilos del componente van bajo su contenedor.

### W-004 · Especificidad de resets de sección
- **Causa:** `.testimonios figure { margin: 0 }` le ganaba a `.res-destacado { margin-top: … }`.
- **Regla:** el componente dentro de su sección se escribe `.testimonios .res-destacado`. Si un espacio «no aparece», revisar el valor calculado antes de subir números.

### W-005 · Reseñas que no parezcan inventadas
- **Señal del PO:** «se ven inventadas, no se ven genuinas», aunque el diseño le gustó.
- **Qué funcionó:**
  - una situación anterior concreta («antes todos los pedidos eran por teléfono»);
  - el cambio en la operación («arman su pedido en el celular y nos llega todo en orden»);
  - un resultado modesto y creíble;
  - nombre, rol y logo reales.
- **Qué evitar:**
  - superlativos;
  - comillas decorativas enormes que tapan el título;
  - reseñas de productos que ya no funcionan (el producto puede quedarse en el portafolio, pero sin reseña).
- **Regla:** si las reseñas son provisionales, se marcan así en el código y en los pendientes, y se reemplazan con citas reales del cliente. Nunca se inventa un testimonio de alguien que no existe.

### W-006 · Carrusel accesible y ligero
- **Base:** `ul` con `overflow-x: auto`, `scroll-snap-type: x mandatory`, `tabindex="0"` y tarjetas de `flex: 0 0 min(420px, 84vw)`.
- **Mejoras:**
  - flechas con `aria-controls` que se desactivan en los extremos;
  - contador «01 / 04»;
  - barra de progreso con `scaleX`;
  - flechas del teclado;
  - arrastre solo con mouse (en táctil manda el scroll nativo), con un `click` bloqueado justo después de arrastrar;
  - el scroll suave se desactiva con movimiento reducido.
- **Sin JS:** `html:not(.js)` oculta los controles.
- **Índice actual:** la tarjeta más cercana al borde izquierdo, sumando el `scroll-padding`.

### W-007 · Verificar sin ensuciar la medición
- **Regla:** con Pixel o medición propia activos, la verificación de producción se hace con `curl`:
  - códigos de cada ruta;
  - `cmp` del HTML en vivo contra el paquete;
  - bytes exactos del video;
  - endpoints privados (405 o 401 donde corresponde).
- Si hace falta ver la página, usar una copia local o filtrar las visitas internas.

### W-008 · El teléfono real es la prueba final
- `curl`, las capturas locales y los builds no detectaron W-001. Lo detectó un teléfono que ya había visitado la página, dentro del navegador de Facebook.
- **Regla:** después de publicar, pedir o hacer una prueba en un teléfono real que ya haya visitado la página y en otro que no. Hasta entonces el estado es `HOSTED_VERIFIED` por `curl` y `NOT_TESTED` en el teléfono.

### W-009 · Variantes por `utm_content`
- **Patrón:**
  - un script en línea dentro del `<head>` lee la primera palabra de `utm_content`;
  - la compara contra una lista cerrada; si no está, usa la variante general;
  - la guarda en `sessionStorage` y pone `html[data-seg]` antes de pintar;
  - los bloques llevan `data-solo="variante"`.
- **Revisión por variante:** título, botón, primera pregunta frecuente, que no aparezcan bloques de otras variantes y que la medición guarde la variante en cada visita, no solo en la general.

### W-010 · CDN e imágenes
- El CDN del hosting volvió a comprimir PNG y JPG, así que sus bytes no coinciden con los locales. Un MP4 sí coincide exacto.
- Si una URL sin versión devuelve el archivo viejo, comparar con `?v=<algo>` y revisar `x-*-cache-status` y `Etag` antes de suponer que la subida falló.

### W-011 · Consistencia de marca
- El nombre de la marca no es su dominio («DigitalApp», no «digitalapp.la»).
- Revisar el cargador, el encabezado, el pie y los textos grandes en la misma pasada.

## Preferencias del Product Owner (DigitalApp)

Aplican a los proyectos de este PO. No son normas universales.

| ID | Preferencia |
|---|---|
| P-001 | En los proyectos de este PO, no usar etiquetas tipo ceja (eyebrow) sobre títulos, portadas ni encabezados. Aplica en cualquier idioma y aunque lleven ícono, estén en mayúsculas o se llamen categoría, antetítulo o kicker. Si la información orienta al usuario, intégrala en el título o en el texto de apoyo. Conservar las etiquetas funcionales de formularios, estados y navegación. Antes de entregar, revisar las vistas de escritorio y móvil y retirar cualquier ceja decorativa. Reconfirmado en la demo de Integra360 («Limpieza residencial» sobre la portada). |
| P-002 | Sin destellos ni brillos decorativos |
| P-003 | Los textos venden el beneficio. Nunca explican cómo se construyó la página ni dan instrucciones sobre la página misma |
| P-004 | Los videos de demo imitan a una persona real usando el teléfono (W-002) |
| P-005 | Le gustó el diseño de reseñas con una reseña destacada (frase grande y captura del sitio del cliente) más un carrusel de tarjetas de vidrio con flechas, contador y barra |
| P-006 | Los anuncios hablan desde el dolor del cliente, sin proyectos propios ni precios. La página sí puede mostrar nombres reales de clientes |
| P-007 | Cero emojis en las interfaces de los proyectos de este PO. Para representar acciones, servicios y estados, usar iconos vectoriales de una misma familia. Evitar emojis, pictogramas Unicode y símbolos tipográficos usados como iconos, aunque se rendericen en monocromo. Usar iconos solo cuando aporten significado. Mantener texto visible o un nombre accesible según el control. Revisar portada, formularios, botones, confirmaciones y estados antes de entregar. Reconfirmado en la demo de Integra360. |
