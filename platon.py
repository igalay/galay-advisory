"""Private-chat adviser. Index only public pages of the current build."""
from datetime import datetime
from functools import lru_cache
from html import unescape
import json
from pathlib import Path
import re
import threading
import time
from zoneinfo import ZoneInfo

import telegram_api

ROOT = Path(__file__).resolve().parent / 'dist'
SITE = 'https://igalay.com/'
COURSES = {
    'nego': ('NEGO', 'переговор|него|nego'),
    'executive4k': ('EXECUTIVE4K', 'делегир|executive|экзек'),
    'menedzher4k': ('МЕНЕДЖЕР4К', 'менеджер.?4|управлени. команд|руководител'),
    'feedback': ('FEEDBACK', 'обратн.{1,4}связ|фидбек|фидбэк|feedback'),
    'prodazhi-eto-sex': ('ПРОДАЖИ — ЭТО SEX', 'продаж.{1,8}(это|sex)|тренинг.{0,12}продаж'),
    'iskrennij-servis': ('ИСКРЕННИЙ СЕРВИС', 'сервис|претензи|жалоб'),
    'creativenost': ('CREATIVEНОСТЬ', 'иде[ияй]|креатив|creative')
}
GUIDES = {
    'nego':'В NEGO участники тренируются вести переговоры с клиентами и партнёрами. На чём чаще застревает разговор — на цене, сроках или условиях сделки?',
    'executive4k':'Для делегирования подойдёт EXECUTIVE4K. Начните с одной задачи, которую руководитель постоянно забирает обратно. Что сложнее — передать ответственность или проверить результат?',
    'menedzher4k':'В МЕНЕДЖЕР4К разбирают работу руководителя с командой. Подскажите, участники только стали руководителями или уже управляют отделом?',
    'feedback':'В FEEDBACK отрабатывают сложные разговоры. С чем нужна помощь — обсудить ошибку, договориться об изменениях или дать обратную связь по итогам работы?',
    'prodazhi-eto-sex':'Для отработки навыков продавцов есть тренинг «ПРОДАЖИ — ЭТО SEX». Где нужна практика — на первой встрече, при выявлении потребности или на этапе возражений?',
    'iskrennij-servis':'Для команды, которая общается с клиентами, подойдёт «ИСКРЕННИЙ СЕРВИС». Что хотите разобрать в первую очередь — первое обращение, конфликт или повторную жалобу?',
    'creativenost':'Для поиска новых решений есть CREATIVEНОСТЬ. Какую задачу вы хотите принести на тренинг — придумать продукт, улучшить процесс или найти другой подход к клиентам?'
}
MENU = {'keyboard': [[{'text':x} for x in row] for row in
        [('Консалтинг','Обучение','GALAY AI'),('Календарь','Оставить заявку')]],'resize_keyboard':True}
WELCOME = ('Я Платон, помощник Евгения Галая. Помогу выбрать формат работы и найти условия на сайте. '
           'Что сейчас важнее — разобраться в бизнесе, обучить команду или снять рутину с помощью ИИ? '
           'Можно описать задачу своими словами. Не присылайте личные данные и внутренние документы.')


def clean(html):
    return ' '.join(unescape(re.sub('<[^>]+>', ' ', html)).split())


def tokens(text):
    skip = {'можно','нужно','какие','какой','меня','есть','хочу','сколько','стоит','ваши','чтобы','когда','как','что','это','для','или','при','мне','вас','про','подскажите','расскажите'}
    return {w[:6] for w in re.findall('[а-яa-z0-9]{3,}', text.lower().replace('ё','е')) if w not in skip}


@lru_cache(maxsize=1)
def library():
    pages = {}
    for path in ROOT.rglob('*.html'):
        if path.name == '404.html':
            continue
        html = path.read_text().split('<main',1)[-1].split('</main>')[0]
        html = re.sub('<(script|style|form|nav)\\b.*?</\\1>', '', html, flags=re.S)
        segments = []
        heading = ""
        for m in re.finditer(r'<(h[123]|p|li|details)\b[^>]*>(.*?)</\1>', html, re.S):
            if m[1]=='details':
                q,_,a=m[2].partition('</summary>')
                segments.append((tokens(clean(q)),clean(a),True))
            elif m[1] in ('h1','h2','h3'):
                heading=clean(m[2])
            elif len(clean(m[2]))>30:
                segments.append((tokens(heading+' '+clean(m[2])),clean(m[2]),False))
        prices = [clean(name)+' — '+clean(value) for name,value in re.findall(
            r'<h3 class="price-item-title">(.*?)</h3>\s*<div class="price-item-val">(.*?)</div>',html,re.S)]
        prices += [clean(t) for t in re.findall(r'<h2[^>]*>(.*?)</h2>',html,re.S) if 'BYN' in t]
        if not prices:
            prices=[clean(n)+' — '+clean(v) for n,v in re.findall(
                r'<h2>([^<]+)</h2>\s*<p class="role">[^<]+</p>\s*<strong class="price">(.*?)</strong>',html,re.S)]
        pages[path.relative_to(ROOT).as_posix()] = (segments,prices)
    return pages


