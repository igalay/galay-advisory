"""Compile a PHP-only Telegram receiver from the reviewed website. No credentials."""
import json
import ast
from pathlib import Path
import re
import sys

base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
import platon

pages=platon.library()
assert len(pages)==49
content={}
for path,(parts,prices) in pages.items():
    html=(platon.ROOT/path).read_text()
    title=platon.clean(re.search('<h1.*?</h1>',html,re.S)[0])
    paragraphs=[text for terms,text,faq in parts if not faq and 42<len(text)<600 and 'GALAY ADVISORY /' not in text]
    body=platon.ADVICE.get(path) or ' '.join(paragraphs[:2])
    if path.startswith('programs/'):
        body=platon.GUIDES[path.split('/')[1]]
    content[path]=dict(title=title,body=body,prices=prices)
for q in ['Консалтинг','Обучение','Проекты','GALAY AI']:
    answer,path=platon.answer(q)
    content[path]['body']=answer.split('\nhttps://')[0]
# Read literal catalogue records only. Never execute page scripts.
js=(platon.ROOT/'assets/advisory-v21.js').read_text()
services={}
block=js.split('const services = {',1)[1].split('\n};',1)[0]
for key,record in re.findall(r"^  (\w+): \{(.*?)^  \}",block,re.M|re.S):
    fields=dict(re.findall(r"(\w+): '([^'\n]*)'",record))
    assert {'group','title','work','result','url','task'}<=fields.keys(),key
    path=fields['url'].split('#')[0]
    fields['page']=path+('index.html' if path.endswith('/') else '')
    assert fields['page'] in pages,key
    services[key]=fields
goals=ast.literal_eval(js.split('const goals = ',1)[1].split(';',1)[0])
assert len(services)==21 and len(goals)==6 and sum(len(g[2]) for g in goals)==18
faq=platon.questions()
for question in list(faq):
    faq[question].pop('index.html',None) # Interactive exercises are not FAQ entries.
    if not faq[question]:del faq[question]
data=dict(pages=content,faq=faq,services=services,goals=goals,
          routes={slug:v[1] for slug,v in platon.COURSES.items()})
code=(base/'hosting/receiver.php').read_text()
code=code.replace('// CATALOGUE', (base/'hosting/catalogue.php').read_text().removeprefix('<?php'))
assert code.count('__KNOWLEDGE__')==1
out=Path(sys.argv[1])
out.write_text(code.replace('__KNOWLEDGE__',json.dumps(data,ensure_ascii=False,separators=(',',':'))))
print(len(content),'pages',sum(map(len,data['faq'].values())),'FAQ entries',out.stat().st_size,'bytes')
