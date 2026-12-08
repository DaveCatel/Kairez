"""KAREZ local-first MVP. Single event; SQLite WAL, FastAPI, React frontend."""
import os, json, time, secrets, hashlib, sqlite3, hmac, io, csv, threading
from pathlib import Path
from contextlib import contextmanager, asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import FileResponse, JSONResponse, Response, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from PIL import Image, ImageOps, UnidentifiedImageError
from mosaic import build_mosaic
BASE=Path(__file__).resolve().parent
FRONTEND=BASE.parent/'frontend'
BUILD=FRONTEND/'dist'
BUILT_AT_START=(BUILD/'index.html').is_file()
DATA=Path(os.getenv('KAIREZ_DATA',str(BASE/'data'))); DATA.mkdir(parents=True,exist_ok=True)
MEDIA=DATA/'media'; MEDIA.mkdir(exist_ok=True)
DB=DATA/'kairez.db'
MODES=['welcome','quiz','leaderboard','poll','blessings','draw','video','photos','mosaic','blank']
CATEGORIES=['The Joyful Table','The Creative Heart','Elegance in Unity','The Joy of Celebration']
Image.MAX_IMAGE_PIXELS=24_000_000

def now(): return time.time()
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def token(): return secrets.token_urlsafe(32)
def fail(msg,code=400): raise HTTPException(code,msg)
def obj(row): return dict(row) if row else None
@contextmanager
def db(write=False):
    c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row
    c.execute('PRAGMA foreign_keys=ON'); c.execute('PRAGMA busy_timeout=10000')
    try:
        if write: c.execute('BEGIN IMMEDIATE')
        yield c
        c.commit()
    except: c.rollback(); raise
    finally: c.close()
def one(c,q,p=()): return c.execute(q,p).fetchone()
def allrows(c,q,p=()): return [dict(x) for x in c.execute(q,p)]
def state(c): return dict(one(c,'SELECT * FROM state WHERE id=1'))
def bump(c): c.execute('UPDATE state SET revision=revision+1 WHERE id=1')
def audit(c,who,action,ref=''): c.execute('INSERT INTO audit(actor,action,ref,created) VALUES(?,?,?,?)',(who,action,str(ref),now()))
SCHEMA='''
CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY CHECK(id=1), mode TEXT DEFAULT 'welcome', active_id INTEGER, active_kind TEXT, revision INTEGER DEFAULT 0, published_draw INTEGER, published_mosaic INTEGER, photo_open INTEGER DEFAULT 1, blessing_open INTEGER DEFAULT 1);
INSERT OR IGNORE INTO state(id) VALUES(1);
CREATE TABLE IF NOT EXISTS guests(id INTEGER PRIMARY KEY, token_hash TEXT UNIQUE NOT NULL, expires REAL NOT NULL);
CREATE TABLE IF NOT EXISTS staff_sessions(token_hash TEXT PRIMARY KEY, role TEXT NOT NULL, expires REAL NOT NULL);
CREATE TABLE IF NOT EXISTS teams(id INTEGER PRIMARY KEY, label TEXT UNIQUE, code_hash TEXT UNIQUE, captain INTEGER REFERENCES guests(id), eligible INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('quiz','poll')), prompt TEXT NOT NULL, choices TEXT NOT NULL, correct INTEGER, points INTEGER DEFAULT 100, duration INTEGER DEFAULT 20, round TEXT DEFAULT '', phase TEXT DEFAULT 'ready', deadline REAL, couple TEXT, media TEXT, media_type TEXT);
CREATE TABLE IF NOT EXISTS answers(question_id INTEGER REFERENCES questions(id), team_id INTEGER REFERENCES teams(id), guest_id INTEGER REFERENCES guests(id), choice INTEGER NOT NULL, accepted REAL NOT NULL, PRIMARY KEY(question_id,team_id));
CREATE TABLE IF NOT EXISTS blessings(id INTEGER PRIMARY KEY, guest_id INTEGER REFERENCES guests(id), name TEXT, category TEXT, message TEXT, visibility TEXT, status TEXT DEFAULT 'pending', created REAL);
CREATE TABLE IF NOT EXISTS prizes(id INTEGER PRIMARY KEY,label TEXT,quantity INTEGER CHECK(quantity>=0));
CREATE TABLE IF NOT EXISTS draws(id INTEGER PRIMARY KEY, prize_id INTEGER REFERENCES prizes(id),team_id INTEGER REFERENCES teams(id),request_key TEXT UNIQUE, eligible_snapshot TEXT,status TEXT DEFAULT 'drawn',created REAL);
CREATE TABLE IF NOT EXISTS photos(id INTEGER PRIMARY KEY,guest_id INTEGER REFERENCES guests(id),team_id INTEGER REFERENCES teams(id),category TEXT,filename TEXT UNIQUE,display_ok INTEGER,mosaic_ok INTEGER,status TEXT DEFAULT 'pending',created REAL,checksum TEXT, UNIQUE(guest_id,checksum,category));
CREATE UNIQUE INDEX IF NOT EXISTS photo_entry ON photos(team_id,category) WHERE category IS NOT NULL AND status!='rejected';
CREATE TABLE IF NOT EXISTS scores(photo_id INTEGER REFERENCES photos(id),judge TEXT,creativity INTEGER,relevance INTEGER,participation INTEGER,quality INTEGER,PRIMARY KEY(photo_id,judge));
CREATE TABLE IF NOT EXISTS mosaics(id INTEGER PRIMARY KEY,filename TEXT,manifest TEXT,cols INTEGER,rows INTEGER,status TEXT,created REAL,error TEXT);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,actor TEXT,action TEXT,ref TEXT,created REAL);
'''
@asynccontextmanager
async def lifespan(app):
    with db() as c:
        c.execute('PRAGMA journal_mode=WAL'); c.executescript(SCHEMA)
        if not one(c,'SELECT id FROM questions LIMIT 1'):
            for q in json.loads((BASE/'content/questions.json').read_text(encoding='utf-8')):
                c.execute('INSERT INTO questions(kind,prompt,choices,correct,points,duration,round) VALUES(?,?,?,?,?,?,?)',(q['kind'],q['prompt'],json.dumps(q['choices']),q.get('correct'),q.get('points',100),q.get('duration',20),q.get('round','')))
        if 'published_photo' not in [r['name'] for r in c.execute('PRAGMA table_info(state)')]: c.execute('ALTER TABLE state ADD COLUMN published_photo INTEGER')
        if 'blackout' not in [r['name'] for r in c.execute('PRAGMA table_info(state)')]: c.execute('ALTER TABLE state ADD COLUMN blackout INTEGER NOT NULL DEFAULT 0')
        if 'unique_used' not in [r['name'] for r in c.execute('PRAGMA table_info(mosaics)')]: c.execute('ALTER TABLE mosaics ADD COLUMN unique_used INTEGER')
        c.execute("UPDATE mosaics SET status='failed',error='Interrupted by restart' WHERE status='building'")
    yield
