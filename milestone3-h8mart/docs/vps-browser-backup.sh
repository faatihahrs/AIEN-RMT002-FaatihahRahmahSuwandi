#!/usr/bin/env bash
# Run on the existing VPS as ubuntu. Does not change business data or restart Mock API.
set -euo pipefail
project_dir=$(find "$HOME" -maxdepth 3 -name compose.vps.yaml -printf '%h\n' | head -n 1)
[ -n "$project_dir" ] || { echo 'STOP: solution directory not found'; exit 1; }
cd "$project_dir"
backup_dir="$HOME/h8mart-private-backups/$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$backup_dir"
chmod 700 "$HOME/h8mart-private-backups" "$backup_dir"
umask 077
printf 'Project: %s\nBackup: %s\n' "$project_dir" "$backup_dir"
docker compose -f compose.yaml -f compose.vps.yaml config --quiet
for item in .env compose.yaml compose.vps.yaml Caddyfile; do
  [ ! -f "$item" ] || cp "$item" "$backup_dir/"
done
docker exec h8mart-ops-n8n-1 n8n export:workflow --all --output=/tmp/h8mart-before-deploy.json >/dev/null
docker cp h8mart-ops-n8n-1:/tmp/h8mart-before-deploy.json "$backup_dir/workflows.json" >/dev/null
docker exec h8mart-ops-postgres-1 sh -c 'pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$backup_dir/business.dump"
docker exec -i h8mart-ops-postgres-1 sh -c 'pg_restore --list' < "$backup_dir/business.dump" > "$backup_dir/business-dump-contents.txt"
# Stop only n8n briefly to copy a consistent SQLite directory; always restart it.
trap 'docker start h8mart-ops-n8n-1 >/dev/null || true' EXIT
docker stop h8mart-ops-n8n-1 >/dev/null
docker cp h8mart-ops-n8n-1:/home/node/.n8n "$backup_dir/n8n-data" >/dev/null
docker start h8mart-ops-n8n-1 >/dev/null
trap - EXIT
chmod -R go-rwx "$backup_dir"
printf '\nBACKUP CREATED (restore not yet tested)\n'
du -sh "$backup_dir"
docker ps --format '{{.Names}} {{.Status}}'
printf '\nN8N VERSION\n'
docker exec h8mart-ops-n8n-1 n8n --version
printf '\nDOMAIN DNS\n'
getent ahostsv4 h8mart-aien2frs.duckdns.org | head -n 1 || true
printf '\nSAFE BUSINESS COUNTS\n'
docker exec h8mart-ops-postgres-1 sh -c 'psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Atc "SELECT '\''orders='\''||count(*) FROM core.orders; SELECT '\''stock_rows='\''||count(*) FROM core.merchant_stock;"'
