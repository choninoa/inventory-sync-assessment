# Content of the answers PDF. Separated from the layout code so the text can be
# edited without touching reportlab plumbing.

CANDIDATE = "Benediorkis Noa"

# Each block is a tuple: (kind, text)
#   h1 section | h2 question | p paragraph | b bullet | code | table | note
CONTENT = [
    ("h1", "Part A &mdash; Technical judgement"),

    ("h2", "A1. Webhooks without exactly-once delivery"),
    ("p", "<b>Idempotency keyed on the provider&rsquo;s <font face='Courier'>eventId</font>, enforced by a "
          "uniqueness constraint at the point where the effect is applied.</b> Two layers:"),
    ("b", "<b>Edge:</b> enqueue with <font face='Courier'>jobId = eventId</font>. BullMQ ignores the duplicate "
          "<font face='Courier'>add()</font>. Cheap, but not the guarantee &mdash; the id is freed when the job is "
          "cleaned up."),
    ("b", "<b>Effect:</b> the write itself is idempotent. Either a unique index on "
          "<font face='Courier'>eventId</font> written in the same operation as the business effect, or a "
          "version-guarded conditional update &mdash; which is what this service does (B4)."),
    ("p", "<b>Not</b> an in-memory <font face='Courier'>Set</font> or a Redis <font face='Courier'>GET</font>-then-"
          "<font face='Courier'>SET</font>: not durable, not shared across replicas, and check-then-act. The "
          "uniqueness check and the effect have to be the same atomic operation."),

    ("h2", "A2. Guard vs Interceptor vs Middleware"),
    ("table", [
        ["", "What it is", "Use case"],
        ["Middleware", "Runs before routing. Plain Express req/res/next, no ExecutionContext, does not know which "
                       "handler will run.",
                       "Correlation id; capturing the raw body so a webhook HMAC can be verified over the exact "
                       "signed bytes; helmet/CORS."],
        ["Guard", "A boolean: may this request proceed? Has ExecutionContext + Reflector, so it can read route "
                  "metadata such as @Roles(). Rejects with 403.",
                  "AuthN/AuthZ. Here, the HMAC check on the webhook route."],
        ["Interceptor", "Wraps the handler and sees both sides through an RxJS stream.",
                        "Response envelope, timeouts, caching, latency metrics."],
    ]),
    ("p", "<b>Order:</b> middleware &rarr; guards &rarr; interceptors (before) &rarr; pipes &rarr; handler &rarr; "
          "interceptors (after) &rarr; filters."),
    ("p", "<b>Rule of thumb:</b> need to reject &rarr; Guard. Need to touch or measure the response &rarr; "
          "Interceptor. Transport plumbing that should not know Nest exists &rarr; Middleware."),

    ("h2", "A3. Embed or reference"),
    ("p", "<b>Embed</b> when the data is read with its parent, is bounded, and you want a point-in-time snapshot. "
          "<b>Reference</b> when the entity is shared, mutable, unbounded, or queried on its own."),
    ("p", "<b>Orders and customers: both.</b> Keep <font face='Courier'>customerId</font> as a reference, and embed "
          "a frozen snapshot of what the order needs (name, address, tax id). An order is a historical record &mdash; "
          "if a customer moves house, last year&rsquo;s invoices must not change address. The duplication is "
          "correctness, not caching."),
    ("p", "<b>What would change my mind:</b>"),
    ("b", "Reads genuinely need the live customer &rarr; reference only."),
    ("b", "The customer document is large or changes often &rarr; do not embed it."),
    ("b", "Anything unbounded (orders inside the customer) &rarr; never; 16&nbsp;MB limit and every write rewrites "
          "the array."),
    ("b", "&ldquo;Orders by customer&rdquo; is slow &rarr; index on <font face='Courier'>customerId</font>, not a "
          "change of shape."),

    ("h2", "A4. A Bull job failing intermittently on a 503"),
    ("b", "<font face='Courier'>attempts: 8</font> with <b>exponential backoff plus full jitter</b>. The jitter is "
          "the point: without it every job that failed during the same outage retries in lockstep and knocks the "
          "provider over again on recovery."),
    ("b", "<b>Worker limiter</b> <font face='Courier'>{ max: 10, duration: 1000 }</font>, enforced in Redis so it "
          "holds across every replica, not per process."),
    ("b", "<b>429 &rarr; <font face='Courier'>worker.rateLimit(retryAfter)</font> + "
          "<font face='Courier'>Worker.RateLimitError()</font></b>: pauses the worker and requeues without "
          "consuming an attempt. Retrying the single job would burn its attempts while the rest keep hammering."),
    ("b", "<b>Permanent 4xx &rarr; <font face='Courier'>UnrecoverableError</font></b>, straight to the DLQ. A 404 "
          "will still be a 404 in eight retries."),
    ("b", "<b><font face='Courier'>removeOnFail: false</font> + a dead-letter queue</b>, so exhausted jobs are kept "
          "with their reason and can be replayed."),
    ("p", "Nothing is lost: jobs live in Redis and are removed only on success, and a job whose worker died has its "
          "lock expire and is redelivered. For an outage lasting minutes, add a circuit breaker &mdash; the queue is "
          "already the buffer, so stopping costs nothing."),

    ("h2", "A5. OAuth2 vs JWT"),
    ("p", "<b>They are not alternatives.</b> OAuth2 is a delegated-authorisation protocol (flows, grants, token "
          "endpoints). JWT is a token format (signed claims). OAuth2 can issue opaque tokens; JWTs exist outside "
          "OAuth2."),
    ("p", "<b>Authorisation.</b> The API validates the token to decide what the caller may do; authentication is "
          "the earlier event that minted it. The nuance worth keeping: an OIDC "
          "<font face='Courier'>id_token</font> is also a JWT, and that one does carry authentication &mdash; so "
          "the precise claim is about the access token, not about JWTs in general."),
    ("p", "<b>Refresh token in a web client</b>, best first:"),
    ("b", "<b>BFF</b> &mdash; the token never reaches the browser."),
    ("b", "<b>httpOnly + Secure + SameSite cookie</b> scoped to the refresh path, with CSRF protection, rotation and "
          "reuse detection."),
    ("b", "Access token in memory, short TTL."),
    ("p", "<b>Never localStorage.</b> XSS is the realistic threat and localStorage has no defence against it; "
          "httpOnly at least removes JavaScript read access, and rotation bounds the damage if it leaks anyway."),

    ("h2", "A6. p50 = 40&nbsp;ms, p99 = 3&nbsp;s"),
    ("p", "The shape says the code path is not slow &mdash; a 75&times; tail is queueing or a distinct cohort. I "
          "start from traces of actual slow requests and break latency down by route, tenant and payload size, not "
          "from averages."),
    ("b", "<b>H1 &mdash; Pool saturation</b> (Mongo pool, HTTP agent). The request waits, it does not work. "
          "<i>Rule out:</i> measure time-in-pool and plot p99 against concurrency; if the work span is still "
          "40&nbsp;ms while the total is 3&nbsp;s, it is queueing. Confirm by raising "
          "<font face='Courier'>maxPoolSize</font> on a canary."),
    ("b", "<b>H2 &mdash; Event-loop blocking.</b> One sync CPU path (large JSON, bcrypt, bad regex) freezes every "
          "in-flight request &mdash; exactly the &ldquo;most fine, some terrible&rdquo; signature. <i>Rule out:</i> "
          "<font face='Courier'>monitorEventLoopDelay</font> plus profiling; if loop-lag p99 tracks request p99, "
          "that is it. GC pauses look the same &mdash; check pause times."),
    ("b", "<b>H3 &mdash; A path only some requests take:</b> a missing index that bites large tenants, a cold cache, "
          "an N+1 scaling with result size, a downstream call with no timeout. <i>Rule out:</i> per-dependency "
          "histograms, tracing on the slow exemplars, Mongo slow-query log and "
          "<font face='Courier'>explain()</font>."),
    ("p", "Regardless of which it is: put timeouts on every outbound call. A fast explicit error beats a 3-second "
          "hostage."),

    ("pagebreak", ""),
    ("h1", "Part B &mdash; Inventory synchronisation service"),

    ("h2", "B1. Component architecture"),
    ("code",
     "provider --webhook--> [ Receiver ]  --enqueue-->  ( Redis / BullMQ )\n"
     "                          |                              |\n"
     "                       202 fast                     [ Workers ]  --GET detail-->  provider API\n"
     "                                                         |\n"
     "                                              conditional write\n"
     "                                                         v\n"
     "                                                   ( MongoDB )  <--reads--  [ Internal API ]  --> 3 teams"),
    ("b", "<b>Receiver:</b> verify HMAC, validate DTO, enqueue with "
          "<font face='Courier'>jobId = eventId</font>, return <b>202</b>. No provider call, no write. The peak is "
          "50,000 / 600&nbsp;s &asymp; <b>83 webhooks/s</b> &mdash; trivial to accept, impossible to process inline "
          "against an API capped at 10&nbsp;req/s."),
    ("b", "<b>Queue</b> (BullMQ on Redis, AOF): buffer, retries, rate limit and durability in one component."),
    ("b", "<b>Workers</b>, deployed separately: concurrency &asymp;&nbsp;80, limiter 10/s. Per job, fetch the detail "
          "and do one conditional write."),
    ("b", "<b>MongoDB</b> <font face='Courier'>products</font>: unique index on <font face='Courier'>sku</font>, "
          "index on <font face='Courier'>providerUpdatedAt</font>."),
    ("b", "<b>Internal API</b>: reads Mongo only, own process. A webhook storm must not degrade the three teams."),
    ("note", "Worth saying out loud: 10&nbsp;req/s out against 83&nbsp;webhooks/s in means the backlog grows to ~45k "
             "and drains ~75 minutes after the peak. No architecture fixes that ratio. The real fix is to coalesce "
             "per SKU &mdash; if those 50k events cover 8k distinct products, only the latest pending event per SKU "
             "needs a fetch and the drain drops to ~13 minutes. Otherwise: publish the lag as an SLO and negotiate a "
             "bulk endpoint."),

    ("h2", "B2. Respecting the rate limit without dropping events"),
    ("b", "The limiter is <b>enforced in Redis</b>, so it is global: adding replicas adds concurrency, not "
          "throughput. A per-process limiter gets this wrong."),
    ("b", "<b>Concurrency comes from Little&rsquo;s law:</b> 10&nbsp;req/s &times; 8&nbsp;s = <b>80 calls in "
          "flight</b> just to keep the quota busy. With concurrency 10 and 8-second responses we would use "
          "1.25&nbsp;req/s of a 10&nbsp;req/s budget."),
    ("b", "<b>Nothing is dropped.</b> Excess events wait in Redis. Backpressure shows up as lag, never as loss."),
    ("b", "429s pause the worker for <font face='Courier'>Retry-After</font>; a 10-second timeout stops a hung call "
          "from occupying a concurrency slot forever."),

    ("h2", "B3. Crash with 20,000 events queued"),
    ("p", "<b>Nothing is lost; the workers resume on restart.</b>"),
    ("b", "Redis with <font face='Courier'>appendonly yes</font> / <font face='Courier'>appendfsync everysec</font> "
          "&mdash; loss window bounded to ~1&nbsp;s of accepted webhooks."),
    ("b", "<font face='Courier'>maxmemory-policy noeviction</font>: a full Redis must refuse new jobs, not evict "
          "queued ones. A 503 to the provider gets the webhook redelivered; an eviction is silent loss."),
    ("b", "Jobs are removed only on success; anything <font face='Courier'>active</font> when the process died has "
          "its lock expire and is picked up as stalled."),
    ("b", "Redelivery is safe because processing is idempotent (A1 + B4). That is what makes at-least-once "
          "acceptable."),
    ("b", "<font face='Courier'>enableShutdownHooks()</font> so SIGTERM drains in-flight jobs on a normal deploy."),

    ("h2", "B4. Two webhooks 100&nbsp;ms apart"),
    ("p", "<b>The one with the newer provider timestamp wins</b> &mdash; not the first to arrive, not the last to "
          "finish. The comparison lives inside the write, so check and update are one atomic operation with no "
          "read-modify-write window:"),
    ("code",
     "await this.model.updateOne(\n"
     "  { sku, $or: [{ providerUpdatedAt: { $lt: ts } }, { providerUpdatedAt: { $exists: false } }] },\n"
     "  { $set: { stock, price, providerUpdatedAt: ts, lastEventId }, $setOnInsert: { sku } },\n"
     "  { upsert: true },\n"
     ");"),
    ("b", "An out-of-order job matches nothing and is a no-op, recorded as <font face='Courier'>stale</font> &mdash; "
          "a normal outcome and a metric, not an error."),
    ("b", "The first event for a SKU is the upsert. If two workers race to insert it, the unique index rejects the "
          "loser with E11000, which we read as &ldquo;someone fresher won&rdquo;."),
    ("b", "No locks, no transactions. It also makes the pipeline idempotent for free, which is what A1 leans on."),
    ("p", "Without a reliable version field I would use a monotonic sequence; failing that, treat the detail-fetch "
          "response as the source of truth &mdash; both jobs then write the same current stock."),

    ("h2", "B5. Metrics"),
    ("b", "<b>Sync lag</b> (webhook received &rarr; stock persisted), p50/p95/p99. What the three teams feel; the "
          "SLO."),
    ("b", "<b>Queue depth by state.</b> Sustained growth means under-provisioned or provider degraded."),
    ("b", "<b>Webhooks received.</b> A drop to zero is an outage no error rate would show."),
    ("b", "<b>Provider latency and responses by status.</b> Separates &ldquo;they are slow&rdquo; from &ldquo;we are "
          "slow&rdquo;."),
    ("b", "<b>429 count.</b> Sustained hits mean the limiter is mis-tuned or we share the quota."),
    ("b", "<b>applied vs stale ratio.</b> A rising stale ratio is a change in provider behaviour worth knowing."),
    ("b", "<b>Dead-lettered jobs.</b> Should be zero; anything here is stock we are not serving."),
    ("b", "<b>Redis memory vs maxmemory.</b> With <font face='Courier'>noeviction</font>, approaching it means we "
          "are about to reject webhooks."),
    ("p", "<b>Page on:</b> sync lag p99 above SLO, DLQ &gt; 0, Redis memory &gt; 80%. The rest is a dashboard."),

    ("pagebreak", ""),
    ("h1", "Part C &mdash; Code review"),

    ("h2", "C1. Problems"),
    ("b", "<b>1. Double charge.</b> The <font face='Courier'>status === 'paid'</font> check and the state change are "
          "separate operations: two concurrent calls both read <font face='Courier'>pending</font>, both charge. "
          "Check-then-act race, and it moves real money."),
    ("b", "<b>2. Null dereference.</b> <font face='Courier'>findById</font> can return "
          "<font face='Courier'>null</font>; <font face='Courier'>order.status</font> throws a TypeError, so the "
          "client gets a 500 instead of a 404."),
    ("b", "<b>3. No idempotency key sent to the gateway.</b> On a timeout we cannot tell whether the charge landed, "
          "and any retry charges again."),
    ("b", "<b>4. Effect and persistence are not atomic.</b> If <font face='Courier'>charge</font> succeeds and "
          "<font face='Courier'>save()</font> fails, the customer has paid and the order is still "
          "<font face='Courier'>pending</font> &mdash; so the next attempt charges again. No intermediate state, no "
          "reconciliation."),
    ("b", "<b>5. <font face='Courier'>amount</font> is caller-supplied</b> and never compared to the order: anyone "
          "can charge any amount. Integrity bug, not untidiness."),
    ("b", "<b>6. Only <font face='Courier'>paid</font> is excluded.</b> A cancelled or refunded order is charged "
          "just as happily. There is no notion of a payable state."),
    ("b", "<b>7. <font face='Courier'>save()</font> writes the whole document</b>, so it can clobber concurrent "
          "changes. No optimistic concurrency."),
    ("b", "<b>8. No timeout, no error handling, no logging, no return type.</b> Gateway errors surface raw as 500s "
          "and nothing records that a charge was attempted."),

    ("h2", "C2. The fix"),
    ("p", "<b>Make it an atomic state machine:</b> claim the order before anyone talks to the gateway, so exactly "
          "one caller can reach it. Adding validation or a mutex around the original shape does not fix the race; "
          "moving the check into the write does."),
    ("code",
     "async processPayment(orderId: string): Promise<Order> {\n"
     "  // pending -> charging, atomically. Only one caller can win.\n"
     "  const claimed = await this.orders.claim(orderId);\n"
     "  if (!claimed) return this.resolveUnclaimed(orderId); // 404, already paid, or 409\n"
     "\n"
     "  // The order's own amount + an idempotency key derived from the id, so a\n"
     "  // retry is a lookup at the gateway. On failure, release the claim.\n"
     "  const chargeId = await this.charge(claimed, orderId);\n"
     "\n"
     "  const paid = await this.orders.markPaid(orderId, chargeId);\n"
     "  if (!paid) {\n"
     "    // Charged but not recorded: stays in 'charging' for reconciliation.\n"
     "    // Rolling back to 'pending' is what would charge them twice.\n"
     "    this.logger.error(`order ${orderId} charged (${chargeId}) but not marked paid`);\n"
     "    throw new ConflictException('payment recorded out of band, pending reconciliation');\n"
     "  }\n"
     "  return paid;\n"
     "}"),
    ("p", "<font face='Courier'>pending &rarr; charging &rarr; paid</font>, with a defined recovery for each edge. "
          "Paying an already-paid order returns it rather than erroring, because idempotent is what callers need. "
          "Full version in <font face='Courier'>src/payments/payment.service.ts</font>."),

    ("h2", "C3. The first test"),
    ("p", "<b>&ldquo;Two concurrent calls for the same order result in exactly one "
          "<font face='Courier'>gateway.charge</font>.&rdquo;</b>"),
    ("p", "It is the only defect whose blast radius is irreversible &mdash; a real double charge and a chargeback. "
          "It is also the one a reviewer cannot catch by reading, and the one a future refactor is most likely to "
          "reintroduce. Everything else produces a wrong response; this one produces a wrong bank statement."),
    ("p", "The fake repository keeps the conditional-update semantics instead of mocking the atomicity away, and the "
          "gateway is deliberately slow to widen the race window. Then: already-paid is a no-op, a gateway failure "
          "returns the order to <font face='Courier'>pending</font>, and a charged-but-unrecorded order never does. "
          "See <font face='Courier'>src/payments/payment.service.spec.ts</font>."),
]
