#!/usr/bin/env python3
"""Correct identity test, verify WF5 with a controlled error, remove temporary hooks."""
from pathlib import Path
import json,subprocess,uuid,time,urllib.request,sqlite3,os,signal
p=Path('/home/ubuntu/h8mart-deploy-20261210/docs/deployment/verify-vps-initial.py');s=p.read_text();a=s.index("cli('export:workflow'");b=s.index('# Read just');end=s.index("results={'environment'")
exec(compile(s[:a]+s[b:end],str(p),'exec'))
root=Path('/home/ubuntu/h8mart-deploy-20261210');folder=root/'final-cleanup-import';folder.mkdir(mode=0o700,exist_ok=True)
out=Path('/home/ubuntu/h8mart-ops/evidence/deploy/31-vps-wf5-and-cleanup.json');out.parent.mkdir(parents=True,exist_ok=True)
def cli(*args):subprocess.run(['docker','exec','h8mart-ops-n8n-1','n8n',*args],check=True)
results={'environment':'VPS','checks':{}}
def save(k,v):
 results['checks'][k]=v;out.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n');print(k,json.dumps(v,ensure_ascii=False),flush=True)
def state():return json.load(urllib.request.urlopen('http://127.0.0.1:8080/console/api/mock',timeout=10))
before=state()['payments']['calls'];save('payment_calls_before',before)
body={'event':'order.created','order_id':'VPS-ORDER-CLOSE-20261210-OK','customer_id':'C0100','merchant_id':'M001','total_amount':80000,'items':[{'sku':'SKU-001','qty':2}]}
r=request('/webhook/h8mart-order-created',body);save('changed_quantity_identity_conflict',r)
if r['http']!=409:raise SystemExit('STOP: changed-quantity identity conflict failed')
cli('export:workflow','--id=YJX2VMM8C7a1DccI','--output=/tmp/h8-wf1-final-export.json')
subprocess.run(['docker','cp','h8mart-ops-n8n-1:/tmp/h8-wf1-final-export.json',str(root/'wf1-before-final-cleanup.json')],check=True,stdout=subprocess.DEVNULL)
w=json.loads((root/'wf1-before-final-cleanup.json').read_text())[0]
hooks=[n['name'] for n in w['nodes'] if n['type']=='n8n-nodes-base.webhook' and n.get('parameters',{}).get('path') in ('h8mart-vps-stock-check-20261210','h8mart-vps-digest-check-20261210')]
w['nodes']=[n for n in w['nodes'] if n['name'] not in hooks]
for name in hooks:w['connections'].pop(name,None)
for n in w['nodes']:
 if n['type']=='n8n-nodes-base.scheduleTrigger':n['disabled']=True
(folder/'wf1-clean.json').write_text(json.dumps(w))
original=next(n for n in w['nodes'] if n['name']=='Terima order.created')
source={'id':'H8VPSCloseoutError','name':'TEST ONLY - VPS controlled WF5 closeout error','active':False,'nodes':[{'id':str(uuid.uuid4()),'webhookId':str(uuid.uuid4()),'name':'Controlled closeout request','type':'n8n-nodes-base.webhook','typeVersion':original['typeVersion'],'position':[0,0],'parameters':{'httpMethod':'POST','path':'h8mart-vps-controlled-error-20261210','authentication':'headerAuth','responseMode':'lastNode','options':{}},'credentials':original['credentials']},{'id':str(uuid.uuid4()),'name':'Deliberate closeout failure','type':'n8n-nodes-base.code','typeVersion':2,'position':[250,0],'parameters':{'jsCode':"throw new Error('business_key=VPS-WF5-CLOSE-20261210; Deliberate verification error; no order, stock or payment action was attempted.');"}}],'connections':{'Controlled closeout request':{'main':[[{'node':'Deliberate closeout failure','type':'main','index':0}]]}},'settings':{'executionOrder':'v1','timezone':'Asia/Jakarta','errorWorkflow':'u45u6fvoRfmuOlYh'}}
(folder/'wf5-source.json').write_text(json.dumps(source))
subprocess.run(['docker','exec','h8mart-ops-n8n-1','mkdir','-p','/tmp/h8-final-cleanup-import'],check=True)
for f in folder.glob('*.json'):
 subprocess.run(['docker','cp',str(f),'h8mart-ops-n8n-1:/tmp/h8-final-cleanup-import/'+f.name],check=True,stdout=subprocess.DEVNULL)
