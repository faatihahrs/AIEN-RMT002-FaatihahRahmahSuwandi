#!/usr/bin/env python3
"""Prepare imports using existing VPS credential IDs. Never reads credential secrets."""
import json, sys, pathlib, importlib.util
base=pathlib.Path(__file__).resolve().parents[2]
backup=pathlib.Path(sys.argv[1]); output=pathlib.Path(sys.argv[2]); output.mkdir(parents=True,exist_ok=True)
old=json.loads(backup.read_text()); mapping={}
for w in old:
 for n in w.get('nodes',[]):
  for kind,c in n.get('credentials',{}).items():
   k=(kind,c.get('name')); value=c.get('id')
   if k in mapping and mapping[k]!=value: raise SystemExit('STOP: conflicting credential IDs for '+str(k))
   mapping[k]=value
kuma=[n['parameters']['url'] for w in old if w.get('id')=='YJX2VMM8C7a1DccI' for n in w.get('nodes',[]) if '/api/push/' in str(n.get('parameters',{}).get('url',''))]
if len(kuma)!=1 or 'ISI_TOKEN' in kuma[0]:raise SystemExit('STOP: existing Kuma push URL missing')
spec=importlib.util.spec_from_file_location('native',base/'docs/prepare-vps-finance.py'); module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
files=['wf1-stock-sync-order-intake.json','wf2-merchant-data-tools.json','wf3-ai-merchant-assistant.json','wf4-compensation-refund.json','wf5-reliability-monitoring.json','wf1b-stock-notice-delivery.json','wf1c-manual-notice-review.json','wf3b-telegram-merchant-chat.json','wf4b-payment-reconciliation.json','wf4c-notification-retry.json']
for filename in files:
 w=json.loads((base/'workflows'/filename).read_text())
 if filename=='wf4-compensation-refund.json':w=module.prepare(w,'8795919880')
 w['active']=False
 for n in w['nodes']:
  for kind,c in n.get('credentials',{}).items():
   k=(kind,c.get('name'))
   if k not in mapping:raise SystemExit('STOP: target credential not found: '+str(k))
   c['id']=mapping[k]
  if n['type']=='n8n-nodes-base.scheduleTrigger':n['disabled']=True
  p=n.get('parameters',{})
  if 'ISI_TOKEN_PUSH_KUMA' in str(p.get('url','')):p['url']=kuma[0]
  for field in ('url','endpointUrl','sseEndpoint'):
   if isinstance(p.get(field),str):
    p[field]=p[field].replace('http://localhost:5678','http://n8n:5678').replace('http://127.0.0.1:5678','http://n8n:5678').replace('http://phase3-n8n-1:5678','http://n8n:5678')
 text=json.dumps(w,ensure_ascii=False,indent=2)
 if 'GANTI-ID-' in text or 'ISI_TOKEN_PUSH_KUMA' in text:raise SystemExit('STOP: unresolved placeholder '+filename)
 (output/filename).write_text(text+'\n');(output/filename).chmod(0o600)
 print('Prepared:',w['name'])
# Explicitly inspect same-bot active receivers before switching ownership.
bot=mapping[('telegramApi','Telegram account')]
receivers=[(w['id'],w['name']) for w in old if w.get('active') and any(n['type']=='n8n-nodes-base.telegramTrigger' and n.get('credentials',{}).get('telegramApi',{}).get('id')==bot for n in w.get('nodes',[]))]
print('Existing same-bot receivers:',receivers)
if any(i not in ('H8FinanceCallbacks','H8MerchantTelegramChat') for i,_ in receivers):raise SystemExit('STOP: additional bot receiver needs review')
print('TARGET FILES PREPARED. No imports or database changes performed.')