app=FastAPI(title='KAREZ',version='0.5.1',lifespan=lifespan,docs_url='/docs' if os.getenv('KAIREZ_DEV')=='1' else None,redoc_url=None,openapi_url='/openapi.json' if os.getenv('KAIREZ_DEV')=='1' else None)
# Only public frontend assets are served; backend data and project configuration stay private.
for url, directory in [('/static/src', FRONTEND/'src'), ('/static/vendor', FRONTEND/'offline/vendor'), ('/static/build', BUILD)]:
    if directory.is_dir():
        app.mount(url, StaticFiles(directory=directory), name='frontend-'+directory.name)

_attempts={}; _attempt_lock=threading.Lock()
def rate_limit(req,key,max_count,window):
    bucket=(key,req.client.host if req.client else 'unknown'); t=now()
    with _attempt_lock:
        if len(_attempts)>4096:
            for k,v in list(_attempts.items()):
                if not v or v[-1]<t-600:_attempts.pop(k,None)
        hits=[x for x in _attempts.get(bucket,[]) if x>t-window]
        if len(hits)>=max_count:fail('Too many attempts. Try again shortly.',429)
        _attempts[bucket]=hits+[t]

def guest(req:Request):
    t=req.cookies.get('kairez_guest','')
    with db() as c: r=one(c,'SELECT id FROM guests WHERE token_hash=? AND expires>?',(digest(t),now()))
    if not r: fail('Join the guest portal first.',401)
    return r['id']
def staff(req:Request):
    with db() as c:r=one(c,'SELECT role FROM staff_sessions WHERE token_hash=? AND expires>?',(digest(req.cookies.get('kairez_staff','')),now()))
    if not r: fail('Staff sign-in required.',401)
    return r['role']
def roles(*allowed):
    def check(r=Depends(staff)):
        if r!='admin' and r not in allowed: fail('Not authorized.',403)
        return r
    return check
operator=roles('operator'); moderator=roles('moderator'); judge=roles('judge1','judge2','judge3'); admin=roles(); display=roles('operator','display')
@app.middleware('http')
async def protection(req,call_next):
    # Same-origin writes; scripts/CLI may omit Origin. Cookie SameSite also protects browsers.
    origin=req.headers.get('origin'); host=req.headers.get('host')
    if req.method not in ('GET','HEAD','OPTIONS') and origin and origin not in (f'http://{host}',f'https://{host}'):
        return JSONResponse({'detail':'Cross-origin write blocked'},403)
    res=await call_next(req); res.headers['X-Content-Type-Options']='nosniff'; res.headers['Referrer-Policy']='no-referrer'; res.headers['X-Frame-Options']='DENY'
    if req.url.path.startswith('/api'): res.headers['Cache-Control']='no-store'
    return res
@app.get('/health')
def health():
    with db() as c:c.execute('SELECT 1')
    return {'status':'ok'}
@app.post('/api/guest/session')
def join(req:Request,res:Response):
    t=req.cookies.get('kairez_guest','')
    with db(True) as c:
        r=one(c,'SELECT id FROM guests WHERE token_hash=? AND expires>?',(digest(t),now()))
        if not r:
            t=token(); gid=c.execute('INSERT INTO guests(token_hash,expires) VALUES(?,?)',(digest(t),now()+86400*7)).lastrowid
        else:gid=r['id']
        team=obj(one(c,'SELECT id,label FROM teams WHERE captain=?',(gid,)))
    res.set_cookie('kairez_guest',t,httponly=True,samesite='strict',max_age=86400*7,secure=os.getenv('KAIREZ_HTTPS')=='1')
    return {'id':gid,'team':team}
class Login(BaseModel): role:str; password:str
@app.post('/api/admin/login')
def login(body:Login,res:Response,req:Request):
    rate_limit(req,'staff',20,60)
    role=body.role
    if role not in ['admin','operator','moderator','judge1','judge2','judge3','display']:fail('Invalid credentials',401)
    expected=os.getenv('KAIREZ_'+role.upper()+'_PASSWORD','')
    if not expected or not hmac.compare_digest(expected,body.password): fail('Invalid credentials',401)
    t=token()
    with db(True) as c:c.execute('INSERT INTO staff_sessions VALUES(?,?,?)',(digest(t),role,now()+43200))
    res.set_cookie('kairez_staff',t,httponly=True,samesite='strict',max_age=43200,secure=os.getenv('KAIREZ_HTTPS')=='1'); return {'role':role}
@app.post('/api/admin/logout')
def logout(req:Request,res:Response):
    with db(True) as c:c.execute('DELETE FROM staff_sessions WHERE token_hash=?',(digest(req.cookies.get('kairez_staff','')),))
    res.delete_cookie('kairez_staff'); return {'ok':True}
@app.get('/api/admin/me')
def me(role=Depends(staff)):return {'role':role}
class Code(BaseModel):code:str=Field(min_length=1,max_length=64)
@app.post('/api/table/join')
def claim(b:Code,req:Request,g=Depends(guest)):
    rate_limit(req,'table-'+str(g),10,60)
    with db(True) as c:
        r=one(c,'SELECT * FROM teams WHERE code_hash=?',(digest(b.code.strip().upper()),))
        if not r:fail('Invalid table code',404)
        if r['captain'] not in (None,g):fail('Table already has a captain. Ask the operator to reset it.',409)
        if one(c,'SELECT id FROM teams WHERE captain=? AND id!=?',(g,r['id'])):fail('You already represent another table.',409)
        c.execute('UPDATE teams SET captain=? WHERE id=?',(g,r['id']));return {'id':r['id'],'label':r['label']}
