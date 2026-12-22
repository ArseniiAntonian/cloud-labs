#!/bin/sh
set -eu
cd "$(dirname "$0")"
url=http://127.0.0.1:18083/tasks
docker compose up -d --build --wait
code=$(curl -sS -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' -d '{"title":" "}' "$url")
test "$code" = 400
marker="persistence-$(date +%s)-$$"
row=$(curl -fsS -H 'Content-Type: application/json' -d "{\"title\":\"$marker\"}" "$url")
echo "$row"
docker compose down
docker compose up -d --wait
curl -fsS "$url" | python3 -c '
import json, sys
created = json.loads(sys.argv[1])
assert created["title"] == sys.argv[2] and created in json.load(sys.stdin)
print("Same ID and title after recreation:", created)
' "$row" "$marker"
