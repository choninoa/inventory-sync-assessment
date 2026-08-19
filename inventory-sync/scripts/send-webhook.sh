#!/usr/bin/env bash
# Sends a correctly signed webhook. Usage: ./scripts/send-webhook.sh <eventId> <sku> [occurredAt]
set -euo pipefail

EVENT_ID="${1:?eventId required}"
SKU="${2:?sku required}"
OCCURRED_AT="${3:-$(date -u +%Y-%m-%dT%H:%M:%S.000Z)}"

SECRET="$(grep '^WEBHOOK_SECRET=' "$(dirname "$0")/../.env" | cut -d= -f2-)"
URL="${API_URL:-http://localhost:3000}/webhooks/provider/stock-changed"

BODY="$(printf '{"eventId":"%s","sku":"%s","occurredAt":"%s"}' "$EVENT_ID" "$SKU" "$OCCURRED_AT")"
SIGNATURE="$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$SECRET" -hex | awk '{print $2}')"

curl -sS -X POST "$URL" \
  -H 'content-type: application/json' \
  -H "x-provider-signature: $SIGNATURE" \
  -d "$BODY" -w '\n'