class Teams(BaseModel):count:int=Field(ge=1,le=150)
@app.post('/api/admin/teams/generate')
def generate_teams(b:Teams,r=Depends(admin)):
    out=[]
    with db(True) as c:
        if one(c,'SELECT id FROM teams LIMIT 1'):fail('Tables already exist. Use existing codes or reset a captain.',409)
        for i in range(1,b.count+1):
            code=secrets.token_hex(4).upper();label=f'Table {i:02}'
            c.execute('INSERT INTO teams(label,code_hash) VALUES(?,?)',(label,digest(code)));out.append({'label':label,'code':code})
        audit(c,r,'teams.generate',b.count)
    return out
@app.post('/api/admin/teams/{tid}/reset')
def reset_captain(tid:int,r=Depends(operator)):
    with db(True) as c:c.execute('UPDATE teams SET captain=NULL WHERE id=?',(tid,));audit(c,r,'captain.reset',tid)
    return {'ok':True}
class Eligible(BaseModel):eligible:bool
@app.patch('/api/admin/teams/{tid}')
def set_eligible(tid:int,b:Eligible,r=Depends(operator)):
    with db(True) as c:c.execute('UPDATE teams SET eligible=? WHERE id=?',(b.eligible,tid));audit(c,r,'table.eligible',tid)
    return {'ok':True}
def leaderboard(c):
    rows=allrows(c,"""SELECT t.label,t.id,COALESCE(SUM(CASE WHEN q.kind='quiz' AND q.phase='revealed' AND a.choice=q.correct THEN q.points ELSE 0 END),0) AS score FROM teams t LEFT JOIN answers a ON t.id=a.team_id LEFT JOIN questions q ON q.id=a.question_id WHERE t.captain IS NOT NULL OR a.team_id IS NOT NULL GROUP BY t.id ORDER BY score DESC,t.id""")
    prev=None;rank=0
    for i,row in enumerate(rows,1):
        if row['score']!=prev:rank=i;prev=row['score']
        row['rank']=rank
    return rows
def public_question(c,q):
    if not q:return None
    d={k:q[k] for k in ('id','kind','prompt','points','duration','round','phase','deadline','media_type')}; d['choices']=json.loads(q['choices']);d['media_url']=f'/api/question-media/{q["id"]}' if q['media'] else None
    if d['phase']=='open' and q['deadline']<=now():d['phase']='locked'
    d['count']=one(c,'SELECT count(*) n FROM answers WHERE question_id=?',(q['id'],))['n']
    if q['phase']=='revealed':
        d['correct']=q['correct']; d['counts']=[0]*len(d['choices'])
        for a in c.execute('SELECT choice,count(*) n FROM answers WHERE question_id=? GROUP BY choice',(q['id'],)):d['counts'][a['choice']]=a['n']
        d['couple']=json.loads(q['couple']) if q['couple'] else None
    return d
@app.get('/api/event/state')
def snapshot(req:Request):
    with db() as c:
        s=state(c); q=one(c,'SELECT * FROM questions WHERE id=?',(s['active_id'],));d=public_question(c,q)
        g=one(c,'SELECT id FROM guests WHERE token_hash=? AND expires>?',(digest(req.cookies.get('kairez_guest','')),now()));team=obj(one(c,'SELECT id,label FROM teams WHERE captain=?',(g['id'],))) if g else None
        answer=one(c,'SELECT choice FROM answers WHERE question_id=? AND team_id=?',(s['active_id'],team['id'])) if team else None
        draw=obj(one(c,'SELECT d.id,t.label,p.label prize,d.status FROM draws d JOIN teams t ON t.id=d.team_id JOIN prizes p ON p.id=d.prize_id WHERE d.id=?',(s['published_draw'],)))
        m=obj(one(c,"SELECT id,cols,rows,unique_used FROM mosaics WHERE id=? AND status='published'",(s['published_mosaic'],)))
        award=obj(one(c,"SELECT p.id,p.category,t.label FROM photos p JOIN teams t ON t.id=p.team_id WHERE p.id=? AND p.status='approved' AND p.display_ok=1",(s['published_photo'],)))
        return {'photo_award':award,'mode':'blank' if s['blackout'] else s['mode'],'revision':s['revision'],'server_time':now(),'question':d,'team':team,'answer':answer['choice'] if answer else None,'draw':draw,'mosaic':m,'film_ready':(DATA/'love-story.mp4').exists(),'photo_open':bool(s['photo_open']),'blessing_open':bool(s['blessing_open']),'photo_count':one(c,"SELECT count(*) n FROM photos WHERE status='approved' AND mosaic_ok=1")['n']}
class Question(BaseModel):kind:str;prompt:str=Field(min_length=1,max_length=500);choices:list[str]=Field(min_length=2,max_length=6);correct:int|None=None;points:int=Field(default=100,ge=0,le=200);duration:int=Field(default=20,ge=5,le=120);round:str=Field(default='',max_length=100)
def validate_question(b:Question):
    if b.kind not in ('quiz','poll') or (b.kind=='quiz' and (b.correct is None or not 0<=b.correct<len(b.choices))) or (b.kind=='poll' and len(b.choices)!=2) or any(not x.strip() or len(x)>200 for x in b.choices):fail('Invalid question')

def question_values(b):
    return (b.kind,b.prompt,json.dumps(b.choices),b.correct if b.kind=='quiz' else None,b.points,b.duration,b.round)

@app.post('/api/admin/questions')
def new_question(b:Question,r=Depends(admin)):
    validate_question(b)
    with db(True) as c:
        q=c.execute('INSERT INTO questions(kind,prompt,choices,correct,points,duration,round) VALUES(?,?,?,?,?,?,?)',(b.kind,b.prompt,json.dumps(b.choices),b.correct if b.kind=='quiz' else None,b.points,b.duration,b.round)).lastrowid;audit(c,r,'question.create',q)
    return {'id':q}
