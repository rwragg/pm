#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="pm-app"
NAME="pm-app"
PORT="8000"

cd "$ROOT"

if ! docker info >/dev/null 2>&1; then
  echo "Docker is not running. Start Docker Desktop (or the daemon) and retry." >&2
  exit 1
fi

docker build -t "$IMAGE" .

if docker container inspect "$NAME" >/dev/null 2>&1; then
  docker rm -f "$NAME" >/dev/null
fi

if [[ -f "$ROOT/.env" ]]; then
  docker run -d --name "$NAME" -p "${PORT}:8000" --env-file "$ROOT/.env" "$IMAGE"
else
  docker run -d --name "$NAME" -p "${PORT}:8000" "$IMAGE"
fi

echo "Started $NAME on http://127.0.0.1:${PORT}"
