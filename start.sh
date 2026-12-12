#!/usr/bin/env bash
set -euo pipefail
export DJANGO_DEBUG=0
# A free Render instance has an ephemeral filesystem. Rebuild the seeded,
# read-only project catalog on startup; do not store user submissions here.
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-$(python -c 'import secrets; print(secrets.token_urlsafe(64))')}"
python manage.py migrate --noinput
exec gunicorn config.wsgi --bind "0.0.0.0:${PORT:-8000}" --threads 4 --timeout 40
