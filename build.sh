#!/usr/bin/env bash
# Render build step: install packages, collect static files, update the database.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input

# Create the admin account from DJANGO_SUPERUSER_* env vars (skipped if it already exists)
if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then
  python manage.py createsuperuser --no-input || echo "Superuser not created (it probably exists already)."
fi
