"""Page-specific decorative prints, shared by review and production."""
from pathlib import PurePosixPath

# Palette and arrangement for each plate. Angles are in degrees.
PLATES = {
    'ai': ('flight', -23), 'audit': ('lens', 12), 'pilot': ('flight', -35),
    'learn': ('steps', -12), 'report': ('steps', 8),
    'ai/index': ('orbit', -18), 'ai/business': ('steps', -21),
    'ai/personal': ('orbit', 22), 'ai/blog': ('press', -15),
    'ai/faq': ('lens', -24), 'ai/examples': ('press', 16),
    'ai/test': ('flight', 8), 'ai/about': ('orbit', -32),
    'ai/privacy': ('press', -5),
    'ai/article-16-hours': ('orbit', 12), 'ai/article-ai-hygiene': ('lens', -13),
    'ai/article-courses': ('steps', 0), 'ai/article-knowledge': ('press', -24),
    'ai/article-meeting': ('orbit', -8), 'ai/article-pilot': ('flight', -12),
    'ai/article-sales': ('steps', -6), 'ai/article-skills': ('flight', 16),
    'ai/article-suppliers': ('press', 7), 'ai/article-which-ai': ('lens', 23),
}
COLLAGES = {
    'restaurant':'interim', 'projects':'projects', 'contact':'contact',
    'privacy':'projects', 'about':'strategy',
    'fidzhital/index':'brand', 'obuchenie-18/index':'education',
    'predprinimatelskoe-myshlenie/index':'strategy', 'tehnika-hvostik/index':'sales',
    'programs/nego/index':'session', 'programs/executive4k/index':'interim',
    'programs/menedzher4k/index':'strategy', 'programs/creativenost/index':'education',
    'programs/iskrennij-servis/index':'contact', 'programs/feedback/index':'sales',
    'programs/prodazhi-eto-sex/index':'sales',
}


def plate(layout, angle):
    ink, red, blue, sky, gold = '#19191b','#d93823','#10568a','#b8dfea','#f4bd38'

    def bar(x,y,w,h,color,tilt=0):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" '
                f'transform="rotate({tilt} {x+w/2} {y+h/2})"/>')

    def dot(x,y,r,color):
        return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'

    if layout == 'flight':
        shapes = (dot(366,198,119,red) + bar(83,176,411,43,ink)
                  + bar(175,89,54,187,sky,12) + bar(275,256,183,17,blue)
                  + bar(109,236,295,4,ink) + dot(150,122,23,gold))
    elif layout == 'orbit':
        shapes = (dot(258,197,134,sky) + dot(258,197,88,ink)
                  + bar(101,175,401,24,red,7) + dot(399,121,59,red)
                  + bar(345,215,21,101,blue,-12) + dot(110,236,13,ink))
    elif layout == 'steps':
        shapes = (dot(192,162,90,sky) + bar(155,209,67,87,ink)
                  + bar(242,154,67,142,blue) + bar(329,99,67,197,red)
                  + bar(78,198,428,7,ink,-25) + dot(451,84,29,gold))
    elif layout == 'press':
        shapes = (bar(140,67,164,240,ink,-8) + bar(240,79,199,247,sky,5)
                  + dot(376,152,75,red) + bar(114,223,366,19,blue)
                  + bar(196,256,218,5,ink) + bar(196,272,170,5,ink))
    else:
        shapes = (bar(136,81,202,202,sky,6) + dot(312,178,112,ink)
                  + dot(312,178,86,'#fff') + dot(336,162,53,red)
                  + bar(371,266,139,32,ink,35) + bar(114,201,216,9,blue,-9))
    marks = (bar(85,162,429,3,ink,-angle/2-7) + bar(420,238,11,69,red,15)
             + bar(391,266,69,11,red,15))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 400">'
            f'<g transform="rotate({angle} 300 200)">{shapes}</g>{marks}</svg>')


def decorate(text, path, out, prefix):
    key = PurePosixPath(path).with_suffix('').as_posix()
    if key in PLATES:
        asset = 'sup-' + key.replace('/', '-') + '.svg'
        (out/'assets/art'/asset).write_text(plate(*PLATES[key]), encoding='utf8')
    elif key in COLLAGES:
        asset = COLLAGES[key] + '.webp'
    else:
        return text

    def art(style, lazy=False):
        loading = ' loading="lazy"' if lazy else ''
        return (f'<img class="spot-art {style}" src="{prefix}assets/art/{asset}" '
                f'width="840" height="560" alt="" decoding="async"{loading}>')

    def insert(marker, style, after=True, lazy=False):
        if marker not in text:
            raise ValueError(f'Missing illustration anchor {marker} on {path}')
        image = art(style, lazy)
        return text.replace(marker, marker+image if after else image+marker, 1)

    if key == 'ai':
        return text.replace('assets/art/ai.webp', 'assets/art/'+asset)
    if key.startswith('programs/'):
        return insert('<section id="course-price" class="company-quote">','quote-print',lazy=True)
    if key == 'ai/test':
        return insert('<div class="quiz" data-quiz>', 'strip-print', False)
    if key == 'ai/index':
        return insert('</div>\n<aside class="paperstage hero-slider"', 'opening-print', False)
    if key == 'ai/about':
        return insert('<h2>Как AI работает у меня','side-print',False,True)
    if key.startswith('ai/'):
        return insert('<div class="intro">','intro-print')
    if key == 'contact':
        return insert('<aside class="ask-platon">','letter-print',False)
    if key == 'about':
        return insert('<!-- directions-art -->', 'chapter-print',lazy=True)
    if key in ('report','restaurant'):
        return insert('</h2><div><p>', 'case-print',False,True)
    if key == 'projects':
        return insert('<h1>Проекты</h1>','shelf-print',False)
    return insert('</h1>','side-print')


