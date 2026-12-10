from contextlib import closing
"""Run real React rendering and backend APIs via a local HTTP bridge. Network navigation
is not exercised. Module import/export statements are wrapped for the isolated harness.
"""
import os,sys,tempfile,re,json,base64,io
from PIL import Image
from pathlib import Path
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
os.environ["DATABASE_URL"] = os.environ["KAREZ_TEST_DATABASE_URL"]
os.environ['KAIREZ_DATA']=tempfile.mkdtemp(prefix='kairez-react-dom-');os.environ['KAIREZ_ADMIN_PASSWORD']='dom-test-only'
from app import app
FRONTEND=BASE.parent/'frontend'
SRC=FRONTEND/'src'
def wrap_module(path):
    s=path.read_text();exports=[]
    def imp(m):
        what,where=m.group(1),m.group(2)
        if where=='react':return 'const React=window.React;'
        if where=='react-dom':return 'const ReactDOM=window.ReactDOM;'
        rel=(path.parent/where).resolve().relative_to(SRC.resolve()).as_posix()
        return f'const {what}=modules[{json.dumps(rel)}]'+('.default' if not what.startswith('{') else '')+';'
    s=re.sub(r"^import (.*?) from ['\"]([^'\"]+)['\"];?",imp,s,flags=re.M)
    def exp(m):
        kind,name=m.group(1),m.group(2);exports.append(name);return kind+' '+name
    s=re.sub(r'export (const|function|class|async function) (\w+)',exp,s)
    default=re.search(r'export default class (\w+)',s)
    if default:s=s.replace('export default class','class',1)
    if path.name=='App.js':s=s.replace("this.path = location.pathname.replace", "this.path = window.__testPath.replace")
    properties=exports+(['default:'+default.group(1)] if default else [])
    return f'modules[{json.dumps(path.relative_to(SRC).as_posix())}]=(()=>{{\n{s}\nreturn {{{",".join(properties)}}};}})();'