def calendar(slug=''):
    items=json.loads((ROOT/'assets/dates.js').read_text().split('=',1)[1].strip().rstrip(';'))
    now=datetime.now(ZoneInfo('Europe/Minsk')).date().isoformat()
    lines=[]
    for e in sorted(items,key=lambda i:(i['start'],i.get('time',''))):
        if e.get('status')=='draft' or e['start']<now or (slug and e['program']!=slug):
            continue
        name=COURSES[e['program']][0] if e['program'] in COURSES else e.get('name','Тренинг')
        when=' – '.join('.'.join(d.split('-')[::-1]) for d in dict.fromkeys(filter(None,[e['start'],e.get('end')])))
        lines.append(' · '.join(filter(None,[name,when,e['place'],e.get('time'),'лист ожидания' if e.get('status')=='wait' else 'открыт набор'])))
    return ('\n'.join(lines[:6]) or 'Новых дат пока нет. Можно оставить запрос на следующий набор или пригласить Евгения в компанию.')+'\n'+SITE+'education.html#calendar'


def answer(text, previous=''):
    q=' '.join(text.lower().replace('ё','е').split())
    has=lambda pattern: re.search(pattern,q) is not None
    if q in ('/start','/help','меню','привет','здравствуйте','добрый день','/reset'):
        return WELCOME,''
    if has('оставить заявку|записаться|связаться|телефон|контакты|поговорить с евген'):
        return 'Опишите задачу и оставьте контакт в форме. Евгений получит заявку в Telegram.\n'+SITE+'contact.html\nМожно позвонить по номеру +375 29 692 0617.',previous
    slug=next((s for s,(_,pattern) in COURSES.items() if has(pattern)),'')
    ai=has(r'\b(ai|ии)\b|нейросет|искусственн|автоматиз|chatgpt|claude')
    pricing=has('стоим|сколько стоит|сколько будет стоить|цен[ауые]|прайс|тариф|почем')
    if (has(r'календар|расписан|ближайш|следующ.{1,6}набор|открыт.{1,6}групп|\bдат[уыа]\b|когда.{0,14}(тренинг|старт|занят|курс)') or (has('когда') and (slug or previous.startswith('programs/')))) and not ai and not has('основан|компани. работа|с какого года'):
        if not slug and previous.startswith('programs/') and q!='календарь':
            slug=previous.split('/')[1]
        return calendar(slug),('programs/'+slug+'/index.html' if slug else 'education.html')
    path=''
    intro=''
    if previous in ('ai.html','ai/business.html','ai/personal.html') and has('для себя|лично|для команды|для отдела|для компании'):
        ai=True
    if ai:
        path='ai/business.html' if has('отдел|команд|бизнес|компани|сотрудник|корпорат') else 'ai/personal.html' if has('личн|себя|одному|помощник') else 'ai.html'
        if has('обучен|обучить|практикум') and not pricing:path='learn.html'
        if has('аудит'):path='audit.html'
        if has('пилот'):path='pilot.html'
        if has('запис.{0,10}встреч'):path='ai/article-meeting.html'
        if has('баз.{1,3}знани'):path='ai/article-knowledge.html'
        if has('chatgpt|claude|gemini|deepseek'):path='ai/article-which-ai.html'
        if path=='ai.html':intro='Можно начать с личного помощника, практикума для команды или разбора операции для автоматизации. Что чаще отнимает время — отчёты, встречи или работа с документами?'
    elif has('сравнить.{0,15}кп|коммерческ.{1,6}предложен'):path='ai/article-suppliers.html'
    elif has('временн.{1,6}руков|интерим|interim'):path='interim.html'
    elif slug:
        path='programs/'+slug+'/index.html'
    elif has('корпоратив|тренинг|обучен|программ[ыау]|семинар'):
        path='education.html'
        intro='Можно присоединиться к открытой группе или заказать тренинг для своей команды. Есть переговоры, продажи, сервис, обратная связь, управление и поиск идей. Какую ситуацию хотите отработать?'
    elif has('запас|закуп|оборотн|склад|парти[юяи]'):
        path='inventory.html'
        intro='Сравните экономию от скидки с затратами на хранение и стоимостью денег до продажи партии. На странице можно посчитать оба варианта. На сколько дней хватит текущего запаса?'
    elif has('продаж|сделк|лид[ыаов]|воронк'):
        path='sales.html'
        intro='Предлагаю начать с этапа, на котором теряются сделки. Клиенты пропадают после первого разговора, после предложения или уже на согласовании?'
    elif has('консалт|консультац|бизнес'):
        path='consult.html'
        intro='Начнём с решения, которое нужно принять. Например, стоит ли увеличить закупку, где отдел теряет сделки или кому передать управление на время изменений. Что сейчас требует вашего участия каждый день?'
    elif has('abw|абв'):path='abw.html'
    elif has('альтерини|alterini|этикетк'):path='alterini.html'
    elif has('управленческ.{1,4}отчет'):path='report.html'
    elif has('кейс|пример.{1,6}работ|проекты'):
        path='projects.html'
        intro='В проектах можно посмотреть, как руководитель совмещает управление отделом с личными продажами и как команда выбирает, что покупатель увидит на упаковке. Какой случай вам ближе?'
    elif has('галай|евгени|о компании'):path='about.html'
    elif has('политик|персональн.{1,6}данн'):path='privacy.html'
    elif previous and (pricing or has('а |для кого|сколько|формат|длится|подробнее|срок|что входит')):path=previous
    pages=library()
    def link(key):return SITE+key.removesuffix('index.html')
    if not path and previous and has('сертифик|длит|оплат|получу|дней|пакет|gold|basic'):
        path=previous
    if pricing:
        if path=='ai.html':
            return 'Цены зависят от формата. Вы выбираете для себя или для команды?\n'+link('ai/personal.html')+'\n'+link('ai/business.html'),path
        if path and pages[path][1] and not (path.startswith('programs/') and has('корпорат|компани|команд')):
            return 'На странице указаны такие варианты\n'+'\n'.join(pages[path][1])+'\n'+link(path),path
        return 'Для точного расчёта нужны формат и количество участников. Укажите их в заявке, чтобы Евгений уточнил стоимость.\n'+SITE+'contact.html',path
    if path and path.startswith('programs/') and has('корпоратив|для компании|для команды'):
        return 'Для команды можно заказать отдельный тренинг. Укажите число участников, город и ситуацию, которую хотите отработать. Евгений уточнит формат и условия.\n'+link(path),path
    if slug and not ai and path.startswith('programs/') and not has('сертифик|длит|входит|сколько|дней|онлайн|формат|пройдет|оплат|после|получу'):
        return GUIDES[slug]+'\n'+link(path),path
    words=tokens(q)
    candidates=[]
    for key,(parts,_) in pages.items():
        for terms,part,faq in parts:
            hits=len(words&terms)
            if not hits:continue
            if path and path!=key and not (ai and key=='ai/faq.html') and hits<2:continue
            score=hits*2+hits/max(1,len(terms))+(key==path)*2+(key==previous)*0.6+faq*0.7
            candidates.append((score,key,part,faq,hits))
    if candidates:
        score,key,part,faq,hits=max(candidates)
        if (not path and (hits>=2 or (len(words)==1 and faq))) or (
                (key==path or (ai and key=='ai/faq.html')) and ((faq and hits>=1) or (hits>=2 and not intro))):
            return part[:1300]+'\n'+link(key),key
    if path:
        parts=pages[path][0]
        body=intro
        if not body:
            for _,part,faq in parts:
                if faq or len(part)<45 or 'GALAY ADVISORY /' in part:continue
                if body and len(body)+len(part)>480:break
                body=(body+' '+part).strip()
                if len(body)>280:break
        if body:return body+'\n'+link(path),path
    return 'Уточните, пожалуйста, задачу. Что хотите изменить, кто будет участвовать и какой результат вам нужен? Если вопрос адресован Евгению, оставьте его здесь.\n'+SITE+'contact.html',previous


# A single worker retains only a page identifier, never the conversation.
lock=threading.Lock()
recent={}
topics={}


def receive(update):
    if not isinstance(update,dict) or type(update.get('update_id')) is not int:return
    uid=update['update_id']
    msg=update.get('message')
    if not isinstance(msg,dict) or not isinstance(msg.get('text'),str):return
    chat=msg.get('chat',{})
    if not isinstance(chat,dict) or chat.get('type')!='private' or type(chat.get('id')) is not int:return
    ident=chat['id']
    now=time.monotonic()
    with lock:
        for cache in (recent,topics):
            for key in [k for k,v in cache.items() if now-v[0]>1800]:del cache[key]
        if uid in recent or len(recent)>=10000:return
        recent[uid]=(now,ident)
        if sum(cid==ident and now-ts<60 for ts,cid in recent.values())>20:return
        previous=topics.get(ident,(0,''))[1]
    try:
        reply,path=answer(msg['text'][:1200],previous)
        telegram_api.send(ident,reply[:2000],MENU)
    except Exception:
        with lock:recent.pop(uid,None)
        raise
    with lock:topics[ident]=(now,path)
