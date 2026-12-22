#!/bin/sh

set -eu

echo "Running database migrations..."
alembic upgrade head

echo "Starting Smart Shipment Management API..."
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port "${PORT:-8000}"