@app.put('/api/admin/questions/{qid}')
def edit_question(qid:int,b:Question,r=Depends(admin)):
    validate_question(b)
    with db(True) as c:
        q=one(c,'SELECT * FROM questions WHERE id=?',(qid,))
        if not q:fail('Unknown question',404)
        if q['phase']!='ready':fail('Only unused questions may be edited',409)
        c.execute('UPDATE questions SET kind=?,prompt=?,choices=?,correct=?,points=?,duration=?,round=? WHERE id=?',(*question_values(b),qid));audit(c,r,'question.edit',qid)
    return {'ok':True}
@app.delete('/api/admin/questions/{qid}')
def delete_question(qid:int,r=Depends(admin)):
    with db(True) as c:
        if not one(c,"SELECT id FROM questions WHERE id=? AND phase='ready'",(qid,)):fail('Only unused questions may be deleted',409)
        c.execute('DELETE FROM questions WHERE id=?',(qid,));audit(c,r,'question.delete',qid)
    return {'ok':True}
class QuestionImport(BaseModel):
    questions:list[Question]=Field(min_length=1,max_length=200)
    replace_ready:bool=False
@app.post('/api/admin/question-bank/import')
def import_questions(b:QuestionImport,r=Depends(admin)):
    for q in b.questions:validate_question(q)
    with db(True) as c:
        if b.replace_ready:c.execute("DELETE FROM questions WHERE phase='ready'")
        for q in b.questions:c.execute('INSERT INTO questions(kind,prompt,choices,correct,points,duration,round) VALUES(?,?,?,?,?,?,?)',question_values(q))
        audit(c,r,'question.import',len(b.questions))
    return {'imported':len(b.questions)}
class WeddingConfig(BaseModel):
    name:str=Field(min_length=1,max_length=32)
    couple_first:str=Field(min_length=1,max_length=80)
    couple_second:str=Field(min_length=1,max_length=80)
    subtitle:str=Field(min_length=1,max_length=100)
    theme:str=Field(min_length=1,max_length=120)
    tagline:str=Field(min_length=1,max_length=150)
    date:str=Field(min_length=1,max_length=60)
    date_display:str=Field(min_length=1,max_length=60)
    demo:bool=True
    background_opacity:int=Field(default=18,ge=0,le=45)
    background_position:str=Field(default="center center",pattern=r"^(center center|center top|center bottom|left center|right center)$")
    photo_goal:int=Field(ge=1,le=5000)
    welcome_message:str=Field(min_length=1,max_length=250)
def wedding_config():
    p=DATA/'wedding.json'
    config = WeddingConfig.model_validate_json((p if p.exists() else BASE/'content/wedding.json').read_text(encoding='utf-8'))
    if config.name.upper() == 'KAIREZ':
        config.name = 'KAREZ'
    return config
@app.get('/api/wedding')
def wedding():
    b=wedding_config().model_dump();p=DATA/'background.jpg'
    b['background_revision']=p.stat().st_mtime_ns//1_000_000 if p.exists() else 0
    return b
@app.get('/api/wedding/background')
def wedding_background():
    p=DATA/'background.jpg'
    if p.exists():return FileResponse(p,media_type='image/jpeg')
    return FileResponse(BASE/'content/background-placeholder.svg',media_type='image/svg+xml')
@app.post('/api/admin/wedding/background')
def set_background(file:UploadFile=File(...),r=Depends(admin)):
    raw=file.file.read(8*1024*1024+1)
    if len(raw)>8*1024*1024:fail('Maximum upload is 8 MB',413)
    payload=clean_image(raw,2400)
    with db(True) as c:
        tmp=DATA/'background.tmp';tmp.write_bytes(payload);os.replace(tmp,DATA/'background.jpg');bump(c);audit(c,r,'wedding.background')
    return wedding()
@app.delete('/api/admin/wedding/background')
def reset_background(r=Depends(admin)):
    with db(True) as c:
        (DATA/'background.jpg').unlink(missing_ok=True);bump(c);audit(c,r,'wedding.background.reset')
    return wedding()
@app.put('/api/admin/wedding')
def change_wedding(b:WeddingConfig,r=Depends(admin)):
    with db(True) as c:
        tmp=DATA/'wedding.tmp';tmp.write_text(b.model_dump_json(indent=2),encoding='utf-8');os.replace(tmp,DATA/'wedding.json');bump(c);audit(c,r,'wedding.config')
    return b
@app.post('/api/admin/teams/{tid}/reissue')
def reissue_code(tid:int,r=Depends(admin)):
    with db(True) as c:
        row=one(c,'SELECT label FROM teams WHERE id=?',(tid,))
        if not row:fail('Unknown table',404)
        code=secrets.token_hex(4).upper();c.execute('UPDATE teams SET captain=NULL,code_hash=? WHERE id=?',(digest(code),tid));audit(c,r,'table.reissue',tid)
    return {'label':row['label'],'code':code}
@app.get('/api/admin/assets')
def assets(r=Depends(operator)):
    return {'film_ready':(DATA/'love-story.mp4').exists(),'target_ready':(DATA/'target.jpg').exists()}
@app.get('/api/admin/question-bank')
def export_questions(r=Depends(admin)):
    with db() as c:
        qs=allrows(c,"SELECT kind,prompt,choices,correct,points,duration,round FROM questions WHERE phase='ready' ORDER BY id")
        for q in qs:q['choices']=json.loads(q['choices'])
    return JSONResponse(qs,headers={'Content-Disposition':'attachment; filename="karez-ready-questions.json"'})
