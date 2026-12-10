"""Optional Chromium smoke test: pip install playwright; set CHROMIUM_PATH if needed."""
import os,subprocess,sys,tempfile,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE=Path(__file__).resolve().parents[1]
env=dict(os.environ,DATABASE_URL=os.environ['KAREZ_TEST_DATABASE_URL'],KAIREZ_DATA=tempfile.mkdtemp(prefix='kairez-browser-'),KAIREZ_ADMIN_PASSWORD='browser-test',KAIREZ_HTTPS='0')
p=subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port','8765'],cwd=BASE,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(100):
        try:urllib.request.urlopen('http://127.0.0.1:8765/health',timeout=.3);break
        except Exception:time.sleep(.1)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
        guest=browser.new_page(viewport={'width':390,'height':844});errors=[];guest.on('pageerror',lambda e:errors.append(str(e)))
        guest.goto('http://127.0.0.1:8765/');guest.get_by_role('heading',name='KAREZ',exact=True).wait_for();guest.get_by_role('link',name='Play the Games').click();guest.get_by_role('link',name='03 Royal Blessing Wall Share a prayer or message').click();guest.locator('[name=message]').fill('May your union be blessed.');guest.get_by_text('Public',exact=True).click();guest.get_by_role('button',name='Seal my wish').click();guest.get_by_text('Your wish has been sealed. Thank you.').wait_for()
        admin=browser.new_page(viewport={'width':1280,'height':900});admin.on('pageerror',lambda e:errors.append(str(e)));admin.goto('http://127.0.0.1:8765/admin/login');admin.locator('[name=password]').fill('browser-test');admin.get_by_role('button',name='Sign in').click();admin.get_by_role('heading',name='Show Desk').wait_for();admin.goto('http://127.0.0.1:8765/admin/moderation');admin.get_by_role('button',name='approved',exact=True).click();admin.get_by_text('approved',exact=True).first.wait_for();admin.goto('http://127.0.0.1:8765/admin/control');admin.locator('[name=mode]').select_option('blessings');admin.get_by_role('button',name='Take live').click();admin.wait_for_timeout(300);admin.goto('http://127.0.0.1:8765/display');admin.get_by_text('“May your union be blessed.”').wait_for();assert not errors,errors;browser.close()
    print('Browser smoke test passed: mobile portal, blessing submission, admin login, moderation, LED display.')
finally:p.terminate();p.wait(timeout=5)
