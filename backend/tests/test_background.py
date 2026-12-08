from contextlib import closing
import io,os,tempfile
from PIL import Image
from fastapi.testclient import TestClient
os.environ.setdefault('KAIREZ_DATA',tempfile.mkdtemp(prefix='kairez-bg-'))
os.environ.setdefault('KAIREZ_ADMIN_PASSWORD','test-ADMIN')
from app import app

def test_background():
    with TestClient(app) as admin, closing(TestClient(app)) as guest:
        assert guest.get('/api/wedding/background').headers['content-type'].startswith('image/')
        buf=io.BytesIO();Image.new('RGB',(800,600),'gold').save(buf,'JPEG');raw=buf.getvalue()
        files={'file':('portrait.jpg',raw,'image/jpeg')}
        assert guest.post('/api/admin/wedding/background',files=files).status_code==401
        assert admin.post('/api/admin/login',json={'role':'admin','password':os.environ['KAIREZ_ADMIN_PASSWORD']}).is_success
        assert admin.post('/api/admin/wedding/background',files={'file':('fake.jpg',b'not an image','image/jpeg')}).status_code==400
        uploaded=admin.post('/api/admin/wedding/background',files=files);assert uploaded.is_success,uploaded.text
        assert uploaded.json()['background_revision']>0
        assert guest.get('/api/wedding/background').headers['content-type']=='image/jpeg'
        b=admin.get('/api/wedding').json();b.update(background_opacity=25,background_position='center top');assert admin.put('/api/admin/wedding',json=b).is_success
        assert guest.get('/api/wedding').json()['background_opacity']==25
        b['background_opacity']=80;assert admin.put('/api/admin/wedding',json=b).status_code==422
        assert admin.delete('/api/admin/wedding/background').is_success
        assert guest.get('/api/wedding').json()['background_revision']==0
        assert guest.get('/api/wedding/background').headers['content-type'].startswith('image/svg+xml')