@app.post('/api/admin/questions/{qid}/{action}')
def action_question(qid:int,action:str,r=Depends(operator)):
    with db(True) as c:
        q=one(c,'SELECT * FROM questions WHERE id=?',(qid,));s=state(c)
        if not q:fail('Unknown question',404)
        phase=q['phase']
        if action=='open':
            if phase!='ready':fail('Question cannot be reopened',409)
            active=one(c,'SELECT * FROM questions WHERE id=?',(s['active_id'],))
            if active and active['phase'] in ('open','locked'):fail('Reveal or void the current question first.',409)
            c.execute("UPDATE questions SET phase='open',deadline=? WHERE id=?",(now()+q['duration'],qid));c.execute('UPDATE state SET active_id=?,active_kind=?,mode=? WHERE id=1',(qid,q['kind'],q['kind']))
        elif action=='lock' and phase=='open' and s['active_id']==qid:c.execute("UPDATE questions SET phase='locked' WHERE id=?",(qid,))
        elif action=='reveal' and s['active_id']==qid and (phase=='locked' or (phase=='open' and now()>=q['deadline'])):c.execute("UPDATE questions SET phase='revealed' WHERE id=?",(qid,))
        elif action=='reveal' and phase=='revealed':return {'ok':True}
        elif action=='void' and phase in ('open','locked','revealed'):c.execute("UPDATE questions SET phase='voided' WHERE id=?",(qid,))
        else:fail('Invalid question transition',409)
        bump(c);audit(c,r,'question.'+action,qid)
    return {'ok':True}
class Answer(BaseModel):question_id:int;choice:int
@app.post('/api/answer')
def answer(b:Answer,g=Depends(guest)):
    with db(True) as c:
        t=one(c,'SELECT id FROM teams WHERE captain=?',(g,));q=one(c,'SELECT * FROM questions WHERE id=?',(b.question_id,));s=state(c)
        if not t:fail('Only table captains can answer',403)
        if not q or s['active_id']!=b.question_id:fail('Question not active',409)
        existing=one(c,'SELECT choice FROM answers WHERE question_id=? AND team_id=?',(q['id'],t['id']))
        if existing:return {'accepted':True,'choice':existing['choice'],'already_submitted':True}
        if q['phase']!='open' or now()>=q['deadline']:fail('Answers are locked',409)
        if not 0<=b.choice<len(json.loads(q['choices'])):fail('Invalid answer')
        c.execute('INSERT INTO answers VALUES(?,?,?,?,?)',(q['id'],t['id'],g,b.choice,now()));bump(c)
    return {'accepted':True,'choice':b.choice}
class Couple(BaseModel):groom:int=Field(ge=0,le=1);bride:int=Field(ge=0,le=1)
@app.post('/api/admin/polls/{qid}/couple')
def couple(qid:int,b:Couple,r=Depends(operator)):
    with db(True) as c:
        q=one(c,"SELECT * FROM questions WHERE id=? AND kind='poll' AND phase='revealed'",(qid,))
        if not q:fail('Reveal audience poll first',409)
        c.execute('UPDATE questions SET couple=? WHERE id=?',(b.model_dump_json(),qid));bump(c);audit(c,r,'poll.couple',qid)
    return {'ok':True}
@app.get('/api/quiz/leaderboard')
def ranks():
    with db() as c:return leaderboard(c)
class Mode(BaseModel):mode:str
@app.post('/api/admin/display')
def mode(b:Mode,r=Depends(operator)):
    if b.mode not in MODES:fail('Unknown mode')
    with db(True) as c:c.execute('UPDATE state SET mode=?,published_photo=NULL WHERE id=1',(b.mode,));bump(c);audit(c,r,'display',b.mode)
    return {'ok':True}
class Blackout(BaseModel): enabled:bool
@app.post('/api/admin/show/blackout')
def show_blackout(b:Blackout,r=Depends(operator)):
    # Independent overlay: game clocks and votes are deliberately unaffected.
    with db(True) as c:
        c.execute('UPDATE state SET blackout=? WHERE id=1',(int(b.enabled),));bump(c);audit(c,r,'show.blackout',str(b.enabled))
    return {'enabled':b.enabled}
@app.get('/api/admin/show')
def show_status(r=Depends(operator)):
    with db() as c:
        s=state(c); q=public_question(c,one(c,'SELECT * FROM questions WHERE id=?',(s['active_id'],)))
        ready=allrows(c,"SELECT id,kind,prompt,choices,round,duration,media_type FROM questions WHERE phase='ready' ORDER BY id")
        for item in ready:item['choices']=json.loads(item['choices'])
        return {'mode':s['mode'],'blackout':bool(s['blackout']),'question':q,'ready':ready,'server_time':now(),'joined':one(c,'SELECT count(*) n FROM teams WHERE captain IS NOT NULL')['n'],'tables':one(c,'SELECT count(*) n FROM teams')['n'],'pending_blessings':one(c,"SELECT count(*) n FROM blessings WHERE status='pending'")['n'],'pending_photos':one(c,"SELECT count(*) n FROM photos WHERE status='pending'")['n'],'photo_open':bool(s['photo_open']),'blessing_open':bool(s['blessing_open']),'film_ready':(DATA/'love-story.mp4').exists()}
class Availability(BaseModel):photos:bool;blessings:bool
@app.post('/api/admin/availability')
def availability(b:Availability,r=Depends(operator)):
    with db(True) as c:c.execute('UPDATE state SET photo_open=?,blessing_open=? WHERE id=1',(b.photos,b.blessings));bump(c)
    return {'ok':True}
class Blessing(BaseModel):name:str=Field(default='',max_length=80);category:str;message:str=Field(min_length=1,max_length=240);visibility:str
@app.post('/api/blessings')
def add_blessing(b:Blessing,g=Depends(guest)):
    if b.category not in ['Prayer','Scripture','Marriage advice','Congratulations'] or b.visibility not in ['public','private'] or not b.message.strip():fail('Invalid blessing')
    with db(True) as c:
        if not state(c)['blessing_open']:fail('Blessings are closed',409)
        if one(c,'SELECT count(*) n FROM blessings WHERE guest_id=? AND created>?',(g,now()-60))['n']>=3:fail('Please wait before submitting again',429)
        bid=c.execute('INSERT INTO blessings(guest_id,name,category,message,visibility,created) VALUES(?,?,?,?,?,?)',(g,b.name.strip(),b.category,b.message.strip(),b.visibility,now())).lastrowid
    return {'id':bid,'status':'pending'}
