#!/usr/bin/env python3
"""Fresh mock-payment checks; does not reset the provider or modify existing orders."""
from pathlib import Path
import json,urllib.request,time
p=Path('/home/ubuntu/h8mart-deploy-20261210/docs/deployment/verify-vps-initial.py')
s=p.read_text();a=s.index("cli('export:workflow'");b=s.index('# Read just');end=s.index("results={'environment'")
exec(compile(s[:a]+s[b:end],str(p),'exec'))
results={'environment':'VPS','checks':{}}
out=Path('/home/ubuntu/h8mart-ops/evidence/deploy/24-vps-payment-and-finance-tests.json');out.parent.mkdir(parents=True,exist_ok=True)
def save(k,v):
 results['checks'][k]=v;out.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n');print(k,json.dumps(v,ensure_ascii=False),flush=True)
def payment_calls():
 return json.load(urllib.request.urlopen('http://127.0.0.1:8080/console/api/mock',timeout=10))['payments']['calls']
save('payment_calls_before',payment_calls())
for suffix,amount,status in [('VOUCHER',80000,'active'),('AUTO',80000,'failed'),('APPROVE',100001,'failed'),('DECLINE',100001,'failed')]:
 oid='VPS-CLOSE-20261210-'+suffix
 q="INSERT INTO core.orders SELECT (jsonb_populate_record(NULL::core.orders,to_jsonb(o)||jsonb_build_object('order_id','"+oid+"','total_amount',"+str(amount)+",'status','"+status+"','payment_status','captured','order_date',current_date))).* FROM core.orders o WHERE merchant_id='M001' ORDER BY order_id LIMIT 1 ON CONFLICT(order_id) DO NOTHING"
 sql(q)
 save('fixture_'+suffix,sql("SELECT order_id||' / '||status||' / '||payment_status||' / '||total_amount FROM core.orders WHERE order_id='"+oid+"'"))
for label,path,body in [
 ('voucher','delivery-late',{'event':'delivery.late','order_id':'VPS-CLOSE-20261210-VOUCHER','minutes_late':10}),
 ('auto_refund','order-failed',{'event':'order.failed','order_id':'VPS-CLOSE-20261210-AUTO','reason':'kurir_tidak_ada'})]:
 first=request('/webhook/'+path,body);save(label,first)
 if first['http']!=200:raise SystemExit('STOP: first mock action did not complete; investigate before retrying')
 before=payment_calls();save(label+'_replay',request('/webhook/'+path,body));after=payment_calls()
 save(label+'_replay_payment_call_delta',after-before)
 if after!=before:raise SystemExit('STOP: replay made another provider call')
save('calls_before_finance',payment_calls())
for suffix in ('APPROVE','DECLINE'):
 save('finance_'+suffix,request('/webhook/order-failed',{'event':'order.failed','order_id':'VPS-CLOSE-20261210-'+suffix,'reason':'kurir_tidak_ada'}))
time.sleep(3)
save('calls_after_pending_finance',payment_calls())
save('finance_pending_rows',sql("SELECT json_agg(r) FROM (SELECT order_id,status,amount FROM ops.refund_actions WHERE order_id IN ('VPS-CLOSE-20261210-APPROVE','VPS-CLOSE-20261210-DECLINE') ORDER BY order_id) r"))
print('Before clicking: capture the two pending Finance messages with buttons and the pending Refund rows.',flush=True)
print('Then approve ONLY VPS-CLOSE-20261210-APPROVE and decline ONLY VPS-CLOSE-20261210-DECLINE.',flush=True)
print('Saved:',out,flush=True)
