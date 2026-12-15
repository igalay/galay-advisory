"""Use the landing page as the single source for navigation and contact details."""
import re

def prepare(root,out):
    home=(root/'index.html').read_text()
    header=re.search(r'<header .*?</header>',home,re.S)[0]
    footer=re.search(r'<footer .*?</footer>',home,re.S)[0]
    styles=(root/'assets/advisory-v21.css').read_text()
    fonts,css=styles.split(':root {',1)
    # Keep landing-only layout rules away from forms, course exercises and articles.
    (out/'assets/frame-23.css').write_text(fonts+'''
@scope (:root) to (main) {
    :where(header,footer,header *,footer *) { all: revert }
    :scope {'''+css.replace(':root {',':scope {').replace('.arrow','.frame-arrow')+'\n}\n'+(root/'assets/detail-23.css').read_text())
    return header.replace('class="arrow','class="frame-arrow'),footer.replace('class="arrow','class="frame-arrow')

def render(text,parts,path,prefix,production):
    header,footer=parts
    if path=='about.html':
        text=text.replace('src="assets/galay-802x638.jpg"','src="assets/evgeniy-studio.webp" width="800" height="1000"')
    home=prefix+('' if production else 'index.html')
    if not home:home='./'
    section='education' if path.startswith(('education.','programs/')) else 'ai' if path.startswith(('ai/','ai.','pilot.','audit.','learn.','report.')) else 'consulting'
    if path in ('contact.html','about.html','projects.html','privacy.html','404.html'):
        section=''
    heading,brief,action={
        'education':('Чему научить команду?','Укажите число участников и ситуацию, которую хотите отработать на тренинге.','Запросить программу'),
        'consulting':('Какое решение вы откладываете?','Опишите варианты, между которыми выбираете, и что мешает договориться.','Обсудить задачу'),
        'ai':('Что занимает ваше время?','Опишите одну повторяющуюся операцию и сколько времени она занимает.','Обсудить автоматизацию'),
        '':('С чего начнём?','Расскажите, что хотите изменить в бизнесе. Евгений уточнит детали и предложит следующий шаг.','Связаться с Евгением')
    }[section]
    if path=='contact.html':
        heading,brief,action='Уже знаете задачу?','Оставьте удобный способ связи. Евгений ответит лично.','Заполнить форму'
    if section:
        header=header.replace(f'href="#{section}"',f'aria-current="location" href="#{section}"',1)
    footer=re.sub(r'(<h2 id="outro">).*?</h2>',r'\1'+heading+'</h2>',footer)
    footer=re.sub(r'(<p id="brief">).*?</p>',r'\1'+brief+'</p>',footer)
    footer=footer.replace('contact.html?from=ai','contact.html').replace('Автоматизация процесса',action).replace('Обсудить задачу',action)
    def links(m):
        attr,url=m.groups()
        if url.startswith(('https:','tel:','mailto:')):return m[0]
        if url=='#contact':return m[0]
        if url=='contact.html' and path=='contact.html':url='#request'
        elif url.startswith('#'):url=home+url
        else:url=prefix+url
        return f'{attr}="{url}"'
    def frame(html):
        return re.sub(r'(href|src)="([^"]+)"',links,html)
    text=re.sub(r'<header>.*?</header>',lambda _:frame(header),text,count=1,flags=re.S)
    text=re.sub(r'<footer class="footer company-footer">.*?</footer>',lambda _:frame(footer).replace('id="to-top" href="'+home+'#home"','id="to-top" href="#main"'),text,count=1,flags=re.S)
    # Existing component styles retain their relative order in a lower cascade layer.
    def sheet(m):
        return '<style>@import url("'+m[1]+'") layer(components);</style>'
    text=re.sub(r'<link rel="stylesheet" href="([^"]+)">',sheet,text)
    return text.replace('</head>',f'<link rel="stylesheet" href="{prefix}assets/frame-23.css"><script defer src="{prefix}assets/frame-23.js"></script></head>')
