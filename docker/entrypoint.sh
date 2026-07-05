#!/usr/bin/env sh
# Container entrypoint: apply database migrations, then hand off to the CMD.
# Migrations run before the API starts so every instance boots against an
# up-to-date schema (deployment spec: Startup -> Migration Check -> Run -> API).
set -eu

if [ "${WELLIO_RUN_MIGRATIONS:-true}" = "true" ]; then
    echo "[entrypoint] Applying database migrations..."
    alembic upgrade head
fi

echo "[entrypoint] Starting: $*"
exec "$@"
