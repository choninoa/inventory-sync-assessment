/**
 * Local development stub for the external provider. Not part of the service.
 * Serves GET /products/:sku and mimics the two behaviours that matter:
 * an occasional 503 (retry path) and an occasional 429 (rate-limit path).
 */
const http = require('node:http');

const PORT = Number(process.env.FAKE_PROVIDER_PORT ?? 4000);
let requests = 0;

http
  .createServer((req, res) => {
    requests += 1;
    const sku = decodeURIComponent(req.url.split('/').pop());

    if (requests % 13 === 0) {
      res.writeHead(429, { 'retry-after': '1' });
      return res.end('slow down');
    }
    if (requests % 7 === 0) {
      res.writeHead(503);
      return res.end('unavailable');
    }

    res.writeHead(200, { 'content-type': 'application/json' });
    res.end(
      JSON.stringify({
        sku,
        name: `Widget ${sku}`,
        stock: Math.floor(Math.random() * 500),
        price: 9.99,
        warehouse: 'MAD',
        updatedAt: new Date().toISOString(),
      }),
    );
  })
  .listen(PORT, () => console.log(`fake provider listening on http://localhost:${PORT}`));
