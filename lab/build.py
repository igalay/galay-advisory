"""Run python3 lab/build.py from repository root after building the main site. Requires beautifulsoup4."""
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup as Soup
from shutil import copyfile
from urllib.parse import quote
import re
root=Path('lab')
out=Path('dist-lab')
out.mkdir(exist_ok=True)
for src in [root/'lab30.css',root/'lab30.js',root/'galay-ai.svg',*Path('assets').glob('manrope-*.woff2')]:
    copyfile(src,out/src.name)
host='https://ai.igalay.com/'
main='https://igalay.com/ai.html'
request='https://igalay.com/contact.html?topic='+quote('GALAY AI — ')
pages=[]
def link(url,label,style='btn'):
    return f'<a class="{style}" href="{url}">{label} <span aria-hidden="true">→</span></a>'
def page(name,title,desc,body):
    url=host+('' if name=='index' else name+'.html')
    pages.append(url)
    nav=''.join(f'<a href="{k}.html"'+(' aria-current="page"' if name==k else '')+f'>{v}</a>' for k,v in [('examples','Демо'),('test','Тест'),('blog','Журнал'),('about','Команда')])
    title=escape(title)+' · GALAY AI Lab'
    desc=escape(desc)
    html=f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="https://igalay.com/assets/art/ai.webp"><link rel="icon" href="/galay-ai.svg"><link rel="stylesheet" href="/lab30.css"><script defer src="/lab30.js"></script></head>
