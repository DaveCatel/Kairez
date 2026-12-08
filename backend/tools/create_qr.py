"""Generate a public guest QR image. pip install qrcode[pil]. Never place private captain codes in a public QR."""
import argparse,ipaddress
from urllib.parse import urlsplit
from pathlib import Path
import qrcode
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--url',required=True);p.add_argument('--output',default='KAIREZ_guest_QR.png');a=p.parse_args();u=urlsplit(a.url)
if u.scheme not in ('http','https') or not u.hostname or u.username or u.password or u.query or u.fragment or u.path not in ('','/'):p.error('Use the public guest home URL, not a private/admin link')
if u.hostname.lower()=='localhost' or u.hostname in ('127.0.0.1','0.0.0.0','::1'):p.error('Use a reachable venue LAN IP or approved domain, not localhost')
q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=14,border=4);q.add_data(a.url);q.make(fit=True);q.make_image(fill_color='black',back_color='white').save(a.output);print('Public guest QR saved to',Path(a.output).resolve())