@app.get('/api/blessings/public')
def public_blessings():
    with db() as c:return allrows(c,"SELECT id,name,category,message FROM blessings WHERE status='approved' AND visibility='public' ORDER BY id DESC")
class Review(BaseModel):status:str
@app.patch('/api/admin/blessings/{bid}')
def review_blessing(bid:int,b:Review,r=Depends(moderator)):
    if b.status not in ['approved','rejected','pending']:fail('Invalid status')
    with db(True) as c:
        if not one(c,'SELECT id FROM blessings WHERE id=?',(bid,)):fail('Not found',404)
        c.execute('UPDATE blessings SET status=? WHERE id=?',(b.status,bid));bump(c);audit(c,r,'blessing.'+b.status,bid)
    return {'ok':True}
class Prize(BaseModel):label:str=Field(min_length=1,max_length=100);quantity:int=Field(ge=1,le=100)
@app.post('/api/admin/prizes')
def add_prize(b:Prize,r=Depends(admin)):
    with db(True) as c:p=c.execute('INSERT INTO prizes(label,quantity) VALUES(?,?)',(b.label,b.quantity)).lastrowid
    return {'id':p}
class Draw(BaseModel):prize_id:int;request_key:str=Field(min_length=8,max_length=100)
@app.post('/api/admin/draws')
def draw(b:Draw,r=Depends(operator)):
    with db(True) as c:
        existing=one(c,'SELECT id FROM draws WHERE request_key=?',(b.request_key,))
        if existing:return {'id':existing['id']}
        p=one(c,'SELECT * FROM prizes WHERE id=?',(b.prize_id,))
        if not p or p['quantity']<=0:fail('Prize unavailable',409)
        eligible=allrows(c,"SELECT id,label FROM teams WHERE eligible=1 AND id NOT IN (SELECT team_id FROM draws WHERE status!='voided') ORDER BY id")
        if not eligible:fail('No eligible tables remaining',409)
        winner=secrets.choice(eligible)
        did=c.execute('INSERT INTO draws(prize_id,team_id,request_key,eligible_snapshot,created) VALUES(?,?,?,?,?)',(p['id'],winner['id'],b.request_key,json.dumps(eligible),now())).lastrowid
        c.execute('UPDATE prizes SET quantity=quantity-1 WHERE id=?',(p['id'],));c.execute("UPDATE state SET mode='draw',published_draw=? WHERE id=1",(did,));bump(c);audit(c,r,'draw',did)
    return {'id':did,'winner':winner['label']}
@app.patch('/api/admin/draws/{did}')
def claim_draw(did:int,b:Review,r=Depends(operator)):
    if b.status not in ['claimed','unclaimed']:fail('Invalid status')
    with db(True) as c:c.execute('UPDATE draws SET status=? WHERE id=?',(b.status,did));audit(c,r,'draw.'+b.status,did);bump(c)
    return {'ok':True}
# Store only re-encoded images; EXIF removed. Raw files are never served.
def clean_image(raw,limit=1600):
    try:
        with Image.open(io.BytesIO(raw)) as im:
            if im.format not in ['JPEG','PNG','WEBP']:fail('Use JPEG, PNG or WebP')
            if im.width*im.height>24_000_000:fail('Image dimensions too large')
            im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((limit,limit));out=io.BytesIO();im.save(out,'JPEG',quality=84,optimize=True);return out.getvalue()
    except (UnidentifiedImageError,OSError,ValueError,Image.DecompressionBombError):fail('Invalid or unsupported image')
@app.post('/api/photos')
def upload_photo(file:UploadFile=File(...),category:str=Form(''),display_ok:bool=Form(False),mosaic_ok:bool=Form(False),consent:bool=Form(False),g=Depends(guest)):
    if not consent or not (display_ok or mosaic_ok):fail('Consent and at least one use permission are required')
    if category and (category not in CATEGORIES or not display_ok):fail('Challenge entries require display permission')
    raw=file.file.read(8*1024*1024+1)
    if len(raw)>8*1024*1024:fail('Maximum upload is 8 MB',413)
    payload=clean_image(raw); checksum=hashlib.sha256(payload).hexdigest(); filename=secrets.token_hex(16)+'.jpg'
    with db(True) as c:
        if not state(c)['photo_open']:fail('Photo submissions closed',409)
        team=one(c,'SELECT id FROM teams WHERE captain=?',(g,));tid=team['id'] if team else None
        if category and not tid:fail('Join as table captain to enter the challenge',403)
        same=one(c,'SELECT id,status FROM photos WHERE guest_id=? AND checksum=? AND category IS ?',(g,checksum,category or None))
        if same:return {'id':same['id'],'status':same['status']}
        if one(c,'SELECT count(*) n FROM photos WHERE guest_id=? AND created>?',(g,now()-60))['n']>=5:fail('Please wait before uploading again',429)
        if category and one(c,"SELECT id FROM photos WHERE team_id=? AND category=? AND status!='rejected'",(tid,category)):fail('Your table already entered this category',409)
        (MEDIA/filename).write_bytes(payload)
        try:pid=c.execute('INSERT INTO photos(guest_id,team_id,category,filename,display_ok,mosaic_ok,created,checksum) VALUES(?,?,?,?,?,?,?,?)',(g,tid,category or None,filename,display_ok,mosaic_ok,now(),checksum)).lastrowid
        except: (MEDIA/filename).unlink(missing_ok=True);raise
    return {'id':pid,'status':'pending'}
@app.get('/api/admin/moderation')
def queue(r=Depends(moderator)):
    with db() as c:return {'blessings':allrows(c,'SELECT * FROM blessings ORDER BY id DESC'),'photos':allrows(c,'SELECT p.id,p.category,p.display_ok,p.mosaic_ok,p.status,p.created,t.label FROM photos p LEFT JOIN teams t ON p.team_id=t.id ORDER BY p.id DESC')}
