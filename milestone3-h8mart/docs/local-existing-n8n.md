# Local milestone on existing n8n

Use http://localhost:5678 and its existing Personal project. Extra milestone n8n and task-runner containers on 5690 are stopped.

The existing phase3-n8n-1 container is attached to h8mart-ops_default. Use database host h8mart-ops-postgres-1, port 5432, database h8mart; avoid the ambiguous postgres hostname because the lab network also has a postgres service. Keep separate milestone credentials for mcp_reader and ops_writer.

Start supporting services with `docker compose -f compose.yaml -f reuse-n8n.yaml up -d postgres mock-api postgrest uptime-kuma`. Do not run the default full stack, which would start an extra n8n. After recreating phase3-n8n-1, reconnect it with `docker network connect h8mart-ops_default phase3-n8n-1`.

This is a local development adaptation. The final VPS will use the supplied milestone stack and exported workflows.