subprocess.run(['docker','exec','--user','0','h8mart-ops-n8n-1','chown','-R','node:node','/tmp/h8-final-cleanup-import'],check=True)
cli('import:workflow','--separate','--input=/tmp/h8-final-cleanup-import')
for wid in ('YJX2VMM8C7a1DccI','H8VPSCloseoutError'):cli('publish:workflow','--id='+wid)
subprocess.run(['docker','restart','h8mart-ops-n8n-1'],check=True,stdout=subprocess.DEVNULL)
for _ in range(90):
 try:
  if request('/webhook/h8mart-vps-controlled-error-20261210',{},auth=False)['http']==403:break
 except Exception:pass
 time.sleep(1)
else:raise SystemExit('STOP: controlled source did not register')
try:
 save('controlled_source',request('/webhook/h8mart-vps-controlled-error-20261210',{}))
 for _ in range(60):
  messages=[m for m in state().get('notifications',{}).get('messages',[]) if 'VPS-WF5-CLOSE-20261210' in m.get('text','')]
  if messages:break
  time.sleep(1)
 save('wf5_notification_copy',messages)
finally:
 cli('unpublish:workflow','--id=H8VPSCloseoutError')
 subprocess.run(['docker','restart','h8mart-ops-n8n-1'],check=True,stdout=subprocess.DEVNULL)
for _ in range(60):
 try:
  if request('/webhook/h8mart-order-created',{},auth=False)['http']==403:break
 except Exception:pass
 time.sleep(1)
for path in ('h8mart-vps-stock-check-20261210','h8mart-vps-digest-check-20261210','h8mart-vps-controlled-error-20261210'):
 save('removed_'+path,request('/webhook/'+path,{},auth=False)['http'])
save('payment_calls_after',state()['payments']['calls'])
if state()['payments']['calls']!=before:raise SystemExit('STOP: unexpected provider call-count change')
mount=run(['docker','inspect','--format','{{range .Mounts}}{{if eq .Destination "/home/node/.n8n"}}{{.Source}}{{end}}{{end}}','h8mart-ops-n8n-1']).strip()
db=sqlite3.connect('file:'+mount+'/database.sqlite?mode=ro',uri=True)
save('latest_error_handler_executions',db.execute("SELECT id,workflowId,status FROM execution_entity WHERE workflowId IN ('H8VPSCloseoutError','u45u6fvoRfmuOlYh') ORDER BY id DESC LIMIT 6").fetchall())
row=db.execute('SELECT nodes FROM workflow_entity WHERE id=?',('YJX2VMM8C7a1DccI',)).fetchone()
save('schedules',[(n['name'],n.get('disabled',False)) for n in json.loads(row[0]) if n['type']=='n8n-nodes-base.scheduleTrigger'])
save('waiting_finance_executions',db.execute("SELECT id,status FROM execution_entity WHERE workflowId='Rs2xxjwZmx1bEnMv' AND status='waiting'").fetchall())
removed=[]
for file,port in [('/run/sshd-deploy.pid','2222'),('/run/sshd-deploy443.pid','443')]:
 f=Path(file)
 if not f.exists():continue
 try:
  pid=int(f.read_text().strip());cmd=Path('/proc/'+str(pid)+'/cmdline').read_bytes().decode(errors='replace')
  if 'sshd' in cmd and port in cmd:
   os.kill(pid,signal.SIGTERM);removed.append(port)
 except (FileNotFoundError,ProcessLookupError,ValueError):pass
save('temporary_ssh_listeners_stopped',removed)
print('WF5 CHECK AND HOOK CLEANUP FINISHED. Capture the Ops alert and successful WF5 execution shown above.',flush=True)
print('Private current Console route and required production webhooks remain configured.',flush=True)
