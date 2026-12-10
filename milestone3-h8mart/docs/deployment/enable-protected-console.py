#!/usr/bin/env python3
"""Expose only Console behind HTTPS Basic Auth; leave database/MCP private."""
from pathlib import Path
import secrets,subprocess,json
p=Path('/home/ubuntu/h8mart-ops/Caddyfile')
private=Path('/home/ubuntu/h8mart-deploy-20261210');private.mkdir(exist_ok=True)
credentials=private/'console-login-private.txt'
if credentials.exists():
 username,password=credentials.read_text().splitlines()[:2]
else:
 username='h8mart-review';password=secrets.token_urlsafe(24)
 credentials.write_text(username+'\n'+password+'\n');credentials.chmod(0o600)
r=subprocess.run(['docker','exec','-e','H8_CONSOLE_PASSWORD='+password,'h8mart-ops-caddy-1','sh','-c','caddy hash-password --plaintext "$H8_CONSOLE_PASSWORD"'],capture_output=True,text=True,check=True)
hashed=r.stdout.strip()
if not hashed.startswith('$2'):raise SystemExit('STOP: password hashing failed')
old=p.read_text();(private/'Caddyfile-before-console').write_text(old);(private/'Caddyfile-before-console').chmod(0o600)
trace_backup=private/'Caddyfile-before-trace'
base=trace_backup.read_text() if trace_backup.exists() else old
if 'h8mart-review' in base:raise SystemExit('STOP: Console configuration already present; review before modifying')
block='''{$DOMAIN_NAME} {
    @console path /console /console/*
    handle @console {
        basic_auth {
            USERNAME HASH
        }
        reverse_proxy mock-api:8080
    }
'''.replace('USERNAME',username).replace('HASH',hashed)
if '{$DOMAIN_NAME} {' not in base:raise SystemExit('STOP: expected site block missing')
p.write_text(base.replace('{$DOMAIN_NAME} {',block,1))
try:
 subprocess.run(['docker','exec','h8mart-ops-caddy-1','caddy','validate','--config','/etc/caddy/Caddyfile'],check=True)
 subprocess.run(['docker','exec','h8mart-ops-caddy-1','caddy','reload','--config','/etc/caddy/Caddyfile'],check=True)
except Exception:
 p.write_text(old)
 subprocess.run(['docker','exec','h8mart-ops-caddy-1','caddy','reload','--config','/etc/caddy/Caddyfile'])
 raise
print('Protected Console: https://h8mart-aien2frs.duckdns.org/console')
print('Private login saved at:',credentials)
print('Do not paste that file into chat or include it in evidence.')
subprocess.run(['docker','exec','h8mart-ops-postgres-1','psql','-X','-U','h8mart','-d','h8mart','-c',"SELECT order_id,status,amount,payment_ref FROM ops.refund_actions WHERE order_id LIKE 'VPS-CLOSE-20261210-%' ORDER BY order_id"])
d=json.loads(subprocess.check_output(['curl','-fsS','http://127.0.0.1:8080/console/api/mock'],text=True))
print('Payment calls:',d['payments']['calls'])
