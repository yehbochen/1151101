import os,tempfile,unittest,uuid
from datetime import datetime,timezone,timedelta
T=tempfile.TemporaryDirectory()
os.environ["DATABASE_PATH"]=T.name+"/test.sqlite3"
from app.main import app,conn
from fastapi.testclient import TestClient

class Integration(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.ctx=TestClient(app);cls.c=cls.ctx.__enter__()
  cls.tokens={}
  for a in ['member','member2','staff','repair','admin','reviewer']:
   cls.tokens[a]=cls.c.post('/api/v1/auth/demo',json={'account':a}).json()['token']
 @classmethod
 def tearDownClass(cls):cls.ctx.__exit__(None,None,None);T.cleanup()
 def call(self,method,path,role='member',body=None,status=200,key=None):
  h={'Authorization':'Bearer '+self.tokens[role]}
  if key:h['Idempotency-Key']=key
  r=self.c.request(method,'/api/v1'+path,headers=h,json=body)
  self.assertEqual(r.status_code,status,r.text)
  return r.json()
 def test_01_seed(self):
  for b,n,m in [(1,120,1500),(2,100,1200),(3,80,1000)]:
   r=self.call('GET',f'/reports?branch_id={b}');self.assertEqual((r['staff'],r['members'],r['assets']),(n,m,50))
  with conn() as c:
   self.assertEqual(c.execute('PRAGMA foreign_key_check').fetchall(),[])
   self.assertEqual(c.execute('SELECT COUNT(*) FROM job_catalog').fetchone()[0],19)
 def test_02_tip_idempotent_transparency_and_refund(self):
  x={'branch_id':1,'staff_id':1,'amount_minor':123400,'receipt_mode':'company_collected','method':'sandbox_bank','acknowledged':True}
  key=uuid.uuid4().hex
  r=self.call('POST','/tips','member',x,key=key)
  self.assertEqual(r,self.call('POST','/tips','member',x,key=key))
  self.call('POST','/tips','member',{**x,'amount_minor':999},409,key)
  for role in ['member','staff','admin','reviewer']:
   rows=self.call('GET','/tips?branch_id=1',role);a=next(t for t in rows if t['tip_id']==r['tip_id'])
   self.assertEqual(a['gross_tip'],123400);self.assertEqual(a['employee_minor']+a['company_minor'],123400)
   self.assertEqual(a['gateway_tx_id'],r['transaction']['gateway_tx_id'])
  self.assertFalse(any(t['tip_id']==r['tip_id'] for t in self.call('GET','/tips?branch_id=1','member2')))
  for role in ('member','staff','admin'):
   allocation=self.call('GET',f'/tips/{r["tip_id"]}/allocation',role)
   self.assertEqual(allocation['gross_minor'],123400)
   self.assertEqual(sum(x['minor'] for x in allocation['planned'])+allocation['reserve_minor'],allocation['company_minor'])
  self.call('GET',f'/tips/{r["tip_id"]}/allocation','member2',status=403)
  self.call('POST','/refunds','member2',{'payment_id':a['payment_id'],'reason':'無權'},403)
  rr=self.call('POST','/refunds','member',{'payment_id':a['payment_id'],'reason':'測試退款'})
  self.call('POST',f'/refunds/{rr["id"]}/approve','admin',{},403)
  self.call('POST',f'/refunds/{rr["id"]}/approve','reviewer',{})
  self.call('POST',f'/refunds/{rr["id"]}/approve','reviewer',{},409)
  self.assertEqual(next(t for t in self.call('GET','/tips?branch_id=1') if t['tip_id']==r['tip_id'])['status'],'refunded')
  self.assertTrue(self.call('GET','/settlements?branch_id=1','admin')['ledger_balanced'])
  self.call('POST','/tips','member',{**x,'method':'live_card'},422,uuid.uuid4().hex)
 def test_03_deposit_booking_conflict_consent_and_cancel(self):
  rooms=self.call('GET','/rooms?branch_id=1');start=datetime.now(timezone.utc)+timedelta(hours=2);end=start+timedelta(hours=1)
  x={'branch_id':1,'room_id':rooms[0]['room_id'],'staff_id':1,'start_at':start.isoformat(),'end_at':end.isoformat(),'method':'sandbox_card'}
  r=self.call('POST','/bookings','member',x,key=uuid.uuid4().hex)
  self.assertEqual(r['status'],'pending')
  self.call('POST','/bookings','member2',x,409,uuid.uuid4().hex)
  bid=r['booking_id']
  self.call('POST','/refunds','member',{'payment_id':r['payment_id'],'reason':'未取消預約'},409)
  for role in ('member','staff','admin'):
   self.assertTrue(any(p['payment_id']==r['payment_id'] for p in self.call('GET','/payments?branch_id=1',role)))
  self.call('POST',f'/bookings/{bid}/respond','repair',{'decision':'accept'},403)
  self.call('POST',f'/bookings/{bid}/respond','staff',{'decision':'accept'})
  for role in ('member','staff','admin'):
   b=next(b for b in self.call('GET','/bookings?branch_id=1',role) if b['booking_id']==bid);self.assertEqual(b['status'],'confirmed');self.assertEqual(b['deposit_minor'],100000)
  self.call('POST',f'/bookings/{bid}/cancel','member',{'reason':'測試'})
  rr=next(x for x in self.call('GET','/refunds?branch_id=1','reviewer') if x['payment_id']==r['payment_id'])
  self.call('POST',f'/refunds/{rr["id"]}/approve','reviewer',{})
  b=next(b for b in self.call('GET','/bookings?branch_id=1') if b['booking_id']==bid);self.assertEqual(b['deposit_status'],'refunded')
  # Separate bar policy and no shared deposit.
  bar=next(r for r in rooms if r['room_type']=='bar');x.update(room_id=bar['room_id'],staff_id=None)
  b2=self.call('POST','/bookings','member',x,key=uuid.uuid4().hex)
  self.assertEqual(next(b for b in self.call('GET','/bookings?branch_id=1') if b['booking_id']==b2['booking_id'])['deposit_minor'],30000)
 def test_04_maintenance_end_to_end(self):
  a=self.call('GET','/assets?branch_id=1')[0];aid=a['id']
  r=self.call('POST',f'/assets/{aid}/fault','staff',{'issue':'測試故障'});tid=r['id']
  self.call('POST',f'/assets/{aid}/fault','staff',{'issue':'重複'},409)
  self.call('POST',f'/maintenance/{tid}/transition','admin',{'action':'assign','staff_id':1},409)
  self.call('POST',f'/maintenance/{tid}/transition','admin',{'action':'assign','staff_id':9})
  self.call('POST',f'/maintenance/{tid}/transition','repair',{'action':'start'})
  self.call('POST',f'/maintenance/{tid}/transition','repair',{'action':'complete','resolution':'測試完成'})
  self.call('POST',f'/maintenance/{tid}/transition','repair',{'action':'approve'},403)
  self.assertEqual(next(a for a in self.call('GET','/assets?branch_id=1') if a['id']==aid)['status'],'inspection')
  self.call('POST',f'/maintenance/{tid}/transition','admin',{'action':'approve'})
  for role in ['member','staff','admin']:
   self.assertEqual(next(a for a in self.call('GET','/assets?branch_id=1',role) if a['id']==aid)['status'],'standby')
 def test_05_support_consent(self):
  start=datetime.now(timezone.utc)-timedelta(minutes=1);end=start+timedelta(minutes=10)
  r=self.call('POST','/support','admin',{'staff_id':1,'to_branch':2,'start_at':start.isoformat(),'end_at':end.isoformat(),'reason':'測試跨館'})
  id=r['id']
  self.call('POST',f'/support/{id}/transition','admin',{'action':'activate'},409)
  self.call('POST',f'/support/{id}/transition','repair',{'action':'accept'},403)
  self.call('POST',f'/support/{id}/transition','staff',{'action':'accept'})
  # Bar reservation had no staff assignment and old assigned booking cancelled.
  self.call('POST',f'/support/{id}/transition','admin',{'action':'activate'})
  self.assertTrue(any(s['staff_id']==1 for s in self.call('GET','/staff?branch_id=2')))
  self.call('POST',f'/support/{id}/transition','admin',{'action':'return'})
  self.assertTrue(any(s['staff_id']==1 for s in self.call('GET','/staff?branch_id=1')))
 def test_06_privacy_and_integrity(self):
  self.call('POST','/members/me/leaderboard','member',{'opt_in':False})
  self.assertFalse(any(r['name']=='會員 M0001' for r in self.call('GET','/rankings?branch_id=1','member2')['members']))
  self.assertTrue(any(r['name']=='會員 M0001' for r in self.call('GET','/rankings?branch_id=1','admin')['members']))
  self.call('GET','/audit-logs?branch_id=1','member',status=403)
  self.call('GET','/settlements?branch_id=1','staff',status=403)
  with conn() as c:
   self.assertFalse(c.execute('SELECT payment_id FROM ledger_entries GROUP BY payment_id HAVING SUM(amount_minor)!=0').fetchall())
   self.assertFalse(c.execute('PRAGMA foreign_key_check').fetchall())
   with self.assertRaises(Exception):c.execute("DELETE FROM audit_logs")
if __name__=='__main__':unittest.main(verbosity=2)
