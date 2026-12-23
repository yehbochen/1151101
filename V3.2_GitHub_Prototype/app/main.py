"""V3.2 sandbox. All money and identities are synthetic; no live payment integrations."""
from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from contextlib import contextmanager, asynccontextmanager
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sqlite3, os, secrets, hashlib, json, uuid
ROOT=Path(__file__).resolve().parents[1]
if os.getenv("APP_ENV","sandbox")!="sandbox":raise RuntimeError("V3.2 尚未核准正式上線；只允許 sandbox")
DB=Path(os.getenv("DATABASE_PATH",str(ROOT/"data"/"demo.sqlite3")))
JOB_NAMES=[
("首席荷官","桌遊活動主持","非投注活動帶領"),("實習荷官","桌遊活動助理","受督導活動協助"),("發牌督導","桌遊活動督導","活動品質與交接"),("場內陪聊師","公開社交接待","公開區域接待"),("VIP 專屬侍應","貴賓服務員","餐飲與接待"),("包廂管家","包廂管家","包廂交接與服務"),("視聽音響技師","音響技師","影音檢修"),("直播互動主理","演藝與直播主理","唱歌、舞蹈、直播需技能認證"),("合規設備維運","設備修繕員","非投注設備維護"),("貴賓接待禮賓","迎賓禮賓","接待、泊車需資格"),("實名核驗專員","身分核驗員","必要身分核對"),("門禁安管人員","安管人員","門禁與消防"),("VIP 伴遊護衛","安全護送員","合法安全護送"),("爭議調解稽核","爭議調解員","受理與移交，不自審"),("吧台調飲師","餐飲與調飲師","調飲、廚房、侍酒需資格"),("倉儲點數核銷","倉儲核銷員","物料與核銷"),("清潔場復專員","清潔場復員","清潔與安全檢查"),("輪班調度副理","輪班調度副理","公平調度"),("營運管理師","營運管理師","協調、派修、追蹤，不自行驗收")]
# Planned allocation, not actual expenses. All bps sum to 10000.
BUDGET=[("water","水費",200),("power","電費",1000),("gas","瓦斯",200),("insurance","保險",500),("payroll","人事與雇主成本",3500),("admin","行政管銷",800),("rent","場地租金",1600),("repair","設備修繕",700),("it","資訊與資安",500),("wellness","教育訓練與福利",400),("clean","清潔耗材",400),("other","其他核准支出",200)]
assert sum(x[2] for x in BUDGET)==10000
def now():return datetime.now(timezone.utc).isoformat(timespec="seconds")
def date(x):
 try:
  d=datetime.fromisoformat(x.replace("Z","+00:00"))
  if d.tzinfo is None:raise ValueError()
  return d.astimezone(timezone.utc).isoformat(timespec="seconds")
 except Exception:raise HTTPException(422,"時間需含時區")
def fail(status,msg):raise HTTPException(status,msg)
def conn():
 DB.parent.mkdir(exist_ok=True,parents=True)
 c=sqlite3.connect(DB,timeout=10,isolation_level=None);c.row_factory=sqlite3.Row
 c.execute("PRAGMA foreign_keys=ON");c.execute("PRAGMA busy_timeout=10000")
 return c
@contextmanager
def tx():
 c=conn()
 try:
  c.execute("BEGIN IMMEDIATE")
  yield c;c.commit()
 except: c.rollback();raise
 finally:c.close()
def allq(c,q,args=()):return [dict(r) for r in c.execute(q,args)]
def row(c,q,args=()):
 r=c.execute(q,args).fetchone();return dict(r) if r else None
def ins(c,t,**v):
 return c.execute(f"INSERT INTO {t} ({','.join(v)}) VALUES ({','.join('?' for _ in v)})",tuple(v.values())).lastrowid
def event(c,u,b,kind,table,id,detail=None):
 ins(c,"audit_logs",actor_user_id=u["user_id"],branch_id=b,action_code=kind,target_table=table,target_pk=str(id),diff_payload_json=json.dumps(detail or {},ensure_ascii=False),created_at=now(),request_id=uuid.uuid4().hex)
 ins(c,"outbox_events",branch_id=b,event_type=kind,entity_id=id,created_at=now())
