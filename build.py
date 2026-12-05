from pathlib import Path
import json,html,re,mistune,os
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parent
E=lambda s:html.escape(str(s),quote=True)
J=lambda p:json.loads((R/p).read_text())
settings=J('content/settings.json'); acts=J('content/legislation.json'); courses=[J(f'content/courses/law-{i}00/course.json') for i in range(1,5)]+[J('content/courses/'+slug+'/course.json') for slug in ('gov-100','gov-200','gov-300')]
cases=[J(f'content/cases/{c["id"]}.json') for c in J('content/cases/index.json')]; search=[]
release=E(settings.get('release','1.0 RC1'))
base=(os.environ.get('AJPA_SITE_URL') or settings.get('siteUrl','')).rstrip('/')
if base and (urlsplit(base).scheme!='https' or not urlsplit(base).hostname or urlsplit(base).query or urlsplit(base).fragment or urlsplit(base).username): raise ValueError('siteUrl must be an HTTPS public base URL')
legal_notice='Курсы описывают опубликованную редакцию реформы. Вступление нового порядка в силу не подтверждено: Конституция §§ 10.1–10.2, ПК § 13.2, СК § 16.3, закон о юстиции § 14.1; GA § 5.8, SSA § 5.5(e), Senate Act § 5.5. Перед применением нормы в игре проверяйте действующую редакцию.'
nav=[('index.html','Главная'),('programs.html','Программы'),('cases.html','Практика'),('rp.html','Игровые навыки'),('examination.html','Аттестация'),('reference.html','Законодательство')]
def link(url,text,cls=''): return f'<a class="{cls}" href="{E(url)}">{E(text)}</a>'
def page(name,title,content,active=None,extra=''):
 n=''.join(f'<a href="{u}"'+(' aria-current="page"' if (active or name)==u else '')+f'>{t}</a>' for u,t in nav)
 descs={'index.html':'AJPA: открытые курсы права и юстиции Santa Maria RP, практические дела и подготовка к игровому экзамену.','programs.html':'Программы самостоятельной подготовки специалистов юстиции и государственного управления штата Сан-Андреас.','cases.html':'Три профессиональные позиции по тринадцати учебным делам Santa Maria RP.'}
 desc=E(descs.get(name,title+' — образовательный портал AJPA, Santa Maria RP.'))
 canonical=(base+'/' + ('' if name=='index.html' else name)) if base else ''
 social=(f'<link rel="canonical" href="{E(canonical)}"><meta property="og:url" content="{E(canonical)}"><meta property="og:image" content="{E(base)}/assets/images/social.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">' if base else '')
 (R/name).write_text(f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)} | AJPA</title><meta name="description" content="{desc}"><meta name="theme-color" content="#000000"><meta property="og:type" content="website"><meta property="og:locale" content="ru_RU"><meta property="og:site_name" content="AJPA"><meta property="og:title" content="{E(title)} | AJPA"><meta property="og:description" content="{desc}">{social}<link rel="icon" type="image/svg+xml" href="assets/images/favicon.svg"><link rel="stylesheet" href="assets/site.css"></head><body><a class="skip" href="#main">К содержанию</a><header><div class="govbar"><div class="wrap"><span>GOVERNMENT OF SAN ANDREAS</span><a href="{E(settings['forum'])}">SANTA MARIA ROLEPLAY ↗</a></div></div><div class="wrap brandline"><a class="wordmark" href="index.html"><b>AJPA.</b><span>ACADEMY OF JUSTICE<br>AND PUBLIC ADMINISTRATION</span></a><form class="topsearch" action="search.html" method="get"><input name="q" type="search" aria-label="Поиск по академии" placeholder="Поиск по академии" required><button>Найти</button></form></div><nav class="site-nav" aria-label="Основная навигация"><div class="wrap">{n}</div></nav></header><main id="main" class="wrap"><aside class="release-notice" aria-label="Статус материалов"><b>AJPA {release} / ПРЕДРЕЛИЗ</b> {E(legal_notice)} <a href="reference.html#legal-status">Подробнее о статусе норм →</a></aside>{content}</main><footer class="sitefooter"><div class="wrap"><div><b>AJPA / SAN ANDREAS</b><p>Учебный проект Santa Maria RP. Материалы не являются источником права. Экзамены проводятся в игре, официальные реестры ведутся на форуме.</p></div><div><a href="reference.html">Источники и фотографии</a><br><a href="{E(settings['forum'])}">Форум проекта ↗</a><br>{release} · 05.12.2026</div></div></footer><script src="assets/site.js" defer></script>{extra}</body></html>''')
def head(tag,title,desc):return f'<section class="pagehead"><div class="eyebrow">{E(tag)}</div><h1>{E(title)}</h1><p>{E(desc)}</p></section>'
def note(t):return f'<p class="notice">{E(t)}</p>'
def photo(url,alt):return f'<div class="photo"><span class="photo-fallback"><b>AJPA.</b><br>PUBLIC SERVICE<br><small>{E(alt)} · фото недоступно</small></span><img src="{E(url)}" alt="{E(alt)}" width="1280" height="850" decoding="async" referrerpolicy="no-referrer" data-photo></div>'
keys=['ajpa-law100-v02','ajpa-law200-v01','ajpa-law300-v01','ajpa-law400-v01','ajpa-gov100-v01','ajpa-gov200-v01','ajpa-gov300-v01']
def progress(key,n):return f'<div class="progresslabel" data-progress="{key}" data-total="{n}">0 из {n} изучено</div><div class="track" aria-hidden="true"><span data-track="{key}"></span></div>'
def learning_path():
 return '<section class="block learning-path"><div class="eyebrow">START HERE / LEARNING ROUTE</div><h2>С чего начать?</h2><p>Если вы впервые пробуете юридический RP, начните с основ. Если уже знаете законку, переходите сразу к профессии. Обязательного прохождения вводного курса нет.</p><div class="route-grid"><article><div class="eyebrow">01 / FOUNDATION</div><h3>Разобраться в праве</h3><p>Узнайте, как проверить полномочия, состав нарушения и доказательства.</p>'+link('law-100.html','Начать с основ →','button primary')+'</article><article><div class="eyebrow">02 / SPECIALIZATION</div><h3>Выбрать профессию</h3><p>Адвокат, прокурор, судья или государственный управленец — выберите подходящую роль.</p>'+link('programs.html#catalog','Выбрать направление →','button')+'</article><article><div class="eyebrow">03 / PRACTICE</div><h3>Проверить себя</h3><p>Разберите дело с позиции выбранной профессии. Когда будете готовы, изучите порядок игрового экзамена.</p>'+link('cases.html','Открыть дела →','button')+'</article></div></section>'
goals=[
 ('Разобраться в правилах игры','Отделять факт от предположения; проверять состав нарушения; выбирать правовой механизм.','CASE-001'),
 ('Научиться защищать интересы доверителя','Устанавливать цель защиты; проверять принуждение и обвинение отдельно; выбирать способ обжалования.','CASE-003'),
 ('Научиться выбирать меру реагирования','Разграничивать надзор и руководство; проверять жалобы; оценивать доказательства и основания реагирования.','CASE-007'),
 ('Научиться разрешать правовой конфликт','Проверять компетенцию и беспристрастность; выбирать стандарт доказывания; объяснять решение.','CASE-013'),
 ('Организовать работу государства','Решать задачи жителей, координировать органы и проверять полномочия, ресурсы и результат.','CASE-012'),
 ('Организовать работу ведомства','Делегировать задачи, вести переговоры, развивать сотрудников и решать кадровые вопросы в пределах компетенции.','CASE-012'),
 ('Участвовать в законодательной работе','Выбирать вид инициативы, разрабатывать нормы, аргументировать позицию, проверять голосование и оформление результата.','CASE-012')
]
def course_intro(i):
 t,d,cid=goals[i]
 return '<section class="course-intro"><div class="eyebrow">LEARNING OUTCOMES</div><h2>'+E(t)+'</h2><p>'+E(d)+'</p><p><b>Как учиться:</b> прочитайте модуль, ответьте на вопросы самопроверки, затем отметьте его завершённым. Отметка означает только личный прогресс, а не официальную аттестацию.</p><div class="actions">'+link('#m01','Начать обучение →','button primary')+link('cases.html#'+cid,'Попробовать учебное дело','button')+('' if i==0 else link('law-100.html','При необходимости: основы права'))+'</div></section>'
def cards():
 return '<div class="cards">'+''.join(f'<article class="course-card"><div class="eyebrow">{c["id"]} / {"FOUNDATION" if i==0 else "PROFESSIONAL"}</div><h3>{E(c["title"])}</h3><p>{E(c["description"])}</p><div class="cardmeta">{len(c["modules"])} модулей · {c["durationMinutes"]} мин.</div>{progress(keys[i],len(c["modules"]))}{link(c["id"].lower()+".html","Открыть программу →","button")}</article>' for i,c in enumerate(courses))+'</div>'
quizcount=sum(len(J(f'content/courses/{c["id"].lower()}/quiz.json')) for c in courses); mods=sum(len(c['modules']) for c in courses)
page('index.html','Академия юстиции и государственного управления',f'''<section class="hero"><div class="hero-copy"><div class="eyebrow">PUBLIC SERVICE / PROFESSIONAL DEVELOPMENT</div><h1>Начните карьеру на государственной службе.</h1><p>Академия юстиции и государственного управления штата Сан-Андреас. Изучайте право и управление, взаимодействуйте с ведомствами и создавайте полноценные игровые ситуации.</p><div class="actions">{link('programs.html','Выбрать программу →','button primary')}{link('cases.html','Практические дела','button')}</div></div>{photo(settings['heroPhoto'],'Мэрия Лос-Анджелеса')}</section><p class="photocredit">Иллюстрация: Techgeist / Wikimedia Commons (Public Domain). <a href="reference.html#photos">Источник</a>.</p><div class="stats"><div><b>{len(courses)}</b><span>программы</span></div><div><b>{mods}</b><span>учебных модуля</span></div><div><b>{len(cases)}</b><span>практических дел</span></div><div><b>{quizcount}</b><span>вопросов самопроверки</span></div></div>{learning_path()}<section class="block"><div class="blockhead"><div><div class="eyebrow">01 / CAREER PATHS</div><h2>Выберите направление</h2></div><a href="programs.html">Все программы →</a></div>{cards()}</section><section class="block"><div class="eyebrow">02 / LEARN · PRACTICE · QUALIFY</div><h2>Как устроена академия</h2><div class="featuregrid"><article class="feature"><h3>Изучайте самостоятельно</h3><p>Открытый доступ, без регистрации и обязательных занятий. Прогресс хранится в вашем браузере.</p><a href="programs.html">К программам →</a></article><article class="feature"><h3>Разбирайте ситуации</h3><p>Один конфликт, три профессиональные позиции. Сравните своё решение с учебным разбором.</p><a href="cases.html">К библиотеке →</a></article><article class="feature"><h3>Подтвердите знания</h3><p>Квалификационное собеседование проводится в игре. Курс не заменяет лицензию или назначение.</p><a href="examination.html">Об аттестации →</a></article></div></section>{note('Предрелиз портала. Официальное применение учебных норм и начало аттестации требуют подтверждения компетентными органами.')}''')
page('programs.html','Образовательные программы',head('AJPA / TRAINING CATALOG','Образовательные программы','Открытая самостоятельная подготовка. Начните с основ либо сразу перейдите к интересующей профессии.')+learning_path()+f'<section class="block" id="catalog"><h2>Каталог программ</h2>{cards()}</section><section class="block"><h2>Государственное управление</h2><p>GOV-100, GOV-200 и GOV-300 доступны. Отраслевые программы управления будут добавляться после подготовки.</p></section>')
md=mistune.create_markdown(escape=True,plugins=['table'])
rp=J('content/rp-skills.json')
def module_rp(mid):
 q,a,anchor=rp['modulePractice'][mid]
 dialogue='<h4>Пример служебного диалога</h4><div class="answer">'+''.join('<p>'+E(line)+'</p>' for line in rp['moduleDialogue'][mid])+'</div><p class="muted">Учебные реплики, не обязательная формула. Используйте допустимый IC-канал и собственные полномочия.</p>'
 return '<section class="module-rp"><div class="eyebrow">RP SKILLS / Применение в игре</div><h3>Игровая ситуация</h3><p>'+E(q)+'</p><details class="module-rp-answer"><summary>Сравнить с рекомендуемым действием</summary><p>' +E(a)+'</p></details>'+dialogue+'<p>'+link('rp.html#'+anchor,'Правила и игровые навыки →')+'</p></section>'
def rp_sources(ids):
 return '<p class="rp-sources"><b>Источники:</b> '+ ' · '.join(link(rp['sources'][n]['url'],rp['sources'][n]['title']) for n in ids)+'</p>'
def rp_questions(items):
 return ''.join('<details class="rp-question"><summary>'+E(q)+'</summary><p>'+E(a)+'</p></details>' for q,a in items)
def rp_section(i,slug):
 r=rp['role'][i]
 search.append({'kind':'Игровой практикум','title':r['title'],'label':courses[i]['id'],'url':slug+'.html#rp-practice','text':r['intro']+' '+' '.join(r['steps'])+' '+' '.join(q+' '+a for q,a in r['scenarios'])})
 return '<section class="block rp-practice" id="rp-practice"><div class="eyebrow">RP SKILLS / Практика взаимодействия</div><h2>'+E(r['title'])+'</h2><p>'+E(r['intro'])+'</p><p>Учебный алгоритм, а не самостоятельный источник полномочий. Сверяйте правила сервера и применимую законку.</p><ol class="rp-steps">'+''.join('<li>'+E(x)+'</li>' for x in r['steps'])+'</ol><h3>Попробуйте ответить самостоятельно</h3>'+rp_questions(r['scenarios'])+rp_sources([0,1,2])+ '<p>'+link('rp.html','Общий справочник игровых навыков →','button')+'</p></section>'

for i,c in enumerate(courses):
 slug=c['id'].lower(); p=R/'content/courses'/slug; qs=J(f'content/courses/{slug}/quiz.json'); sections=[]; toc=[]
 for mi,m in enumerate(c['modules']):
  num=m['id'].split('-')[-1]; raw=(p/m['file']).read_text(); raw=re.sub(r'^---\n.*?\n---\n','',raw,flags=re.S); raw=re.sub(r'^# .*?\n','',raw,count=1,flags=re.M); raw=re.sub(r'^::quiz\[.*?\]\s*$','',raw,flags=re.M)
  markup=BeautifulSoup(md(raw),'html.parser')
  for h in list(markup.find_all('h2')):h.name='h3'
  for im in list(markup.find_all('img')):
   src=im['src']; alt=im.get('alt','Учебная схема'); target='assets/diagrams/'+Path(src).name
   assert (R/target).exists(),target
   fig=BeautifulSoup(f'<figure class="diagram"><img src="{E(target)}" alt="{E(alt)}" loading="lazy" decoding="async"><figcaption>{E(alt)}</figcaption></figure>','html.parser').figure
   if im.parent.name=='p' and len(im.parent.contents)==1:im.parent.replace_with(fig)
   else:im.replace_with(fig)
  for tb in list(markup.find_all('table')):
   div=markup.new_tag('div',attrs={'class':'tablewrap'});tb.wrap(div)
  for a in markup.find_all('a'):
   if a.get('href','').startswith('https://'):a['target']='_blank';a['rel']='noopener noreferrer'
  text=' '.join(markup.stripped_strings)
  search.append({'kind':'Модуль','title':m['title'],'label':c['id']+' / '+num,'url':slug+'.html#m'+num,'text':text+' '+' '.join(rp['modulePractice'][m['id']][:2]+rp['moduleDialogue'][m['id']])})
  quiz=''
  for q in qs:
   if q['module']!=num:continue
   options=''.join(f'<label><input type="radio" name="{E(q["id"])}" value="{j}"> {E(o)}</label>' for j,o in enumerate(q['options']))
   quiz+=f'<fieldset data-answer="{q["correctAnswer"]}"><legend>{E(q["question"])}</legend>{options}<button type="button" class="check">Проверить ответ</button><p class="feedback" hidden aria-live="polite" data-explanation="{E(q["explanation"])}"></p></fieldset>'
  next_url='#m'+c['modules'][mi+1]['id'].split('-')[-1] if mi+1<len(c['modules']) else '#rp-practice'
  next_text='Следующий модуль →' if mi+1<len(c['modules']) else 'Перейти к игровому практикуму →'
  module_nav='<div class="module-nav">'+(link('#m'+c['modules'][mi-1]['id'].split('-')[-1],'← Предыдущий модуль') if mi else link('programs.html','← Каталог программ'))+link(next_url,next_text,'button')+'</div>'
  sections.append(f'<section class="module" id="m{num}"><div class="eyebrow">{c["id"]} / МОДУЛЬ {num} · {m["durationMinutes"]} МИН.</div><h2>{E(m["title"])}</h2>{markup}{module_rp(m['id'])}<p class="rp-crosslink">{link("#rp-practice","Как применить знания в игре →")} · {link("rp.html","Рация и взаимодействие")}</p><h3>Самопроверка</h3>{quiz}<button class="finish" type="button" data-module="{num}" aria-pressed="false">Отметить модуль завершённым</button>{module_nav}</section>')
  toc.append(f'<a href="#m{num}" data-nav="{num}"><span class="mark">○</span> {num}. {E(m["title"])}</a>')
 related=[x for x in cases if c['id'] in x['courses'] or (i>=4 and x['id'] in ('CASE-007','CASE-011','CASE-012'))]
 rel=''.join(f'<li>{link("cases.html#"+x["id"],x["title"])}</li>' for x in related)
 caution='Учебная редакция '+c['version']+' · источники: '+c['reviewedAt']+'. Самопроверка не является экзаменом. Приоритет имеет действующее законодательство штата.'+(' До применения нового порядка в игре сверить акт о введении судебной реформы (§ 16.3 СК).' if i==3 else '')
 page(slug+'.html',c['title'],head(c['id']+' / PROFESSIONAL DEVELOPMENT',c['title'],c['description']+f' · {len(c["modules"])} модулей · {c["durationMinutes"]} мин.')+note(caution)+course_intro(i)+f'<div class="layout" data-course="{keys[i]}"><aside class="sidebar"><strong>Содержание программы</strong>{progress(keys[i],len(c["modules"]))}{"".join(toc)}<a href="#rp-practice">Игровой практикум</a><a href="#related">Связанные дела</a><a href="programs.html">← Все программы</a></aside><div>{"".join(sections)}{rp_section(i,slug)}<section id="related"><h2>Связанные учебные дела</h2><ul>{rel}</ul><p>{link("examination.html","Об аттестации →","button")}</p></section></div></div>','programs.html')
levels={'BASIC':'Базовый','STANDARD':'Стандартный','ADVANCED':'Углублённый'}; role_names={'advocate':'Адвокат','prosecutor':'Прокурор','judge':'Судья'}; articles=[]; ctoc=[]
for c in cases:
 cid=c['id']; label=c['title']; st=' '.join([label,c['topic'],c['facts']]+[x['text'] for x in c['materials']]+[v['question'] for v in c['roles'].values()]);search.append({'kind':'Дело','title':label,'label':cid,'url':'cases.html#'+cid,'text':st})
 tabs=''.join(f'<button type="button" data-role-button="{k}" aria-pressed="{str(j==0).lower()}">{v}</button>' for j,(k,v) in enumerate(role_names.items()))
 panels=''.join(f'<div data-role-panel="{k}"'+(' hidden' if j else '')+f'><p>{E(c["roles"][k]["question"])}</p><details><summary>Открыть правовой разбор</summary><div class="answer"><p>{E(c["roles"][k]["analysis"])}</p></div></details></div>' for j,k in enumerate(role_names))
 variants=''.join(f'<details><summary>{E(v["question"])}</summary><div class="answer"><p>{E(v["analysis"])}</p></div></details>' for v in c['variants'])
 materials=''.join(f'<dt>{E(x["id"])}</dt><dd>{E(x["text"])}</dd>' for x in c['materials'])
 src=''.join(f'<li><a href="{E(x["url"])}" target="_blank" rel="noopener noreferrer">{E(x["title"]+" — "+x["sections"])}</a></li>' for x in c['sources'])
 diag=f'<figure class="diagram"><img src="{E(c["diagram"])}" alt="Схема дела {E(cid)}" loading="lazy" decoding="async"></figure>' if c.get('diagram') else ''
 articles.append(f'<article id="{cid}" class="case" data-level="{c["level"]}" data-search="{E(st)}"><div class="eyebrow">{cid} / {levels[c["level"]]} · {c["duration"]} МИН.</div><h2>{E(label)}</h2><p class="muted">{E(c["topic"])}</p><h3>01 / Фабула</h3><p>{E(c["facts"])}</p><h3>02 / Материалы</h3><dl class="materials">{materials}</dl><h3>03 / Профессиональная роль</h3><div class="role-tabs">{tabs}</div>{panels}<h3>04 / Изменение обстоятельств</h3>{variants}<p class="principle">{E(c["keyPrinciple"])}</p>{diag}<h3>05 / Правовые источники</h3><ul>{src}</ul><label class="complete"><input type="checkbox" data-case-complete="{cid}"> Отметить дело изученным</label><p><a href="#catalog">К каталогу ↑</a></p></article>')
 ctoc.append(f'<a data-case-link="{cid}" href="#{cid}"><span class="eyebrow">{cid}</span><br>{E(label)}</a>')
page('cases.html','Библиотека учебных дел',head('AJPA / CASE LIBRARY','Библиотека учебных дел','Один конфликт, три профессиональные позиции. Изучите материалы, сформулируйте решение и откройте разбор.')+note('Все дела вымышлены. Разборы являются учебным толкованием, а не официальными судебными решениями.')+f'<div class="layout" data-library><aside class="sidebar" id="catalog"><strong>Каталог / <span id="case-count">{len(cases)}</span></strong>{progress("ajpa-case-library-v1",len(cases))}<label for="case-filter">Поиск по делам</label><input type="search" id="case-filter" placeholder="Например: задержание"><label for="case-level">Сложность</label><select id="case-level"><option value="all">Все уровни</option>'+''.join(f'<option value="{k}">{v}</option>' for k,v in levels.items())+f'</select><p><button id="case-reset" type="button">Сбросить отметки</button></p>{"".join(ctoc)}</aside><div><p id="case-empty" hidden>Нет подходящих дел.</p>{"".join(articles)}</div></div>')
# Public URLs only; never accept edit links or spreadsheets as application endpoints.
from urllib.parse import urlsplit, parse_qsl, urlencode, urlunsplit

def checked_url(value, kind):
 if not value: return ''
 u=urlsplit(value)
 if u.scheme!='https' or u.username or u.password or u.port or u.fragment: raise ValueError(f'Некорректный {kind}: {value}')
 if kind=='form':
  if u.hostname=='docs.google.com' and re.fullmatch(r'/forms/d/(?:e/)?[A-Za-z0-9_-]+/viewform/?',u.path):
   return urlunsplit(('https',u.hostname,u.path,'',''))
  if u.hostname=='forms.gle' and re.fullmatch(r'/[A-Za-z0-9_-]+/?',u.path): return urlunsplit(('https',u.hostname,u.path,'',''))
  raise ValueError('Нужна публичная ссылка Google Forms для респондентов, не /edit и не таблица.')
 if u.hostname!='forum.santamaria-rp.com' or not re.fullmatch(r'/(?:threads|forums)/[^/]+/?',u.path): raise ValueError('Нужна ссылка на тему или раздел официального форума.')
 return urlunsplit(('https',u.hostname,u.path,'',''))

form_url=checked_url(settings.get('applicationUrl',''),'form')
registry_url=checked_url(settings.get('registryUrl',''),'forum')
academy_url=checked_url(settings.get('academyForumUrl',''),'forum')
app='<p class="notice">Запись через портал пока не открыта. Для получения частной адвокатской лицензии используйте официальную тему на форуме (см. ниже).</p>'
if form_url:
 app=link(form_url,'Открыть форму записи →','button primary')+'<p class="muted">Форма Google: указывайте только данные персонажа и игровой контакт для согласования времени. Не отправляйте реальные документы, пароли, телефоны или электронную почту.</p>'
 if settings.get('applicationEmbed') and urlsplit(form_url).hostname=='docs.google.com':
  embedded=form_url+'?embedded=true'
  app+='<details class="form-embed"><summary>Заполнить форму прямо на портале</summary><p class="muted">При открытии форма загружается с Google. Если она не отображается, используйте прямую ссылку выше.</p><iframe title="Запись на экзамен AJPA" data-src="'+E(embedded)+'" referrerpolicy="no-referrer" loading="lazy" decoding="async"></iframe></details><script src="assets/examination.js" defer></script>'
reg=link(registry_url,'Открыть реестр квалификаций AJPA →','button primary') if registry_url else '<p class="notice">Прямая ссылка на официальный реестр квалификаций AJPA ещё не добавлена. Реестр ведётся только на форуме.</p>'
academy=link(academy_url,'Официальная тема академии →','button') if academy_url else '<p>Официальная тема академии пока не подключена. '+link('https://forum.santamaria-rp.com/forums/24/','Раздел Мэрия на форуме ↗')+'.</p>'
resources='<div class="official-grid">'+''.join('<article class="feature"><h3>'+E(x['title'])+'</h3><p>'+E(x['description'])+'</p>'+link(checked_url(x['url'],'forum'),'Перейти на форум ↗')+'</article>' for x in settings['officialResources'])+'</div>'
steps=[('Выберите квалификацию','Адвокатская, прокурорская или судебная деятельность. Программы GOV доступны для самостоятельного изучения; порядок их аттестации пока не утверждён.'),('Подготовьтесь самостоятельно','Изучение материалов рекомендовано, но не является обязательной аттестацией.'),('Подайте заявку на согласование времени','Заполните форму записи. Для официального лицензирования и назначения соблюдайте профильный порядок.' if form_url else 'После подключения формы запись будет доступна на этой странице.'),('Пройдите экзамен в игре','Ответственное лицо согласует время и проводит устное собеседование с игровыми ситуациями.'),('Узнайте результат','Официальные сведения размещаются на форуме. Квалификация не заменяет лицензию, назначение или специальные полномочия.')]
page('examination.html','Квалификационная аттестация',head('AJPA / QUALIFICATION','Квалификационная аттестация','Профессиональная оценка проводится непосредственно в игре. Сайт предназначен для подготовки и согласования экзамена.')+'<section class="block"><h2>Порядок участия</h2><div class="steps">'+''.join(f'<div class="step"><div><h3>{E(t)}</h3><p>{E(d)}</p></div></div>' for t,d in steps)+'</div></section><section class="block" id="apply"><h2>Запись на экзамен</h2>'+app+'</section><section class="block" id="registry"><h2>Реестр квалификаций и результаты</h2>'+reg+'<div class="actions">'+academy+'</div></section><section class="block" id="official"><h2>Официальные ресурсы</h2><p>Для получения частной адвокатской лицензии необходимо подать официальное заявление на форуме. Запись через AJPA не заменяет установленный порядок.</p>'+resources+'</section>'+note('Порядок является проектным до официального утверждения. Требования профильного законодательства имеют приоритет.'))
status_refs=[('Конституция §§ 10.1–10.2','constitution'),('ПК § 13.2','cpc'),('СК § 16.3','judicial'),('Закон о юстиции § 14.1','justice'),('Government Act § 5.8','government'),('SSA § 5.5(e)','service'),('Senate Act § 5.5','senate')]
status_html='<section class="block" id="legal-status"><div class="eyebrow">LEGAL STATUS / 05.12.2026</div><h2>Опубликовано не значит вступило в силу</h2><p>Материалы AJPA объясняют опубликованные модели юстиции и управления. Даты её официального введения по найденным источникам пока не подтверждены. Сам факт появления текста в законодательном разделе не подтверждает вступление нормы в силу. При реальном IC-конфликте проверяйте дату события, редакцию акта на эту дату, переходные правила и компетенцию органа.</p><ul>'+''.join('<li>'+link(next(a['url'] for a in acts if a['id']==aid),title)+'</li>' for title,aid in status_refs)+'</ul><p>Если акт о введении отсутствует или недоступен, не переносите автоматически учебное решение на действующее дело. Проверьте прежнее регулирование и отдельно утверждённые переходные процедуры.</p></section>'
refs=''.join(f'<li><a href="{E(a["url"])}" target="_blank" rel="noopener noreferrer">{E(a["title"])}</a><br><span class="muted">Дата проверки по исходному учебному реестру: {E(a.get("checkedAt","05.12.2026"))}</span></li>' for a in acts)
for a in acts:search.append({'kind':'Нормативный акт','title':a['title'],'label':'Законодательство','url':a['url'],'text':a['title']})
rp_toc='<nav class="rp-toc" aria-label="Разделы игровых навыков">'+''.join(link('#'+g['id'],g['title']) for g in rp['guide'])+'</nav>'
rp_parts=[]
for g in rp['guide']:
 content=BeautifulSoup(md(g['body']),'html.parser')
 for table in content.find_all('table'):
  wrapper=content.new_tag('div',attrs={'class':'table-scroll'})
  table.wrap(wrapper)
 rp_parts.append('<section class="block" id="'+E(g['id'])+'"><h2>'+E(g['title'])+'</h2>'+str(content)+'<h3>Самопроверка</h3>'+rp_questions(g['questions'])+rp_sources(g['sourceIds'])+'</section>')
 search.append({'kind':'Игровой навык','title':g['title'],'label':'RP Skills','url':'rp.html#'+g['id'],'text':g['body']+' '+' '.join(q+' '+a for q,a in g['questions'])})
rp_links='<section class="block"><h2>Практика по профессиям</h2><ul>'+''.join('<li>'+link(c['id'].lower()+'.html#rp-practice',c['title'])+'</li>' for c in courses)+'</ul></section>'
rp_reference='<section class="block"><h2>Официальные правила проекта</h2><p>Дата сверки: '+E(rp['reviewedAt'])+'. При обновлении правил проверьте новую редакцию.</p><ul>'+''.join('<li>'+link(s['url'],s['title'])+' — '+E(s['scope'])+'</li>' for s in rp['sources'])+'</ul>'+link('https://forum.santamaria-rp.com/forums/43/','Все правила государственных организаций →','button')+'</section>'
page('rp.html','Игровые навыки',head('AJPA / RP SKILLS','Игровые навыки','Служебная связь, взаимодействие с игроками и ведомствами, правила RP и практические ситуации.')+note('Обязательная компетенция подготовки, а не отдельный официальный допуск. Учебные примеры не заменяют правила сервера и законку.')+rp_toc+''.join(rp_parts)+rp_links+rp_reference)
page('reference.html','Законодательство и источники',head('AJPA / LEGAL REFERENCE','Законодательство и источники','Учебные материалы основаны на законодательстве Santa Maria RP. При расхождении руководствуйтесь действующей редакцией нормативного акта, а не учебным текстом.')+status_html+'<section class="block"><h2>Правила игры и государственных организаций</h2><p>Правила сервера изучаются вместе с законодательством штата, но не подменяют его.</p>'+link('rp.html','Игровые навыки и источники →','button')+'</section>'+f'<section class="block">{link(settings["legislation"],"Официальный раздел законодательства ↗","button primary")}<ul class="source-list">{refs}</ul></section><section class="block" id="photos"><h2>Фотографии</h2><div class="hero"><div class="hero-copy"><h3>Архитектура государственных учреждений</h3><p>Реальные фотографии используются как иллюстрации, а не как изображения игрового штата. На главной и здесь: <a href="https://commons.wikimedia.org/wiki/File:Lacityhall2.jpg">Los Angeles City Hall, Techgeist, public domain</a>. Изображения отображаются в градациях серого.</p></div>{photo(settings["cityPhoto"],"Мэрия Лос-Анджелеса")}</div><p class="muted">Фотографии загружаются с внешних источников; если сеть их блокирует, отображается текстовая замена.</p></section>'+note('До официального запуска аттестации необходимо подтвердить применимые редакции норм и переходные положения.'))
page('search.html','Поиск',head('AJPA / SEARCH','Поиск по академии','Поиск по названиям и содержанию учебных модулей, фабулам дел и названиям нормативных актов.')+'<section class="block"><form id="global-form" class="searchbox"><input type="search" id="global-query" aria-label="Поисковый запрос" placeholder="Например: задержание, ордер, адвокат"><button>Найти</button></form><p id="global-count" aria-live="polite"></p><div class="searchresult-list" id="global-results"></div></section>',extra='<script src="assets/search-index.js" defer></script><script src="assets/search.js" defer></script>')
(R/'assets/search-index.js').write_text('window.AJPA_INDEX='+json.dumps(search,ensure_ascii=False,separators=(',',':'))+';')
if base:
 (R/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+E(base+'/'+('' if x.name=='index.html' else x.name))+'</loc></url>' for x in sorted(R.glob('*.html')) if x.name not in {'404.html','search.html'})+'</urlset>')
 (R/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml\n')
else:
 for stale in ('sitemap.xml','robots.txt'):
  (R/stale).unlink(missing_ok=True)
print('Built',len(courses),mods,len(cases),quizcount,len(search))