def assistant(path, prefix, title):
    """A local next step and a real Telegram link. No visitor data leaves the page."""
    if path == 'contact.html':
        return ''
    from html import escape
    routes = {
        'index.html': ('С чего начать?', 'Выберите, что хотите изменить в бизнесе. Покажу услуги под вашу задачу.', '#goals', 'Выбрать задачу'),
        'strategy.html': ('Что принести на сессию?', 'Запишите решение, которое откладываете. Добавьте варианты, ограничения по бюджету и список тех, кто будет отвечать за результат.', '#sample','Посмотреть образец решения'),
        'inventory.html': ('Скидка оправдает закупку?', 'К цене партии добавьте расходы на хранение и стоимость денег. Сравните их с экономией на всём объёме.', '#lot','Сравнить партии'),
        'finance.html': ('Сколько продаж покроет расходы?', 'Понадобятся три числа за один период. Возьмите постоянные расходы, цену и переменные затраты на единицу.', '#break-even','Рассчитать объём'),
        'education.html': ('Как подобрать тренинг?', 'Начните с ситуации, в которой сотрудникам нужна практика. Покажу программу и упражнение для команды.', '#skill','Подобрать программу'),
        'audit.html': ('Как оценить эффект внедрения?', 'Сравните время на операцию до и после автоматизации. Добавьте стоимость запуска и ежемесячной поддержки.', '#payback','Оценить эффект'),
        'ai.html': ('Какой формат вам подойдёт?', 'Ответьте на несколько вопросов о работе с ИИ. Подберу формат для вас или команды.', 'https://ai.igalay.com/test.html','Подобрать формат'),
        'restaurant.html': ('Как передать часть решений?', 'Проверьте, какие вопросы сотрудники могут решать без вашего участия.', 'consult.html#diagnostic','Пройти диагностику'),
        'alterini.html': ('Кто возьмёт на себя запуск?', 'Если в команде пока нет руководителя направления, можно привлечь его на срок проекта.', 'interim.html','Как работает интерим-менеджер'),
        'sales.html': ('Где остановилась сделка?', 'Возьмите последнее предложение без ответа. Что вы согласовали с покупателем до отправки цены?', 'programs/nego/index.html','Посмотреть тренинг по переговорам'),
        'interim.html': ('Как задать границы полномочий?', 'Начните с одного решения, которое хотите передать руководителю. Определите бюджет и дату проверки.', 'consult.html#diagnostic','Проверить готовность команды'),
        'projects.html': ('Что можно применить у вас?', 'Сформулируйте, какой показатель хотите изменить. Затем определите, кто сможет повлиять на него.', 'index.html#goals','Выбрать задачу'),
        'about.html': ('Как начать работу с Евгением?', 'Опишите решение, которое нужно принять, и что мешает сделать это сейчас.', 'contact.html','Написать Евгению'),
        'ai/test.html': ('Как выбрать между двумя пакетами?', 'Сравните, что вы хотите получить после первой встречи и какие задачи сможете решать сами.', 'ai.html','Сравнить варианты'),
    }
    if path.startswith('programs/'):
        default = ('Как подготовить команду?', 'Для программы «'+title.split(' — ')[0]+'» выберите две рабочие ситуации, которые хотите разобрать с тренером.', '#course-price','Узнать условия')
    elif path.startswith('ai/') or path in ('report.html','pilot.html','learn.html'):
        default = ('Что попробовать первым?', 'Выберите одну повторяющуюся операцию. Сравните время на неё вручную и с ИИ, включая проверку ответа.', 'audit.html#payback','Рассчитать эффект')
    elif path.endswith('/index.html'):
        default = ('Как закрепить навык?', 'Возьмите одну ситуацию из статьи и разберите похожий случай из работы команды.', 'education.html#skill','Подобрать тренинг')
    else:
        default = ('С чего начать изменения?', 'Три вопроса помогут понять, где команде не хватает самостоятельности и что проверить в первую очередь.', 'consult.html#diagnostic','Пройти диагностику')
    if 'privacy' in path:
        return ''
    question, tip, link, action = routes.get(path,default)
    url = link if link.startswith('#') else prefix+link
    return (f'<aside class="platon-guide" aria-label="Подсказка Платона"><img src="{prefix}assets/platon.svg" width="84" height="82" alt="" loading="lazy">'
            f'<div><p><strong>Платон — ваш ИИндивидуальный помощник</strong></p><details><summary>{escape(question)}</summary><div><p>{escape(tip)}</p>'
            f'<a href="{url}">{action} →</a></div></details></div>'
            '<a href="https://t.me/galayaibot" target="_blank" rel="noopener">Спросить в Telegram ↗</a></aside>')
