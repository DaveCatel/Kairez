import io,os,tempfile,time,concurrent.futures
from pathlib import Path
import pytest
from PIL import Image
from fastapi.testclient import TestClient
os.environ['KAIREZ_DATA']=tempfile.mkdtemp(prefix='kairez-test-')
for role in ['ADMIN','OPERATOR','MODERATOR','JUDGE1','JUDGE2','JUDGE3','DISPLAY']:
    os.environ[f'KAIREZ_{role}_PASSWORD']=f'test-{role}'
from app import app,db,DATA

def auth(client,role):
    assert client.post('/api/admin/login',json={'role':role,'password':'test-'+role.upper()}).status_code==200

def photo(color):
    b=io.BytesIO();Image.new('RGB',(120,100),color).save(b,'JPEG');return b.getvalue()

def test_full_event():
    with TestClient(app) as admin:
        assert admin.get('/health').json()=={'status':'ok'}
        g1=TestClient(app);g2=TestClient(app);anon=TestClient(app)
        for c in (g1,g2,anon):assert c.post('/api/guest/session').status_code==200
        assert anon.post('/api/admin/display',json={'mode':'blank'}).status_code==401
        auth(admin,'admin');teams=admin.post('/api/admin/teams/generate',json={'count':100}).json();assert len(teams)==100
        for c,t in zip((g1,g2),teams):assert c.post('/api/table/join',json={'code':t['code']}).status_code==200
        assert anon.post('/api/table/join',json={'code':teams[0]['code']}).status_code==409
        assert admin.post('/api/admin/questions/1/open').status_code==200
        q=g1.get('/api/event/state').json()['question'];assert 'correct' not in q and 'counts' not in q
        assert anon.post('/api/answer',json={'question_id':1,'choice':2}).status_code==403
        assert g1.post('/api/answer',json={'question_id':1,'choice':2}).json()['choice']==2
        assert g1.post('/api/answer',json={'question_id':1,'choice':0}).json()['choice']==2
        assert g2.post('/api/answer',json={'question_id':1,'choice':1}).status_code==200
        assert admin.post('/api/admin/questions/2/open').status_code==409
        assert admin.post('/api/admin/questions/1/reveal').status_code==409
        assert admin.post('/api/admin/questions/1/lock').status_code==200
        assert admin.post('/api/admin/questions/1/reveal').status_code==200
        assert admin.post('/api/admin/questions/1/reveal').status_code==200
        assert g1.get('/api/quiz/leaderboard').json()[0]['score']==100
        assert admin.get('/api/admin/exports/leaderboard').json()[0]['score']==100
        assert admin.post('/api/admin/questions/4/open').status_code==200
        assert g1.post('/api/answer',json={'question_id':4,'choice':1}).status_code==200
        assert admin.post('/api/admin/questions/4/lock').status_code==200
        assert admin.post('/api/admin/polls/4/couple',json={'groom':1,'bride':0}).status_code==409
        assert admin.post('/api/admin/questions/4/reveal').status_code==200
        assert admin.post('/api/admin/polls/4/couple',json={'groom':1,'bride':0}).status_code==200
        assert g1.get('/api/event/state').json()['question']['couple']=={'groom':1,'bride':0}
        for visibility in ['public','private']:
            b=g1.post('/api/blessings',json={'name':'Test','message':visibility+' blessing','category':'Prayer','visibility':visibility}).json();assert b['status']=='pending'
            assert admin.patch(f"/api/admin/blessings/{b['id']}",json={'status':'approved'}).status_code==200
        assert [b['message'] for b in anon.get('/api/blessings/public').json()]==['public blessing']
        assert anon.get('/api/admin/exports/private').status_code==401
        for i in [1,2]:assert admin.patch(f'/api/admin/teams/{i}',json={'eligible':True}).status_code==200
        prize=admin.post('/api/admin/prizes',json={'label':'Sample prize','quantity':2}).json()['id']
        a=admin.post('/api/admin/draws',json={'prize_id':prize,'request_key':'retry-key-1'}).json();b=admin.post('/api/admin/draws',json={'prize_id':prize,'request_key':'retry-key-1'}).json();assert a['id']==b['id']
        d=admin.post('/api/admin/draws',json={'prize_id':prize,'request_key':'retry-key-2'}).json();assert a['winner']!=d['winner']
        assert admin.post('/api/admin/draws',json={'prize_id':prize,'request_key':'retry-key-3'}).status_code==409
        data={'category':'The Joyful Table','display_ok':'true','mosaic_ok':'true','consent':'true'}
        p=g1.post('/api/photos',data=data,files={'file':('test.jpg',photo('blue'),'image/jpeg')}).json();pid=p['id'];assert p['status']=='pending'
        assert anon.get(f'/api/photos/{pid}/image').status_code==401
        assert not anon.get('/api/photos/public').json()
        assert admin.patch(f'/api/admin/photos/{pid}',json={'status':'approved'}).status_code==200
        assert anon.get(f'/api/photos/{pid}/image').status_code==200
        private=g2.post('/api/photos',data={'mosaic_ok':'true','consent':'true'},files={'file':('test.jpg',photo('red'),'image/jpeg')}).json()['id']
        assert admin.patch(f'/api/admin/photos/{private}',json={'status':'approved'}).status_code==200
        assert anon.get(f'/api/photos/{private}/image').status_code==401
        for role in ['judge1','judge2','judge3']:
            j=TestClient(app);auth(j,role);assert j.post(f'/api/admin/photos/{pid}/score',json=dict(creativity=8,relevance=8,participation=8,quality=8)).status_code==200;assert j.post('/api/admin/display',json={'mode':'blank'}).status_code==403
        assert admin.get('/api/admin/photo-ranks').json()[0]['score']==80
        assert j.get('/api/admin/judging').json()[0]['creativity']==8
        assert anon.get('/api/admin/judging').status_code==401
        assert admin.get('/help').status_code==200
        assert admin.post(f'/api/admin/photos/{private}/publish-award').status_code==409
        assert admin.post(f'/api/admin/photos/{pid}/publish-award').status_code==200
        assert anon.get('/api/event/state').json()['photo_award']['id']==pid
        assert admin.post('/api/admin/target',files={'file':('target.jpg',photo('gold'),'image/jpeg')}).status_code==200
        m=admin.post('/api/admin/mosaic/generate',json={'cols':8,'rows':5}).json()['id']
        for _ in range(100):
            st=admin.get('/api/admin/control').json()['mosaics'][0]['status']
            if st!='building':break
            time.sleep(.05)
        assert st=='ready';assert anon.get(f'/api/mosaic/{m}/image').status_code==401
        assert admin.post(f'/api/admin/mosaic/{m}/publish').status_code==200
        assert anon.get(f'/api/mosaic/{m}/image').status_code==200
        assert admin.patch(f'/api/admin/photos/{pid}',json={'status':'rejected'}).status_code==200
        assert anon.get(f'/api/mosaic/{m}/image').status_code==404
        assert admin.post('/api/admin/questions/2/open').status_code==200
        with db(True) as c:c.execute('UPDATE questions SET deadline=%s WHERE id=2',(time.time()-1,))
        assert g1.post('/api/answer',json={'question_id':2,'choice':1}).status_code==409
        assert admin.post('/api/admin/questions/2/reveal').status_code==200
        # 100 simultaneous unique captains, database enforced uniqueness.
        clients=[g1,g2]
        for t in teams[2:]:
            c=TestClient(app);assert c.post('/api/guest/session').status_code==200;assert c.post('/api/table/join',json={'code':t['code']}).status_code==200;clients.append(c)
        qid=admin.post('/api/admin/questions',json={'kind':'quiz','prompt':'Load test','choices':['A','B'],'correct':0,'duration':120}).json()['id']
        assert admin.post(f'/api/admin/questions/{qid}/open').status_code==200
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as pool:
            responses=list(pool.map(lambda c:c.post('/api/answer',json={'question_id':qid,'choice':0}).status_code,clients))
        assert responses==[200]*100
        assert admin.get('/api/event/state').json()['question']['count']==100
        assert admin.post(f'/api/admin/questions/{qid}/lock').status_code==200
        assert admin.post(f'/api/admin/questions/{qid}/reveal').status_code==200
    with TestClient(app) as restarted:
        assert restarted.get('/api/event/state').json()['question']['count']==100
        assert restarted.get('/api/quiz/leaderboard').json()[0]['score']==200

