#!/usr/bin/env bash
# Explicit second-stage install after backup and generated files have been reviewed.
set -euo pipefail
umask 077
package_dir=$(cd "$(dirname "$0")/../.." && pwd)
project_dir=/home/ubuntu/h8mart-ops
backup_dir=/home/ubuntu/h8mart-private-backups/20261210T090632Z
[ -s "$backup_dir/business.dump" ] && [ -s "$backup_dir/workflows.json" ] || { echo 'STOP: backup missing'; exit 1; }
python3 "$package_dir/docs/deployment/prepare-target.py" "$backup_dir/workflows.json" "$package_dir/target-workflows"
[ "${1:-}" = '--apply' ] || { echo 'Prepared only. --apply is required for migration/import.'; exit 0; }
cd "$project_dir"
# Current controlled maintenance: unpublish the obsolete callback receiver before replacing bot ownership.
docker exec h8mart-ops-n8n-1 n8n unpublish:workflow --id=H8FinanceCallbacks
for file in "$package_dir"/docs/sql/0[1-6]-*.sql; do
 echo "Applying $(basename "$file")"
 docker exec -i h8mart-ops-postgres-1 sh -c 'psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < "$file" > "$package_dir/$(basename "$file").log" 2>&1 || { echo 'STOP: migration failed; inspect its private log'; exit 1; }
done
docker cp "$package_dir/target-workflows" h8mart-ops-n8n-1:/tmp/h8mart-target-workflows >/dev/null
docker exec h8mart-ops-n8n-1 n8n import:workflow --separate --input=/tmp/h8mart-target-workflows
# Dependencies first; manual review/reconciliation helpers remain unpublished.
for id in u45u6fvoRfmuOlYh SsoNv1JR9wLSPgyi H8StockNoticeDelivery YJX2VMM8C7a1DccI 3eEMd5zyAwomfk6b Rs2xxjwZmx1bEnMv H8MerchantTelegramChat; do
 docker exec h8mart-ops-n8n-1 n8n publish:workflow --id="$id"
done
docker restart h8mart-ops-n8n-1 >/dev/null
# Keep the installed sources with the solution; preserve .env, seed, Mock API state and existing Compose config.
mkdir -p workflows docs/sql docs/deployment
cp "$package_dir"/workflows/*.json workflows/
cp "$package_dir"/docs/sql/*.sql docs/sql/
cp "$package_dir"/docs/prepare-vps-finance.py docs/
cp "$package_dir"/docs/deployment/*.py "$package_dir"/docs/deployment/*.sh docs/deployment/
printf '\nIMPORT COMPLETE; production tests still required. Schedules remain disabled.\n'
docker ps --format '{{.Names}} {{.Status}}'
