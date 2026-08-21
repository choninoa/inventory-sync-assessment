# Version en espanol de las respuestas. Cada bloque ("q", ...) es el enunciado
# original de la prueba; debajo va la respuesta.

CANDIDATE = "Benediorkis Noa"

CONTENT = [
    ("h1", "Parte A &mdash; Criterio t&eacute;cnico"),

    ("h2", "A1. Webhooks sin entrega exactly-once"),
    ("q", "Tienes un endpoint REST que recibe webhooks de un proveedor externo. El proveedor no "
          "garantiza entrega exactly-once: el mismo evento puede llegar dos o tres veces. "
          "&iquest;C&oacute;mo te aseguras de que el efecto se aplique una sola vez? Nombra la estrategia "
          "y d&oacute;nde la implementar&iacute;as."),
    ("p", "<b>Idempotencia con el <font face='Courier'>eventId</font> del proveedor como clave, garantizada "
          "por una restricci&oacute;n de unicidad en el punto donde se aplica el efecto.</b> Dos capas:"),
    ("b", "<b>En el borde:</b> encolar con <font face='Courier'>jobId = eventId</font>. BullMQ ignora el "
          "<font face='Courier'>add()</font> duplicado. Es barato, pero no es la garant&iacute;a: el id se "
          "libera cuando el job se limpia."),
    ("b", "<b>En el efecto:</b> la escritura misma es idempotente. O un &iacute;ndice &uacute;nico sobre "
          "<font face='Courier'>eventId</font> escrito en la misma operaci&oacute;n que el efecto de negocio, "
          "o una actualizaci&oacute;n condicional guardada por versi&oacute;n &mdash; que es lo que hace este "
          "servicio (B4)."),
    ("p", "<b>No</b> en un <font face='Courier'>Set</font> en memoria ni en un "
          "<font face='Courier'>GET</font>-y-luego-<font face='Courier'>SET</font> contra Redis: no es "
          "duradero, no se comparte entre r&eacute;plicas y es check-then-act. La comprobaci&oacute;n de "
          "unicidad y el efecto tienen que ser la misma operaci&oacute;n at&oacute;mica."),

    ("h2", "A2. Guard vs Interceptor vs Middleware"),
    ("q", "En NestJS, &iquest;cu&aacute;l es la diferencia entre un Guard, un Interceptor y un Middleware? "
          "Da un caso de uso real de cada uno."),
    ("table", [
        ["", "Qu&eacute; es", "Caso de uso"],
        ["Middleware", "Corre antes del enrutado. Express puro (req/res/next), sin ExecutionContext; no sabe "
                       "qu&eacute; handler se va a ejecutar.",
                       "Correlation id; capturar el raw body para verificar el HMAC del webhook sobre los bytes "
                       "exactos que se firmaron; helmet/CORS."],
        ["Guard", "Un booleano: &iquest;puede continuar esta petici&oacute;n? Tiene ExecutionContext + Reflector, "
                  "as&iacute; que puede leer metadata de la ruta como @Roles(). Rechaza con 403.",
                  "AuthN/AuthZ. Aqu&iacute;, la verificaci&oacute;n del HMAC en la ruta del webhook."],
        ["Interceptor", "Envuelve la llamada al handler y ve los dos lados a trav&eacute;s de un stream RxJS.",
                        "Envoltorio de respuesta, timeouts, cacheo, m&eacute;tricas de latencia."],
    ]),
    ("p", "<b>Orden:</b> middleware &rarr; guards &rarr; interceptors (antes) &rarr; pipes &rarr; handler &rarr; "
          "interceptors (despu&eacute;s) &rarr; filters."),
    ("p", "<b>Regla pr&aacute;ctica:</b> si hay que rechazar &rarr; Guard. Si hay que tocar o medir la respuesta "
          "&rarr; Interceptor. Si es fontaner&iacute;a de transporte que no deber&iacute;a saber que Nest existe "
          "&rarr; Middleware."),

    ("h2", "A3. Embeber o referenciar en MongoDB"),
    ("q", "Est&aacute;s modelando una colecci&oacute;n <font face='Courier'>orders</font> y una colecci&oacute;n "
          "<font face='Courier'>customers</font> en MongoDB. &iquest;Cu&aacute;ndo embeber&iacute;as el cliente "
          "dentro del pedido y cu&aacute;ndo lo referenciar&iacute;as? &iquest;Qu&eacute; te har&iacute;a cambiar "
          "de opini&oacute;n?"),
    ("p", "<b>Embeber</b> cuando el dato se lee junto a su padre, est&aacute; acotado y quieres una foto del "
          "momento. <b>Referenciar</b> cuando la entidad es compartida, mutable, no acotada, o se consulta por "
          "s&iacute; sola."),
    ("p", "<b>Pedidos y clientes: las dos cosas.</b> Mantener <font face='Courier'>customerId</font> como "
          "referencia y embeber una copia congelada de lo que el pedido necesita (nombre, direcci&oacute;n, NIF). "
          "Un pedido es un registro hist&oacute;rico: si el cliente se muda, las facturas del a&ntilde;o pasado no "
          "pueden cambiar de direcci&oacute;n. La duplicaci&oacute;n aqu&iacute; es correcci&oacute;n, no cach&eacute;."),
    ("p", "<b>Qu&eacute; me har&iacute;a cambiar de opini&oacute;n:</b>"),
    ("b", "Las lecturas necesitan de verdad el cliente vivo &rarr; solo referencia."),
    ("b", "El documento del cliente es grande o cambia a menudo &rarr; no embeberlo."),
    ("b", "Cualquier cosa no acotada (pedidos dentro del cliente) &rarr; nunca; l&iacute;mite de 16&nbsp;MB y cada "
          "escritura reescribe el array."),
    ("b", "&ldquo;Pedidos por cliente&rdquo; va lento &rarr; &iacute;ndice sobre "
          "<font face='Courier'>customerId</font>, no un cambio de forma."),

    ("h2", "A4. Un job de Bull que falla de forma intermitente por un 503"),
    ("q", "Un job de Bull falla de forma intermitente porque un servicio externo devuelve 503. &iquest;C&oacute;mo "
          "lo configuras para que no se pierda trabajo y no se sature al proveedor?"),
    ("b", "<font face='Courier'>attempts: 8</font> con <b>backoff exponencial m&aacute;s jitter completo</b>. El "
          "jitter es lo importante: sin &eacute;l, todos los jobs que fallaron durante la misma ca&iacute;da "
          "reintentan a la vez y tumban al proveedor otra vez justo cuando se recupera."),
    ("b", "<b>Limiter en el worker</b> <font face='Courier'>{ max: 10, duration: 1000 }</font>, aplicado en Redis "
          "para que valga entre todas las r&eacute;plicas y no por proceso."),
    ("b", "<b>429 &rarr; <font face='Courier'>worker.rateLimit(retryAfter)</font> + "
          "<font face='Courier'>Worker.RateLimitError()</font></b>: pausa el worker y reencola sin consumir un "
          "intento. Reintentar solo ese job quemar&iacute;a sus intentos mientras los dem&aacute;s siguen "
          "golpeando."),
    ("b", "<b>4xx permanente &rarr; <font face='Courier'>UnrecoverableError</font></b>, directo a la DLQ. Un 404 "
          "va a seguir siendo 404 dentro de ocho reintentos."),
    ("b", "<b><font face='Courier'>removeOnFail: false</font> + una dead-letter queue</b>, para conservar los jobs "
          "agotados con su motivo de fallo y poder reprocesarlos."),
    ("p", "No se pierde nada: los jobs viven en Redis y solo se borran al completarse, y un job cuyo worker muri&oacute; "
          "pierde el lock y se vuelve a entregar. Para una ca&iacute;da de minutos, a&ntilde;adir un circuit breaker "
          "&mdash; la cola ya es el b&uacute;fer, as&iacute; que parar no cuesta nada."),

    ("h2", "A5. OAuth2 vs JWT"),
    ("q", "&iquest;Cu&aacute;l es la diferencia entre OAuth2 y JWT? &iquest;Es un JWT un mecanismo de "
          "autenticaci&oacute;n o de autorizaci&oacute;n? &iquest;D&oacute;nde guardar&iacute;as el refresh token "
          "en un cliente web, y por qu&eacute;?"),
    ("p", "<b>No son alternativas.</b> OAuth2 es un protocolo de autorizaci&oacute;n delegada (flujos, grants, "
          "endpoints de token). JWT es un formato de token (claims firmados). OAuth2 puede emitir tokens opacos, y "
          "hay JWTs fuera de OAuth2."),
    ("p", "<b>Autorizaci&oacute;n.</b> El API valida el token para decidir qu&eacute; puede hacer quien llama; la "
          "autenticaci&oacute;n es el evento anterior que lo emiti&oacute;. El matiz que conviene mantener: un "
          "<font face='Courier'>id_token</font> de OIDC tambi&eacute;n es un JWT y ese s&iacute; transporta "
          "autenticaci&oacute;n, as&iacute; que lo preciso es afirmarlo del access token, no de los JWT en general."),
    ("p", "<b>Refresh token en un cliente web</b>, de mejor a peor:"),
    ("b", "<b>BFF</b> &mdash; el token nunca llega al navegador."),
    ("b", "<b>Cookie httpOnly + Secure + SameSite</b> acotada a la ruta de refresh, con protecci&oacute;n CSRF, "
          "rotaci&oacute;n y detecci&oacute;n de reuso."),
    ("b", "Access token en memoria, con TTL corto."),
    ("p", "<b>Nunca en localStorage.</b> XSS es la amenaza realista y localStorage no tiene ninguna defensa contra "
          "ella; httpOnly al menos quita el acceso de lectura desde JavaScript, y la rotaci&oacute;n acota el "
          "da&ntilde;o si aun as&iacute; se filtra."),

    ("h2", "A6. p50 = 40&nbsp;ms, p99 = 3&nbsp;s"),
    ("q", "Tu API responde en 40&nbsp;ms de media, pero el percentil 99 es de 3 segundos. &iquest;Por d&oacute;nde "
          "empiezas a mirar? Nombra tres hip&oacute;tesis concretas y c&oacute;mo descartar&iacute;as cada una."),
    ("p", "La forma ya dice que el camino de c&oacute;digo no es lento: una cola de 75&times; es encolamiento o un "
          "subconjunto concreto de peticiones. Empiezo por trazas de peticiones lentas reales y desgloso la "
          "latencia por ruta, tenant y tama&ntilde;o de payload; nunca por medias."),
    ("b", "<b>H1 &mdash; Saturaci&oacute;n de pool</b> (pool de Mongo, agente HTTP). La petici&oacute;n espera, no "
          "trabaja. <i>Descartar:</i> medir el tiempo dentro del pool y cruzar el p99 con la concurrencia; si el "
          "tramo de trabajo sigue en 40&nbsp;ms mientras el total es 3&nbsp;s, es cola. Confirmar subiendo "
          "<font face='Courier'>maxPoolSize</font> en un canary."),
    ("b", "<b>H2 &mdash; Bloqueo del event loop.</b> Un solo tramo s&iacute;ncrono de CPU (JSON grande, bcrypt, "
          "regex mala) congela todas las peticiones en vuelo, que es exactamente la firma de &ldquo;casi todas "
          "bien, algunas fatal&rdquo;. <i>Descartar:</i> <font face='Courier'>monitorEventLoopDelay</font> m&aacute;s "
          "profiling; si el p99 del lag sigue al p99 de la petici&oacute;n, es eso. Las pausas de GC se ven igual."),
    ("b", "<b>H3 &mdash; Un camino que solo toman algunas peticiones:</b> un &iacute;ndice que falta y solo duele "
          "en tenants grandes, una cach&eacute; fr&iacute;a, un N+1 que escala con el tama&ntilde;o del resultado, "
          "una llamada aguas abajo sin timeout. <i>Descartar:</i> histogramas por dependencia, tracing sobre los "
          "ejemplares lentos, slow-query log de Mongo y <font face='Courier'>explain()</font>."),
    ("p", "Sea cual sea la causa: poner timeouts en toda llamada saliente. Un error r&aacute;pido y expl&iacute;cito "
          "es mejor que un secuestro de 3 segundos."),

    ("pagebreak", ""),
    ("h1", "Parte B &mdash; Servicio de sincronizaci&oacute;n de inventario"),
    ("q", "Necesitas construir un servicio de sincronizaci&oacute;n de inventario:<br/>"
          "&bull; Un proveedor externo env&iacute;a <b>webhooks</b> cada vez que cambia el stock de un producto.<br/>"
          "&bull; Cada webhook dispara una llamada a la API del proveedor para obtener el detalle completo del "
          "producto.<br/>"
          "&bull; El proveedor tiene un <b>l&iacute;mite de 10 peticiones por segundo</b> y a veces tarda hasta 8 "
          "segundos en responder.<br/>"
          "&bull; El stock actualizado se guarda en <b>MongoDB</b> y se expone por una API interna que consumen 3 "
          "equipos.<br/>"
          "&bull; Los picos llegan a <b>50.000 webhooks en 10 minutos</b>."),

    ("h2", "B1. Arquitectura de componentes"),
    ("q", "Describe la arquitectura de componentes: qu&eacute; recibe el webhook, qu&eacute; lo procesa, qu&eacute; "
          "lo persiste."),
    ("code",
     "proveedor --webhook--> [ Receptor ]  --encola-->  ( Redis / BullMQ )\n"
     "                           |                             |\n"
     "                        202 rapido                  [ Workers ]  --GET detalle-->  API proveedor\n"
     "                                                         |\n"
     "                                              escritura condicional\n"
     "                                                         v\n"
     "                                                   ( MongoDB )  <--lee--  [ API interna ]  --> 3 equipos"),
    ("b", "<b>Receptor:</b> verifica el HMAC, valida el DTO, encola con "
          "<font face='Courier'>jobId = eventId</font> y devuelve <b>202</b>. Ni llamada al proveedor ni escritura. "
          "El pico es 50.000 / 600&nbsp;s &asymp; <b>83 webhooks/s</b>: trivial de aceptar, imposible de procesar "
          "en l&iacute;nea contra una API limitada a 10&nbsp;req/s."),
    ("b", "<b>Cola</b> (BullMQ sobre Redis, con AOF): b&uacute;fer, reintentos, rate limit y durabilidad en un solo "
          "componente."),
    ("b", "<b>Workers</b>, desplegados aparte: concurrencia &asymp;&nbsp;80, limiter a 10/s. Por job, buscar el "
          "detalle y hacer una escritura condicional."),
    ("b", "<b>MongoDB</b> <font face='Courier'>products</font>: &iacute;ndice &uacute;nico sobre "
          "<font face='Courier'>sku</font>, &iacute;ndice sobre <font face='Courier'>providerUpdatedAt</font>."),
    ("b", "<b>API interna</b>: solo lee Mongo, en su propio proceso. Una tormenta de webhooks no puede degradar a "
          "los tres equipos."),
    ("note", "Conviene decirlo en voz alta: 10&nbsp;req/s de salida contra 83&nbsp;webhooks/s de entrada significa "
             "que el backlog crece hasta ~45k y tarda ~75 minutos en drenar tras el pico. Ninguna arquitectura "
             "arregla esa proporci&oacute;n. La soluci&oacute;n real es colapsar por SKU: si esos 50k eventos cubren "
             "8k productos distintos, solo el &uacute;ltimo evento pendiente de cada SKU necesita una llamada y el "
             "drenaje baja a ~13 minutos. Si no, publicar el lag como SLO y negociar un endpoint masivo."),

    ("h2", "B2. Respetar el rate limit sin perder eventos"),
    ("q", "&iquest;C&oacute;mo respetas el rate limit sin descartar eventos?"),
    ("b", "El limiter se aplica <b>en Redis</b>, as&iacute; que es global: a&ntilde;adir r&eacute;plicas suma "
          "concurrencia, no throughput. Un limiter por proceso se equivoca justo en esto."),
    ("b", "<b>La concurrencia sale de la ley de Little:</b> 10&nbsp;req/s &times; 8&nbsp;s = <b>80 llamadas en "
          "vuelo</b> solo para mantener la cuota ocupada. Con concurrencia 10 y respuestas de 8 segundos "
          "usar&iacute;amos 1,25&nbsp;req/s de un presupuesto de 10."),
    ("b", "<b>No se descarta nada.</b> Los eventos sobrantes esperan en Redis. La contrapresi&oacute;n se manifiesta "
          "como retraso, nunca como p&eacute;rdida."),
    ("b", "Los 429 pausan el worker durante <font face='Courier'>Retry-After</font>; un timeout de 10 segundos evita "
          "que una llamada colgada ocupe un hueco de concurrencia para siempre."),

    ("h2", "B3. Ca&iacute;da con 20.000 eventos en cola"),
    ("q", "&iquest;Qu&eacute; pasa si el servicio se cae con 20.000 eventos encolados?"),
    ("p", "<b>No se pierde nada; los workers retoman al reiniciar.</b>"),
    ("b", "Redis con <font face='Courier'>appendonly yes</font> / <font face='Courier'>appendfsync everysec</font> "
          "&mdash; ventana de p&eacute;rdida acotada a ~1&nbsp;s de webhooks aceptados."),
    ("b", "<font face='Courier'>maxmemory-policy noeviction</font>: un Redis lleno debe rechazar jobs nuevos, no "
          "expulsar los encolados. Un 503 al proveedor hace que reenv&iacute;e el webhook; una expulsi&oacute;n es "
          "p&eacute;rdida silenciosa."),
    ("b", "Los jobs solo se borran al completarse; lo que estuviera <font face='Courier'>active</font> cuando "
          "muri&oacute; el proceso pierde el lock y se recoge como stalled."),
    ("b", "Reprocesar es seguro porque el procesamiento es idempotente (A1 + B4). Eso es lo que hace aceptable el "
          "at-least-once."),
    ("b", "<font face='Courier'>enableShutdownHooks()</font> para que SIGTERM drene los jobs en vuelo en un deploy "
          "normal."),

    ("h2", "B4. Dos webhooks con 100&nbsp;ms de diferencia"),
    ("q", "Si llegan dos webhooks del mismo producto con 100&nbsp;ms de diferencia, &iquest;cu&aacute;l gana? "
          "&iquest;C&oacute;mo lo garantizas?"),
    ("p", "<b>Gana el que tiene el timestamp del proveedor m&aacute;s reciente</b>, no el que llega primero ni el "
          "que termina el &uacute;ltimo. La comparaci&oacute;n vive dentro de la escritura, as&iacute; que "
          "comprobaci&oacute;n y actualizaci&oacute;n son una sola operaci&oacute;n at&oacute;mica, sin ventana de "
          "leer-modificar-escribir:"),
    ("code",
     "await this.model.updateOne(\n"
     "  { sku, $or: [{ providerUpdatedAt: { $lt: ts } }, { providerUpdatedAt: { $exists: false } }] },\n"
     "  { $set: { stock, price, providerUpdatedAt: ts, lastEventId }, $setOnInsert: { sku } },\n"
     "  { upsert: true },\n"
     ");"),
    ("b", "Un job fuera de orden no encaja con nada y no hace nada; se registra como "
          "<font face='Courier'>stale</font>, que es un resultado normal y una m&eacute;trica, no un error."),
    ("b", "El primer evento de un SKU es el upsert. Si dos workers compiten por insertarlo, el &iacute;ndice "
          "&uacute;nico rechaza al perdedor con E11000, que interpretamos como &ldquo;alguien m&aacute;s fresco "
          "gan&oacute;&rdquo;."),
    ("b", "Sin locks ni transacciones. Adem&aacute;s deja todo el pipeline idempotente de regalo, que es en lo que "
          "se apoya A1."),
    ("p", "Sin un campo de versi&oacute;n fiable usar&iacute;a una secuencia mon&oacute;tona; y si tampoco, "
          "tratar&iacute;a la respuesta del detalle como fuente de verdad &mdash; ambos jobs escribir&iacute;an "
          "entonces el mismo stock actual."),

    ("h2", "B5. M&eacute;tricas"),
    ("q", "&iquest;Qu&eacute; m&eacute;tricas vigilar&iacute;as para saber si el sistema est&aacute; sano?"),
    ("b", "<b>Lag de sincronizaci&oacute;n</b> (webhook recibido &rarr; stock persistido), p50/p95/p99. Es lo que "
          "sienten los tres equipos; es el SLO."),
    ("b", "<b>Profundidad de la cola por estado.</b> Crecimiento sostenido significa infraaprovisionado o proveedor "
          "degradado."),
    ("b", "<b>Webhooks recibidos.</b> Una ca&iacute;da a cero es una interrupci&oacute;n que ninguna tasa de error "
          "mostrar&iacute;a."),
    ("b", "<b>Latencia del proveedor y respuestas por c&oacute;digo.</b> Separa &ldquo;van lentos ellos&rdquo; de "
          "&ldquo;vamos lentos nosotros&rdquo;."),
    ("b", "<b>N&uacute;mero de 429.</b> Golpes sostenidos significan limiter mal ajustado o cuota compartida con "
          "otro consumidor."),
    ("b", "<b>Proporci&oacute;n applied vs stale.</b> Un stale creciente es un cambio de comportamiento del "
          "proveedor que conviene conocer."),
    ("b", "<b>Jobs en dead-letter.</b> Deber&iacute;a ser cero; lo que haya ah&iacute; es stock que no estamos "
          "sirviendo."),
    ("b", "<b>Memoria de Redis frente a maxmemory.</b> Con <font face='Courier'>noeviction</font>, acercarse al "
          "l&iacute;mite significa que estamos a punto de rechazar webhooks."),
    ("p", "<b>Alerta que despierta a alguien:</b> p99 del lag por encima del SLO, DLQ &gt; 0, memoria de Redis "
          "&gt; 80%. El resto es dashboard."),

    ("pagebreak", ""),
    ("h1", "Parte C &mdash; Code review"),
    ("q", "C&oacute;digo a revisar:"),
    ("code",
     "@Injectable()\n"
     "export class PaymentService {\n"
     "  constructor(\n"
     "    @InjectModel(Order.name) private orderModel: Model<Order>,\n"
     "    private readonly gateway: GatewayClient,\n"
     "  ) {}\n"
     "\n"
     "  async processPayment(orderId: string, amount: number) {\n"
     "    const order = await this.orderModel.findById(orderId);\n"
     "    if (order.status === 'paid') return order;\n"
     "    const charge = await this.gateway.charge(order.customerId, amount);\n"
     "    order.status = 'paid';\n"
     "    order.chargeId = charge.id;\n"
     "    await order.save();\n"
     "    return order;\n"
     "  }\n"
     "}"),

    ("h2", "C1. Problemas"),
    ("q", "Lista todos los problemas que veas. Hay al menos cuatro."),
    ("b", "<b>1. Cobro duplicado.</b> La comprobaci&oacute;n <font face='Courier'>status === 'paid'</font> y el "
          "cambio de estado son operaciones separadas: dos llamadas concurrentes leen ambas "
          "<font face='Courier'>pending</font> y ambas cobran. Carrera check-then-act, y mueve dinero real."),
    ("b", "<b>2. Desreferencia de null.</b> <font face='Courier'>findById</font> puede devolver "
          "<font face='Courier'>null</font>; <font face='Courier'>order.status</font> lanza un TypeError, as&iacute; "
          "que el cliente recibe un 500 en vez de un 404."),
    ("b", "<b>3. No se env&iacute;a clave de idempotencia a la pasarela.</b> Ante un timeout no sabemos si el cobro "
          "entr&oacute;, y cualquier reintento vuelve a cobrar."),
    ("b", "<b>4. Efecto y persistencia no son at&oacute;micos.</b> Si <font face='Courier'>charge</font> tiene "
          "&eacute;xito y <font face='Courier'>save()</font> falla, el cliente ha pagado y el pedido sigue en "
          "<font face='Courier'>pending</font>, as&iacute; que el siguiente intento cobra otra vez. No hay estado "
          "intermedio ni conciliaci&oacute;n."),
    ("b", "<b>5. <font face='Courier'>amount</font> lo pone quien llama</b> y nunca se compara con el pedido: "
          "cualquiera puede cobrar cualquier importe. Es un fallo de integridad, no de estilo."),
    ("b", "<b>6. Solo se excluye <font face='Courier'>paid</font>.</b> Un pedido cancelado o reembolsado se cobra "
          "igual de contento. No existe la noci&oacute;n de estado cobrable."),
    ("b", "<b>7. <font face='Courier'>save()</font> escribe el documento entero</b>, as&iacute; que puede pisar "
          "cambios concurrentes. Sin control de concurrencia optimista."),
    ("b", "<b>8. Sin timeout, sin manejo de errores, sin logging, sin tipo de retorno.</b> Los errores de la "
          "pasarela salen crudos como 500 y nada deja constancia de que se intent&oacute; un cobro."),

    ("h2", "C2. La correcci&oacute;n"),
    ("q", "Reescribe el m&eacute;todo, o describe el cambio, corrigiendo el problema m&aacute;s grave."),
    ("p", "<b>Convertirlo en una m&aacute;quina de estados at&oacute;mica:</b> reclamar el pedido antes de que nadie "
          "hable con la pasarela, para que solo un llamante pueda llegar a ella. A&ntilde;adir validaciones o un "
          "mutex alrededor de la forma original no arregla la carrera; mover la comprobaci&oacute;n dentro de la "
          "escritura, s&iacute;."),
    ("code",
     "async processPayment(orderId: string): Promise<Order> {\n"
     "  // pending -> charging, atomico. Solo un llamante puede ganar.\n"
     "  const claimed = await this.orders.claim(orderId);\n"
     "  if (!claimed) return this.resolveUnclaimed(orderId); // 404, ya pagado, o 409\n"
     "\n"
     "  // El importe del pedido + clave de idempotencia derivada del id, para que\n"
     "  // un reintento sea una consulta en la pasarela. Si falla, libera el claim.\n"
     "  const chargeId = await this.charge(claimed, orderId);\n"
     "\n"
     "  const paid = await this.orders.markPaid(orderId, chargeId);\n"
     "  if (!paid) {\n"
     "    // Cobrado pero no registrado: se queda en 'charging' para conciliar.\n"
     "    // Devolverlo a 'pending' es lo que le cobraria dos veces.\n"
     "    this.logger.error(`order ${orderId} charged (${chargeId}) but not marked paid`);\n"
     "    throw new ConflictException('payment recorded out of band, pending reconciliation');\n"
     "  }\n"
     "  return paid;\n"
     "}"),
    ("p", "<font face='Courier'>pending &rarr; charging &rarr; paid</font>, con una recuperaci&oacute;n definida "
          "para cada borde. Pagar un pedido ya pagado lo devuelve en vez de fallar, porque idempotente es lo que "
          "necesita quien llama. Versi&oacute;n completa en "
          "<font face='Courier'>src/payments/payment.service.ts</font>."),

    ("h2", "C3. El primer test"),
    ("q", "&iquest;Qu&eacute; test escribir&iacute;as primero, y por qu&eacute;?"),
    ("p", "<b>&ldquo;Dos llamadas concurrentes sobre el mismo pedido producen exactamente un "
          "<font face='Courier'>gateway.charge</font>.&rdquo;</b>"),
    ("p", "Es el &uacute;nico defecto cuyo radio de da&ntilde;o es irreversible: un cobro duplicado real y un "
          "contracargo. Adem&aacute;s es el que un revisor no puede detectar leyendo, y el que una refactorizaci&oacute;n "
          "futura tiene m&aacute;s papeletas de reintroducir. Todo lo dem&aacute;s produce una respuesta "
          "equivocada; este produce un extracto bancario equivocado."),
    ("p", "El repositorio falso conserva la sem&aacute;ntica de actualizaci&oacute;n condicional en lugar de simular "
          "la atomicidad, y la pasarela es lenta a prop&oacute;sito para ensanchar la ventana de la carrera. "
          "Despu&eacute;s: ya pagado no hace nada, un fallo de la pasarela devuelve el pedido a "
          "<font face='Courier'>pending</font>, y un pedido cobrado pero no registrado nunca vuelve. Ver "
          "<font face='Courier'>src/payments/payment.service.spec.ts</font>."),
]
