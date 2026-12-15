"""Private-chat adviser. Index only public pages of the current build."""
from functools import lru_cache
from html import unescape
import json
import os
from pathlib import Path
import re
import threading
import time

import telegram_api
import semantic

ROOT = Path(__file__).resolve().parent / 'dist'
SITE = 'https://igalay.com/'
COURSES = {
    'nego': ('NEGO', r'переговор|^него$|nego|договариваться с покупател'),
    'executive4k': ('EXECUTIVE4K', 'делегир|executive|экзек'),
    'menedzher4k': ('МЕНЕДЖЕР4К', 'менеджер.?4|управлени. команд|руководител'),
    'feedback': ('FEEDBACK', 'обратн.{1,4}связ|фидбек|фидбэк|feedback|подчиненн.{0,20}ошибк|сотрудник.{0,20}ошибк'),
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
        [('Консалтинг','Обучение','GALAY AI'),('Финансовый контроль','Оставить заявку')]],'resize_keyboard':True}
WELCOME = ('Платон — ваш ИИндивидуальный помощник. Помогу выбрать формат работы и найти условия на сайте. '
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
        html = path.read_text().split('<aside class="platon-guide"',1)[0].split('<main',1)[-1].split('</main>')[0]
        html = re.sub('<(script|style|form|nav)\\b.*?</\\1>', '', html, flags=re.S)
        # Open-group offers are dated and never a quote for a company.
        html = re.sub(r'<div class="section price-section" data-open-group.*?(?=<div class="section faq-section")', '', html, flags=re.S)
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
        if path.name in ('personal.html','business.html'):
            prices = [clean(n)+' — '+clean(v) for n,v in re.findall(r'<h3>([^<]+)</h3><strong class="price">([^<]+)</strong>',html)]
            if path.name=='personal.html':
                solo = re.search(r'id="consultation".*?<h3>([^<]+)</h3>.*?<strong class="price">([^<]+)</strong>', html, re.S)
                if solo:
                    prices.append(clean(solo[1])+' — '+clean(solo[2]))
        else:
            prices += [clean(t) for t in re.findall(r'<h2[^>]*>(.*?)</h2>',html,re.S) if 'BYN' in t]
        if not prices:
            prices=[clean(n)+' — '+clean(v) for n,v in re.findall(
                r'<h2>([^<]+)</h2>\s*<p class="role">[^<]+</p>\s*<strong class="price">(.*?)</strong>',html,re.S)]
        pages[path.relative_to(ROOT).as_posix()] = (segments,prices)
    return pages


def calendar(slug=''):
    return 'Даты корпоративного обучения согласуем с вашей командой. Сколько человек планируют участвовать?\n'+SITE+'education.html#corporate'


def normalize(text):
    return ' '.join(re.findall('[а-яa-z0-9]+',text.lower().replace('ё','е')))


@lru_cache(maxsize=1)
def questions():
    result={}
    for key in library():
        html=(ROOT/key).read_text().split('<aside class="platon-guide"',1)[0]
        for q,a in re.findall(r'<summary[^>]*>(.*?)</summary>(.*?)</details>',html,re.S):
            result.setdefault(normalize(clean(q)),{})[key]=clean(a)
    return result


@lru_cache(maxsize=1)
def model():
    if os.environ.get('GALAY_E5_DIR'):
        return semantic.build(ROOT,library(),questions(),clean)
    return None


def match(text,previous):
    if len(text.split())<4 or not model():return None
    ranked=model().rank(text)
    for key,score in ranked:
        if key.startswith('faq:') and not (tokens(key[4:]) & tokens(text)):continue
        if key in semantic.EXAMPLES or key.startswith('faq:'):break
    else:return None
    if score<ranked[0][1]-0.015:return None
    if key.startswith('faq:'):
        if score<0.86 or key!=ranked[0][0] or score-ranked[1][1]<0.008:return None
        choices=questions()[key[4:]]
        path=previous if previous in choices else next(iter(choices))
        if path.startswith('programs/') and previous not in choices:return None
        return choices[path],path
    if key not in semantic.EXAMPLES or score<0.83:return None
    if key.startswith('programs/'):
        return GUIDES[key.split('/')[1]],key
    if key in ADVICE:return ADVICE[key],key
    paragraphs=[body for _,body,faq in library()[key][0] if not faq and 48<len(body)<650]
    if paragraphs:return paragraphs[0],key
    return None


ADVICE={
    'restaurant.html':'Евгений был генеральным директором и управляющим партнёром. С командой, которую он создал, бизнес прошёл через кризисы и вырос с одного ресторана до пяти. Вместе они запустили несколько проектов с нуля. Прибыль компании выросла втрое.',
    'alterini.html':'Евгений придумал бренд ALTERINI и вместе с командой запустил собственную торговую марку. Сейчас он ведёт маркетинг как интерим-менеджер. Хотите запустить свою марку или усилить команду?',
    'about.html':'Евгений Галай руководит GALAY ADVISORY и лично ведёт проекты для собственников бизнеса. Был коммерческим директором и партнёром MAUNFELD в Казахстане, директором по продажам маркетплейса OHI-S, CEO и партнёром в ресторанном бизнесе. В Alterini работает как интерим-менеджер по маркетингу. Какую задачу хотите обсудить с Евгением?',
    'finance.html':'Поможем настроить управленческий учёт. Сверим прибыль, движение денег и баланс, составим платёжный календарь. Каких цифр сейчас не хватает для решения?',
    'report.html':'В дистрибуционной компании сотрудники вручную объединяли выгрузки из нескольких баз. Мы автоматизировали сбор данных, а команда проверяет готовую сводку. Подготовка отчёта сократилась с двух недель до четырёх часов. Сколько времени занимает ваш отчёт?',
    'consult.html':'Разберём один недавний сбой. Какой результат ждали, кто за него отвечал и в какой момент работа остановилась? По этому примеру можно отличить проблему процесса от нехватки навыков.',
    'inventory.html':'Скидка выгодна, если экономия покрывает хранение и стоимость денег до продажи партии. На сколько дней хватит новой поставки? На странице есть расчёт для сравнения вариантов.',
    'sales.html':'Предлагаю взять пять последних предложений и проверить, где назначен следующий разговор с клиентом. На каком этапе чаще пропадает связь — до обсуждения цены или после?',
    'ai.html':'Выберите одну повторяющуюся задачу, где легко проверить результат. Что приходится делать вручную чаще всего — сводить отчёты, разбирать итоги встреч или искать ответы в документах?',
    'ai/article-meeting.html':'После встречи разделите решения, идеи и поручения. Для каждого поручения попросите ИИ указать исполнителя, срок и исходную реплику. Если срок не прозвучал, его нужно уточнить. Есть запись встречи или только заметки?',
    'ai/article-courses.html':'Выберите одну задачу, которую команда повторяет каждую неделю. Попросите сотрудников выполнить её на своих данных и сравните результат с привычным способом. На каком шаге они возвращаются к ручной работе?',
    'interim.html':'Временный руководитель может принять ответственность за конкретный результат на переходный период. Что нужно успеть до выхода постоянного директора?',
}


def answer(text, previous=''):
    q=' '.join(text.lower().replace('ё','е').split())
    has=lambda pattern: re.search(pattern,q) is not None
    if q in ('/start','/help','меню','привет','здравствуйте','добрый день','/reset'):
        return WELCOME,''
    exact=questions().get(normalize(q))
    if exact:
        key=previous if previous in exact else next(iter(exact))
        return exact[key]+'\n'+SITE+key.removesuffix('index.html'),key
    if has('оставить заявку|записаться|связаться|телефон|контакты|поговорить с евген'):
        return 'Опишите задачу и оставьте контакт в форме. Евгений получит заявку в Telegram.\n'+SITE+'contact.html\nМожно позвонить по номеру +375 29 692 0617.',previous
    if has('консультац') and has(r'персональн|личн|индивидуальн|\b(ии|ai)\b|нейросет'):
        path='ai/personal.html'
        return library()[path][1][-1]+'. Разберём вашу задачу и подберём инструменты.\n'+SITE+path+'#consultation',path
    if has('управленческ.{1,5}учет|финансов.{1,6}контрол|кассов.{1,6}разрыв|платежн.{1,6}календар'):
        return ADVICE['finance.html']+'\n'+SITE+'finance.html','finance.html'
    if has('текуч|удержать сотрудник'):
        return 'Разберём, из каких отделов уходят люди и на каком этапе. Чаще увольняются новички или опытные сотрудники?\n'+SITE+'consult.html','consult.html'
    if has('стратег|стратсесси'):
        return 'На стратегической сессии Евгений поможет руководителям выбрать приоритеты и договориться, кто за что отвечает и в какие сроки. Какое решение вы хотите принять и кто будет участвовать?\n'+SITE+'strategy.html','strategy.html'
    slug=next((s for s,(_,pattern) in COURSES.items() if has(pattern)),'')
    if has('менеджмент|учиться управлять|управлени[еяю] людьми'):slug='menedzher4k'
    ai=has(r'\b(ai|ии)\b|нейросет|искусственн|автоматиз|chatgpt|claude')
    pricing=has(r'стоим|сколько (?:это |будет )?стои[тл]|\bцен[ауые]|прайс|тариф|\bпочем\b')
    if previous=='ai.html' and not slug:
        if has('отчет'):return answer('управленческий отчет')
        if has('встреч'):return answer('AI запись встречи')
        if has('документ'):return answer('AI база знаний')
    if previous=='sales.html' and has('после предложен|после кп|после отправки'):
        return ('Предлагаю взять последние пять предложений и проверить, по каким из них согласованы дата и цель следующего разговора. Что обычно отвечает клиент после получения предложения?\n'+SITE+'sales.html'),previous
    if previous=='programs/nego/index.html' and has('^на цене|скидк|торг'):
        return ('Для NEGO можно взять пример, где клиент просит скидку. Попробуйте сначала уточнить, что для него важнее — сумма сделки, срок оплаты или объём. Хотите разобрать этот разговор с командой?\n'+SITE+'programs/nego/'),previous
    if previous.startswith('programs/') and not slug and not ai and has('для команды|корпоратив|для компании|с коллегами'):
        slug=previous.split('/')[1]
    if previous in ('ai/business.html','ai/personal.html','ai.html') and has('подписк|платформ|доступност|сервисов'):
        words=tokens(q)
        matches=[(len(words&terms),body) for terms,body,faq in library()['ai/faq.html'][0] if faq]
        if matches and max(matches)[0]>=2:
            return max(matches)[1]+'\n'+SITE+'ai/faq.html',previous
    if (has(r'календар|расписан|ближайш|следующ.{1,6}набор|открыт.{1,6}групп|\bдат[уыа]\b|когда.{0,14}(тренинг|старт|занят|курс)') or (has('когда') and (slug or previous.startswith('programs/')))) and not ai and not has('основан|компани. работа|с какого года'):
        if not slug and previous.startswith('programs/') and q!='календарь':
            slug=previous.split('/')[1]
        return calendar(slug),('programs/'+slug+'/index.html' if slug else 'education.html')
    if has('эксел|excel|таблиц|выгрузк') and has('вручную|свод|свожу|собир|отчет') and not pricing:
        return ADVICE['report.html']+'\n'+SITE+'report.html','report.html'
    if has('подписк|лицензи') and has('оплач|покуп|платн|оплат') and not slug:
        return answer('Обязательно ли покупать все подписки?',previous)
    if has('рассроч|частями|оплат.{0,12}поэтап'):
        return 'Условия оплаты частями нужно согласовать с Евгением. Укажите программу и удобный график через «Оставить заявку».',previous
    if has('срыв.{0,22}срок|срок.{0,15}срыв') and not has('поставщик'):
        return ADVICE['consult.html']+'\n'+SITE+'consult.html','consult.html'
    if has('созвон|протокол совещан') and has('задач|поруч|итог|договорен'):
        return ADVICE['ai/article-meeting.html']+'\n'+SITE+'ai/article-meeting.html','ai/article-meeting.html'
    if has('предложен|\\bкп\\b') and has('молчат|не отвеч|пропада|тишин|нет ответа'):
        return ADVICE['sales.html']+'\n'+SITE+'sales.html','sales.html'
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
    elif has('сравнить.{0,15}кп|сопоставить.{0,20}предложен'):path='ai/article-suppliers.html'
    elif has('ресторан|прибыл.{0,12}втрое'):path='restaurant.html'
    elif has('альтерини|alterini|этикетк'):path='alterini.html'
    elif has('временн.{1,6}руков|интерим|interim'):path='interim.html'
    elif slug:
        path='programs/'+slug+'/index.html'
    elif has('корпоратив|тренинг|обучен|программ[ыау]|семинар'):
        path='education.html'
        intro='Проводим корпоративное обучение. Есть переговоры, продажи, сервис, обратная связь, управление и поиск идей. Какую ситуацию хотите отработать?'
    elif has('запас|закуп|оборотн|склад|парти[юяи]'):
        path='inventory.html'
        intro='Сравните экономию от скидки с затратами на хранение и стоимостью денег до продажи партии. На странице можно посчитать оба варианта. На сколько дней хватит текущего запаса?'
    elif has('продаж|сделк|лид[ыаов]|воронк'):
        path='sales.html'
        intro='Предлагаю начать с этапа, на котором теряются сделки. Клиенты пропадают после первого разговора, после предложения или уже на согласовании?'
    elif has('консалт|консультац|бизнес'):
        path='consult.html'
        intro='Берём проекты под ключ, от диагностики до внедрения. Проводим стратегические сессии, разбираем работу отдела продаж и экономику закупок. Евгений также может временно возглавить проект. Какое решение вы хотите принять?'
    elif has('управленческ.{1,4}отчет'):path='report.html'
    elif has('кейс|пример.{1,6}работ|проекты'):
        path='projects.html'
        intro='Могу рассказать, как Евгений создал бренд ALTERINI, управлял ресторанным бизнесом или помог сократить подготовку отчёта с двух недель до четырёх часов. Какой опыт вам интересен?'
    elif has('галай|евгени|о компании'):path='about.html'
    elif has('политик|персональн.{1,6}данн'):path='privacy.html'
    elif previous and (pricing or has('^а |для кого|сколько|формат|длится|подробнее|срок|что входит')):path=previous
    if path in ('restaurant.html','alterini.html'):intro=ADVICE[path]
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
    if not path or path=='ai.html':
        result=match(text,previous)
        if result:
            body,key=result
            return body+'\n'+link(key),key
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


# Drafts are separate from the question index and are never used for search.
CANCEL='Отмена'
CONFIRM='Подтверждаю отправку'
EDIT='Изменить заявку'
REQUEST='Оставить заявку'
ASK_TASK='Опишите задачу одним сообщением. Для тренинга можно указать программу, дату и число участников. Не указывайте конфиденциальные сведения.'
ASK_CONTACT='Как с вами связаться? Укажите свой @username в Telegram, телефон или email.'
CHOICES=[CONFIRM,EDIT,CANCEL]


def keyboard(actions):
    return {'keyboard':[[{'text':label}] for label in actions],'resize_keyboard':True} if actions else MENU


def valid_contact(value):
    valid=re.fullmatch(r'@[A-Za-z][A-Za-z0-9_]{4,31}|[^@\s]+@[^@\s]+\.[^@\s]+',value)
    phone=re.fullmatch(r'\+?[0-9 ()-]+',value) and 7<=sum(c.isdigit() for c in value)<=15
    return len(value)<=254 and bool(valid or phone)


def dialogue(text,previous='',draft=None,deliver=None):
    """Return reply, page, next draft, controls. The preview cannot deliver."""
    value=text.strip()
    if value.lower() in ('/cancel','отмена','/reset','/start','меню'):
        return ('Черновик удалён. Заявка не отправлена.' if draft else WELCOME),'',None,[]
    if value.lower() in (REQUEST.lower(),'/request','хочу записаться','оставить запрос',EDIT.lower()):
        return ASK_TASK,previous,{'step':'task'},[CANCEL]
    if not draft:
        if value==CONFIRM:
            return 'Нет заявки для подтверждения. Чтобы начать заново, выберите «Оставить заявку».',previous,None,[]
        reply,path=answer(value[:1200],previous)
        return reply,path,None,[]
    step=draft['step']
    if step=='task':
        if not 5<=len(value)<=1000 or value==CONFIRM:
            return 'Нужно от 5 до 1000 символов. '+ASK_TASK,previous,draft,[CANCEL]
        return ASK_CONTACT,previous,dict(step='contact',task=value),[CANCEL]
    if step=='contact':
        if not valid_contact(value):
            return ASK_CONTACT,previous,draft,[CANCEL]
        draft=dict(draft,step='confirm',contact=value)
    description=draft['task']+'\n\nКонтакт для ответа — '+draft['contact']
    if previous:
        description+='\nСтраница — '+SITE+previous.removesuffix('index.html')
    if value!=CONFIRM:
        return ('Проверьте заявку\n\n'+description+'\n\nПодтверждая отправку, вы соглашаетесь на передачу этих данных Евгению через Telegram для ответа по заявке. '+SITE+'privacy.html'),previous,draft,CHOICES
    if deliver is None:
        return 'Предпросмотр завершён. Заявка не отправлена в Telegram.',previous,None,[]
    try:
        deliver('Заявка через Платона\n\n'+description)
    except (KeyError,OSError,ValueError):
        return 'Подтверждение от Telegram не получено. Уточнить статус можно по номеру +375 29 692 0617. Повтор может создать копию.',previous,draft,CHOICES
    return 'Заявка отправлена Евгению. Он свяжется с вами по указанному контакту. Дату и условия нужно согласовать отдельно.',previous,None,[]


lock=threading.Lock()
chat_locks=[threading.Lock() for _ in range(64)]
recent={}
topics={}
drafts={}


def expire():
    now=time.monotonic()
    with lock:
        for cache in (recent,topics,drafts):
            for key in [k for k,v in cache.items() if now-v[0]>1800]:
                del cache[key]


def receive(update):
    if not isinstance(update,dict) or type(update.get('update_id')) is not int:return
    uid=update['update_id']
    msg=update.get('message')
    if not isinstance(msg,dict) or not isinstance(msg.get('text'),str):return
    chat=msg.get('chat',{})
    if not isinstance(chat,dict) or chat.get('type')!='private' or type(chat.get('id')) is not int:return
    ident=chat['id']
    with chat_locks[ident%len(chat_locks)]:
        expire()
        now=time.monotonic()
        with lock:
            if uid in recent or len(recent)>=10000:return
            if sum(cid==ident and now-ts<60 for ts,cid in recent.values())>=20:return
            previous=topics.get(ident,(0,''))[1]
            draft=drafts.get(ident,(0,None))[1]
        def forward(body):
            telegram_api.send(os.environ['GALAY_OWNER_ID'],body)
        reply,path,next_draft,buttons=dialogue(msg['text'],previous,draft,forward)
        # Commit a completed transfer before replying, even if the acknowledgement fails.
        completed=bool(draft and draft['step']=='confirm' and msg['text'].strip()==CONFIRM and not next_draft)
        if completed:
            with lock:
                recent[uid]=(now,ident)
                drafts.pop(ident,None)
        telegram_api.send(ident,reply[:3000],keyboard(buttons))
        with lock:
            recent[uid]=(now,ident)
            topics[ident]=(now,path)
            if next_draft:
                drafts[ident]=(now,next_draft)
            else:
                drafts.pop(ident,None)