<body><a href="#content" class="skip">К содержанию</a><header><a href="/" class="brand"><img src="/galay-ai.svg" width="42" height="42" alt="">GALAY AI <b>Lab</b></a><nav>{nav}</nav>{link(main,'Услуги и цены','next')}</header>
<main id="content">{body}</main><aside><div><small>GALAY ADVISORY</small><h2>Разберём вашу задачу?</h2><p>Расскажите, что команда делает вручную и какой результат вы хотите получить.</p></div><div>{link(request+quote('Разбор задачи'),'Описать задачу')}{link('https://t.me/galayaibot','Спросить Платона','next')}</div></aside>
<footer><a href="https://igalay.com/">© ООО «Галай Эдвайзэри»</a><a href="personal.html">Для себя</a><a href="business.html">Для бизнеса</a><a href="faq.html">Вопросы</a><a href="contact.html">Контакты</a><a href="privacy.html">Конфиденциальность</a></footer></body></html>"""
    (out/(name+'.html')).write_text(html)
def intro(label,title,desc):
    return f'<section class="intro"><small>{label}</small><h1>{title}</h1><p>{desc}</p></section>'
def rows(items):
    return '<div class="rows">'+''.join(f'<a href="{url}" id="{key}"><small>{i:02d}</small><h3>{title}</h3><p>{text}</p><b aria-hidden="true">↗</b></a>' for i,(key,url,title,text) in enumerate(items,1))+'</div>'
articles=[]
for key in 'sales meeting suppliers pilot knowledge skills ai-hygiene which-ai 16-hours courses'.split():
    name='article-'+key
    source=Soup(Path('ai',name+'.html').read_text(),'html.parser')
    a=source.article
    title=a.h1.get_text(strip=True)
    desc=a.select_one('.lead').get_text(' ',strip=True)
    articles.append((key,name+'.html',title,desc))
    for el in a.select('svg,.icon-arrow'):el.decompose()
    for el in a.select('a[href="../contact.html"]'):el['href']=request+quote(title)
    for el in a.select('[href="personal.html#lux"]'):el['href']=main+'#lux'
    body=str(a).replace('ЖУРНАЛ / ПРОДАЖАМ','ЖУРНАЛ / ПРОДАЖИ').replace('Пройди тест','Пройдите тест')
    page(name,title,desc,body+link('blog.html','Все статьи','next'))
page('blog','Журнал об ИИ в работе','Десять практических разборов для руководителей и специалистов.',intro('Журнал','ИИ в ежедневной работе','Разборы с примерами, которые можно повторить на своей задаче.')+rows(articles))
hero="""<section class="hero"><div><small>Лаборатория прикладного ИИ</small><h1>Что поручить<br>искусственному<br>интеллекту<span>?</span></h1><p>Попробуйте разобрать продажи или превратить разговор на встрече в план действий. Начните с учебных данных.</p>"""+link('examples.html#sales','Разобрать продажи')+link('test.html','Подобрать формат','next')+"""</div>
<svg class="art" viewBox="0 0 500 480" aria-hidden="true"><g transform="rotate(-26 250 240)"><circle fill="#b8dfea" cx="246" cy="236" r="181"/><path fill="#18191b" d="M47 177h395v119H47z"/><circle cx="294" cy="211" r="114" fill="#e53a23"/><path d="M95 245h359v18H95z" fill="#faf9f5"/><path d="M155 64h32v358h-32z" fill="#19191b"/><path d="M155 245h32v18h-32z" fill="#e53a23"/><path d="M225 347h151v9H225z"/><circle cx="379" cy="73" r="20"/></g></svg></section>"""
demos=[('report','examples.html#sales','Отчёт по продажам','Меняйте цифры и смотрите, какие позиции сильнее всего влияют на выполнение плана.'),('notes','examples.html#meeting','Итоги встречи','Сравните запись разговора с поручениями. Проверьте, где не хватает срока или ответственного.'),('time','examples.html#time','Экономия времени','Посчитайте, сколько часов в месяц вернётся команде с учётом проверки результата.')]
page('index','ИИ для работы и бизнеса — интерактивные примеры','Проверьте на примерах, где ИИ поможет в продажах и управлении. Оцените экономию времени и выберите формат внедрения.',hero+'<section><small>01 / Практика</small><h2>Попробуйте сами</h2>'+rows(demos)+'</section><section><small>02 / Журнал</small><h2>С чего начать</h2>'+rows(articles[:3])+link('blog.html','Все статьи','next')+'</section><section id="plans"><h2>Выберите задачу</h2>'+link('business.html','Для бизнеса')+link('personal.html','Для себя','next')+'</section>')
page('examples','Анализ продаж, протокол встречи и расчёт экономии','Три интерактивных сценария. Расчёты выполняются в браузере.',intro('Демо','Проверьте на примере','Всё работает в браузере. Данные остаются у вас. В демонстрациях используются формулы и готовые примеры без подключения к нейросети.')+Path('lab/examples.html').read_text())
page('test','Какой формат работы с ИИ вам подойдёт','Подберите обучение или внедрение под свою задачу.',intro('Тест / 1 минута','С чего начать работу с ИИ?','Ответы остаются в браузере. В конце вы получите рекомендацию и ссылку на условия.')+'<section id="quiz" tabindex="-1" aria-live="polite">Включите JavaScript или <a href="'+main+'">сравните форматы</a>.</section>')
for team in [True,False]:
    title='ИИ для бизнеса' if team else 'ИИ для личной работы'
    desc='Выберите задачу команды, чтобы посмотреть программу и стоимость.' if team else 'Выберите, что хотите научиться делать с помощью ИИ.'
    items=[('team','Старт для команды','Выбрать первые задачи для ИИ и договориться, как проверять ответы.'),('practicum','Практикум для команды','Отработать рабочие сценарии на примерах своего отдела.'),('agents','Автоматизация с ИИ','Связать повторяющиеся операции и определить, что должен подтверждать человек.')] if team else [('basic','Старт с ИИ','Настроить инструмент и решить первую задачу вместе со специалистом.'),('lux','ИИ для работы','Подготовить сценарии для регулярных задач, от писем до отчётов.'),('first','Личный ИИ-помощник','Собрать помощника под ваши материалы и порядок работы.'),('consultation','Персональная консультация','Разобрать один вопрос с Евгением Галаем. Посмотреть стоимость часа.')]
    page('business' if team else 'personal',title,desc,intro('Форматы',title,desc)+rows([(k,main+'#'+k,t,d) for k,t,d in items])+link('test.html'+('?for=team' if team else ''),'Подобрать формат'))
page('about','Команда GALAY AI','Кто отвечает за бизнес-задачу и техническую реализацию.',intro('Команда','Кто ведёт проекты','Начинаем с процесса, который вы хотите изменить. Вместе определяем, как измерить результат и что проверить до запуска.')+rows([('founder',main+'#evgeniy','Евгений Галай','Разбирает задачу с руководителем, оценивает экономику проекта и обучает команду.'),('cto',main+'#denis','Денис Елшин','Технический директор. Проектирует решение и отвечает за интеграцию с системами компании.')]))
faq=[('Здесь работает нейросеть?','Для демонстраций мы используем прозрачные расчёты и заранее подготовленный пример встречи. Так можно проверить каждый шаг без передачи документов стороннему сервису.'),('Можно использовать свой отчёт?','Да. В демо продаж выберите CSV с тремя столбцами. Файл обрабатывается только в вашей вкладке. Используйте обезличенные данные.'),('Как проверить пользу для компании?','Выберите повторяющуюся задачу. Замерьте время до и после внедрения, включая проверку и исправления. Сравните долю результатов, которые команда приняла с первого раза.'),('Где посмотреть цены?',link(main,'Услуги и цены GALAY AI','next')),('Как подготовиться к разговору?','Опишите один рабочий процесс, его частоту и желаемый результат. Для первого разговора достаточно обезличенного примера.')]
page('faq','Вопросы о GALAY AI Lab','Как проверить демонстрации и подготовить задачу для консультации.',intro('FAQ','Вопросы и ответы','О примерах, данных и выборе решения.')+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faq))
page('contact','Контакты GALAY AI','Связь с командой и реквизиты GALAY ADVISORY.',intro('Контакты','Связаться с GALAY AI','Заявку можно оставить на основном сайте. В Telegram на вопросы ответит Платон — ваш ИИндивидуальный помощник.')+link(request+'Lab','Оставить заявку')+link('https://t.me/galayaibot','Написать Платону','next')+'<section id="requisites"><h2>ООО «Галай Эдвайзэри»</h2><p>УНП 192670684 · <a href="tel:+375296920617">+375 29 692 06 17</a></p>'+link('https://igalay.com/assets/galay-advisory.pdf','Скачать реквизиты','next')+'</section>')
policy=Soup(Path('ai/privacy.html').read_text(),'html.parser').select_one('.ai-content')
page('privacy','Политика обработки персональных данных','Информация об обработке персональных данных на ai.igalay.com.',str(policy))
assert len(set(pages))==20
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{url}</loc></url>' for url in pages)+'</urlset>')