order=['services/api.js','components/Invitation.js','components/ui.js','components/Question.js', 'pages/guest/LivePage.js','pages/guest/Home.js','pages/guest/Game.js','pages/guest/Blessings.js','pages/guest/Photos.js','pages/guest/Mosaic.js','pages/guest/Info.js','pages/guest/Leaderboard.js','pages/staff/Login.js','pages/staff/Moderation.js','pages/staff/Judging.js','pages/staff/QuestionFields.js','pages/staff/Content.js','pages/control/CoupleForm.js','pages/control/ShowDesk.js','pages/control/Control.js','pages/Display.js','App.js','main.js']
JS='const modules={};\n'+'\n'.join(wrap_module(SRC/p) for p in order)
CSS=(SRC/'styles/style.css').read_text()+'\n'+(SRC/'styles/react-theme.css').read_text()+'\n'+(SRC/'styles/invitation-theme.css').read_text()+'\n'+(SRC/'styles/guest.css').read_text()
with TestClient(app) as admin, closing(TestClient(app)) as guest,sync_playwright() as pw:
    assert admin.post('/api/admin/login',json={'role':'admin','password':'dom-test-only'}).is_success
    table=admin.post('/api/admin/teams/generate',json={'count':2}).json()[0]
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);errors=[]
    shots=os.getenv('KAIREZ_SCREENSHOTS')
    def snap(page,name):
        if shots:
            Path(shots).mkdir(parents=True,exist_ok=True);page.wait_for_timeout(350);page.screenshot(path=str(Path(shots)/name),full_page=name in ('KAIREZ_guest.png','KAIREZ_content.png'))
    def mount(path,client,viewport):
        page=browser.new_page(viewport=viewport);page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
        def bridge(method,url,body):
            if isinstance(body,dict) and 'multipart' in body:
                data={};files={}
                for item in body['multipart']:
                    if len(item)==2:data[item[0]]=item[1]
                    else:files[item[0]]=(item[1],base64.b64decode(item[3]),item[2])
                response=client.request(method,url,data=data,files=files)
            else:response=client.request(method,url,content=body,headers={'Content-Type':'application/json'} if body is not None else {})
            return {'status':response.status_code,'body':response.text}
        page.expose_function('bridge',bridge);page.set_content('<div id="app"></div>');page.add_style_tag(content=CSS)
        # Use actual placeholder SVG as data URI for visual checks; browser navigation is blocked here.
        uri='data:image/svg+xml;base64,'+base64.b64encode((BASE/'content/background-placeholder.svg').read_bytes()).decode()
        page.add_style_tag(content=f'.wedding-photo{{background-image:url("{uri}")!important}} .photo-theme-preview{{background-image:url("{uri}");background-size:cover}}')
        page.evaluate('path=>{window.__testPath=path;window.fetch=async(url,opt={})=>{let body=opt.body??null;if(body instanceof FormData){const multipart=[];for(const [k,v] of body){if(typeof v==="string")multipart.push([k,v]);else{const bytes=new Uint8Array(await v.arrayBuffer());let s="";for(const b of bytes)s+=String.fromCharCode(b);multipart.push([k,v.name,v.type,btoa(s)])}}body={multipart}}let r=await window.bridge(opt.method||"GET",url,body);return new Response(r.body,{status:r.status,headers:{"Content-Type":"application/json"}})}}',path)
        for name in ['react.production.min.js','react-dom.production.min.js']:page.add_script_tag(path=str(FRONTEND/'offline/vendor'/name))
        page.add_script_tag(content=JS);return page
    phone={'width':390,'height':844};desk={'width':1280,'height':800}
    home=mount('/',guest,phone);home.get_by_role('heading',name='Kairos & Pharez',exact=True).wait_for(timeout=6000);assert home.get_by_role('link',name='Play the Games').get_attribute('href')=='/?view=games';assert home.locator('.vine-frame .corner').count()==4;assert home.evaluate('document.documentElement.scrollWidth<=innerWidth');snap(home,'KAIREZ_guest.png');home.close();guide=mount('/help',guest,phone);guide.get_by_role('heading',name='Your guide to KAREZ').wait_for();assert guide.get_by_text('First accepted answer',exact=False).count() or guide.get_by_text('first accepted answer',exact=False).count();guide.close()
    p=mount('/play',guest,phone);p.locator('[name=code]').fill(table['code']);p.get_by_role('button',name='Take my seat').click();p.get_by_text(table['label'],exact=True).wait_for()
    op=mount('/admin/control',admin,desk);op.get_by_role('heading',name='Event Control').wait_for();op.locator('[name=qid]').first.select_option('1');op.get_by_role('button',name='Open question').click();p.get_by_role('button',name='C Love').click();p.get_by_text('Locked in. Look up at the big screen.').wait_for();op.get_by_role('button',name='Lock answers').click();op.get_by_role('button',name='Reveal',exact=True).click();p.get_by_text('Correct: Love').wait_for();p.close();op.close()
    wall=mount('/blessings',guest,phone);wall.locator('[name=message]').fill('May your home be filled with grace.');wall.get_by_text('Public',exact=True).click();wall.get_by_role('button',name='Seal my wish').click();wall.get_by_text('Your wish has been sealed. Thank you.').wait_for();wall.close()
    mod=mount('/admin/moderation',admin,desk);mod.get_by_role('button',name='approved',exact=True).click();mod.locator('[name=status]').select_option('approved');mod.locator('article .status').filter(has_text='approved').wait_for();mod.close()
    admin.post('/api/admin/display',json={'mode':'blessings'});led=mount('/display',admin,desk);led.get_by_text('“May your home be filled with grace.”').wait_for();snap(led,'KAIREZ_blessing_LED.png');led.close()
    content=mount('/admin/content',admin,desk);content.get_by_role('heading',name='Wedding content studio').wait_for();content.locator('[name=welcome_message]').fill('Welcome from our rehearsal.');content.locator('[name=background_position]').select_option('center top');content.get_by_role('button',name='Save branding').click();content.get_by_text('Branding saved. Reload other displays.').wait_for();assert admin.get('/api/wedding').json()['background_position']=='center top';snap(content,'KAIREZ_content.png');buf=io.BytesIO();Image.new('RGB',(240,160),'gold').save(buf,'JPEG');sample=buf.getvalue();content.locator('input[name=file]').first.set_input_files({'name':'sample.jpg','mimeType':'image/jpeg','buffer':sample});content.get_by_role('button',name='Upload background').click();content.get_by_text('Background portrait updated').wait_for();assert admin.get('/api/wedding').json()['background_revision']>0;content.get_by_role('button',name='Restore placeholder').click();content.wait_for_timeout(300);assert admin.get('/api/wedding').json()['background_revision']==0;content.close()
    photos=mount('/photos',guest,phone);photos.locator('[name=file]').set_input_files({'name':'sample.jpg','mimeType':'image/jpeg','buffer':sample});photos.locator('[name=consent]').check();photos.locator('[name=display_ok]').check();photos.locator('[name=mosaic_ok]').check();photos.get_by_role('button',name='Upload photo').click();photos.get_by_text('Photo received. Awaiting moderation.').wait_for();photos.close();assert len(admin.get('/api/admin/moderation').json()['photos'])==1
    show=mount('/admin/show',admin,desk);show.get_by_text('Programme visible').wait_for();snap(show,'KAIREZ_show.png');qid=admin.post('/api/admin/questions',json={'kind':'quiz','prompt':'Which word describes a threefold cord?','choices':['Quickly broken','Not quickly broken','Always hidden','Never joined'],'correct':1,'duration':120,'round':'Scripture Masters'}).json()['id'];show.locator('#show-next').select_option(str(qid));show.locator('#show-preview').get_by_text('Which word describes a threefold cord?').wait_for();show.get_by_role('button',name='Start question & timer').click();show.locator('#show-live').get_by_text('Royal Arena').wait_for()
    led=mount('/display',admin,desk);led.get_by_text('VOTING OPEN').wait_for();assert led.locator('.stage-choice').count()==4;snap(led,'KAIREZ_LED_quiz.png');assert guest.post('/api/answer',json={'question_id':qid,'choice':1}).is_success;show.get_by_role('button',name='Black out LED').click();led.locator('.display.blank').wait_for();assert led.locator('.wedding-backdrop').count()==0;show.get_by_role('button',name='Lock answers').click();show.get_by_role('button',name='Reveal results').click();show.get_by_role('button',name='Restore programme').click();led.get_by_text('RESULTS REVEALED').wait_for();assert led.locator('.stage-choice.right').count()==1;snap(led,'KAIREZ_LED_reveal.png');show.locator('#show-mode').select_option('leaderboard');show.get_by_role('button',name='Take selected mode live').click();led.get_by_role('heading',name='Leaderboard').wait_for();led.keyboard.press('h');assert led.locator('#stage-tools').is_hidden();led.keyboard.press('h');assert led.locator('#stage-tools').is_visible();show.close();led.close();assert not errors,errors;browser.close()
print('React DOM integration passed: portal, quiz, blessings, moderation, branding, portrait upload/reset, guest photo upload, preview, blackout/restore and leaderboard.')
