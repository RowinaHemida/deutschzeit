import os,tempfile,time
from pathlib import Path
os.environ['DEUTSCHZEIT_DB']=str(Path(tempfile.mkdtemp())/'test.sqlite3')
from fastapi.testclient import TestClient
from app import app,db,now,schedule
from curriculum import QUESTIONS,LESSONS,VOCAB

def signup(client,email,name='Learner'):
 r=client.post('/api/signup',json={'name':name,'email':email,'password':'test-password-123'});assert r.status_code==200,r.text
 return {'X-CSRF-Token':r.json()['csrf']}
def test_full_core():
 a,b=TestClient(app),TestClient(app)
 assert a.get('/api/state').status_code==401
 ha=signup(a,'a@example.org');hb=signup(b,'b@example.org')
 assert a.post('/api/note',json={'title':'a','body':'private'}).status_code==403
 p={'name':'Rona','level':'A2.1','target':'C1.2','language':'both','minutes':15,'theme':'dark','onboarded':True,'interests':'Robotics'}
 assert a.post('/api/profile',json=p,headers=ha).status_code==200
 assert a.get('/api/me').json()['user']['profile']['level']=='A2.1'
 co=a.get('/api/content').json();assert len(co['lessons'])==9 and len(co['vocab'])==24 and 'answer' not in co['questions'][0]
 assert a.post('/api/step',json={'lesson':'perfect','step':4,'seconds':12},headers=ha).status_code==200
 assert a.post('/api/step',json={'lesson':'perfect','step':14,'complete':True},headers=ha).status_code==409
 for q in [x for x in QUESTIONS if x['lesson']=='perfect']:
  r=a.post('/api/attempt',json={'question':q['id'],'answer':'wrong','seconds':3},headers=ha);assert r.json()['correct']==False
  r=a.post('/api/attempt',json={'question':q['id'],'answer':q['answer'],'seconds':2},headers=ha);assert r.json()['correct']==True
 assert a.post('/api/step',json={'lesson':'perfect','step':14,'complete':True},headers=ha).json()['completed']
 assert a.post('/api/review',json={'item':'v0','rating':'again'},headers=ha).json()['interval']<1
 assert a.post('/api/review',json={'item':'v0','rating':'again'},headers=ha).status_code==200
 assert a.post('/api/review',json={'item':'v0','rating':'good'},headers=ha).json()['interval']==1
 assert a.post('/api/favorite',json={'item':'v0'},headers=ha).json()['favorite']
 note=a.post('/api/note',json={'title':'private','body':'secret text'},headers=ha).json()['id']
 assert b.post('/api/note',json={'id':note,'title':'stolen','body':'changed'},headers=hb).status_code==404
 assert b.post('/api/note/delete',json={'id':note},headers=hb).status_code==200
 st=a.get('/api/state').json();assert st['notes'][0]['body']=='secret text' and st['progress'][0]['completed']==1 and st['favorites']==['v0'] and len(st['attempts'])==6
 assert all(not b.get('/api/state').json()[k] for k in ['notes','progress','attempts','memory','favorites','events'])
 ex=a.get('/api/export').json();assert 'password' not in ex['account'] and len(ex['reviews'])==15
 assert a.post('/api/logout',json={},headers=ha).status_code==200 and a.get('/api/me').status_code==401
 c=TestClient(app);r=c.post('/api/login',json={'email':'a@example.org','password':'test-password-123'});assert r.status_code==200;hc={'X-CSRF-Token':r.json()['csrf']};assert c.get('/api/state').json()['notes']==st['notes']
 assert c.post('/api/delete-account',json={'password':'test-password-123'},headers=hc).status_code==200
 assert c.get('/api/me').status_code==401
 assert b.get('/api/me').status_code==200
 with db() as con:assert con.execute('SELECT count(*) FROM notes').fetchone()[0]==0

def test_security_and_schedule():
 c=TestClient(app);h=signup(c,'c@example.org');assert c.post('/api/review',json={'item':'q0','rating':'good'},headers=h).status_code==400
 assert c.post('/api/profile',json={'name':'x','level':'A2.1','target':'A1.1','language':'ar','minutes':15},headers=h).status_code==400
 assert c.post('/api/note',json={'title':'x','body':'y'},headers={**h,'Origin':'https://evil.example'}).status_code==403
 assert c.post('/api/note',data={'title':'x'},headers=h).status_code==415
 assert c.get('/api/me').headers['cache-control']=='no-store'
 assert c.post('/api/tutor',json={'message':'Explain German'},headers=h).status_code==503
 with db() as con:
  uid=con.execute("SELECT id FROM users WHERE email='c@example.org'").fetchone()[0]
  r=schedule(con,uid,'v2','good');assert r['interval']==1 and r['days']==1
  con.execute('UPDATE memory SET last=last-86400 WHERE user_id=? AND item=?',(uid,'v2'))
  r=schedule(con,uid,'v2','good');assert r['interval']==6 and r['days']==2
  con.execute('UPDATE memory SET last=last-86400 WHERE user_id=? AND item=?',(uid,'v2'))
  r=schedule(con,uid,'v2','good');assert r['interval']>=6 and r['days']==3
  r=schedule(con,uid,'v2','again');assert r['rep']==0 and r['due']-now()==600
