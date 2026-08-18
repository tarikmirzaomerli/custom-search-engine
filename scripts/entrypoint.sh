#!/bin/sh
set -e

export PORT="${PORT:-10000}"

echo "=================================================="
echo " Starting Tarik Search Engine Container on PORT $PORT "
echo "=================================================="

# Generate nginx config with dynamic PORT
envsubst '${PORT}' < /etc/nginx/nginx.conf.template > /etc/nginx/nginx.conf

# Start FastAPI backend in background
python scripts/run_api.py &
BACKEND_PID=$!

# Wait for FastAPI to respond on 127.0.0.1:8000/api/health (up to 30s)
echo "Waiting for FastAPI backend to initialize..."
for i in $(seq 1 30); do
  if curl -s http://127.0.0.1:8000/api/health >/dev/null 2>&1; then
    echo "FastAPI backend is ready!"
    break
  fi
  sleep 1
done

# Start Nginx in foreground
echo "Starting Nginx on port $PORT..."
exec nginx -g "daemon off;"
