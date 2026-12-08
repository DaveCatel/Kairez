"""Check the real frontend asset routes after moving the repository folders."""
import os, tempfile, re
from pathlib import Path
from fastapi.testclient import TestClient
os.environ.setdefault('KAIREZ_DATA', tempfile.mkdtemp(prefix='kairez-layout-'))
from app import app, FRONTEND, BUILD


def test_frontend_layout():
    with TestClient(app) as client:
        response = client.get('/')
        assert response.status_code == 200
        assert 'KAIREZ' in response.text
        for path in re.findall(r'(?:src|href)="(/static/[^" ]+)"', response.text):
            asset = client.get(path)
            assert asset.status_code == 200, path
        for route in ['/play', '/vote', '/help', '/admin/login', '/photos', '/mosaic']:
            assert client.get(route).text == response.text, route
        assert client.get('/display', follow_redirects=False).status_code == 303
        assert client.get('/static/../backend/app.py').status_code == 404
        assert client.get('/static/data/kairez.db').status_code == 404
        assert client.get('/static/package.json').status_code == 404
        # In fallback builds, verify all frontend source module imports resolve.
        if not (BUILD/'index.html').is_file():
            for source in (FRONTEND/'src').rglob('*.js'):
                url = '/static/src/' + source.relative_to(FRONTEND/'src').as_posix()
                assert client.get(url).status_code == 200, url
                for imp in re.findall(r"^import .*? from ['\"](\.[^'\"]+)['\"]", source.read_text(), flags=re.M):
                    resolved = (source.parent / imp).resolve()
                    assert resolved.is_file(), (source, imp)
