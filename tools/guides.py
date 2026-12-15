"""Export the current modules as photo-free handouts after a local build (ReportLab, macOS)."""
from pathlib import Path
import re, html
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

for face,suffix in [('Body',''),('Bold',' Bold')]:
    pdfmetrics.registerFont(TTFont(face,'/System/Library/Fonts/Supplemental/Arial'+suffix+'.ttf'))

def clean(s):
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ',s)).split())

for key,title in [('menedzher4k','МЕНЕДЖЕР4К'),('prodazhi-eto-sex','Продажи — это SEX'),('iskrennij-servis','Искренний сервис'),('creativenost','CREATIVEНОСТЬ')]:
    source=Path('dist/programs',key,'index.html').read_text()
    modules=source.split('id="course-plan"')[1].split('id="course-methods"')[0].split('class="plan-item"')[1:]
    assert modules
    c=Canvas('assets/guides/'+key+'.pdf',pagesize=(595,842),invariant=True)
    c.setTitle(title+' · Программа тренинга')
    c.setAuthor('GALAY EDUCATION')
    def page():
        c.setFillColor('#c33721')
        c.rect(45,789,18,6,stroke=0,fill=1)
        c.setFont('Bold',10)
        c.drawString(72,789,'GALAY EDUCATION    /    КОРПОРАТИВНОЕ ОБУЧЕНИЕ')
        c.setFillColor('#192832')
        c.setFont('Bold',28)
        c.drawString(45,735,title)
        c.setFont('Body',10)
        c.drawString(45,38,'Евгений Галай     /     igalay.com     /     +375 29 692 06 17')
        c.drawRightString(550,38,str(c.getPageNumber()).zfill(2))
        c.setStrokeColor('#96bdd2')
        c.line(45,60,550,60)
        return 688
    y=page()
    for i,m in enumerate(modules,1):
        h,p=re.search('<h3[^>]*>(.*?)</h3>\\s*<p>(.*?)</p>',m,re.S).groups()
        points=re.findall(r'<li[^>]*>(.*?)</li>',m.split('class="plan-item-content"')[1].split('</ol>')[0].split('</ul>')[0],re.S)
        assert points
        rows=[(clean(h),'Bold',16,22,'#07638b'),(clean(p),'Body',12,17,'#192832')]+[(clean(t),'Body',11,15,'#192832') for t in points]
        lines=[simpleSplit(row[0],row[1],row[2],460) for row in rows]
        height=sum(len(line)*row[3]+7 for line,row in zip(lines,rows))
        if y-height<68 and y<688:
            c.showPage()
            y=page()
        for j,((_,font,size,step,color),line) in enumerate(zip(rows,lines)):
            if y-len(line)*step<68:
                c.showPage()
                y=page()
            c.setFillColor(color)
            c.setFont(font,size)
            if not j:c.drawString(45,y,f'{i:02}')
            if j>1:c.circle(77,y+4,1.5,fill=1,stroke=0)
            for t in line:
                c.drawString(83 if j>1 else 75,y,t)
                y-=step
            y-=7
        y-=18
    c.save()
