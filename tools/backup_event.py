"""Copy the complete KAIREZ data directory after STOPPING the server.
The operator must confirm the server is stopped. Never backs up into the source.
Usage: python tools/backup_event.py --source data --destination backups/event-01 --server-stopped
"""
import argparse,shutil,hashlib,json,datetime
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--source',default='data');p.add_argument('--destination',required=True);p.add_argument('--server-stopped',action='store_true',required=True);a=p.parse_args()
src=Path(a.source).resolve();dst=Path(a.destination).resolve()
if not (src/'kairez.db').is_file():p.error('No kairez.db in source')
if dst.exists() or src==dst or src in dst.parents or dst in src.parents:p.error('Use a new destination outside the source directory')
shutil.copytree(src,dst)
manifest={}
for f in dst.rglob('*'):
    if f.is_file():
        with f.open('rb') as stream:manifest[str(f.relative_to(dst))]=hashlib.file_digest(stream,'sha256').hexdigest()
(dst/'BACKUP_MANIFEST.json').write_text(json.dumps({'created':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':manifest},indent=2))
print(f'Backup copied to {dst}. Contains private content: secure it. Test restoration on a separate host.')
