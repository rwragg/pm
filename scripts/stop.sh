#!/usr/bin/env bash
set -euo pipefail

NAME="pm-app"

if ! docker info >/dev/null 2>&1; then
  echo "Docker is not running. Start Docker Desktop (or the daemon) and retry." >&2
  exit 1
fi

if docker container inspect "$NAME" >/dev/null 2>&1; then
  docker rm -f "$NAME" >/dev/null
  echo "Stopped and removed $NAME"
else
  echo "$NAME is not running"
fi
