"""Generate a portable review or production distribution with Python 3.9+."""
from argparse import ArgumentParser
from html import escape, unescape
from pathlib import Path
import json
import re
import shutil
import subprocess

parser = ArgumentParser()
parser.add_argument('--production', action='store_true', help='Allow indexing at igalay.com')
parser.add_argument('--smtp', action='store_true', help='Use same-origin POST /api/inquiry')
parser.add_argument('--pdf', action='store_true', help='Bundle the linked public WordPress PDFs')
args = parser.parse_args()
root = Path(__file__).resolve().parent
out = root / 'dist'
origin = 'https://igalay.com'
# Keep the existing AI site as the search destination for its mirrored pages.
ai_origin = 'https://ai.igalay.com'
pages = list(root.glob('*.html'))
for directory in ('programs','ai'):
    pages.extend((root / directory).rglob('*.html'))
if out.exists():
    shutil.rmtree(out)
shutil.copytree(root/'assets', out/'assets')
notes = json.loads((root/'notes.json').read_text(encoding='utf8'))
urls = []
organization = {'@type':'Organization','@id':origin+'/#company','name':'GALAY ADVISORY',
    'url':origin+'/', 'logo':origin+'/assets/mark.png','telephone':'+375296920617',
    'email':'evgeniy@igalay.com','founder':{'@type':'Person','name':'Евгений Галай'}}
services = {'consult.html','education.html','ai.html','audit.html','pilot.html','learn.html'}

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


for page in sorted(pages + [root/slug/'index.html' for slug in notes]):
    path = page.relative_to(root).as_posix()
    prefix = '../' * path.count('/')
    target = out / path
    target.parent.mkdir(parents=True,exist_ok=True)
    slug = page.parent.name
    text = make_note(notes[slug]) if slug in notes else page.read_text(encoding='utf8')
    text = text.replace('https://igalay.com/o-trenere/', prefix+'about.html')
    if path == 'education.html':
        cards = ''.join('<a href="'+key+'/index.html"><strong>Статья</strong><span>'+escape(n['title'])+'</span></a>'
                        for key,n in notes.items())
        text = text.replace('<section class="next">','<section class="cases"><h2>Материалы для команды</h2>'+cards+'</section><section class="next">')
    if args.production:
        text = re.sub(r'href="((?:[.][.]/)*)([^"]*/)?index.html"',lambda m:'href="'+(m[1] or '')+(m[2] or ('' if m[1] else './'))+'"',text)
    if path == 'ai/privacy.html':
        text = text.replace('<div class="ai-content reading">','<div class="ai-content reading"><p class="source-note">Документ относится к поддомену ai.igalay.com. Для заявок на этом сайте действует <a href="../privacy.html">политика igalay.com</a>.</p>')
    mirror = path.startswith('ai/')
    program = path.startswith('programs/')
    url = (ai_origin+'/'+path[3:] if mirror else origin+'/'+path).removesuffix('index.html')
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
        if args.pdf:
            for link in set(re.findall(r'https://igalay[.]com/wp-content/uploads/[a-z0-9_./-]+[.]pdf',text)):
                relative = link.removeprefix(origin+'/')
                dest = out / relative
                if '..' in Path(relative).parts:
                    raise ValueError(relative)
                dest.parent.mkdir(parents=True,exist_ok=True)
                if not dest.exists():
                    subprocess.run(['curl','-fsSL','--retry','2','--proto','=https','--max-time','40',link,'-o',str(dest)],check=True)
                if not dest.read_bytes().startswith(b'%PDF-'):
                    raise ValueError(link)
                text = text.replace(link, prefix+relative)
    if path == 'contact.html' and args.smtp:
        text = text.replace('id="inquiry-form"', 'id="inquiry-form" data-endpoint="/api/inquiry"')
    text = text.replace('GALAY ADVISORY — управленческий консалтинг. Помогаем собственникам развивать бизнес и проводим изменения вместе с их командами.',
        'Управленческий консалтинг Евгения Галая, корпоративное обучение и внедрение ИИ для бизнеса.')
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
    tags = [f'<link rel="canonical" href="{url}">',
            f'<link rel="icon" href="{prefix}assets/mark.png">',
            '<meta name="referrer" content="strict-origin-when-cross-origin">']
    for key,value in {'type':'article' if slug in notes or '/article-' in path else 'website','title':title,
                      'description':desc,'url':url,'image':origin+'/assets/galay-802x638.jpg',
                      'site_name':'GALAY ADVISORY','locale':'ru_BY'}.items():
        tags.append(f'<meta property="og:{key}" content="{escape(value)}">')
    tags.append('<meta name="twitter:card" content="summary_large_image">')
    tags.append('<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')+'</script>')
    text = text.replace('</head>','\n'.join(tags)+'</head>')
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
<link rel="stylesheet" href="/assets/system.css"><main><p>GALAY ADVISORY / 404</p>
<h1>Страница не найдена</h1><p>Проверьте адрес или выберите раздел.</p>
<a class="button" href="/">На главную</a> <a href="/contact.html">Связаться</a></main></html>""")
if not args.production:
    error = out / '404.html'
    error.write_text(error.read_text().replace('href="/assets/', 'href="assets/').replace('href="/"','href="index.html"').replace('href="/contact.html"','href="contact.html"'))
print(f'{len(pages)+len(notes)} pages + 404, {len(urls)} primary URLs, production={args.production}, smtp={args.smtp}')
