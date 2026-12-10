#!/usr/bin/env python3
"""Controlled VPS stock/digest/validation checks. Uses the target credential privately."""
import copy,datetime,http.client,json,pathlib,socket,ssl,subprocess,time,uuid
root=pathlib.Path('/home/ubuntu/h8mart-deploy-20261210'); root.mkdir(exist_ok=True)
private=root/'verification-private';private.mkdir(mode=0o700,exist_ok=True)
def run(args):return subprocess.check_output(args,text=True)
def cli(*args):subprocess.run(['docker','exec','h8mart-ops-n8n-1','n8n',*args],check=True,stdout=subprocess.DEVNULL)
def sql(q):return run(['docker','exec','h8mart-ops-postgres-1','psql','-X','-U','h8mart','-d','h8mart','-Atc',q]).strip()
if '--resume' not in __import__('sys').argv:
    cli('export:workflow','--id=YJX2VMM8C7a1DccI','--output=/tmp/h8mart-wf1-before-checks.json')
    subprocess.run(['docker','cp','h8mart-ops-n8n-1:/tmp/h8mart-wf1-before-checks.json',str(private/'wf1-before-checks.json')],check=True,stdout=subprocess.DEVNULL)
    w=json.loads((private/'wf1-before-checks.json').read_text())[0]
    original=next(n for n in w['nodes'] if n['name']=='Terima order.created')
    for label,path,target,y in [('VPS Verification Stock','h8mart-vps-stock-check-20261210','Mulai Sinkron',-600),('VPS Verification Digest','h8mart-vps-digest-check-20261210','Hitung KPI Hari Data Terakhir',600)]:
     w['nodes']=[n for n in w['nodes'] if n['name']!=label]
     w['nodes'].append({'id':str(uuid.uuid4()),'webhookId':str(uuid.uuid4()),'name':label,'type':'n8n-nodes-base.webhook','typeVersion':original['typeVersion'],'position':[-600,y],'parameters':{'httpMethod':'POST','path':path,'authentication':'headerAuth','responseMode':'onReceived','options':{}},'credentials':copy.deepcopy(original['credentials'])})
     w['connections'][label]={'main':[[{'node':target,'type':'main','index':0}]]}
    p=private/'wf1-with-checks.json';p.write_text(json.dumps([w]));p.chmod(0o600)
    subprocess.run(['docker','cp',str(p),'h8mart-ops-n8n-1:/tmp/h8mart-wf1-with-checks.json'],check=True,stdout=subprocess.DEVNULL)
    cli('import:workflow','--input=/tmp/h8mart-wf1-with-checks.json')
    cli('publish:workflow','--id=YJX2VMM8C7a1DccI')
    subprocess.run(['docker','restart','h8mart-ops-n8n-1'],check=True,stdout=subprocess.DEVNULL)
# Read just the target webhook credential, never print or persist its decrypted value on the host.
try:
 subprocess.run(['docker','exec','h8mart-ops-n8n-1','sh','-c','umask 077; n8n export:credentials --id=h8martWebhook --decrypted --output=/tmp/h8mart-check-credential.json'],check=True,stdout=subprocess.DEVNULL)
 credential=json.loads(run(['docker','exec','h8mart-ops-n8n-1','cat','/tmp/h8mart-check-credential.json']))[0]['data']
finally:subprocess.run(['docker','exec','h8mart-ops-n8n-1','rm','-f','/tmp/h8mart-check-credential.json'],stdout=subprocess.DEVNULL)
headers={'Content-Type':'application/json',credential['name']:credential['value']}
def request(path,body=None,auth=True):
 c=http.client.HTTPSConnection('h8mart-aien2frs.duckdns.org',timeout=100)
 c.sock=ssl.create_default_context().wrap_socket(socket.create_connection(('54.253.129.196',443),timeout=10),server_hostname='h8mart-aien2frs.duckdns.org')
 c.sock.settimeout(120)
 c.request('POST' if body is not None else 'GET',path,json.dumps(body) if body is not None else None,headers if auth else {'Content-Type':'application/json'})
 r=c.getresponse();text=r.read().decode();code=r.status;c.close()
 try:text=json.loads(text)
 except ValueError:pass
 return {'http':code,'body':text}
for _ in range(40):
 try:
  if request('/healthz',auth=False)['http']==200:break
 except Exception:pass
 time.sleep(1)
else:raise SystemExit('STOP: n8n did not become healthy')
results={'environment':'VPS','tested_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).isoformat(),'checks':{}}
for i in (1,2):
 before=int(sql('SELECT coalesce(max(run_id),0) FROM ops.sync_runs'))
 result=request('/webhook/h8mart-vps-stock-check-20261210',{})
 if result['http']!=200:raise SystemExit('STOP: stock verification webhook failed '+str(result['http']))
 for _ in range(90):
  latest=int(sql('SELECT coalesce(max(run_id),0) FROM ops.sync_runs'))
  if latest>before:break
  time.sleep(1)
 else:raise SystemExit('STOP: no new stock sync record; inspect WF1/WF5 executions')
 results['checks']['stock_run_'+str(i)]=json.loads(sql("SELECT row_to_json(s) FROM (SELECT run_id,merchants_ok,merchants_total,rows_synced,new_stockouts,duration_ms FROM ops.sync_runs ORDER BY run_id DESC LIMIT 1) s"))
 print('STOCK RUN',i,results['checks']['stock_run_'+str(i)],flush=True);time.sleep(2)
results['checks']['unique_stock']=sql('SELECT count(*)||\' total / \'||count(DISTINCT (merchant_id,product_id))||\' unique\' FROM core.merchant_stock')
results['checks']['stock_gate']=sql("SELECT merchant_id||':'||state FROM ops.stock_gate ORDER BY merchant_id")
for path in ['h8mart-order-created','h8mart-merchant-question','delivery-late','order-failed']:
 results['checks']['invalid_'+path]=request('/webhook/'+path,{})
results['checks']['assistant_D01']=request('/webhook/h8mart-merchant-question',{'merchant_id':'M003','question':'Kenapa order saya banyak batal kemarin?'})
results['checks']['digest_trigger']=request('/webhook/h8mart-vps-digest-check-20261210',{})
results['checks']['digest_sql']=sql("SELECT count(*)||' orders / '||count(*) FILTER(WHERE status IN ('cancelled','failed'))||' cancelled or failed' FROM core.orders WHERE order_date=(SELECT hari_data_terakhir FROM core.data_info)")
# Provider acceptance and Telegram receipt must be inspected separately; triggering is not delivery proof.
out=pathlib.Path('/home/ubuntu/h8mart-ops/evidence/deploy/20-vps-initial-functional-tests.json');out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False,indent=2),flush=True)
print('Saved:',out)
print('Temporary authenticated stock/digest hooks remain installed for evidence capture; remove using the saved pre-check WF1 after testing.')