@app.patch('/api/admin/photos/{pid}')
def review_photo(pid:int,b:Review,r=Depends(moderator)):
    if b.status not in ['pending','approved','rejected']:fail('Invalid status')
    with db(True) as c:
        if not one(c,'SELECT id FROM photos WHERE id=?',(pid,)):fail('Not found',404)
        c.execute('UPDATE photos SET status=? WHERE id=?',(b.status,pid))
        if b.status!='approved':
            c.execute('UPDATE state SET published_photo=NULL WHERE published_photo=?',(pid,))
            for m in c.execute("SELECT id,manifest FROM mosaics WHERE status IN ('published','ready')").fetchall():
                if pid in json.loads(m['manifest']):c.execute("UPDATE mosaics SET status='withdrawn' WHERE id=?",(m['id'],));c.execute('UPDATE state SET published_mosaic=NULL WHERE published_mosaic=?',(m['id'],))
        bump(c);audit(c,r,'photo.'+b.status,pid)
    return {'ok':True}
@app.get('/api/photos/public')
def public_photos():
    with db() as c:return allrows(c,"SELECT p.id,p.category,t.label FROM photos p LEFT JOIN teams t ON p.team_id=t.id WHERE p.status='approved' AND p.display_ok=1 ORDER BY p.id DESC LIMIT 100")
@app.get('/api/photos/{pid}/image')
def photo_image(pid:int,req:Request):
    with db() as c:p=one(c,'SELECT * FROM photos WHERE id=?',(pid,))
    if not p:fail('Not found',404)
    if not (p['status']=='approved' and p['display_ok']):
        r=staff(req)
        if r not in ['admin','moderator']:fail('Not authorized',403)
    return FileResponse(MEDIA/p['filename'],media_type='image/jpeg',headers={'Cache-Control':'no-store'})
class Score(BaseModel):creativity:int=Field(ge=0,le=10);relevance:int=Field(ge=0,le=10);participation:int=Field(ge=0,le=10);quality:int=Field(ge=0,le=10)
@app.post('/api/admin/photos/{pid}/score')
def score_photo(pid:int,b:Score,r=Depends(judge)):
    if r=='admin':fail('Sign in as a designated judge',403)
    with db(True) as c:
        if not one(c,"SELECT id FROM photos WHERE id=? AND status='approved' AND category IS NOT NULL AND display_ok=1",(pid,)):fail('Entry not eligible',409)
        c.execute('INSERT INTO scores VALUES(?,?,?,?,?,?) ON CONFLICT(photo_id,judge) DO UPDATE SET creativity=excluded.creativity,relevance=excluded.relevance,participation=excluded.participation,quality=excluded.quality',(pid,r,b.creativity,b.relevance,b.participation,b.quality))
    return {'ok':True}
@app.get('/api/admin/judging')
def judging_entries(r=Depends(judge)):
    with db() as c:return allrows(c,"SELECT p.id,p.category,t.label,s.creativity,s.relevance,s.participation,s.quality FROM photos p JOIN teams t ON t.id=p.team_id LEFT JOIN scores s ON s.photo_id=p.id AND s.judge=? WHERE p.status='approved' AND p.display_ok=1 AND p.category IS NOT NULL ORDER BY p.id",(r,))
@app.get('/api/admin/photo-ranks')
def photo_ranks(r=Depends(roles('operator','judge1','judge2','judge3'))):
    with db() as c:return allrows(c,"""SELECT p.id,p.category,t.label,COUNT(s.judge) judges,ROUND(AVG(s.creativity*3.5+s.relevance*3+s.participation*2+s.quality*1.5),2) score,AVG(s.creativity) creativity FROM photos p JOIN scores s ON p.id=s.photo_id JOIN teams t ON p.team_id=t.id WHERE p.status='approved' AND p.display_ok=1 AND p.category IS NOT NULL GROUP BY p.id HAVING COUNT(s.judge)=3 ORDER BY score DESC,creativity DESC""")
@app.post('/api/admin/photos/{pid}/publish-award')
def publish_photo_award(pid:int,r=Depends(operator)):
    with db(True) as c:
        q=one(c,"SELECT p.id FROM photos p JOIN scores s ON s.photo_id=p.id WHERE p.id=? AND p.status='approved' AND p.display_ok=1 AND p.category IS NOT NULL GROUP BY p.id HAVING COUNT(s.judge)=3",(pid,))
        if not q:fail('Only fully scored, approved challenge entries can be published',409)
        c.execute("UPDATE state SET published_photo=?,mode='photos' WHERE id=1",(pid,));bump(c);audit(c,r,'photo.award',pid)
    return {'ok':True}
@app.post('/api/admin/target')
def upload_target(file:UploadFile=File(...),r=Depends(admin)):
    raw=file.file.read(8*1024*1024+1)
    if len(raw)>8*1024*1024:fail('Maximum 8 MB',413)
    data=clean_image(raw,2400);tmp=DATA/'target.tmp';tmp.write_bytes(data);os.replace(tmp,DATA/'target.jpg');return {'ok':True}
class Grid(BaseModel):cols:int=Field(default=24,ge=8,le=48);rows:int=Field(default=14,ge=5,le=27)
def mosaic_job(mid,cols,rows,photos):
    try:
        target=DATA/'target.jpg';out=MEDIA/f'mosaic-{mid}.jpg';stats=build_mosaic(target,[MEDIA/p['filename'] for p in photos],out,cols,rows)
        with db(True) as c:
            valid=allrows(c,"SELECT id FROM photos WHERE status='approved' AND mosaic_ok=1");ids={p['id'] for p in valid}
            c.execute('UPDATE mosaics SET status=?,unique_used=? WHERE id=?',('ready' if all(p['id'] in ids for p in photos) else 'withdrawn',stats['unique_used'],mid));bump(c)
    except Exception as e:
        with db(True) as c:c.execute("UPDATE mosaics SET status='failed',error=? WHERE id=?",(str(e)[:200],mid));bump(c)
