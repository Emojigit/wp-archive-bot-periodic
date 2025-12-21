#!/bin/sh

PYTHONPATH="${PYTHONPATH}:/pywikibot"
export PYTHONPATH

cat /user-config.py > /app/user-config.py
cat /user-password.py > /app/user-password.py

chmod 600 /app/user-password.py
chmod 600 /app/user-config.py

cd /app || exit 1
exec python3 /app/main.py "$@"