def test_v020_content():
    with TestClient(app) as admin:
        auth(admin,'admin');anon=TestClient(app)
        b=anon.get('/api/wedding').json();assert b['demo'] is True
        b['welcome_message']='Replacement welcome';assert anon.put('/api/admin/wedding',json=b).status_code==401
        assert admin.put('/api/admin/wedding',json=b).status_code==200
        assert anon.get('/api/wedding').json()['welcome_message']=='Replacement welcome'
        q=dict(kind='quiz',prompt='Replaceable rehearsal question',choices=['One','Two'],correct=1)
        qid=admin.post('/api/admin/questions',json=q).json()['id'];q['prompt']='Edited question'
        assert admin.put(f'/api/admin/questions/{qid}',json=q).status_code==200
        assert admin.delete(f'/api/admin/questions/{qid}').status_code==200
        assert admin.put('/api/admin/questions/1',json=q).status_code==409
        old=admin.get('/api/admin/control').json()['questions'];assert any(x['phase']=='revealed' for x in old)
        assert admin.post('/api/admin/question-bank/import',json={'questions':[q,dict(q,correct=9)],'replace_ready':True}).status_code==400
        assert len(admin.get('/api/admin/control').json()['questions'])==len(old)
        assert admin.post('/api/admin/question-bank/import',json={'questions':[q],'replace_ready':True}).json()['imported']==1
        qs=admin.get('/api/admin/control').json()['questions'];assert len([x for x in qs if x['phase']=='ready'])==1;assert any(x['id']==1 and x['phase']=='revealed' for x in qs)
        assert len(admin.get('/api/admin/question-bank').json())==1
        code=admin.post('/api/admin/teams/1/reissue').json()['code'];anon.post('/api/guest/session');assert anon.post('/api/table/join',json={'code':code}).status_code==200
        assert admin.get('/api/admin/assets').json()['target_ready'] is True

