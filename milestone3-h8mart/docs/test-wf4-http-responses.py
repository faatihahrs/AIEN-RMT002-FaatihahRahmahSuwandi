import requests,json,time,subprocess,uuid,pathlib
cfg={}
for l in pathlib.Path('h8mart-ops/.env').read_text().splitlines():
 if '=' in l and not l.lstrip().startswith('#'):
  k,v=l.split('=',1);cfg[k.strip()]=v.strip().strip('\"\'')
h={'X-H8Mart-Token':cfg['WEBHOOK_TOKEN']}; results=[]
def sql(q):
 p=subprocess.run(['docker','exec','-i','h8mart-ops-postgres-1','sh','-c','psql -X -At -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],input=q,text=True,capture_output=True);assert p.returncode==0,p.stderr;return p.stdout.strip()
def run(name,b,code,status,path='h8mart-compensation'):
 r=requests.post('http://localhost:5678/webhook/'+path,headers=h,json=b,timeout=45)
 try:body=r.json()
 except:body={'raw':r.text[:300]}
 ok=r.status_code==code and body.get('status')==status
 results.append({'test':name,'code':r.status_code,'body':body,'passed':ok});print(name,r.status_code,json.dumps(body),flush=True)
 return body
for i in range(20):
 try:
  if requests.get('http://localhost:5678/healthz',timeout=2).status_code==200:break
 except:pass
 time.sleep(1)
run('Invalid event',{'event':'bad','order_id':'LOCAL-NO'},422,'ditolak')
run('Missing order',{'event':'order.failed','order_id':'LOCAL-NO-SUCH-ORDER'},404,'ditolak')
run('Invalid delay',{'event':'delivery.late','order_id':'HM-SP-003','minutes_late':0},422,'ditolak','delivery-late')
for typ,amount,pay in [('refund',80000,'captured'),('voucher',80000,'captured'),('ineligible',80000,'unpaid'),('approval',100001,'captured'),('failure',80000,'captured')]:
 oid='LOCAL-RESP-'+uuid.uuid4().hex[:8]+('-099' if typ=='failure' else '')
 sql("INSERT INTO core.orders SELECT '"+oid+"',customer_id,merchant_id,zone,current_date,clock_timestamp(),'failed',NULL,"+str(amount)+",'"+pay+"',NULL FROM core.orders WHERE order_id='HM-SP-004';")
 b={'event':'delivery.late' if typ=='voucher' else 'order.failed','order_id':oid}
 if typ=='voucher':b['minutes_late']=15
 code,status=(409,'ditolak') if typ=='ineligible' else (202,'pending_approval') if typ=='approval' else (502,'review_required') if typ=='failure' else (200,'voucher_issued' if typ=='voucher' else 'refunded')
 body=run(typ,b,code,status,'delivery-late' if typ=='voucher' else 'order-failed')
 if typ in ['refund','voucher','approval','failure']:
  body=run(typ+' replay',b,409 if typ=='failure' else code,'review_required' if typ=='failure' else status)
pathlib.Path('h8mart-ops/evidence/safeguards/15-wf4-http-responses.json').write_text(json.dumps(results,indent=2)+'\n')
assert all(x['passed'] for x in results),'Some response tests failed'
