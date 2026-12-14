"""Compile a PHP-only Telegram receiver from the reviewed website. No credentials."""
import json
from pathlib import Path
import re
import sys

base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
import platon

pages=platon.library()
assert len(pages)==47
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
dates=json.loads((platon.ROOT/'assets/dates.js').read_text().split('=',1)[1].strip().rstrip(';'))
data=dict(pages=content,faq=platon.questions(),dates=[e for e in dates if e.get('status')!='draft'],
          routes={slug:v[1] for slug,v in platon.COURSES.items()})
code=(base/'hosting/receiver.php').read_text()
assert code.count('__KNOWLEDGE__')==1
out=Path(sys.argv[1])
out.write_text(code.replace('__KNOWLEDGE__',json.dumps(data,ensure_ascii=False,separators=(',',':'))))
print(len(content),'pages',sum(map(len,data['faq'].values())),'FAQ entries',out.stat().st_size,'bytes')