def test_v030_show_blackout():
    with TestClient(app) as admin:
        auth(admin,'admin'); anon=TestClient(app); mod=TestClient(app);auth(mod,'moderator')
        assert anon.get('/api/admin/show').status_code==401
        assert mod.get('/api/admin/show').status_code==403
        assert mod.post('/api/admin/show/blackout',json={'enabled':True}).status_code==403
        qid=admin.post('/api/admin/questions',json={'kind':'quiz','prompt':'Stage test','choices':['A','B'],'correct':0,'duration':120}).json()['id']
        assert admin.post('/api/admin/questions/'+str(qid)+'/open').is_success
        before=anon.get('/api/event/state').json()['question']
        assert admin.post('/api/admin/show/blackout',json={'enabled':True}).is_success
        assert anon.get('/api/event/state').json()['mode']=='blank'
        assert 'correct' not in anon.get('/api/event/state').json()['question']
        assert admin.get('/api/admin/show').json()['mode']=='quiz'
        assert admin.get('/api/admin/show').json()['blackout'] is True
        assert admin.post('/api/admin/questions/'+str(qid)+'/lock').is_success
        assert admin.post('/api/admin/questions/'+str(qid)+'/reveal').is_success
        assert anon.get('/api/event/state').json()['mode']=='blank'
        assert admin.post('/api/admin/display',json={'mode':'leaderboard'}).is_success
        assert anon.get('/api/event/state').json()['mode']=='blank'
        assert admin.post('/api/admin/show/blackout',json={'enabled':False}).is_success
        restored=anon.get('/api/event/state').json();assert restored['mode']=='leaderboard';assert restored['question']['deadline']==before['deadline'];assert restored['question']['phase']=='revealed'
        assert admin.post('/api/admin/show/blackout',json={'enabled':True}).is_success
    with TestClient(app) as restarted:
        assert restarted.get('/api/event/state').json()['mode']=='blank'
        auth(restarted,'admin');assert restarted.post('/api/admin/show/blackout',json={'enabled':False}).is_success
        assert restarted.get('/api/event/state').json()['mode']=='leaderboard'
