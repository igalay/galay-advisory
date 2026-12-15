"""Generate a portable review or production distribution with Python 3.9+."""
from argparse import ArgumentParser
from html import escape, unescape
from pathlib import Path
import json
import course
import ai_offers
import artwork
import re
import shutil
import subprocess
import tempfile

parser = ArgumentParser()
parser.add_argument('--production', action='store_true', help='Allow indexing at igalay.com')
parser.add_argument('--telegram', action='store_true', help='Use same-origin POST /api/inquiry')
parser.add_argument('--pdf-dir', type=Path, help='Directory containing an existing wp-content/ copy')
parser.add_argument('--metrics', action='store_true', help='Enable same-origin aggregate counters')
parser.add_argument('--pdf', action='store_true', help='Bundle the linked public WordPress PDFs')
parser.add_argument('--optimize',action='store_true', help='Optimize image copies with node and sharp')
args = parser.parse_args()
root = Path(__file__).resolve().parent
destination = root / 'dist'
stage = tempfile.TemporaryDirectory(prefix='galay-build-')
out = Path(stage.name)
origin = 'https://igalay.com'
# Keep the existing AI site as the search destination for its mirrored pages.
ai_origin = 'https://ai.igalay.com'
pages = list(root.glob('*.html'))
for directory in ('programs','ai'):
    pages.extend((root / directory).rglob('*.html'))
shutil.copytree(root/'assets', out/'assets')
# Keep the editor in the repository, outside the public bundle.
for asset in ('dates.js','calendar.js'):
    (out/'assets'/asset).unlink()
if args.optimize:
    subprocess.run(['node',str(root/'optimize.cjs'),str(out)],check=True)
notes = json.loads((root/'notes.json').read_text(encoding='utf8'))
urls = []
organization = {'@type':'Organization','@id':origin+'/#company','name':'GALAY ADVISORY',
    'url':origin+'/', 'logo':origin+'/assets/mark.png','telephone':'+375296920617',
    'email':'evgeniy@igalay.com','founder':{'@type':'Person','@id':origin+'/about.html#founder','name':'Евгений Галай'}}
services = {'finance.html','strategy.html','interim.html','inventory.html','sales.html','consult.html','education.html','ai.html','audit.html','pilot.html','learn.html'}

def make_note(note):
    base = (root/'about.html').read_text()
    header = '<header>' + base.split('<header>')[1].split('</header>')[0] + '</header>'
    footer = '<footer ' + base.split('<footer ')[1]
    frame = (header + '<main id="main"></main>' + footer).replace(' aria-current="page"', '')
    frame = re.sub(r'(href|src)="(?!https:|tel:|mailto:|#)',r'\1="../',frame)
    body = '<article class="reading"><a class="back" href="../education.html">← Обучение</a>'
    body += '<h1>'+escape(note['title'])+'</h1><p>'+escape(note['lead'])+'</p>'
    for heading, para in note['sections']:
        body += '<h2>'+escape(heading)+'</h2><p>'+escape(para)+'</p>'
    link = '../programs/'+note['program']+('/' if args.production else '/index.html')
    body += '<a class="button" href="'+link+'">'+escape(note['action'])+'</a></article>'
    head = base.split('<title>')[0] + '<title>'+escape(note['title'])+' — GALAY EDUCATION</title>'
    head += '<meta name="description" content="'+escape(note['description'])+'">'
    head += '<meta name="robots" content="noindex, nofollow"><link rel="stylesheet" href="../assets/site.css">'
    head += '<link rel="stylesheet" href="../assets/system.css"><script defer src="../assets/site.js"></script>'
    return head + '</head><body><a class="skip-link" href="#main">Перейти к содержанию</a>'+frame.replace('</main>',body+'</main>')


