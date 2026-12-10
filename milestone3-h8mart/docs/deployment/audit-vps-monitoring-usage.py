#!/usr/bin/env python3
"""Read-only monitoring, workflow publication and saved usage audit. No secrets exported."""
import sqlite3,json,subprocess,pathlib,datetime

def run(args):return subprocess.check_output(args,text=True)
def mount(container,dest):
 ms=json.loads(run(['docker','inspect',container]))[0]['Mounts']
 return pathlib.Path(next(x['Source'] for x in ms if x['Destination']==dest))
def readonly(path):return sqlite3.connect('file:'+str(path)+'?mode=ro',uri=True)
results={'environment':'VPS','audited_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).isoformat(),'read_only':True}
kuma=mount('h8mart-ops-uptime-kuma-1','/app/data')
files=[x for x in kuma.iterdir() if x.name in ('kuma.db','kuma.sqlite')]
if files:
 c=readonly(files[0]);results['kuma_integrity']=c.execute('PRAGMA quick_check').fetchone()[0]
 cols={x[1] for x in c.execute('PRAGMA table_info(monitor)')};safe=[x for x in ('id','name','type','active','interval') if x in cols]
 monitors=[dict(zip(safe,row)) for row in c.execute('SELECT '+','.join('"'+x+'"' for x in safe)+' FROM monitor')]
 results['monitors']=monitors
 results['heartbeat_history']=[{'monitor_id':row[0],'status':row[1],'count':row[2],'first':row[3],'last':row[4]} for row in c.execute('SELECT monitor_id,status,count(*),min(time),max(time) FROM heartbeat GROUP BY monitor_id,status')]
 results['recent_heartbeats']=[dict(zip(('monitor_id','status','time'),row)) for row in c.execute('SELECT monitor_id,status,time FROM heartbeat ORDER BY time DESC LIMIT 12')]
else:results['kuma_database']='not found under expected filenames; no files modified'
db=readonly(mount('h8mart-ops-n8n-1','/home/node/.n8n')/'database.sqlite')
ids=['YJX2VMM8C7a1DccI','SsoNv1JR9wLSPgyi','3eEMd5zyAwomfk6b','Rs2xxjwZmx1bEnMv','u45u6fvoRfmuOlYh','H8MerchantTelegramChat','H8StockNoticeDelivery','H8FinanceCallbacks','H8VPSCloseoutError']
results['workflow_states']=[{'id':r[0],'name':r[1],'active':bool(r[2])} for r in db.execute('SELECT id,name,active FROM workflow_entity WHERE id IN ('+','.join('?' for _ in ids)+')',ids)]
results['error_workflow_settings']=[]
for wid,settings in db.execute('SELECT id,settings FROM workflow_entity WHERE id IN (?,?,?,?)',ids[:4]):
 results['error_workflow_settings'].append({'workflow_id':wid,'errorWorkflow':json.loads(settings or '{}').get('errorWorkflow')})
results['waiting_executions']=db.execute("SELECT id,workflowId,status FROM execution_entity WHERE status='waiting'").fetchall()
usage=[]
for eid,raw in db.execute("SELECT e.id,d.data FROM execution_entity e JOIN execution_data d ON d.executionId=e.id WHERE e.workflowId='3eEMd5zyAwomfk6b' AND e.startedAt>='2026-12-10' ORDER BY e.id"):
 try:data=json.loads(raw)
 except ValueError:continue
 parts=data if isinstance(data,list) else [data]
 def ref(v):
  if isinstance(data,list) and isinstance(v,str) and v.isdigit() and int(v)<len(data):return data[int(v)]
  return v
 for index,item in enumerate(parts):
  if not isinstance(item,dict):continue
  for key in ('tokenUsage','tokenUsageEstimate','usage_metadata','usage'):
   if key not in item:continue
   obj=ref(item[key])
   if not isinstance(obj,dict):continue
   counts={k:v for k,v in obj.items() if k in ('input_tokens','output_tokens','total_tokens','promptTokens','completionTokens','totalTokens','prompt_tokens','completion_tokens') and isinstance(v,(int,float))}
   if counts:usage.append({'execution_id':eid,'source_field':key,'record_index':index,'counts':counts,'estimated':key=='tokenUsageEstimate'})
results['saved_usage_records']=usage
results['usage_limit']='Records are not summed as invoice billing. Duplicate representations and estimates must be reviewed; no fabricated completion counts or cost are supplied.'
results['compose_ps']=run(['docker','compose','-f','/home/ubuntu/h8mart-ops/compose.yaml','-f','/home/ubuntu/h8mart-ops/compose.vps.yaml','ps'])
out=pathlib.Path('/home/ubuntu/h8mart-ops/evidence/deploy/37-vps-monitoring-usage-audit.json');out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2),flush=True)
print('SAVED:',out)
