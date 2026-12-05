"""Validate built site and stage an explicit public deployment allowlist."""
from pathlib import Path
import json, re, shutil, subprocess, sys
from urllib.parse import urlsplit, unquote
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET
R=Path(__file__).resolve().parents[1]
PAGES=['index.html','programs.html','law-100.html','law-200.html','law-300.html','law-400.html','gov-100.html','gov-200.html','gov-300.html','cases.html','examination.html','reference.html','search.html','rp.html']
assert set(p.name for p in R.glob('*.html'))==set(PAGES), 'Unexpected HTML files'
parsed={p:BeautifulSoup((R/p).read_text(),'html.parser') for p in PAGES}
for name,s in parsed.items():
 ids=[n['id'] for n in s.select('[id]')]; assert len(ids)==len(set(ids)),name
 assert len(s.select('h1'))==1,name
 assert s.select_one('meta[name=description]') and s.select_one('link[rel=icon]'),name
 for tag,attr in [('a','href'),('img','src'),('link','href'),('script','src'),('form','action')]:
  for n in s.find_all(tag):
   if attr not in n.attrs: continue
   u=urlsplit(n[attr]); assert u.scheme in ('','https'),(name,n[attr]);
   if u.scheme:continue
   assert not u.netloc and not u.path.startswith('/'),(name,n[attr])
   path=unquote(u.path) or name; t=(R/path).resolve();assert t.is_relative_to(R) and t.is_file(),(name,n[attr])
   if u.fragment and path in parsed:assert parsed[path].find(id=unquote(u.fragment)),(name,n[attr])
 for im in s.select('img'):assert im.get('alt'),name
mods=quizzes=0
for name in PAGES[2:9]:
 s=parsed[name]; mods+=len(s.select('.module')); quizzes+=len(s.select('fieldset[data-answer]'))
 assert len(s.select('.module-rp'))==len(s.select('.module')),name
 assert len(s.select('.module-rp h4'))==len(s.select('.module')),name
 for fs in s.select('fieldset[data-answer]'):
  assert fs.select_one('input[value="'+fs['data-answer']+'"]') and fs.select_one('.feedback')['data-explanation']
assert len(parsed['rp.html'].select('.rp-question'))==8
for name in PAGES[2:9]:
 assert len(parsed[name].select('#rp-practice .rp-question'))==3,name
 assert parsed[name].select_one('a[href="rp.html"]'),name
cases=parsed['cases.html'].select('article.case'); roles=sum(len(c.select('[data-role-panel]')) for c in cases)
assert (mods,quizzes,len(cases),roles)==(42,103,13,39)
svgs=list((R/'assets/diagrams').glob('*.svg'));assert len(svgs)==61
for p in svgs:ET.parse(p)
for p in (R/'content').rglob('*.json'):json.loads(p.read_text())
idx=(R/'assets/search-index.js').read_text();index=json.loads(idx.removeprefix('window.AJPA_INDEX=').removesuffix(';'));assert len(index)==86
for i in index:
 u=urlsplit(i['url'])
 if not u.scheme:assert u.path in parsed and (not u.fragment or parsed[u.path].find(id=u.fragment)),i['url']
for p in (R/'assets').glob('*.js'):subprocess.run(['node','--check',str(p)],check=True)
# A public artifact should contain only runtime files, never source, private operator files, documents, or spreadsheets.
if '--stage' in sys.argv:
 out=R/'_site';shutil.rmtree(out,ignore_errors=True);out.mkdir()
 allow=[R/n for n in PAGES]+[R/'.nojekyll']+list((R/'assets').glob('*.js'))+list((R/'assets').glob('*.css'))+svgs+[R/'assets/images/favicon.svg',R/'assets/images/social.png']
 # Local approved photos may be configured explicitly.
 settings=json.loads((R/'content/settings.json').read_text())
 for k in ('heroPhoto','cityPhoto'):
  u=urlsplit(settings[k])
  if not u.scheme:
   p=(R/unquote(u.path)).resolve(); assert p.is_relative_to(R/'assets/images') and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp','.avif'} and p.is_file();allow.append(p)
 allow += [R/n for n in ['sitemap.xml','robots.txt'] if (R/n).exists()]
 for p in set(allow):
  dest=out/p.relative_to(R);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
 assert all(p.suffix not in {'.docx','.xlsx','.zip','.gs','.md','.json','.py'} for p in out.rglob('*') if p.is_file())
 print('Public artifact:',sum(p.is_file() for p in out.rglob('*')),'files')
print(f'Validated: {len(PAGES)} pages, {mods} modules, {quizzes} questions, {len(cases)} cases, {roles} analyses, {len(svgs)} SVGs, {len(index)} search entries.')
