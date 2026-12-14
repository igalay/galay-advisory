"""Offline tests for the public knowledge base and Telegram webhook."""
import io
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import inquiry
import platon

lib=platon.library()
assert len(lib)==47 and sum(f for ps,_ in lib.values() for _,_,f in ps)==71
for slug,(name,_) in platon.COURSES.items():
    path='programs/'+slug+'/index.html'
    assert not lib[path][1] and 'BYN' not in platon.answer('А сколько стоит?',path)[0]
for q,expected in [
    ('Разработать стратегию','strategy.html'),
    ('хочу обучиться менеджменту','МЕНЕДЖЕР4К'),
    ('Что есть для переговоров?', 'programs/nego/'),('Тренинг по продажам','prodazhi-eto-sex'),
    ('Клиенты уходят с этапа сделки','sales.html'),('Крупная закупка','inventory.html'),
    ('Где посмотреть проекты?','projects.html'),('Временный руководитель','interim.html'),
    ('AI для себя цена','1 590 BYN'),('Цена ИИ для команды','7 990 BYN'),
    ('Кто такой Евгений Галай','about.html'),('Аудит ИИ','audit.html'),
    ('AI пилот','pilot.html'),('как работать с претензиями','iskrennij-servis'),
    ('Сколько стоит NEGO для компании','contact.html'),('Календарь','education.html#corporate'),
    ('Стоимость NEGO','количество участников'),('Обучение','education.html'),('Консалтинг','consult.html'),
    ('Работает ли это из Беларуси?', 'первой встрече')]:
    result,_=platon.answer(q)
    assert expected in result,(q,result)
with patch.object(Path,'read_text',return_value='window.GALAY_DATES = '+json.dumps([
        dict(start=d,program='nego',place=x,status=s) for d,x,s in [
        ('2099-11-11','Минск','wait'),('2099-12-11','Гомель','draft'),('2000-01-01','Полоцк','open')]])+';'):
    text=platon.calendar()
    assert 'Минск' in text and 'лист ожидания' in text and 'Гомель' not in text and 'Полоцк' not in text
    assert 'Минск' not in platon.calendar('feedback')
def post(i,text,secret='x'*32,kind='private'):
    data=json.dumps(dict(update_id=i,message=dict(chat=dict(id=42,type=kind),text=text))).encode()
    env={'PATH_INFO':'/api/platon','REQUEST_METHOD':'POST','CONTENT_TYPE':'application/json',
         'CONTENT_LENGTH':str(len(data)),'wsgi.input':io.BytesIO(data),'HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN':secret}
    statuses=[]
    inquiry.application(env,lambda s,h:statuses.append(int(s[:3])))
    return statuses[0]
with patch.dict(os.environ,{'GALAY_WEBHOOK_SECRET':'x'*32}),patch('telegram_api.send') as send:
    assert post(1,'NEGO','invalid')==403 and post(2,'hello',kind='group')==200
    send.assert_not_called()
    assert post(3,'NEGO')==post(3,'NEGO')==200
    send.assert_called_once()
    assert post(4,'Сколько стоит?')==200
    assert send.call_args.args[0]==42 and 'количество участников' in send.call_args.args[1]
    send.side_effect=OSError()
    assert post(5,'привет')==503
    send.side_effect=None
    assert post(5,'привет')==200
print('47 pages, 71 answers, programmes, calendar, private chat, follow-up, duplicate and retry OK')

import re
checked=0
for path in lib:
    html=(platon.ROOT/path).read_text()
    for q,a in re.findall(r'<summary[^>]*>(.*?)</summary>(.*?)</details>',html,re.S):
        result,page=platon.answer(platon.clean(q),path)
        assert result.startswith(platon.clean(a)) and page==path,(q,result)
        checked+=1
assert checked==71
assert 'скидку' in platon.answer('На цене','programs/nego/index.html')[0]
assert 'пять предложений' in platon.answer('После КП','sales.html')[0]
assert platon.answer('Для команды','programs/nego/index.html')[1]=='programs/nego/index.html'
assert platon.answer('Встречи','ai.html')[1]=='ai/article-meeting.html'
with patch.dict(os.environ,{'GALAY_WEBHOOK_SECRET':'x'*32,'GALAY_OWNER_ID':'99'}),patch('telegram_api.send') as send:
    task='NEGO для восьми человек'
    for i,text in enumerate([platon.REQUEST,task,'Неверный контакт','@example_user','да'],10):
        assert post(i,text)==200
    assert all(c.args[0]==42 for c in send.call_args_list)
    assert platon.drafts[42][1]['step']=='confirm'
    assert post(15,platon.CANCEL)==200 and 42 not in platon.drafts
    assert post(16,platon.CONFIRM)==200 and 42 not in platon.drafts
    for i,text in enumerate([platon.REQUEST,task,'test@example.org',platon.EDIT,task,'@example_user'],17):
        assert post(i,text)==200
    send.side_effect=[None,OSError()]
    assert post(23,platon.CONFIRM)==503
    send.side_effect=None
    assert post(23,platon.CONFIRM)==200
    assert post(24,platon.CONFIRM)==200 and 42 not in platon.drafts
    forwarded=[c.args[1] for c in send.call_args_list if c.args[0]=='99']
    assert len(forwarded)==1 and task in forwarded[0] and '@example_user' in forwarded[0]
    assert 'test@example.org' not in forwarded[0]
print('All 71 verbatim FAQ answers, dialogue, edit, cancel, consent and acknowledgement failure OK')
