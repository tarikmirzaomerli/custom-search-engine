#!/bin/sh
set -e

export PORT="${PORT:-8080}"

echo "Starting Tarik Search Engine Production Container on PORT ${PORT}..."

envsubst '${PORT}' < /etc/nginx/nginx.conf.template > /etc/nginx/nginx.conf

python scripts/run_api.py &
BACKEND_PID=$!

sleep 2

nginx -g "daemon off;"