import layout
frame=layout.prepare(root,out)
for page in sorted(pages + [root/slug/'index.html' for slug in notes]):
    path = page.relative_to(root).as_posix()
    prefix = '../' * path.count('/')
    target = out / path
    target.parent.mkdir(parents=True,exist_ok=True)
    slug = page.parent.name
    text = make_note(notes[slug]) if slug in notes else page.read_text(encoding='utf8')
    text = text.replace('https://igalay.com/o-trenere/', prefix+'about.html')
    for group in ('business','personal'):
        marker=f'<!-- {group}-offers -->'
        if marker in text:
            text=text.replace(marker,ai_offers.render(group=='business',path.startswith('ai/'),path==f'ai/{group}.html'))
    if path == 'education.html':
        # The same seven native links serve search, the landing page and the standalone directory.
        directory = (root/'index.html').read_text().split('<div class="training-grid programs">',1)[1].split('</div>',1)[0]
        assert directory.count('data-course=') == 7
        directory = directory.replace('href="#training"', 'href="./#training"' if args.production else 'href="index.html#training"')
        text = text.replace('<!-- shared-training-grid -->','<div class="training-grid programs">'+directory+'</div>')
        topics = {
            'feedback':('Развитие сотрудников','Как научить взрослого новому навыку','Что делать, если после тренинга руководитель по-прежнему исправляет отчёты за сотрудников.'),
            'creativenost':('Клиентский опыт','Как помочь покупателю у полки','Что можно узнать о товаре со смартфона и как проверить, стало ли проще выбирать.'),
            'executive4k':('Управление','Как дать команде больше самостоятельности','Как договориться о бюджете и границах решений, чтобы сотрудники могли действовать сами.'),
            'nego':('Переговоры','Как проверить, что вы поняли клиента','Короткое упражнение для отдела продаж. Одна фраза поможет вовремя заметить недопонимание.')}
        cards = ''
        for key,n in notes.items():
            topic,headline,description=topics[n['program']]
            cards += (f'<a href="{key}/index.html"><span class="kicker">{topic}</span>'
                      f'<h3>{headline}</h3><p>{description}</p><span class="read-link">Читать материал →</span></a>')
        text = text.replace('<section class="next" id="corporate">','<section class="team-library"><h2>Материалы для команды</h2><div>'+cards+'</div></section><section class="next" id="corporate">')
    if args.production:
        text = re.sub(r'href="((?:[.][.]/)*)([^"]*/)?index.html"',lambda m:'href="'+(m[1] or '')+(m[2] or ('' if m[1] else './'))+'"',text)
    if path == 'ai/privacy.html':
        text = text.replace('<div class="ai-content reading">','<div class="ai-content reading"><p class="source-note">Документ относится к поддомену ai.igalay.com. Для заявок на этом сайте действует <a href="../privacy.html">политика igalay.com</a>.</p>')
    mirror = path.startswith('ai/')
    program = path.startswith('programs/')
    url = (ai_origin+'/'+path[3:] if mirror else origin+'/'+path).removesuffix('index.html')
    if path in {'sales.html','inventory.html','interim.html'}:
        terms = {
            'sales.html':('Что нужно для оценки стоимости аудита?', 'Расскажите, сколько продавцов в отделе, какие каналы продаж используете и как ведёте сделки. На стоимость влияют число каналов, объём выборки и необходимость интервью. Состав работ и цену согласуем до начала аудита.'),
            'inventory.html':('С чего начать разбор запасов?', 'Выберите одну товарную группу с регулярными продажами. Сначала обсудим условия закупки и срок доставки. Затем согласуем период для сравнения и формат обезличенных данных.'),
            'interim.html':('Как согласуем срок и стоимость?', 'Определим, сколько дней в неделю требуется руководитель, какие решения он принимает лично и по каким критериям завершит работу. Эти условия согласуем до выхода в компанию.')
        }
        question,answer = terms[path]
        text = text.replace('<a class="more"',f'<section class="split"><h2>{question}</h2><div><p>{answer}</p></div></section><a class="more"',1)
    title = unescape(re.search(r'<title>(.*?)</title>',text).group(1))
    desc = unescape(re.search(r'<meta name="description" content="([^"]*)"',text).group(1))
    if not args.production:
        text = re.sub(r'href="(programs/[^/]+/)"', r'href="\1index.html"',text)
    if program:
        text = re.sub(r'<div class="card-date">.*?</div>', '', text)
        text = re.sub(r'<p class="source-note">.*?</p>',
            '<p class="source-note">Уточните даты и стоимость до записи. Для корпоративной группы согласуем программу и условия отдельно.</p>',text)
        text = text.replace('https://igalay.com/o-trenere/',prefix+'about.html')
        text = re.sub(r'<a href="http://ideabank.by/"[^>]*>(.*?)</a>',r'\1',text)
        if args.pdf or args.pdf_dir:
            for link in set(re.findall(r'https://igalay[.]com/wp-content/uploads/[a-z0-9_./-]+[.]pdf',text)):
                relative = link.removeprefix(origin+'/')
                dest = out / relative
                if '..' in Path(relative).parts:
                    raise ValueError(relative)
                dest.parent.mkdir(parents=True,exist_ok=True)
                if args.pdf_dir:
                    shutil.copyfile(args.pdf_dir / relative, dest)
                elif not dest.exists():
                    subprocess.run(['curl','-fsSL','--retry','2','--proto','=https','--max-time','40',link,'-o',str(dest)],check=True)
                if not dest.read_bytes().startswith(b'%PDF-'):
                    raise ValueError(link)
                text = text.replace(link, prefix+relative)
    if program:
        text = text.replace('Уточните даты и стоимость до записи. Для корпоративной группы согласуем программу и условия отдельно.', 'Открытая группа. Стоимость указана за одного участника.')
        text = re.sub(r'<div class="faq-item"><h3 class="faq-item-title">(.*?)</h3><div class="faq-item-content">(.*?)</div></div>',
                      r'<details><summary>\1</summary><div class="answer">\2</div></details>',text,flags=re.S)
        if 'faq-item-title' in text or '<details>' not in text:
            raise ValueError('Check FAQ markup in '+path)
        for old,new in [('ДЛЯ КОГО ОБУЧЕНИЕ','Для кого обучение'),('МЕТОДЫ ОБУЧЕНИЯ','Методы обучения'),
                        ('КАК ПРОЙДУТ 3 ДНЯ ТРЕНИНГА','Как пройдут три дня тренинга'),
                        ('как пройдут 2 дня тренинга','Как пройдут два дня тренинга'),
                        ('ОТВЕТЫ НА ВОПРОСЫ','Вопросы и ответы'),('ТРЕНИНГИ ПРОХОДИЛИ','Участники тренингов'),
                        ('ЕВГЕНИЙ ГАЛАЙ','Евгений Галай'),('БОЛЬШЕ О ТРЕНЕРЕ','Больше о тренере'),
                        ('СКАЧАТЬ В PDF','Скачать программу в PDF')]:
            text=text.replace('>'+old+'<','>'+new+'<')
        corporate_faq = {
            'Как записаться на тренинг?': ('Как рассчитать стоимость обучения?', 'Укажите число участников, город, желаемые даты и задачу команды. Евгений предложит формат и рассчитает стоимость для вашей компании.'),
            'Что делать, если тренинг мне не подошёл?': ('Как подготовиться к тренингу?', 'Выберите один-два рабочих примера, которые хотите разобрать. Уберите имена клиентов и конфиденциальные данные.'),
            'Когда будут проходить занятия?': ('Как согласовать расписание?', 'Укажите удобные дни и часы в заявке. Согласуем график занятий с руководителем команды.'),
            'Публичная оферта': ('Как выбрать программу?', 'Опишите ситуацию, в которой сотрудникам нужна помощь. Евгений подскажет, какую программу выбрать и что отработать на тренинге.')
        }
        for old,(question,answer) in corporate_faq.items():
            text=re.sub('<details><summary>'+re.escape(old)+'</summary>.*?</details>',
                f'<details><summary>{question}</summary><div class="answer"><p>{answer}</p></div></details>',text,flags=re.S)
        actions = ('<div class="card-footer course-actions"><a class="btn" href="../../contact.html" '
                   'data-topic="Корпоративное обучение">Заказать для компании</a></div>')
        if '<div class="card-footer">' in text:
            text=re.sub(r'<div class="card-footer">.*?</div>',actions,text,count=1)
        else:
            text=re.sub(r'(<div class="card-text">.*?</div>)',lambda m:m.group()+actions,text,count=1)
        text = course.layout(text,slug)
        jumps = []
        for section,label in [('target','Для кого'),('plan','Программа'),('methods','Методы'),
                              ('price','Стоимость'),('faq','Вопросы'),('clients','Участники'),('about','Тренер')]:
            match = f'class="section {section}-section"'
            if match in text:
                text = text.replace(match,match+f' id="course-{section}"',1)
                jumps.append(f'<a href="#course-{section}">{label}</a>')
        price = '<div class="section price-section" id="course-price">'
        if price not in text:
            raise ValueError(path)
        start=text.index(price)
        end=text.index('<div class="section faq-section"',start)
        text=text[:start]+('<section id="course-price" class="company-quote"><h2>Стоимость для компании</h2>'
            '<p>Цена зависит от формата и числа участников. Расскажите, чему хотите научить команду, где и когда планируете тренинг.</p>'
            '<a class="btn" href="../../contact.html" data-topic="Корпоративное обучение">Запросить расчёт</a></section>')+text[end:]
        marker = '<div class="program-wrap">'
        if marker not in text:
            marker = '<div class="card">'
        text = text.replace(marker,'<nav class="program-nav" aria-label="Разделы программы">'+
                            ''.join(jumps)+'</nav>'+marker,1)
    text = text.replace('class="tablewrap"', 'class="tablewrap" tabindex="0" role="region" aria-label="Таблица сравнения с горизонтальной прокруткой"')
    text = text.replace('<th></th>','<th scope="col">Параметр</th>')
    first_section = text.find('<h2')
    if first_section < 0:
        first_section = len(text)
    text = text[:first_section].replace('<h3','<h2').replace('</h3>','</h2>') + text[first_section:]
    if args.metrics and args.production:
        text = text.replace('</head>','<meta name="metrics" content="/api/metrics"></head>')
        if path == 'privacy.html':
            text = text.replace('Тест подбора формата', 'Сайт считает просмотры разделов, использование расчётов и обращения по дням. Счётчики не содержат идентификаторов посетителей, адресов электронной почты, текста заявок или введённых чисел. Тест подбора формата')
    if path == 'contact.html' and (args.telegram or args.production):
        text = text.replace('id="inquiry-form"', 'id="inquiry-form" data-endpoint="/api/inquiry"')
    text = text.replace('GALAY ADVISORY — управленческий консалтинг. Помогаем собственникам развивать бизнес и проводим изменения вместе с их командами.',
        'Управленческий консалтинг, корпоративное обучение, внедрение ИИ для бизнеса.')
    text=text.replace('внедрение ИИ для бизнеса.</p></div><div class="footer-group">',
        'внедрение ИИ для бизнеса.</p><a class="company-pdf" download="GALAY-Advisory.pdf" '
        f'href="{prefix}assets/galay-advisory.pdf">Скачать реквизиты <span>PDF ↓</span></a></div><div class="footer-group">')
    text=text.replace('Связаться </a>','Связаться</a>')
    text = text.replace('<span>Дизайн и разработка — GALAY</span>',
        '<span class="credit">Разработка и дизайн — <a href="https://ai.igalay.com/">ai.igalay.com</a></span>')
    text = text.replace('noindex, nofollow','index, follow' if args.production else 'noindex, nofollow')
    if not mirror:
        urls.append(url)
    schema = {'@context':'https://schema.org','@graph':[organization,{
        '@type':'WebPage','name':title,'description':desc,'url':url,'inLanguage':'ru',
        'publisher':{'@id':organization['@id']}}]}
    if program or path in services:
        item = {'@type':'Course' if program else 'Service','name':title,'description':desc,
                'url':url,'provider':{'@id':organization['@id']}}
        schema['@graph'].append(item)
    if path == 'about.html':
        schema['@graph'].append({'@type':'Person','@id':url+'#founder','name':'Евгений Галай',
            'url':url,'jobTitle':'Основатель GALAY ADVISORY','image':origin+'/assets/galay-802x638.jpg',
            'worksFor':{'@id':organization['@id']}})
    if path != 'index.html' and not mirror:
        trail = [('Главная',origin+'/')]
        if program or slug in notes:
            trail.append(('Обучение',origin+'/education.html'))
        elif path in ('alterini.html','restaurant.html','report.html'):
            trail.append(('Проекты',origin+'/projects.html'))
        elif path in ('finance.html','strategy.html','sales.html','inventory.html','interim.html'):
            trail.append(('Консалтинг',origin+'/consult.html'))
        elif path in ('pilot.html','audit.html','learn.html'):
            trail.append(('GALAY AI',origin+'/ai.html'))
        trail.append((title,url))
        schema['@graph'].append({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':pos,'name':name,'item':link}
            for pos,(name,link) in enumerate(trail,1)]})
    if slug in notes:
        schema['@graph'].append({'@type':'Article','headline':notes[slug]['title'],
                                  'author':{'@id':organization['@id']},'url':url})
    if path != "index.html":
        text = artwork.decorate(text, path, out, prefix)
        text = text.replace('</main>', artwork.assistant(path, prefix, title)+'</main>', 1)
    tags = [f'<link rel="stylesheet" href="{prefix}assets/practice.css">',
            f'<link rel="stylesheet" href="{prefix}assets/type.css">',
            f'<link rel="canonical" href="{url}">',
            f'<link rel="icon" href="{prefix}assets/mark.png">',
            '<meta name="referrer" content="strict-origin-when-cross-origin">']
    if program:
        text=text.replace('<link rel="stylesheet" href="../../assets/program-content.css">','')
        tags.extend(['<link rel="stylesheet" href="../../assets/program-content.css">',
                     '<script defer src="../../assets/course.js"></script>'])
    for key,value in {'type':'article' if slug in notes or '/article-' in path else 'website','title':title,
                      'description':desc,'url':url,'image':origin+'/assets/galay-802x638.jpg',
                      'site_name':'GALAY ADVISORY','locale':'ru_BY'}.items():
        tags.append(f'<meta property="og:{key}" content="{escape(value)}">')
    tags.append('<meta name="twitter:card" content="summary_large_image">')
    tags.append('<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')+'</script>')
    if path in ('index.html','projects.html','restaurant.html','alterini.html','report.html'):
        tags.append('<link rel="stylesheet" href="assets/projects.css">')
    if path == 'index.html':
        tags = [tag for tag in tags if 'rel="stylesheet"' not in tag]
    else:
        tags.append(f'<link rel="stylesheet" href="{prefix}assets/interaction.css">')
        offers_css = 'offers.css?v=20' if path == 'ai.html' else 'offers.css'
        tags.append(f'<link rel="stylesheet" href="{prefix}assets/{offers_css}">')
        if 'spot-art' in text or 'platon-guide' in text:
            tags.append(f'<link rel="stylesheet" href="{prefix}assets/art.css">')
    text = text.replace('</head>','\n'.join(tags)+'</head>')
    if path != "index.html":
        text=layout.render(text,frame,path,prefix,args.production)
    if path == 'education.html':
        text=text.replace('</head>','<link rel="stylesheet" href="assets/training-29.css"></head>')
    # Reserve mobile navigation and media geometry before deferred scripts run.
    text = text.replace('<meta charset="utf-8">','<meta charset="utf-8"><script>document.documentElement.classList.add("js")</script>',1)
    sizes = {'mark.png':(222,264),'education-transparent.png':(142,180),'ai.svg':(282,278),
             'galay-802x638.jpg':(802,638),'punk.svg':(556,260)}
    def image_attrs(match):
        tag = match.group()
        file = re.search(r'src="[^"]*/([^"/]+)"',tag)
        if not file:
            return tag
        file = file[1]
        if file in sizes and 'width=' not in tag:
            w,h = sizes[file]
            tag = tag.replace('<img ', f'<img width="{w}" height="{h}" ',1)
        if file == 'galay-2-574x800.png' and args.optimize and path == 'index.html':
            tag = tag.replace('<img ', '<img srcset="assets/portrait-400.webp 400w, assets/galay-2-574x800.png.webp 574w" sizes="(max-width: 760px) min(58vw, 215px), (max-width: 1280px) 30vw, 370px" ',1)
        if file == 'punk.svg' or (program and file.startswith('p-')):
            tag = tag.replace(' loading="lazy"', '')
            tag = tag.replace('<img ','<img fetchpriority="high" ',1)
        elif file.startswith('p-') and 'loading=' not in tag:
            tag = tag.replace('<img ','<img loading="lazy" decoding="async" ',1)
        if args.optimize and (out/'assets'/(file+'.webp')).is_file():
            tag = tag.replace('/'+file+'"','/'+file+'.webp"')
        return tag
    text = re.sub(r'<img [^>]*>',image_attrs,text)
    # Prioritize only the above-fold artwork. Reuse the same responsive candidate as the image.
    if program or path in ('index.html','education.html'):
        hero = re.search(r'<img [^>]*fetchpriority="high"[^>]*>', text)[0]
        names = {'src':'href', 'srcset':'imagesrcset', 'sizes':'imagesizes'}
        attrs = ' '.join(f'{names[key]}="{value}"' for key, value in
                         re.findall(r' (src|srcset|sizes)="([^"]+)"', hero))
        preload = f'<link rel="preload" as="image" fetchpriority="high" {attrs}>'
        text = text.replace('<link rel="stylesheet"',preload+'<link rel="stylesheet"',1)
    target.write_text(text,encoding='utf8')

