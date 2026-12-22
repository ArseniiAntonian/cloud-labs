#!/bin/sh
set -eu
cd "$(dirname "$0")"
docker compose up -d --build --wait
for attempt in $(seq 1 30); do
    logs=$(docker compose logs --no-log-prefix consumer)
    if echo "$logs" | grep -q 'rejected divide'; then
        break
    fi
    sleep 1
done
echo "$logs"
for value in 'add result=15' 'multiply result=42' 'divide result=6.0' 'rejected divide'; do
    echo "$logs" | grep -Fq "$value"
done
docker compose exec -T consumer python - <<'PY'
from broker import open_channel
import json

conn, ch = open_channel()
method, props, body = ch.basic_get("calc.dlq", auto_ack=False)
assert method, "No message in DLQ"
death = props.headers["x-death"][0]
assert death["reason"] == "rejected" and death["queue"] == "calc.divide", death
assert json.loads(body)["b"] == 0
print("DLQ:", death["queue"], death["reason"], body.decode())
ch.basic_nack(method.delivery_tag, requeue=True)
conn.close()
PY