@app.post('/api/admin/mosaic/generate')
def generate(b:Grid,r=Depends(operator)):
    if not (DATA/'target.jpg').exists():fail('Upload approved target portrait first')
    with db(True) as c:
        if one(c,"SELECT id FROM mosaics WHERE status='building'"):fail('Generation already running',409)
        photos=allrows(c,"SELECT id,filename FROM photos WHERE status='approved' AND mosaic_ok=1 ORDER BY id")
        if not photos:fail('No approved mosaic contributions')
        mid=c.execute('INSERT INTO mosaics(manifest,cols,rows,status,created) VALUES(?,?,?,?,?)',(json.dumps([p['id'] for p in photos]),b.cols,b.rows,'building',now())).lastrowid
        c.execute('UPDATE mosaics SET filename=? WHERE id=?',(f'mosaic-{mid}.jpg',mid));audit(c,r,'mosaic.generate',mid)
    threading.Thread(target=mosaic_job,args=(mid,b.cols,b.rows,photos),daemon=True).start();return {'id':mid,'status':'building'}
@app.post('/api/admin/mosaic/{mid}/publish')
def publish(mid:int,r=Depends(operator)):
    with db(True) as c:
        m=one(c,"SELECT * FROM mosaics WHERE id=? AND status IN ('ready','published')",(mid,))
        if not m:fail('Mosaic not ready',409)
        ids={p['id'] for p in allrows(c,"SELECT id FROM photos WHERE status='approved' AND mosaic_ok=1")}
        if not set(json.loads(m['manifest'])).issubset(ids):fail('Consent changed; regenerate',409)
        c.execute("UPDATE mosaics SET status='published' WHERE id=?",(mid,));c.execute("UPDATE state SET published_mosaic=?,mode='mosaic' WHERE id=1",(mid,));bump(c);audit(c,r,'mosaic.publish',mid)
    return {'ok':True}
@app.get('/api/mosaic/{mid}/image')
def mosaic_image(mid:int,req:Request):
    with db() as c:m=one(c,'SELECT * FROM mosaics WHERE id=?',(mid,));s=state(c)
    if not m or m['status'] not in ('ready','published'):fail('Not available',404)
    if not (m['status']=='published' and s['published_mosaic']==mid):
        if staff(req) not in ['admin','operator']:fail('Not authorized',403)
    return FileResponse(MEDIA/m['filename'],media_type='image/jpeg',headers={'Cache-Control':'no-store'})
@app.get('/api/admin/control')
def control(r=Depends(operator)):
    with db() as c:
        qs=allrows(c,'SELECT * FROM questions ORDER BY id');
        for q in qs:q['choices']=json.loads(q['choices'])
        return {'state':state(c),'questions':qs,'teams':allrows(c,'SELECT id,label,eligible,captain IS NOT NULL AS joined FROM teams ORDER BY id'),'prizes':allrows(c,'SELECT * FROM prizes'),'draws':allrows(c,'SELECT d.id,t.label,p.label prize,d.status FROM draws d JOIN teams t ON t.id=d.team_id JOIN prizes p ON p.id=d.prize_id ORDER BY d.id DESC'),'mosaics':[dict(m,unique_photos=len(json.loads(m['manifest']))) for m in allrows(c,'SELECT * FROM mosaics ORDER BY id DESC')]}
@app.get('/api/admin/exports/{kind}')
def export(kind:str,r=Depends(admin)):
    with db() as c:
        if kind in ['public','private']:rows=allrows(c,"SELECT name,category,message,created FROM blessings WHERE status='approved' AND visibility=?",(kind,))
        elif kind=='leaderboard':rows=leaderboard(c)
        elif kind=='draws':rows=allrows(c,'SELECT * FROM draws')
        elif kind=='audit':rows=allrows(c,'SELECT * FROM audit')
        else:fail('Unknown export',404)
    return JSONResponse(rows,headers={'Content-Disposition':f'attachment; filename="karez-{kind}.json"'})
@app.get('/api/question-media/{qid}')
def question_media(qid:int,req:Request):
    with db() as c:q=one(c,'SELECT * FROM questions WHERE id=?',(qid,));s=state(c)
    if not q or not q['media'] or s['active_id']!=qid or q['phase']=='ready':fail('Not available',404)
    return FileResponse(MEDIA/q['media'])
@app.post('/api/admin/questions/{qid}/media')
def add_media(qid:int,file:UploadFile=File(...),r=Depends(admin)):
    raw=file.file.read(12*1024*1024+1)
    if len(raw)>12*1024*1024:fail('Maximum 12 MB',413)
    if file.filename.lower().endswith('.mp3') and (raw[:3]==b'ID3' or raw[:1]==b'\xff'):
        suffix='.mp3';typ='audio'
    else:raw=clean_image(raw);suffix='.jpg';typ='image'
    with db(True) as c:
        if not one(c,"SELECT id FROM questions WHERE id=? AND phase='ready'",(qid,)):fail('Only ready questions can be edited',409)
        name=secrets.token_hex(16)+suffix;(MEDIA/name).write_bytes(raw);c.execute('UPDATE questions SET media=?,media_type=? WHERE id=?',(name,typ,qid));audit(c,r,'question.media',qid)
    return {'ok':True}
@app.get('/api/video')
def video(r=Depends(display)):
    p=DATA/'love-story.mp4'
    if not p.exists():fail('Place approved love-story.mp4 in data directory',404)
    return FileResponse(p,media_type='video/mp4')
def frontend_index():
    built=BUILD/'index.html'
    fallback=FRONTEND/'offline/index.html'
    if BUILT_AT_START and built.is_file(): return built
    if fallback.is_file(): return fallback
    raise HTTPException(503, 'Frontend unavailable. Build it from frontend/ and restart the server.')
@app.get('/display')
def display_page(req:Request):
    try: role=staff(req)
    except HTTPException:return RedirectResponse('/admin/login',303)
    if role not in ['admin','operator','display']:fail('Display role required',403)
    return FileResponse(frontend_index())
@app.get('/')
@app.get('/play')
@app.get('/vote')
@app.get('/blessings')
@app.get('/photos')
@app.get('/mosaic')
@app.get('/leaderboard')
@app.get('/fortune')
@app.get('/story')
@app.get('/help')
@app.get('/admin/{page}')
def page(page:str=''):return FileResponse(frontend_index())