(out/'robots.txt').write_text('User-agent: *\n'+('Allow: /\nSitemap: '+origin+'/sitemap.xml\n'
                                                if args.production else 'Disallow: /\n'))
if args.production:
    (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
        ''.join(f'<url><loc>{url}</loc></url>\n' for url in urls)+'</urlset>')
(out/'404.html').write_text("""<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Страница не найдена · GALAY ADVISORY</title><link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/system.css"><main><img class="spot-art" src="/assets/art/strategy.webp" width="240" height="160" alt=""><p>GALAY ADVISORY / 404</p>
<h1>Страница не найдена</h1><p>Проверьте адрес или выберите раздел.</p>
<a class="button" href="/">На главную</a> <a href="/contact.html">Связаться</a></main></html>""")
if not args.production:
    error = out / '404.html'
    error.write_text(error.read_text().replace('src="/assets/', 'src="assets/').replace('href="/assets/', 'href="assets/').replace('href="/"','href="index.html"').replace('href="/contact.html"','href="contact.html"'))
error=out/'404.html'
not_found=error.read_text().replace('<meta charset=', '<head><meta charset=',1).replace('<main>', '</head><body><header></header><main id="main">').replace('</main></html>', '</main><footer class="footer company-footer"></footer></body></html>')
error.write_text(layout.render(not_found,frame,'404.html','/' if args.production else '',args.production))
# Keep directory identities stable on sync-backed volumes. A failed render leaves dist intact.
if destination.is_symlink():
    raise RuntimeError('dist must be a local directory')
destination.mkdir(exist_ok=True)
previous = {p for p in destination.rglob('*') if p.is_file()}
for source in sorted(out.rglob('*')):
    if not source.is_file():
        continue
    target = destination / source.relative_to(out)
    if destination not in target.resolve().parents or target.is_symlink():
        raise RuntimeError(target)
    target.parent.mkdir(parents=True,exist_ok=True)
    previous.discard(target)
    if target.is_file() and target.read_bytes()==source.read_bytes():
        continue
    with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as handle:
        handle.write(source.read_bytes())
        temp = Path(handle.name)
    temp.chmod(0o644)
    temp.replace(target)
for stale in previous:
    if stale.suffix.lower() in {'.html','.css','.js','.xml','.pdf','.webp','.png','.jpg','.woff2','.svg'} or stale.name=='robots.txt':
        stale.unlink()
stage.cleanup()
print(f'{len(pages)+len(notes)} pages + 404, {len(urls)} primary URLs, production={args.production}, telegram={args.telegram}')