def seed():
 with conn() as c:
  c.execute("PRAGMA journal_mode=WAL")
  c.executescript((ROOT/"app/schema.sql").read_text())
 with tx() as c:
  if row(c,"SELECT branch_id FROM branches LIMIT 1"):return
  for b,name,num,mem,rooms,bars in [(1,"台北旗艦館",120,1500,20,3),(2,"台中藝文館",100,1200,16,2),(3,"高雄港灣館",80,1000,12,2)]:
   ins(c,"branches",branch_id=b,branch_code=["TPE","TXG","KHH"][b-1],name=name,timezone="Asia/Taipei",status="active",created_at=now(),updated_at=now())
   for i in range(rooms):ins(c,"rooms",branch_id=b,room_type="vip_suite",capacity=8,billing_unit_min=15,status="available",name=f"包廂 {i+1:02}")
   for i in range(bars):ins(c,"rooms",branch_id=b,room_type="bar",capacity=12,billing_unit_min=30,status="available",name=f"酒吧區 {i+1:02}")
   for i in range(50):
    cat=["影音娛樂終端","卡拉OK 控制台","互動桌遊終端","舞台音響","公共區影音設備"][i//10]
    ins(c,"assets",branch_id=b,asset_code=f"{['TPE','TXG','KHH'][b-1]}-EQ-{i+1:03}",name=f"{cat} {i%10+1:02}",model=f"DEMO-{['AV','KTV','GAME','SND','DSP'][i//10]}-{i%10+1:02}",status="in_use" if i%11==0 else "standby")
  for t,n,d,l in [(1,"一般",7,1),(2,"銀卡",14,2),(3,"金卡",21,3),(4,"黑卡",30,4)]:
   ins(c,"membership_tiers",tier_id=t,tier_code=["BASE","SILVER","GOLD","BLACK"][t-1],tier_name=n,min_spend_threshold=None,privileges_json=json.dumps({"提前預約天數":d,"每月便利改期":l,"基本權利":"所有會員同等保障"},ensure_ascii=False),status="active",advance_days=d,reschedule_limit=l)
  for i,(src,n,duty) in enumerate(JOB_NAMES,1):ins(c,"job_catalog",code=f"R{i:02}",source_name=src,display_name=n,duty=duty)
  for rn in ["member","staff","admin","reviewer"]:ins(c,"roles",role_code=rn,role_name=rn)
  def user(name,role):
   uid=ins(c,"users",username=name,password_hash="DEMO_LOGIN_ONLY",is_locked=0)
   rid=row(c,"SELECT role_id FROM roles WHERE role_code=?",(role,))["role_id"]
   ins(c,"user_roles",user_id=uid,role_id=rid);return uid
  for name,role in [("demo-admin","admin"),("demo-reviewer","reviewer")]:user(name,role)
  count=0
  for b,n in [(1,120),(2,100),(3,80)]:
   for i in range(n):
    count+=1;job=f"R{i%19+1:02}";uid=user(f"staff-{count:03}","staff")
    sid=ins(c,"staff",user_id=uid,branch_id=b,current_branch_id=b,role_category=job,org_rank_level=1+(i%4),status="active",display_name=f"{['北','中','南'][b-1]}館員工 {i+1:03}",availability="available",demo_hourly_minor=(350+i%6*50)*100)
    ins(c,"staff_jobs",staff_id=sid,job_code=job,qualified=1)
  count=0
  for b,n in [(1,1500),(2,1200),(3,1000)]:
   for i in range(n):
    count+=1;uid=user(f"member-{count:04}","member")
    ins(c,"members",user_id=uid,home_branch_id=b,tier_id=(i%4)+1,status="active",display_name=f"會員 M{count:04}",leaderboard_opt_in=int(i%5==0),privacy_consent_at=now())
  ins(c,"deposit_policies",kind="vip_suite",version="DEMO-1",amount_minor=100000,advance_days=7,cancel_cutoff_hours=24,active=1)
  ins(c,"deposit_policies",kind="bar",version="DEMO-1",amount_minor=30000,advance_days=7,cancel_cutoff_hours=24,active=1)
  ins(c,"tip_policies",version="DEMO-1",employee_bps=8000,active=1,approved=0)
  for k,n,bps in BUDGET:ins(c,"budget_categories",code=k,name=n,bps=bps)
  for b in range(1,4):ins(c,"risk_cases",branch_id=b,category="上線閘門",severity="high",description="法規、會計、金流及敏感資料政策待核准；正式功能停用",status="open",created_at=now())
  # Synthetic consented transactions for first staff and members; use financial functions.
  for b,mid,sid in [(1,1,1),(2,1501,121),(3,2701,221)]:
   m=row(c,"SELECT * FROM members WHERE member_id=?",(mid,))
   for j in range(3):create_tip(c,{"user_id":m["user_id"],"member_id":mid},b,sid if j!=2 else None,(500+j*250)*100,"company_collected","sandbox_card")
@asynccontextmanager
async def life(app):
 seed();yield
app=FastAPI(title="智慧娛樂會所 V3.2 Sandbox",version="3.2.0",lifespan=life)
def identity(authorization:str=Header(default="")):
 if not authorization.startswith("Bearer "):fail(401,"請先登入示範帳號")
 h=hashlib.sha256(authorization[7:].encode()).hexdigest()
 with conn() as c:
  u=row(c,"""SELECT u.user_id,u.username,r.role_code role,m.member_id,m.home_branch_id,s.staff_id,s.current_branch_id FROM demo_sessions d JOIN users u ON d.user_id=u.user_id JOIN user_roles ur ON ur.user_id=u.user_id JOIN roles r ON ur.role_id=r.role_id LEFT JOIN members m ON m.user_id=u.user_id LEFT JOIN staff s ON s.user_id=u.user_id WHERE d.token_hash=? AND d.expires_at>? AND u.is_locked=0""",(h,now()))
  if not u:fail(401,"登入過期")
  return u
def allowed(u,*roles):
 if u["role"] not in roles:fail(403,"角色無權限")
def branch(c,b):
 if not row(c,"SELECT branch_id FROM branches WHERE branch_id=? AND status='active'",(b,)):fail(404,"分館不存在")
def asint(x,key,minimum=1,maximum=10**9):
 v=x.get(key)
 if type(v)!=int or not minimum<=v<=maximum:fail(422,f"{key} 格式或範圍錯誤")
 return v
def desc(x,k):
 v=x.get(k)
 if not isinstance(v,str) or not 1<=len(v.strip())<=300:fail(422,f"{k} 必填，限300字")
 return v.strip()
def method(x):
 m=x.get("method","sandbox_card")
 if m not in ["sandbox_card","sandbox_bank","sandbox_mobile","sandbox_cash"]:fail(422,"僅支援模擬支付")
 return m
def money(c,mid,b,kind,amt,m,parent=None):
 oid=ins(c,"orders",order_no="ORD-"+uuid.uuid4().hex[:12].upper(),member_id=mid,branch_id=b,channel_type=kind,gross_amount=amt,status="paid")
 pid=ins(c,"payments",order_id=oid,parent_payment_id=parent,gateway_tx_id="TX-"+uuid.uuid4().hex[:12].upper(),tx_type="refund" if parent else "charge",amount=amt,gateway_fee=0,status="succeeded",method=m,created_at=now(),is_simulated=1)
 return oid,pid
def entries(c,pid,b,amount,parts,external=False):
 assert sum(parts.values())==amount
 for k,v in {"direct_custody" if external else "sandbox_cash":amount,**{k:-v for k,v in parts.items()}}.items():
  if v:ins(c,"ledger_entries",payment_id=pid,account=k,amount_minor=v,branch_id=b,created_at=now())
def create_tip(c,u,b,sid,amt,mode,m):
 branch(c,b)
 if sid is not None:
  if not row(c,"SELECT staff_id FROM staff WHERE staff_id=? AND current_branch_id=? AND status='active'",(sid,b)):fail(409,"員工未在該館／已停用")
 elif mode=="employee_direct":fail(422,"公司支持不得選直接收款")
 p=row(c,"SELECT * FROM tip_policies WHERE active=1")
 emp=amt if sid and mode=="employee_direct" else amt*p["employee_bps"]//10000 if sid else 0
 co=amt-emp
 oid,pid=money(c,u["member_id"],b,"voluntary_tip",amt,m)
 tid=ins(c,"tips",member_id=u["member_id"],staff_id=sid,payment_id=pid,order_id=oid,gross_tip=amt,gateway_fee=0,settlement_status="settled",recipient_kind="employee" if sid else "company",receipt_mode=mode,company_minor=co,employee_minor=emp,policy_id=p["id"])
 entries(c,pid,b,amt,{"employee_payable":emp,"company_support":co},mode=="employee_direct")
 ins(c,"revenue_settlement_splits",order_id=oid,payment_id=pid,split_model="DEMO-1",allocation_json=json.dumps({"employee_minor":emp,"company_minor":co}),dispute_status="released",branch_id=b)
 event(c,u,b,"tip.created","tips",tid,{"payment_id":pid,"amount_minor":amt})
 return {"tip_id":tid,"transaction":row(c,"SELECT gateway_tx_id,amount FROM payments WHERE payment_id=?",(pid,))}
def idem(c,u,key,x,op):
 if not key or len(key)>100:fail(422,"必須提供 Idempotency-Key")
 h=hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
 prev=row(c,"SELECT * FROM idempotency_records WHERE user_id=? AND key=?",(u["user_id"],key))
 if prev:
  if prev["body_hash"]!=h:fail(409,"同一請求鍵內容不同")
  return json.loads(prev["response_json"])
 out=op();ins(c,"idempotency_records",user_id=u["user_id"],key=key,body_hash=h,response_json=json.dumps(out));return out
@app.post("/api/v1/auth/demo")
def login(x:dict):
 accounts={"member":"member-0001","member2":"member-0002","staff":"staff-001","repair":"staff-009","admin":"demo-admin","reviewer":"demo-reviewer"}
 if x.get("account") not in accounts:fail(422,"未知展示帳號")
 with tx() as c:
  u=row(c,"SELECT user_id FROM users WHERE username=?",(accounts[x["account"]],))
  token=secrets.token_urlsafe(32);ins(c,"demo_sessions",token_hash=hashlib.sha256(token.encode()).hexdigest(),user_id=u["user_id"],expires_at=(datetime.now(timezone.utc)+timedelta(hours=8)).isoformat(timespec="seconds"))
 return {"token":token}
@app.get("/api/v1/auth/me")
def me(u=Depends(identity)):return u
@app.get("/api/v1/branches")
def branches(u=Depends(identity)):
 with conn() as c:return allq(c,"SELECT * FROM branches")
@app.get("/api/v1/staff")
def staff_pool(branch_id:int,u=Depends(identity)):
 with conn() as c:return allq(c,"SELECT s.staff_id,s.display_name,s.availability,s.demo_hourly_minor,s.current_branch_id,j.display_name job,j.code FROM staff s JOIN job_catalog j ON s.role_category=j.code WHERE s.current_branch_id=? AND s.status='active' ORDER BY s.staff_id",(branch_id,))
@app.get("/api/v1/membership-tiers")
def tiers(u=Depends(identity)):
 with conn() as c:return allq(c,"SELECT * FROM membership_tiers")
@app.get("/api/v1/members/me")
def member(u=Depends(identity)):
 allowed(u,"member")
 with conn() as c:return row(c,"SELECT m.*,t.tier_name,t.advance_days FROM members m JOIN membership_tiers t USING(tier_id) WHERE member_id=?",(u["member_id"],))
@app.post("/api/v1/members/me/leaderboard")
def consent(x:dict,u=Depends(identity)):
 allowed(u,"member")
 if type(x.get("opt_in"))!=bool:fail(422,"需明確選擇")
 with tx() as c:
  c.execute("UPDATE members SET leaderboard_opt_in=? WHERE member_id=?",(int(x["opt_in"]),u["member_id"]))
  event(c,u,u["home_branch_id"],"privacy.changed","members",u["member_id"])
 return {"ok":True}
@app.get("/api/v1/rooms")
def rooms(branch_id:int,u=Depends(identity)):
 with conn() as c:return allq(c,"SELECT * FROM rooms WHERE branch_id=?",(branch_id,))
@app.get("/api/v1/assets")
def assets(branch_id:int,u=Depends(identity)):
 with conn() as c:return allq(c,"SELECT * FROM assets WHERE branch_id=?",(branch_id,))
@app.get("/api/v1/bookings")
def bookings(branch_id:int,u=Depends(identity)):
 q="""SELECT b.*,r.name room,m.display_name member,a.assign_id,a.staff_id,a.status assignment_status,s.display_name staff,d.amount_minor deposit_minor,d.status deposit_status FROM bookings b JOIN rooms r USING(room_id) JOIN members m USING(member_id) LEFT JOIN booking_assignments a USING(booking_id) LEFT JOIN staff s ON s.staff_id=a.staff_id LEFT JOIN booking_deposits d USING(booking_id) WHERE b.branch_id=?"""
 args=[branch_id]
 if u["role"]=="member":q+=" AND b.member_id=?";args.append(u["member_id"])
 if u["role"]=="staff":q+=" AND a.staff_id=?";args.append(u["staff_id"])
 with conn() as c:return allq(c,q+" ORDER BY b.booking_id DESC",args)
@app.get("/api/v1/deposit-policies")
def deposits(u=Depends(identity)):
 with conn() as c:return allq(c,"SELECT * FROM deposit_policies WHERE active=1")
@app.post("/api/v1/bookings")
def book(x:dict,u=Depends(identity),key:str=Header(default="",alias="Idempotency-Key")):
 allowed(u,"member")
 with tx() as c:
  def op():
   b=asint(x,"branch_id");rid=asint(x,"room_id");sid=x.get("staff_id");start=date(x.get("start_at",""));end=date(x.get("end_at",""))
   if end<=start or start<now():fail(422,"預約時段不正確")
   m=row(c,"SELECT t.advance_days FROM members m JOIN membership_tiers t USING(tier_id) WHERE member_id=?",(u["member_id"],))
   if start>(datetime.now(timezone.utc)+timedelta(days=m["advance_days"])).isoformat(timespec="seconds"):fail(422,"超過會員提前預約天數")
   r=row(c,"SELECT * FROM rooms WHERE room_id=? AND branch_id=?",(rid,b))
   if not r or r["status"] in ["maintenance","cleaning"]:fail(409,"場地不可用")
   if row(c,"SELECT booking_id FROM bookings WHERE room_id=? AND status!='cancelled' AND start_at<? AND end_at>?",(rid,end,start)):fail(409,"場地時段重疊")
   if sid is not None:
    if type(sid)!=int or sid<1:fail(422,"員工編號錯誤")
    if not row(c,"SELECT staff_id FROM staff WHERE staff_id=? AND current_branch_id=? AND availability='available'",(sid,b)):fail(409,"指定員工不可用")
    if row(c,"SELECT a.assign_id FROM booking_assignments a JOIN bookings b USING(booking_id) WHERE a.staff_id=? AND a.status IN ('requested','accepted') AND b.status!='cancelled' AND b.start_at<? AND b.end_at>?",(sid,end,start)):fail(409,"員工時段重疊")
   p=row(c,"SELECT * FROM deposit_policies WHERE kind=? AND active=1",(r["room_type"],))
   if not p:fail(409,"未設定訂金政策")
   bid=ins(c,"bookings",member_id=u["member_id"],branch_id=b,room_id=rid,start_at=start,end_at=end,idempotency_key=str(u["user_id"])+":"+key,status="pending" if sid else "confirmed",booking_no="BK-"+uuid.uuid4().hex[:8].upper(),booking_kind=r["room_type"],policy_id=p["id"])
   if sid:ins(c,"booking_assignments",booking_id=bid,staff_id=sid,staff_consent=0,status="requested")
   _,pid=money(c,u["member_id"],b,"deposit",p["amount_minor"],method(x))
   entries(c,pid,b,p["amount_minor"],{"deposit_liability":p["amount_minor"]})
   ins(c,"booking_deposits",booking_id=bid,payment_id=pid,policy_id=p["id"],amount_minor=p["amount_minor"],status="held")
   event(c,u,b,"booking.created","bookings",bid)
   return {"booking_id":bid,"payment_id":pid,"status":"pending" if sid else "confirmed"}
  return idem(c,u,key,{"route":"bookings",**x},op)
@app.post("/api/v1/bookings/{bid}/respond")
def respond(bid:int,x:dict,u=Depends(identity)):
 allowed(u,"staff")
 a=x.get("decision")
 if a not in ["accept","decline"]:fail(422,"未知回覆")
 with tx() as c:
  v=row(c,"SELECT a.*,b.branch_id,b.status booking_status FROM booking_assignments a JOIN bookings b USING(booking_id) WHERE a.booking_id=? AND a.staff_id=?",(bid,u["staff_id"]))
  if not v:fail(403,"非本人任務")
  if v["status"]!="requested" or v["booking_status"]!="pending":fail(409,"任務已變更")
  c.execute("UPDATE booking_assignments SET status=?,staff_consent=? WHERE assign_id=?",("accepted" if a=="accept" else "declined",int(a=="accept"),v["assign_id"]))
  if a=="accept":c.execute("UPDATE bookings SET status='confirmed',version=version+1 WHERE booking_id=?",(bid,))
  else:ins(c,"risk_cases",branch_id=v["branch_id"],category="派工",severity="medium",description="員工婉拒，待會員取消或協調替代人選",status="open",source_ref=str(bid),created_at=now())
  event(c,u,v["branch_id"],"assignment."+a,"bookings",bid)
 return {"ok":True}
@app.post("/api/v1/bookings/{bid}/cancel")
def cancel(bid:int,x:dict,u=Depends(identity)):
 allowed(u,"member","admin")
 with tx() as c:
  v=row(c,"SELECT * FROM bookings WHERE booking_id=?",(bid,))
  if not v:fail(404,"找不到預約")
  if u["role"]=="member" and v["member_id"]!=u["member_id"]:fail(403,"非本人預約")
  if v["status"] not in ["pending","confirmed"]:fail(409,"無法取消")
  c.execute("UPDATE bookings SET status='cancelled',version=version+1 WHERE booking_id=?",(bid,))
  d=row(c,"SELECT * FROM booking_deposits WHERE booking_id=?",(bid,))
  if d and d["status"]=="held":
   ins(c,"refund_requests",payment_id=d["payment_id"],requested_by=u["user_id"],reason="預約取消："+desc(x,"reason"),status="pending")
   c.execute("UPDATE booking_deposits SET status='refund_pending' WHERE booking_id=?",(bid,))
  event(c,u,v["branch_id"],"booking.cancelled","bookings",bid)
 return {"ok":True}
@app.post("/api/v1/tips")
def tip(x:dict,u=Depends(identity),key:str=Header(default="",alias="Idempotency-Key")):
 allowed(u,"member")
 with tx() as c:
  def op():
   b=asint(x,"branch_id");amt=asint(x,"amount_minor",100,10000000);sid=x.get("staff_id")
   if sid is not None and (type(sid)!=int or sid<1):fail(422,"員工編號錯誤")
   mode=x.get("receipt_mode")
   if mode not in ["employee_direct","company_collected"]:fail(422,"收款方式錯誤")
   if x.get("acknowledged") is not True:fail(422,"請確認自願付款及模擬分配")
   return create_tip(c,u,b,sid,amt,mode,method(x))
  return idem(c,u,key,{"route":"tips",**x},op)
@app.get("/api/v1/tips")
def tips(branch_id:int,u=Depends(identity)):
 q="""SELECT t.tip_id,t.member_id,t.staff_id,t.gross_tip,t.employee_minor,t.company_minor,t.receipt_mode,t.recipient_kind,p.gateway_tx_id,p.payment_id,p.amount,p.created_at,p.method,m.display_name member,s.display_name staff,m.leaderboard_opt_in,CASE WHEN EXISTS(SELECT 1 FROM payments r WHERE r.parent_payment_id=p.payment_id AND r.status='succeeded') THEN 'refunded' ELSE 'settled' END status FROM tips t JOIN payments p USING(payment_id) JOIN orders o ON o.order_id=p.order_id JOIN members m ON m.member_id=t.member_id LEFT JOIN staff s ON s.staff_id=t.staff_id WHERE o.branch_id=?"""
 args=[branch_id]
 if u["role"]=="member":q+=" AND t.member_id=?";args.append(u["member_id"])
 if u["role"]=="staff":q+=" AND t.staff_id=?";args.append(u["staff_id"])
 with conn() as c:
  out=allq(c,q+" ORDER BY t.tip_id DESC",args)
  if u["role"]=="staff":
   for r in out:
    if not r["leaderboard_opt_in"]:r["member"]="匿名會員";r["member_id"]=None
  return out
@app.get("/api/v1/rankings")
def ranks(branch_id:int,u=Depends(identity)):
 base=""" FROM tips t JOIN payments p USING(payment_id) JOIN orders o ON o.order_id=p.order_id JOIN members m ON m.member_id=t.member_id LEFT JOIN staff s ON s.staff_id=t.staff_id LEFT JOIN job_catalog j ON j.code=s.role_category WHERE o.branch_id=? AND NOT EXISTS(SELECT 1 FROM payments r WHERE r.parent_payment_id=p.payment_id AND r.status='succeeded')"""
 with conn() as c:
  staff=allq(c,"SELECT s.display_name name,SUM(t.gross_tip) gross,SUM(t.employee_minor) employee,SUM(t.company_minor) company"+base+" AND s.staff_id IS NOT NULL GROUP BY s.staff_id ORDER BY gross DESC LIMIT 30",(branch_id,))
  units=allq(c,"SELECT COALESCE(j.display_name,'公司支持') name,SUM(t.gross_tip) gross,SUM(t.employee_minor) employee,SUM(t.company_minor) company"+base+" GROUP BY j.code ORDER BY gross DESC",(branch_id,))
  members=allq(c,"SELECT m.display_name name,SUM(t.gross_tip) gross"+base+(" " if u["role"] in ["admin","reviewer"] else " AND m.leaderboard_opt_in=1")+" GROUP BY m.member_id ORDER BY gross DESC LIMIT 30",(branch_id,))
  return {"staff":staff,"units":units,"members":members}
@app.get("/api/v1/payments")
def payment_list(branch_id:int,u=Depends(identity)):
 q="""SELECT p.payment_id,p.gateway_tx_id,p.parent_payment_id,p.amount,p.method,p.tx_type,p.status,p.created_at,o.channel_type,o.member_id,m.display_name member FROM payments p JOIN orders o USING(order_id) JOIN members m USING(member_id) WHERE o.branch_id=?"""
 args=[branch_id]
 if u["role"]=="member":q+=" AND o.member_id=?";args.append(u["member_id"])
 if u["role"]=="staff":
  q+=" AND (EXISTS(SELECT 1 FROM tips t WHERE t.staff_id=? AND t.payment_id=COALESCE(p.parent_payment_id,p.payment_id)) OR EXISTS(SELECT 1 FROM booking_deposits d JOIN booking_assignments a USING(booking_id) WHERE d.payment_id=COALESCE(p.parent_payment_id,p.payment_id) AND a.staff_id=?))"
  args.extend([u["staff_id"],u["staff_id"]])
 with conn() as c:
  rs=allq(c,q+" ORDER BY p.payment_id DESC",args)
  for r in rs:
   if u["role"]=="staff":
    r["member_id"]=None;r["member"]="相關會員"
   if r["parent_payment_id"]:
    parent=row(c,"SELECT gateway_tx_id FROM payments WHERE payment_id=?",(r["parent_payment_id"],));r["parent_tx"]=parent["gateway_tx_id"] if parent else None
  return rs
@app.get("/api/v1/tips/{tip_id}/allocation")
def allocation(tip_id:int,u=Depends(identity)):
 with conn() as c:
  t=row(c,"SELECT t.*,p.gateway_tx_id FROM tips t JOIN payments p USING(payment_id) WHERE tip_id=?",(tip_id,))
  if not t:fail(404,"交易不存在")
  if u["role"]=="member" and t["member_id"]!=u["member_id"]:fail(403,"非本人交易")
  if u["role"]=="staff" and t["staff_id"]!=u["staff_id"]:fail(403,"非本人取得")
  reserve=t["company_minor"]*5//100;pool=t["company_minor"]-reserve
  cats=allq(c,"SELECT * FROM budget_categories")
  vals=[pool*r["bps"]//10000 for r in cats];vals[-1]+=pool-sum(vals)
  return {"status":"refunded" if row(c,"SELECT payment_id FROM payments WHERE parent_payment_id=? AND status='succeeded'",(t["payment_id"],)) else "settled","transaction":t["gateway_tx_id"],"gross_minor":t["gross_tip"],"employee_minor":t["employee_minor"],"company_minor":t["company_minor"],"reserve_minor":reserve,"planned":[{"name":r["name"],"minor":v} for r,v in zip(cats,vals)],"simulated":True,"shareholder_minor":0}
@app.post("/api/v1/refunds")
def refund(x:dict,u=Depends(identity)):
 allowed(u,"member","admin")
 with tx() as c:
  pid=asint(x,"payment_id");p=row(c,"SELECT p.*,o.member_id,o.branch_id FROM payments p JOIN orders o USING(order_id) WHERE payment_id=?",(pid,))
  if not p or p["tx_type"]!="charge":fail(404,"原交易不存在")
  if u["role"]=="member" and p["member_id"]!=u["member_id"]:fail(403,"非本人交易")
  if row(c,"SELECT booking_id FROM booking_deposits WHERE payment_id=? AND status='held'",(pid,)):fail(409,"訂金退款需先取消對應預約")
  if row(c,"SELECT id FROM refund_requests WHERE payment_id=? AND status IN ('pending','approved')",(pid,)):fail(409,"已申請或退款")
  rid=ins(c,"refund_requests",payment_id=pid,requested_by=u["user_id"],reason=desc(x,"reason"),status="pending")
  event(c,u,p["branch_id"],"refund.requested","refund_requests",rid)
 return {"id":rid}
@app.get("/api/v1/refunds")
def refunds(branch_id:int,u=Depends(identity)):
 allowed(u,"admin","reviewer")
 with conn() as c:return allq(c,"SELECT r.*,p.gateway_tx_id,p.amount FROM refund_requests r JOIN payments p USING(payment_id) JOIN orders o USING(order_id) WHERE o.branch_id=? ORDER BY r.id DESC",(branch_id,))
@app.post("/api/v1/refunds/{rid}/approve")
def approve(rid:int,u=Depends(identity)):
 allowed(u,"reviewer")
 with tx() as c:
  r=row(c,"SELECT r.*,p.amount,p.method,p.gateway_tx_id,o.member_id,o.branch_id FROM refund_requests r JOIN payments p USING(payment_id) JOIN orders o USING(order_id) WHERE r.id=?",(rid,))
  if not r or r["status"]!="pending":fail(409,"退款狀態不允許")
  if r["requested_by"]==u["user_id"]:fail(403,"不得自行覆核")
  _,pid=money(c,r["member_id"],r["branch_id"],"refund",-r["amount"],r["method"],r["payment_id"])
  for l in allq(c,"SELECT * FROM ledger_entries WHERE payment_id=?",(r["payment_id"],)):ins(c,"ledger_entries",payment_id=pid,account=l["account"],amount_minor=-l["amount_minor"],branch_id=l["branch_id"],created_at=now())
  c.execute("UPDATE refund_requests SET approved_by=?,status='approved',reverse_payment_id=? WHERE id=?",(u["user_id"],pid,rid))
  c.execute("UPDATE booking_deposits SET status='refunded',reversed_payment_id=? WHERE payment_id=?",(pid,r["payment_id"]))
  event(c,u,r["branch_id"],"refund.approved","refund_requests",rid)
 return {"ok":True,"reverse_payment_id":pid}
@app.get("/api/v1/settlements")
def settlement(branch_id:int,u=Depends(identity)):
 allowed(u,"admin","reviewer")
 with conn() as c:
  bal={r["account"]:r["net"] for r in allq(c,"SELECT account,SUM(amount_minor) net FROM ledger_entries WHERE branch_id=? GROUP BY account",(branch_id,))}
  co=-bal.get("company_support",0);reserve=co*5//100
  pool=co-reserve;cats=allq(c,"SELECT * FROM budget_categories")
  amounts=[pool*r["bps"]//10000 for r in cats];amounts[-1]+=pool-sum(amounts)
  for r,a in zip(cats,amounts):r["planned_minor"]=a;r["actual_minor"]=row(c,"SELECT COALESCE(SUM(amount_minor),0) n FROM expense_records WHERE branch_id=? AND category=? AND status='approved'",(branch_id,r["code"]))["n"]
  return {"company_minor":co,"reserve_minor":reserve,"employee_minor":-bal.get("employee_payable",0),"deposits_minor":-bal.get("deposit_liability",0),"direct_receipts_minor":bal.get("direct_custody",0),"planned":cats,"ledger_balanced":sum(bal.values())==0,"policy":"僅示範預算配置，非實際支出；5%公司份額規劃，非員工扣款，股東分配未啟用"}
@app.get("/api/v1/maintenance")
def maintenance(branch_id:int,u=Depends(identity)):
 q="SELECT t.*,a.asset_code,a.name asset,a.branch_id,s.display_name assignee FROM maintenance_tickets t JOIN assets a ON a.id=t.asset_id LEFT JOIN staff s ON s.staff_id=t.assignee_id WHERE a.branch_id=?";args=[branch_id]
 if u["role"]=="member":fail(403,"內部維修資料")
 if u["role"]=="staff":q+=" AND (t.assignee_id=? OR t.reporter_user_id=? OR t.status='open')";args.extend([u["staff_id"],u["user_id"]])
 with conn() as c:return allq(c,q+" ORDER BY t.id DESC",args)
@app.post("/api/v1/assets/{aid}/fault")
def fault(aid:int,x:dict,u=Depends(identity)):
 allowed(u,"staff","admin")
 with tx() as c:
  a=row(c,"SELECT * FROM assets WHERE id=?",(aid,))
  if not a:fail(404,"設備不存在")
  if u["role"]=="staff" and a["branch_id"]!=u["current_branch_id"]:fail(403,"分館範圍")
  if a["status"] not in ["standby","in_use"]:fail(409,"已停用或修繕中")
  tid=ins(c,"maintenance_tickets",asset_id=aid,reporter_user_id=u["user_id"],issue=desc(x,"issue"),status="open",created_at=now())
  c.execute("UPDATE assets SET status='fault',version=version+1 WHERE id=?",(aid,));event(c,u,a["branch_id"],"asset.fault","assets",aid)
 return {"id":tid}
@app.post("/api/v1/maintenance/{tid}/transition")
def maint_transition(tid:int,x:dict,u=Depends(identity)):
 with tx() as c:
  t=row(c,"SELECT t.*,a.branch_id FROM maintenance_tickets t JOIN assets a ON a.id=t.asset_id WHERE t.id=?",(tid,))
  if not t:fail(404,"工單不存在")
  action=x.get("action");s=t["status"];target=None
  if action=="assign" and s=="open":
   allowed(u,"admin");sid=asint(x,"staff_id")
   if not row(c,"SELECT s.staff_id FROM staff s JOIN staff_jobs j USING(staff_id) WHERE s.staff_id=? AND s.current_branch_id=? AND j.job_code IN ('R07','R09') AND j.qualified=1 AND s.availability='available'",(sid,t["branch_id"])):fail(409,"須指派同館合格修繕員")
   c.execute("UPDATE maintenance_tickets SET assignee_id=? WHERE id=?",(sid,tid));target="assigned";ast="fault"
  elif action=="start" and s=="assigned":
   allowed(u,"staff")
   if t["assignee_id"]!=u["staff_id"]:fail(403,"非指派修繕員")
   target="repairing";ast="repairing"
  elif action=="complete" and s=="repairing":
   allowed(u,"staff")
   if t["assignee_id"]!=u["staff_id"]:fail(403,"非指派修繕員")
   c.execute("UPDATE maintenance_tickets SET resolution=? WHERE id=?",(desc(x,"resolution"),tid));target="inspection";ast="inspection"
  elif action in ["approve","reject"] and s=="inspection":
   allowed(u,"admin")
   if t["assignee_id"] and row(c,"SELECT user_id FROM staff WHERE staff_id=?",(t["assignee_id"],))["user_id"]==u["user_id"]:fail(403,"不得自行驗收")
   c.execute("UPDATE maintenance_tickets SET inspector_user_id=? WHERE id=?",(u["user_id"],tid));target="closed" if action=="approve" else "assigned";ast="standby" if action=="approve" else "fault"
  else:fail(409,"不允許的狀態轉移")
  c.execute("UPDATE maintenance_tickets SET status=? WHERE id=?",(target,tid));c.execute("UPDATE assets SET status=?,version=version+1 WHERE id=?",(ast,t["asset_id"]))
  event(c,u,t["branch_id"],"maintenance."+action,"maintenance_tickets",tid)
 return {"status":target}
@app.get("/api/v1/support")
def support(branch_id:int,u=Depends(identity)):
 allowed(u,"staff","admin","reviewer")
 q="SELECT r.*,s.display_name staff FROM support_requests r JOIN staff s USING(staff_id) WHERE (r.from_branch=? OR r.to_branch=?)";args=[branch_id,branch_id]
 if u["role"]=="staff":q+=" AND r.staff_id=?";args.append(u["staff_id"])
 with conn() as c:return allq(c,q+" ORDER BY id DESC",args)
@app.post("/api/v1/support")
def support_create(x:dict,u=Depends(identity)):
 allowed(u,"admin")
 with tx() as c:
  sid=asint(x,"staff_id");to=asint(x,"to_branch");branch(c,to)
  s=row(c,"SELECT * FROM staff WHERE staff_id=?",(sid,))
  if not s or s["current_branch_id"]==to or s["availability"]!="available":fail(409,"跨館候選不可用")
  if row(c,"SELECT id FROM support_requests WHERE staff_id=? AND status IN ('requested','accepted','active')",(sid,)):fail(409,"已有調度")
  start=date(x.get("start_at",""));end=date(x.get("end_at",""))
  if end<=start or end<=now():fail(422,"支援時間錯誤")
  if row(c,"SELECT booking_id FROM bookings b JOIN booking_assignments a USING(booking_id) WHERE a.staff_id=? AND b.status IN ('pending','confirmed','in_progress') AND b.start_at<? AND b.end_at>?",(sid,end,start)):fail(409,"與預約衝突")
  rid=ins(c,"support_requests",staff_id=sid,from_branch=s["current_branch_id"],to_branch=to,start_at=start,end_at=end,reason=desc(x,"reason"),status="requested")
  event(c,u,s["current_branch_id"],"support.requested","support_requests",rid)
 return {"id":rid}
@app.post("/api/v1/support/{rid}/transition")
def support_transition(rid:int,x:dict,u=Depends(identity)):
 with tx() as c:
  r=row(c,"SELECT * FROM support_requests WHERE id=?",(rid,))
  if not r:fail(404,"支援不存在")
  action=x.get("action")
  if action in ["accept","decline"] and r["status"]=="requested":
   allowed(u,"staff")
   if r["staff_id"]!=u["staff_id"]:fail(403,"非本人")
   target="accepted" if action=="accept" else "declined"
   c.execute("UPDATE support_requests SET consent=? WHERE id=?",(int(action=="accept"),rid))
  elif action=="activate" and r["status"]=="accepted":
   allowed(u,"admin")
   if not r["consent"] or not r["start_at"]<=now()<=r["end_at"]:fail(409,"未同意或不在支援期間")
   if row(c,"SELECT a.assign_id FROM booking_assignments a JOIN bookings b USING(booking_id) WHERE a.staff_id=? AND a.status IN ('requested','accepted') AND b.status IN ('pending','confirmed','in_progress') AND b.start_at<? AND b.end_at>?",(r["staff_id"],r["end_at"],now())):fail(409,"與預約衝突")
   c.execute("UPDATE staff SET current_branch_id=? WHERE staff_id=?",(r["to_branch"],r["staff_id"]))
   c.execute("UPDATE support_requests SET approved_by=? WHERE id=?",(u["user_id"],rid));target="active"
  elif action=="return" and r["status"]=="active":
   allowed(u,"admin")
   if row(c,"SELECT a.assign_id FROM booking_assignments a JOIN bookings b USING(booking_id) WHERE a.staff_id=? AND b.status IN ('confirmed','in_progress','pending') AND b.end_at>?",(r["staff_id"],now())):fail(409,"尚有預約")
   c.execute("UPDATE staff SET current_branch_id=? WHERE staff_id=?",(r["from_branch"],r["staff_id"]));target="returned"
  else:fail(409,"不允許的調度狀態")
  c.execute("UPDATE support_requests SET status=? WHERE id=?",(target,rid))
  event(c,u,r["from_branch"],"support."+action,"support_requests",rid)
  ins(c,"outbox_events",branch_id=r["to_branch"],event_type="support.changed",entity_id=rid,created_at=now())
 return {"status":target}
@app.get("/api/v1/reports")
def reports(branch_id:int,u=Depends(identity)):
 with conn() as c:
  counts=row(c,"SELECT (SELECT COUNT(*) FROM staff WHERE current_branch_id=?) staff,(SELECT COUNT(*) FROM members WHERE home_branch_id=?) members,(SELECT COUNT(*) FROM assets WHERE branch_id=?) assets,(SELECT COUNT(*) FROM assets WHERE branch_id=? AND status IN ('fault','repairing','inspection')) unavailable,(SELECT COUNT(*) FROM rooms WHERE branch_id=?) rooms",(branch_id,)*5)
  return counts
@app.get("/api/v1/risk")
def risk(branch_id:int,u=Depends(identity)):
 allowed(u,"admin","reviewer")
 with conn() as c:return allq(c,"SELECT * FROM risk_cases WHERE branch_id=? ORDER BY id DESC",(branch_id,))
@app.get("/api/v1/audit-logs")
def audit(branch_id:int,u=Depends(identity)):
 allowed(u,"admin","reviewer")
 with conn() as c:return allq(c,"SELECT audit_id,action_code,target_table,target_pk,created_at,actor_user_id FROM audit_logs WHERE branch_id=? ORDER BY audit_id DESC LIMIT 100",(branch_id,))
@app.get("/api/v1/events")
def events(branch_id:int,after:int=0,u=Depends(identity)):
 # No private event payload/IDs exposed to unrelated users. Only branch revision signal.
 with conn() as c:
  r=row(c,"SELECT COALESCE(MAX(id),0) revision FROM outbox_events WHERE branch_id=?",(branch_id,))
  return {"revision":r["revision"],"changed":r["revision"]>after}
@app.get("/api/v1/health")
def health():return {"status":"ok","environment":"sandbox","live_payments":False}
@app.get("/")
def index():return FileResponse(ROOT/"web/index.html")
app.mount("/static",StaticFiles(directory=ROOT/"web"),name="static")
