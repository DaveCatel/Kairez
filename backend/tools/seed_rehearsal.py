"""Create a separate, disposable rehearsal dataset. No real wedding content or credentials.
Requires httpx (test dependency). Refuses to overwrite an existing directory.
Usage: python tools/seed_rehearsal.py --directory rehearsal-data
"""
import argparse, os, sys, secrets, csv, io, shutil, time
from pathlib import Path
from contextlib import closing
from PIL import Image, ImageDraw
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',default='rehearsal-data');p.add_argument('--photos',type=int,default=24,choices=range(1,101));args=p.parse_args()
folder=Path(args.directory).resolve()
if folder.exists():p.error('Choose a NEW directory. Existing data is never overwritten.')
if folder== (BASE/'data').resolve():p.error('Do not seed the live data directory.')
from migrate_postgres import initialize
if not os.getenv("KAREZ_REHEARSAL_DATABASE_URL"):
    p.error("Set KAREZ_REHEARSAL_DATABASE_URL to a separate empty PostgreSQL database.")
os.environ["DATABASE_URL"] = os.environ["KAREZ_REHEARSAL_DATABASE_URL"]
initialize(os.environ["DATABASE_URL"], None)
os.environ['KAIREZ_DATA']=str(folder)
# Random temporary seed credential; operator chooses own password when running the server.
os.environ['KAIREZ_ADMIN_PASSWORD']=secrets.token_urlsafe(24);os.environ['KAIREZ_HTTPS']='0'
from fastapi.testclient import TestClient
from app import app

def sample(i):
    im=Image.new('RGB',(640,480),((i*71)%200+30,(i*47)%200+30,(i*19)%200+30));d=ImageDraw.Draw(im)
    d.rectangle((28,28,612,452),outline='#f5e5c7',width=4);d.ellipse((180,85,460,365),outline='#f5e5c7',width=7);d.text((55,55),f'SAMPLE TILE {i:02}',fill='white');d.text((55,410),'KAIREZ REHEARSAL - NOT A GUEST PHOTO',fill='white');out=io.BytesIO();im.save(out,'JPEG');return out.getvalue()
with TestClient(app) as admin:
    def ok(response):
        response.raise_for_status();return response.json()
    ok(admin.post('/api/admin/login',json={'role':'admin','password':os.environ['KAIREZ_ADMIN_PASSWORD']}))
    teams=ok(admin.post('/api/admin/teams/generate',json={'count':8}))
    with (folder/'PRIVATE-table-codes.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['label','code']);w.writeheader();w.writerows(teams)
    for i in range(1,9):ok(admin.patch(f'/api/admin/teams/{i}',json={'eligible':True}))
    for prize in ['SAMPLE — Gift hamper','SAMPLE — Book gift','SAMPLE — Surprise package']:ok(admin.post('/api/admin/prizes',json={'label':prize,'quantity':2}))
    for i in range(1,args.photos+1):
        with closing(TestClient(app)) as g:
            ok(g.post('/api/guest/session'))
            if i<=8:ok(g.post('/api/table/join',json={'code':teams[i-1]['code']}))
            r=ok(g.post('/api/photos',data={'consent':'true','display_ok':'true','mosaic_ok':'true','category':'The Joyful Table' if i<=8 else ''},files={'file':('sample.jpg',sample(i),'image/jpeg')}));ok(admin.patch(f"/api/admin/photos/{r['id']}",json={'status':'approved'}))
            if i<=3:
                r=ok(g.post('/api/blessings',json={'name':f'Sample guest {i}','category':'Prayer','message':'REHEARSAL: May your home be filled with grace, joy and peace.','visibility':'public'}));ok(admin.patch(f"/api/admin/blessings/{r['id']}",json={'status':'approved'}))
    target=BASE/'content/demo_assets/placeholder-target.jpg';ok(admin.post('/api/admin/target',files={'file':('placeholder.jpg',target.read_bytes(),'image/jpeg')}))
    film=BASE/'content/demo_assets/placeholder-film.mp4'
    if film.exists():shutil.copyfile(film,folder/'love-story.mp4')
    mid=ok(admin.post('/api/admin/mosaic/generate',json={'cols':24,'rows':14}))['id']
    for _ in range(200):
        status=ok(admin.get('/api/admin/control'))['mosaics'][0]['status']
        if status!='building':break
        time.sleep(.1)
    if status!='ready':raise RuntimeError('Mosaic not ready: '+status)
    for i in range(1,9):ok(admin.post(f'/api/admin/teams/{i}/reset'))
    # Leave mosaic in preview state, do not publish it or set a live mode.
    ok(admin.post('/api/admin/logout'))
print(f'Rehearsal ready: {folder}. Set KAIREZ_DATA to this path and set your own admin password before starting. Never reuse this data for the wedding.')
