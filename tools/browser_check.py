"""Optional smoke test: pip install playwright; playwright install chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, mimetypes
from urllib.parse import urlsplit,unquote
R=Path(__file__).resolve().parents[1]
# Route interception simulates Pages subdirectory with actual static files and a persistent origin.
# External URLs are blocked intentionally: no external service availability claims.
base='https://ajpa-check.invalid/ajpa-academy/'
with sync_playwright() as p:
 opts={'headless':True,'args':['--no-sandbox']}
 if os.environ.get('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
 browser=p.chromium.launch(**opts); ctx=browser.new_context(viewport={'width':1366,'height':900});page=ctx.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 def route(r):
  u=r.request.url
  if not u.startswith(base):return r.abort()
  path=R/unquote(urlsplit(u).path.removeprefix('/ajpa-academy/') or 'index.html')
  if not path.resolve().is_relative_to(R) or not path.is_file():return r.fulfill(status=404,body='Not found')
  return r.fulfill(status=200,body=path.read_bytes(),content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')
 ctx.route('**/*',route)
 pages=['index.html','programs.html','law-100.html','law-200.html','law-300.html','law-400.html','gov-100.html','gov-200.html','gov-300.html','cases.html','examination.html','reference.html','search.html','rp.html']; widths=[320,390,768,1366]
 for w in widths:
  page.set_viewport_size({'width':w,'height':900})
  for f in pages:
   page.goto(base+f,wait_until='load');assert page.locator('h1').count()==1,f
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(w,f,page.evaluate('document.documentElement.scrollWidth'))
 page.goto(base+'index.html');page.locator('a[href="programs.html"]').first.click();assert page.url.endswith('programs.html');page.locator('a[href="law-100.html"]').first.click();assert page.url.endswith('law-100.html')
 # verify answers both ways, seven courses
 n=0
 for f in pages[2:9]:
  page.goto(base+f)
  assert page.locator('.module-rp').count()==page.locator('.module').count()
  for block in page.locator('.module-rp').all():
   block.locator('summary').click();assert block.locator('details[open] p').is_visible()
  for fs in page.locator('fieldset[data-answer]').all():
   answer=int(fs.get_attribute('data-answer')); fs.locator(f'input[value="{answer}"]').check(); fs.locator('.check').click();assert fs.locator('.feedback').inner_text().startswith('Верно.')
   fs.locator(f'input[value="{(answer+1)%fs.locator("input").count()}"]').check();fs.locator('.check').click();assert fs.locator('.feedback').inner_text().startswith('Не совсем.');n+=1
  page.locator('[data-module]').first.click(); assert '1 из' in page.locator('[data-progress]').first.inner_text();page.reload();assert '1 из' in page.locator('[data-progress]').first.inner_text()
 page.goto(base+'programs.html');assert all('1 из' in x for x in page.locator('[data-progress]').all_inner_texts())
 page.goto(base+'cases.html');roles=0
 for a in page.locator('article.case').all():
  for b in a.locator('[data-role-button]').all():
   b.click();panel=a.locator('[data-role-panel]:visible');assert panel.count()==1;panel.locator('summary').click();assert panel.locator('.answer').is_visible();roles+=1
 page.locator('[data-case-complete]').first.check();page.reload();assert page.locator('[data-case-complete]').first.is_checked();page.locator('#case-filter').fill('zzzz-no-match');assert page.locator('#case-empty').is_visible();page.locator('#case-filter').fill('');assert page.locator('article.case:visible').count()==13
 page.goto(base+'search.html?q=задержание'); assert page.locator('.result').count()>0;page.locator('.result a').first.click();assert page.url.startswith(base)
 page.goto(base+'examination.html');assert page.locator('iframe').count()==0;assert 'Запись через портал пока не открыта' in page.locator('main').inner_text()
 assert not errors,errors
 print('Browser: 56 viewport checks,',n,'questions (both answers),',roles,'role panels, navigation, search, filters, progress reload and cross-page passed; external requests blocked.')
 if os.environ.get('AJPA_SCREENSHOT'):
  page.goto(base+'index.html');page.screenshot(path=os.environ['AJPA_SCREENSHOT'],full_page=True)
 browser.close()
