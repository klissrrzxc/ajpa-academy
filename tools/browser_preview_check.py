"""Offline rendering and interaction checks; navigation and real storage excluded."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import os,base64,json
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 opts={'headless':True,'args':['--no-sandbox']}
 if os.environ.get('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
 browser=p.chromium.launch(**opts);page=browser.new_page(viewport={'width':1366,'height':900});errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 def load(f,query=''):
  s=BeautifulSoup((R/f).read_text(),'html.parser')
  for n in s.select('link[rel=stylesheet]'):
   t=s.new_tag('style');t.string=(R/n['href']).read_text();n.replace_with(t)
  for n in s.select('script[src]'):
   t=s.new_tag('script');t.string=(R/n['src']).read_text();n.replace_with(t)
  for n in s.select('img[src]'):
   if n['src'].startswith('https:'):n['src']='data:,'
   else:n['src']='data:image/svg+xml;base64,'+base64.b64encode((R/n['src']).read_bytes()).decode()
  page.set_content(str(s),wait_until='load')
  if query:page.locator('#global-query').fill(query);page.locator('#global-form button').click()
 pages=['index.html','programs.html','law-100.html','law-200.html','law-300.html','law-400.html','gov-100.html','gov-200.html','gov-300.html','cases.html','examination.html','reference.html','search.html','rp.html']
 for w in [320,390,768,1366]:
  page.set_viewport_size({'width':w,'height':900})
  for f in pages:
   load(f);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(w,f,page.evaluate('document.documentElement.scrollWidth'))
 n=0
 for f in pages[2:9]:
  load(f)
  assert page.locator('.module-rp').count()==page.locator('.module').count()
  for block in page.locator('.module-rp').all():
   block.locator('summary').click();assert block.locator('details[open] p').is_visible()
  for fs in page.locator('fieldset[data-answer]').all():
   answer=int(fs.get_attribute('data-answer'));fs.locator(f'input[value="{answer}"]').check();fs.locator('.check').click();assert fs.locator('.feedback').inner_text().startswith('Верно.')
   fs.locator(f'input[value="{(answer+1)%fs.locator("input").count()}"]').check();fs.locator('.check').click();assert fs.locator('.feedback').inner_text().startswith('Не совсем.');n+=1
 load('cases.html');roles=0
 for a in page.locator('article.case').all():
  for b in a.locator('[data-role-button]').all():
   b.click();panel=a.locator('[data-role-panel]:visible');assert panel.count()==1;panel.locator('summary').click();assert panel.locator('.answer').is_visible();roles+=1
 page.locator('#case-filter').fill('zzzz-no-match');assert page.locator('#case-empty').is_visible();page.locator('#case-filter').fill('');assert page.locator('article.case:visible').count()==13
 load('search.html','задержание');assert page.locator('.result').count()>0
 assert not errors,errors
 print('Offline browser: 56 viewport checks,',n,'questions (both answers),',roles,'role panels, filter and search passed.')
 if os.environ.get('AJPA_SCREENSHOT'):
  load('index.html');page.screenshot(path=os.environ['AJPA_SCREENSHOT'],full_page=True)
 browser.close()
