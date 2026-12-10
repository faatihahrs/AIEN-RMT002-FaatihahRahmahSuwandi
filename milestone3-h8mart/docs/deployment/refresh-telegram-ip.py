#!/usr/bin/env python3
"""Refresh the existing Telegram receiver's IP without discarding queued updates."""
import json,re,sqlite3,subprocess,time,urllib.request,urllib.parse

def run(args):return subprocess.check_output(args,text=True)
mount=run(['docker','inspect','--format','{{range .Mounts}}{{if eq .Destination "/home/node/.n8n"}}{{.Source}}{{end}}{{end}}','h8mart-ops-n8n-1']).strip()
db=sqlite3.connect('file:'+mount+'/database.sqlite?mode=ro',uri=True)
wid='H8MerchantTelegramChat'
row=db.execute('SELECT nodes FROM workflow_entity WHERE id=?',(wid,)).fetchone()
if not row:raise SystemExit('STOP: merchant receiver missing')
node=next(n for n in json.loads(row[0]) if n['type']=='n8n-nodes-base.telegramTrigger')
secret=re.sub(r'[^a-zA-Z0-9_-]','',wid+'_'+node['id'])
try:
 subprocess.run(['docker','exec','h8mart-ops-n8n-1','sh','-c','umask 077; n8n export:credentials --id=uada4vhNUKPE6kyV --decrypted --output=/tmp/h8-telegram-ip.json'],check=True,stdout=subprocess.DEVNULL)
 token=json.loads(run(['docker','exec','h8mart-ops-n8n-1','cat','/tmp/h8-telegram-ip.json']))[0]['data']['accessToken']
finally:subprocess.run(['docker','exec','h8mart-ops-n8n-1','rm','-f','/tmp/h8-telegram-ip.json'],stdout=subprocess.DEVNULL)
def api(method,data=None):
 req=urllib.request.Request('https://api.telegram.org/bot'+token+'/'+method,data=json.dumps(data).encode() if data else None,headers={'Content-Type':'application/json'})
 result=json.load(urllib.request.urlopen(req,timeout=20))
 if not result.get('ok'):raise SystemExit('Telegram operation failed')
 return result['result']
info=api('getWebhookInfo')
if node['webhookId'] not in info.get('url',''):raise SystemExit('STOP: another receiver owns this bot')
api('setWebhook',{'url':info['url'],'ip_address':'54.253.129.196','secret_token':secret,'allowed_updates':['message','callback_query'],'drop_pending_updates':False})
print('Telegram receiver refreshed; queued updates preserved.',flush=True)
time.sleep(8)
info=api('getWebhookInfo');print('Telegram target IP:',info.get('ip_address'));print('Pending updates:',info.get('pending_update_count'))
print(run(['docker','exec','h8mart-ops-postgres-1','psql','-X','-U','h8mart','-d','h8mart','-c',"SELECT order_id,status,amount,payment_ref FROM ops.refund_actions WHERE order_id IN ('VPS-CLOSE-20261210-APPROVE','VPS-CLOSE-20261210-DECLINE') ORDER BY order_id"]))
print('Payment calls:',json.load(urllib.request.urlopen('http://127.0.0.1:8080/console/api/mock',timeout=10))['payments']['calls'])
