// Порядок групп определяет порядок в общем каталоге.
const groups = {
  consulting: 'Консалтинг',
  education: 'Обучение',
  ai: 'Автоматизация с ИИ',
  training: 'ИИ для команды',
  personal: 'ИИ для себя'
};

const services = {
  strategy: {
    group: 'consulting', title: 'Стратегическая сессия',
    task: 'Выбрать между ростом на своём рынке и запуском нового направления',
    work: 'Собственники и руководители сравнят вложения, риски и ожидаемую отдачу. Если план уже есть, разберём, где он разошёлся с фактом.',
    result: 'План с первыми шагами, ответственными и датами проверки. Отдельно запишем, что отложить. Можно договориться о сопровождении запуска.',
    url: 'strategy.html', tags: 'стратегия развитие компании стратегическая сессия бизнес план масштабирование рост выбор приоритетов фасилитация сопровождение'
  },
  finance: {
    group: 'consulting', title: 'Финансовый контроль',
    task: 'Понять, почему при хорошей выручке не хватает денег на платежи',
    work: 'Сопоставим прибыль направлений, остатки на складе, поступления и сроки платежей.',
    result: 'Управленческие отчёты по направлениям и платёжный календарь. Собственник заранее увидит, когда может не хватить денег.',
    url: 'finance.html', tool: ['Посчитать точку безубыточности','finance.html#break-even'],
    tags: 'выручка прибыльность бюджет финансы ддс p&l pnl кассовый разрыв оборотные средства прибыль управленческий учет деньги'
  },
  inventory: {
    group: 'consulting', title: 'Запасы и закупки',
    task: 'Решить, стоит ли брать большую партию со скидкой',
    work: 'Посчитаем, сколько денег понадобится в день оплаты. Учтём сроки продаж, хранение, финансирование и списания.',
    result: 'Два сопоставимых расчёта заказа. Будет видно, покрывает ли скидка дополнительные расходы.',
    url: 'inventory.html', tool: ['Сравнить две партии','inventory.html#lot'], tags: 'склад поставщик логистика деньги товар оборачиваемость запасы закупки'
  },
  sales: {
    group: 'consulting', title: 'Аудит отдела продаж',
    task: 'Узнать, где теряются сделки и почему клиенты перестают отвечать',
    work: 'Евгений вместе с руководителем отдела сравнит записи в CRM и переписку. Отделим отказы покупателей от сделок, которые зависли внутри компании.',
    result: 'Карта воронки, причины потерь и правила разбора сделок. Для каждого изменения выберем показатель и ответственного.',
    url: 'sales.html', tags: 'диагностика отдел продаж воронка конверсия продавцы лиды заявки падают продажи теряем клиентов'
  },
  interim: {
    group: 'consulting', title: 'Временное управление проектом',
    task: 'Запустить направление, пока ищете постоянного руководителя',
    work: 'Согласуем цель, бюджет, срок и полномочия. Евгений возглавит проект и наладит взаимодействие отделов.',
    result: 'К моменту передачи дел постоянный руководитель получит порядок работы, список открытых задач и показатели для контроля.',
    url: 'interim.html', tool: ['Пример ALTERINI','#alterini'], tags: 'интерим-менеджмент директор заместить руководителя управление бизнесом маркетинг внедрение'
  },
  executive: {
    group: 'education', title: 'Управление командой', brand: 'EXECUTIVE4K · 3 дня',
    task: 'Передать сотрудникам часть решений и сохранить контроль',
    work: 'За три дня руководители разберут планирование, распределение полномочий и мотивацию сотрудников на примерах своей команды.',
    result: 'Каждый выберет задачу для делегирования и определит границы самостоятельных решений сотрудника.',
    url: 'programs/executive4k/', tags: 'мотивация руководители делегирование менеджмент экзекьютив'
  },
  manager: {
    group: 'education', title: 'Планирование и делегирование', brand: 'МЕНЕДЖЕР4К · онлайн · 14 занятий',
    task: 'Ставить задачу так, чтобы потом не переделывать работу самому',
    work: 'На онлайн-занятиях руководитель разложит цель на задачи, проговорит критерии результата и назначит промежуточные встречи.',
    result: 'План работы и понятное задание, которое можно проверить вместе с сотрудником.',
    url: 'programs/menedzher4k/', tags: 'менеджер 4к 4k менеджмент руководители управление команда'
  },
  nego: {
    group: 'education', title: 'Переговоры и защита цены', brand: 'NEGO · 20 часов',
    task: 'Отвечать на просьбу о скидке и договариваться о встречных условиях',
    work: 'Менеджеры разыграют переговоры с покупателем или поставщиком, поменяются ролями и проверят несколько вариантов ответа.',
    result: 'В следующей сделке продавец сможет выяснить, зачем клиенту скидка, и обсудить встречное условие, например объём заказа.',
    url: 'programs/nego/', tags: 'него скидка торговля переговоры продажи закупки поставщики условия возражения'
  },
  selling: {
    group: 'education', title: 'Продажи и работа с возражениями', brand: 'ПРОДАЖИ — ЭТО SEX · онлайн · 24 часа',
    task: 'Продолжить разговор после «я подумаю» и договориться о следующем шаге',
    work: 'Пройдём одну сделку от первого звонка до решения покупателя. Разберём, какие вопросы помогают выяснить его приоритеты.',
    result: 'Сотрудники отработают разговор с клиентом, включая ответ на возражение и договорённость о следующем контакте.',
    url: 'programs/prodazhi-eto-sex/', tags: 'продажи секс менеджер воронка холодный звонок продавец клиент'
  },
  creative: {
    group: 'education', title: 'Поиск идей для продукта', brand: 'CREATIVEНОСТЬ · 20 часов',
    task: 'Найти новое решение, когда команда предлагает одно и то же',
    work: 'Возьмём задачу, с которой команда уже сталкивалась. Изменим её постановку и проведём обратный мозговой штурм.',
    result: 'Несколько вариантов решения и план проверки выбранной идеи.',
    url: 'programs/creativenost/', tags: 'креативность creative инновации продукт идеи разработка'
  },
  service: {
    group: 'education', title: 'Работа с жалобами', brand: 'ИСКРЕННИЙ СЕРВИС · 20 часов',
    task: 'Уладить спор с недовольным клиентом и сохранить контакт',
    work: 'Сотрудники разыграют разговор в ситуации, когда клиент требует возврата или объяснений.',
    result: 'Команда сможет выяснить причину недовольства, предложить допустимые варианты и договориться о дальнейших действиях.',
    url: 'programs/iskrennij-servis/', tags: 'претензии обслуживание сервис конфликт клиент поддержка'
  },
  feedback: {
    group: 'education', title: 'Обратная связь', brand: 'FEEDBACK · 2 дня',
    task: 'Обсудить повторную ошибку сотрудника и договориться об изменениях',
    work: 'За два дня руководители попробуют обе роли в разговоре один на один. Разберут, как описать поступок и его последствия.',
    result: 'Руководитель сможет провести встречу, зафиксировать договорённость и назначить проверку результата.',
    url: 'programs/feedback/', tags: 'фидбек фидбэк один на один 1:1 менеджер руководитель конфликт'
  },
  audit: {
    group: 'ai', title: 'AI-аудит отдела',
    task: 'Сравнить 3–5 операций и найти ту, которую выгодно автоматизировать',
    work: 'Аудит платный. Евгений выяснит, где сотрудники теряют время. Денис проверит, какие данные доступны и что потребуется для подключения систем.',
    result: 'Сравнение задач по времени, ошибкам и затратам. Для выбранной задачи подготовим план пилота с критериями успеха.',
    price: 'По запросу', url: 'audit.html', tool: ['Оценить экономию','#calculator'],
    tags: 'ии аудит экономия окупаемость автоматизация рутина процесс'
  },
  pilot: {
    group: 'ai', title: 'Пилот на ваших данных',
    task: 'Есть конкретная задача. Нужно проверить точность и выигрыш во времени',
    work: 'Евгений согласует показатели. Денис соберёт прототип и прогонит его на обезличенных примерах, включая сложные случаи.',
    result: 'Рабочий пример и сравнение с ручной обработкой. Учтём время на проверку и исправления, чтобы вы могли принять решение о запуске.',
    url: 'pilot.html', tool: ['Кейсы команды','#cases'], tags: 'прототип пилот автоматизация заявки документы отчет сверка агент бот'
  },
  launch: {
    group: 'ai', title: 'Внедрение и передача команде',
    task: 'Подключить проверенное решение к рабочим системам',
    work: 'Денис отвечает за технический запуск, интеграции и проверку качества. Евгений согласует новый порядок работы с руководителем и обучит сотрудников.',
    result: 'Команда получит работающий процесс, инструкции, порядок проверки и действий при сбое. Поддержку и доступы согласуем до запуска.',
    url: 'pilot.html', tags: 'разработка проект внедрение автоматизация crm 1с отчетность'
  },
  team: {
    group: 'training', title: 'Старт для команды',
    task: 'До 6 участников. Настроить ИИ и разобрать две задачи каждого',
    work: 'Около двух часов на человека. Общую часть пройдём группой, приложения и первые задания настроим индивидуально.',
    result: 'У каждого есть доступ и два разобранных примера. У команды — общие правила проверки ответов.',
    price: '4 990 BYN', url: 'ai/business.html#team', tags: 'обучение начинающие маленькая группа тренинг нейросети'
  },
  practicum: {
    group: 'training', title: 'Практикум для отдела',
    task: 'До 12 участников. За день собрать помощников на материалах команды',
    work: 'За один день разберём письма, документы и отчёты. Каждый участник настроит помощника под свою повторяющуюся задачу.',
    result: 'У отдела будут шаблоны и правила проверки. В течение двух недель отвечаем на вопросы в чате. Для групп больше 12 человек стоимость рассчитываем отдельно.',
    price: '7 990 BYN', url: 'learn.html', tool: ['Пример задания','#practice'], tags: 'воркшоп обучение руководитель сотрудники тренинг нейросети научить команду'
  },
  consultation: {
    group: 'personal', title: 'Личная консультация',
    task: 'Разобрать один вопрос и выбрать инструменты',
    work: 'Покажите Евгению пример своей задачи. Вместе выберете подходящий сервис и договоритесь, как проверить результат.',
    result: 'План самостоятельной настройки.', price: '600 BYN в час', url: 'ai/personal.html', tags: 'частный индивидуальный помощь совет'
  },
  basic: {
    group: 'personal', title: 'Старт с ИИ',
    task: 'За одну встречу настроить приложения и попробовать две задачи',
    work: 'За два часа настроим доступ на телефоне и компьютере, подготовим первый результат и проверим его вместе.',
    result: 'Два разобранных примера и семь дней поддержки.',
    price: '990 BYN', url: 'ai/personal.html#basic', tags: 'настройка доступ подписка новичок начинающие chatgpt'
  },
  lux: {
    group: 'personal', title: 'ИИ для работы',
    task: 'Самостоятельно готовить письма, отчёты и предложения по шаблонам',
    work: 'За две встречи по 90 минут подключим нужные сервисы и отработаем пять задач из вашей практики.',
    result: 'Пять готовых сценариев, личные инструкции и 14 дней поддержки.',
    price: '1 590 BYN', url: 'ai/personal.html#lux', tags: 'шаблоны тексты письма документы промпты'
  },
  first: {
    group: 'personal', title: 'Личный ИИ-помощник',
    task: 'Поручить помощнику до трёх регулярных задач по расписанию',
    work: 'Подключим до трёх сервисов, настроим расписание и договоримся, для каких действий понадобится ваше подтверждение.',
    result: 'Помощник выполняет согласованные задачи, например готовит утреннюю сводку. Поддержка в течение 30 дней.',
    price: '3 990 BYN', url: 'ai/personal.html#first', tool: ['Пример настройки','#example'], tags: 'автоматизация личный персональный ассистент агент настройка'
  }
};

const goals = [
  ['Увеличить продажи', 'Где теряется клиент?', [
    ['sales', 'Клиенты пропадают, а причина непонятна'],
    ['nego', 'Менеджеры сразу соглашаются на скидку'],
    ['selling', 'После «я подумаю» разговор заканчивается']
  ]],
  ['Разобраться с деньгами', 'Какое решение нужно принять?', [
    ['finance', 'Прибыль есть, а платить поставщикам нечем'],
    ['inventory', 'Поставщик предлагает скидку за большую партию'],
    ['pilot', 'Нужные цифры есть, но отчёт собирают вручную']
  ]],
  ['Передать часть управления', 'Что пока держится на вас?', [
    ['executive', 'Сотрудники ждут одобрения каждого шага'],
    ['manager', 'За командой приходится переделывать задачи'],
    ['interim', 'Проект согласован, но им некому руководить']
  ]],
  ['Разработать стратегию', 'Где нужна помощь?', [
    ['strategy', 'Партнёры по-разному видят приоритеты'],
    ['creative', 'Нужны новые идеи для продукта'],
    ['interim', 'Нужен руководитель на время запуска']
  ]],
  ['Обучить команду', 'Что должно получаться лучше?', [
    ['education', 'Управление, переговоры, продажи и сервис'],
    ['feedback', 'Разговор с сотрудником об ошибке'],
    ['training', 'Работа с ИИ на примерах отдела']
  ]],
  ['Сократить ручную работу', 'С какой задачей вы пришли?', [
    ['audit', 'Хотим выбрать, что выгодно автоматизировать'],
    ['pilot', 'Нужно проверить решение на своих данных'],
    ['personal', 'Ищу ИИ-помощника лично для себя']
  ]]
];

const stories = {
  evgeniy: {
    tag: 'Основатель GALAY ADVISORY', title: 'Евгений Галай', lead: 'Отвечает за бизнес-результат и работу команды.',
    parts: [['До запуска','Разбирает процесс с руководителем, выбирает задачу и определяет, чем измерить эффект.'],['При внедрении','Помогает сотрудникам освоить новый порядок работы и проверяет с руководителем, что изменилось.']],
    link: ['Опыт Евгения','#founder'], topic: 'Встреча с Евгением Галаем'
  },
  denis: {
    tag: 'Технический директор GALAY AI', title: 'Денис Елшин', lead: 'Ведёт техническую часть проекта от первой проверки данных до запуска.',
    parts: [['На пилоте','Собирает прототип и на примерах клиента сравнивает скорость и точность с ручной работой. Определяет, где решение должен проверить человек.'],['При внедрении','Подключает рабочие системы, проверяет качество на сложных примерах и готовит решение к запуску.']],
    link: ['Как Денис автоматизировал сверку','#documents'], topic: 'Встреча с Евгением и Денисом по внедрению ИИ'
  },
  'management-report': {
    tag: 'Отчётность · Практика Евгения', title: 'Четыре часа вместо двух недель',
    lead: 'Столько проходит от начала подготовки управленческого отчёта до его готовности у дистрибьютора.',
    parts: [['Раньше','Сотрудники выгружали данные из нескольких баз. Когда цифры менялись, строки приходилось сводить заново.'],['После запуска','Система собирает сводку. Специалисты проверяют её и передают руководителю. Для пилота такой процесс удобно повторить на закрытом периоде с уже известными итогами.']],
    link: ['Разобрать расчёт','report.html'], topic: 'Автоматизация отчётности'
  },
  documents: {
    tag: 'Проверка документов · Практика Дениса', title: 'Два часа на поиск противоречий',
    lead: 'Раньше юрист тратил неделю на сверку проекта нормативного акта со связанными нормами.',
    parts: [['Что сделал Денис','Разработал алгоритм, который сопоставляет нормы, учитывает оговорки и за два часа собирает пары цитат с возможными противоречиями.'],['Кто принимает решение','Юрист сверяет найденные места и решает, что вернуть на доработку. Его проверка требует дополнительного времени.']],
    link: ['Как проходит пилот','#pilot'], topic: 'Поиск противоречий в документах'
  },
  'modular-homes': {
    tag: 'Продажи · Практика Евгения', title: 'Первый звонок уже о конкретном доме',
    lead: 'В первом сообщении покупателя часто не хватало деталей для подбора модульного дома.',
    parts: [['Что изменили','Telegram-бот уточняет пожелания покупателя и передаёт ответы в отдел продаж вместе с заявкой.'],['Что получает менеджер','Ещё до звонка он знает, какой дом нужен человеку, и может подготовить подходящие варианты.']],
    link: ['Проверить свою идею','#pilot'], topic: 'Подготовка заявок для отдела продаж'
  },
  news: {
    tag: 'Редакции · Практика Дениса', title: 'Две сводки в день для каждого региона',
    lead: 'Модераторы вручную объединяли дубли и повторяли одинаковые правки в региональных подборках.',
    parts: [['Что сделал Денис','Связал анализ поисковых запросов с выпуском сводок. Сервис выделяет растущие темы и переносит правки из федеральной подборки.'],['Результат','В 06:00 и 16:00 по местному времени сервис формирует сводку. После проверки модератором редактор получает список тем и выбирает сюжеты к эфиру.']],
    link: ['Как проходит пилот','#pilot'], topic: 'Автоматизация регулярных сводок'
  },
  alterini: {
    tag: 'Временное управление · ALTERINI', title: 'Одна марка, шесть линеек сладостей',
    lead: 'Евгений придумал марку ALTERINI и вместе с командой вывел её на рынок. В проекте он взял на себя управление маркетингом.',
    parts: [['У полки','Для покупателя пряников важна начинка. Для того, кто ищет десерт в подарок, важен повод. Одной смены цвета пачки было мало.'],['Решение','На всех упаковках сохранили узнаваемую табличку марки. Для каждой линейки выбрали свой акцент. На мини-круассанах, например, показали начинку в разрезе.']],
    link: ['Рассмотреть упаковку','alterini.html'], topic: 'Временное управление запуском продукта', source: 'consult'
  },
  restaurant: {
    tag: 'Ресторанный бизнес · Опыт CEO', title: 'От одного ресторана до пяти',
    lead: 'Евгений был генеральным директором и управляющим партнёром. За время его работы прибыль компании выросла втрое.',
    parts: [['Что мешало расти','Повседневные вопросы зала и кухни замыкались на первом лице. Запускать следующие заведения одновременно с такой работой было трудно.'],['Что изменил Евгений','Собрал команду руководителей и передал ей ежедневное управление. Вместе они открыли несколько заведений с нуля.']],
    link: ['История сети','restaurant.html'], topic: 'Передача управления команде', source: 'consult'
  }
};

const byId = id => document.getElementById(id);
const site = new URL('./',location.href).href;
const arrow = '<span class="arrow ne" aria-hidden="true"></span>';
const smallScreen = window.matchMedia('(max-width:780px)');
const pageTitles = {
  home: 'Консалтинг и обучение для бизнеса',
  consulting: 'Управленческий консалтинг',
  education: 'Корпоративное обучение',
  ai: 'Автоматизация с ИИ',
  training: 'Обучение команды работе с ИИ',
  personal: 'Личный ИИ-помощник',
  catalog: 'Услуги и форматы'
};
const pageAnchors = {
  goals: 'home', founder: 'home', projects: 'home', exercise: 'education',
  cases: 'ai', practice: 'training', example: 'personal', calculator: 'ai'
};
const aliases = {business:'ai', agents:'ai', plans:'personal', work:'projects', directions:'home', experience:'founder'};
const serviceTitles = {
  consulting: 'С чем нужна помощь?',
  education: 'Выберите навык',
  ai: 'С какого этапа начать?',
  training: 'Форматы и стоимость',
  personal: 'Варианты и цены',
  catalog: 'Услуги и форматы'
};
const questions = {
  home: [
    ['Что подготовить к первому разговору?', 'Один недавний случай. Например, три отдела согласовывали заказ неделю и не успели к сроку. Расскажите, кто участвовал и что вы хотели бы изменить. Имена клиентов и файлы можно оставить у себя.'],
    ['Как понять, нужен тренинг или консалтинг?', 'Если продавец вправе согласовать условия, но теряется при просьбе о скидке, полезна практика переговоров. Если он ждёт подписи директора по каждой сделке, начнём с порядка согласования.'],
    ['Кто будет работать с нами?', 'Евгений Галай ведёт переговоры с заказчиком, проводит сессии и тренинги. В корпоративных проектах GALAY AI за разработку и технический запуск отвечает Денис Елшин.'],
    ['Как узнать стоимость и сроки?', 'Для консалтинга Евгений уточнит задачу и объём участия. Для обучения понадобятся состав группы, город и даты. После этого вы получите предложение. Цены на стандартные форматы GALAY AI есть в каталоге.']
  ],
  consulting: [
    ['Сколько стоит проект?', 'Стоимость зависит от числа процессов и подразделений, доступности данных и роли Евгения. Объём, сроки, полномочия и бюджет согласуем до начала работы.'],
    ['Можно ограничиться диагностикой?', 'Да. Например, по итогам аудита продаж вы получите карту потерь и правила разбора сделок. Внедрять изменения сможет ваш руководитель отдела.'],
    ['Как проверить результат?', 'До старта выбираем показатель. Для поставки это может быть срок от заявки до заказа, для продаж — доля предложений, после которых назначили встречу. Через согласованный срок проверяем его повторно.']
  ],
  education: [
    ['Как подобрать программу и узнать цену?', 'Укажите число участников, их роли, город или онлайн-формат и желаемые даты. Добавьте пример разговора, который сейчас не получается. Евгений предложит программу и рассчитает стоимость для компании.'],
    ['Можно разобрать наши ситуации?', 'Да. Выберите один-два примера без имён клиентов и закрытых данных. На занятии участники отработают разговор, получат обратную связь и попробуют ещё раз.'],
    ['Как руководителю проверить результат?', 'Заранее выберите наблюдаемое действие. Например, при просьбе о скидке продавец уточняет причину и предлагает встречное условие. После обучения разберите звонок по тем же критериям.']
  ],
  ai: [
    ['Обязательно начинать с аудита?', 'Если вы уже выбрали операцию и знаете, как выглядит правильный результат, можно сразу обсудить пилот. Аудит помогает сравнить несколько вариантов.'],
    ['Какие данные понадобятся?', 'Для первого разговора достаточно описать процесс. Для пилота подготовьте обезличенные примеры и назначьте сотрудника, который проверит результаты. Способ передачи и доступы согласуем отдельно.'],
    ['Что будет, если пилот не даст экономии?', 'Сверим скорость и качество с ручной работой, включая исправление ошибок. По итогам вы решите, запускать решение, изменить задачу или остановиться на пилоте.']
  ],
  training: [
    ['В группе больше 12 человек. Как быть?', 'Напишите, сколько участников и чем они занимаются. Евгений предложит состав групп, продолжительность и стоимость.'],
    ['Что взять на практикум?', 'Выберите материалы, которые разрешено использовать на обучении. Подойдёт обезличенное письмо, отчёт или шаблон предложения.']
  ],
  personal: [
    ['Чем отличаются пять сценариев и три задачи?', 'В формате «ИИ для работы» вы сами запускаете пять сценариев. Личный помощник подключается к сервисам и выполняет до трёх задач по расписанию.'],
    ['Нужно оплачивать подписку отдельно?', 'В три пакета настройки включён первый месяц подписки на один выбранный сервис. Дальше вы продлеваете её самостоятельно. На консультации можно подобрать подходящий вариант.'],
    ['Кто управляет доступами?', 'Аккаунты остаются у вас. В начале вы выбираете, какие источники открыть и какие действия помощник выполняет только с вашего подтверждения.']
  ]
};
const briefs = {
  home: ['С чего начнём?', 'Расскажите Евгению, что произошло и что вы хотите изменить. Он свяжется с вами, чтобы уточнить детали и предложить первый шаг.'],
  consulting: ['Какое решение вы откладываете?', 'Опишите ситуацию, между какими вариантами вы выбираете и что мешает договориться.'],
  education: ['Чему научить команду?', 'Напишите, сколько будет участников, где и когда планируете тренинг и что сотрудники должны уметь после него.'],
  ai: ['Что занимает ваше время?', 'Назовите одну ручную операцию. Как часто её повторяют, сколько времени тратят и кто проверяет результат?'],
  training: ['Что команда делает вручную?', 'Напишите, сколько человек в отделе и какие рабочие примеры вы хотите разобрать.'],
  personal: ['Что поручить помощнику?', 'Приведите пример задачи и расскажите, в каких приложениях вы работаете.']
};
let currentPage = '';
let currentFilter = 'all';
const aiPages = ['ai', 'training', 'personal'];

function sourceFor(page) {
  if (page === 'training') return 'education';
  if (page === 'ai' || page === 'personal') return 'ai';
  if (page === 'consulting') return 'consult';
  return page === 'education' ? 'education' : 'home';
}
function setContact(link, topic, source) {
  const url = new URL('contact.html', site);
  url.searchParams.set('from', source);
  url.searchParams.set('topic', topic);
  link.href = url.href;

  link.rel = 'noopener';
}
function refreshContacts() {
  const active = byId('list').querySelectorAll('details[open]:not([hidden])');
  const topic = ['home','catalog'].includes(currentPage) ? 'Задача для GALAY ADVISORY' : pageTitles[currentPage];
  for (const id of ['main-contact','closing-contact']) {
    const link = byId(id);
    setContact(link,topic,sourceFor(currentPage));
    if (active.length === 1) link.href = active[0].querySelector('.button').href;
  }
}
function extraLink([label,path]) {
  const target = path.startsWith('#') ? 'href="' + path + '"' :
    'href="' + site + path + '"';
  return '<a class="text-action" ' + target + '>' + label + arrow + '</a>';
}
function showGoals() {
  const container = byId('options');
  container.style.setProperty('--row-end',goals.length + 1);
  goals.forEach(([label, question, choices], index) => {
    const button = document.createElement('button');
    const panel = document.createElement('div');
    button.type = 'button';
    button.className = 'option';
    panel.className = 'offer';
    panel.id = 'answer-' + index;
    button.setAttribute('aria-controls',panel.id);
    button.innerHTML = '<span class="option-title">' + label + '</span><span class="arrow" aria-hidden="true"></span>';
    panel.innerHTML = '<h3>' + question + '</h3>';
    for (const [id, problem] of choices) {
      const choice = document.createElement('a');
      choice.href = '#' + id;
      const title = services[id]?.title || groups[id];
      choice.innerHTML = '<span>' + problem + '</span><strong>' + title + arrow + '</strong>';
      panel.append(choice);
    }
    container.append(button, panel);
    button.addEventListener('click', () => {
      const collapse = smallScreen.matches && !panel.hidden;
      openGoal(collapse ? null : button);
      if (smallScreen.matches) button.scrollIntoView({block:'nearest'});
    });
  });
  openGoal(smallScreen.matches ? null : container.querySelector('button'));
}
function openGoal(button) {
  for (const row of document.querySelectorAll('.option')) {
    row.setAttribute('aria-expanded',row === button);
    row.nextElementSibling.hidden = row !== button;
  }
}
smallScreen.addEventListener('change', () => {
  if (!smallScreen.matches && !document.querySelector('.option[aria-expanded=true]')) {
    openGoal(document.querySelector('.option'));
  }
});

function renderService(id) {
  const data = services[id];
  const entry = document.createElement('details');
  entry.id = id;
  entry.className = 'service';
  const label = data.brand || '';
  const price = data.price || 'По запросу';
  const fee = data.group === 'education' ? 'Цена зависит от формата и числа участников. Укажите город, даты и состав группы.' :
    'Объём работ, сроки и стоимость согласуем до старта.';
  const detailLabel = data.group === 'education' ? 'Полная программа' : 'Подробнее об услуге';
  entry.innerHTML = `
    <summary>
      <span class="service-main"><strong>${data.title}</strong><small>${label}</small></span>
      <span class="task">${data.task}</span>
      <span class="price">${price}</span>
    </summary>
    <div class="detail">
      <div><h3>Как работаем</h3><p>${data.work}</p></div>
      <div><h3>Что получите</h3><p>${data.result}</p></div>
      <div class="service-actions">
        <a class="button black">${data.group === 'education' ? 'Запросить программу и цену' : 'Получить предложение'} ${arrow}</a>
        ${extraLink([detailLabel,data.url])}
        ${data.tool ? extraLink(data.tool) : ''}
      </div>
      ${!data.price || id === 'audit' ? '<p class="helper">' + fee + '</p>' : ''}
    </div>`;
  setContact(entry.querySelector('.button'),[data.title,data.brand].filter(Boolean).join(' · '),sourceFor(data.group));
  return entry;
}
function normalize(value) {
  return value.toLowerCase().replace(/ё/g,'е').replace(/[^a-zа-я0-9]+/g,' ').trim();
}
// Короткие слова вроде «ИИ» ищем целиком. Для длинных допускаем изменение окончания.
function matchesSearch(data, query) {
  const words = normalize([
    groups[data.group], data.title, data.brand, data.task, data.tags,
    aiPages.includes(data.group) ? 'ии ai искусственный интеллект' : '',
    data.group === 'education' ? 'обучение тренинг курсы семинар' : ''
  ].join(' ')).split(' ');
  return query.every(word => {
    if (word.length <= 2) return words.includes(word);
    const prefix = word.length > 4 ? word.replace(/(ами|ями|ому|ого|ение|ения|ией|ах|ях|ов|ый|ая|ые|ой|ом|ам|ую|ть|а|и|ы|у|е|я)$/,'') : word;
    return words.some(candidate => candidate.startsWith(prefix));
  });
}
function selectSkill(filter) {
  for (const button of byId('skills').querySelectorAll('button')) {
    button.setAttribute('aria-pressed',button.dataset.skill === filter);
  }
  const selected = filter.split(' ');
  for (const service of byId('list').children) {
    service.hidden = filter !== 'all' && !selected.includes(service.id);
  }
  refreshContacts();
}
function renderList() {
  const list = byId('list');
  list.replaceChildren();
  const catalog = currentPage === 'catalog';
  const query = catalog ? normalize(byId('search').value).split(' ').filter(word => word && !['я','мы','нам','мне','хочу','хотим','нужно','надо','как','для','по','в','на','и'].includes(word))
    .map(word => /^(обучиться|научиться|обучить)$/.test(word) ? 'обучение' : word) : [];
  let count = 0;
  let previousGroup;
  for (const [id,data] of Object.entries(services)) {
    if (catalog) {
      const direction = aiPages.includes(data.group) ? 'ai' : data.group;
      if (currentFilter !== 'all' && direction !== currentFilter) continue;
      if (!matchesSearch(data,query)) continue;
      if (data.group !== previousGroup) {
        const heading = document.createElement('h3');
        heading.className = 'eyebrow';
        heading.textContent = groups[data.group];
        list.append(heading);
        previousGroup = data.group;
      }
    } else if (data.group !== currentPage) continue;
    list.append(renderService(id));
    count++;
  }
  if (currentPage === 'education') selectSkill('all');
  if (catalog) {
    refreshContacts();
    byId('count').textContent = count ? 'Найдено услуг — ' + count : 'Совпадений нет. Попробуйте другое слово или расскажите Евгению о задаче.';
    if (!count) list.innerHTML = '<div class="actions"><button class="plain" id="reset-search">Сбросить поиск</button><a class="text-action" href="#contact">Связаться с Евгением ' + arrow + '</a></div>';
  }
}
function filterBy(group) {
  currentFilter = group;
  for (const button of byId('filters').children) {
    button.setAttribute('aria-pressed',button.dataset.group === group);
  }
  renderList();
}
function setupSearch() {
  for (const [id,name] of Object.entries({all:'Все',consulting:'Консалтинг',education:'Обучение',ai:'Решения с ИИ'})) {
    const button = document.createElement('button');
    button.type = 'button';
    button.dataset.group = id;
    button.textContent = name;
    button.addEventListener('click',() => filterBy(id));
    byId('filters').append(button);
  }
  byId('search').addEventListener('input',renderList);
  byId('skills').addEventListener('click',event => {
    const button = event.target.closest('button');
    if (button) selectSkill(button.dataset.skill);
  });
  byId('list').addEventListener('click',event => {
    if (event.target.id !== 'reset-search') return;
    byId('search').value = '';
    filterBy('all');
    byId('search').focus();
  });
}

function renderPage(page) {
  if (currentPage === page) return;
  currentPage = page;
  document.title = page === 'home' ? 'GALAY ADVISORY — управленческий консалтинг под ключ' : pageTitles[page] + ' · GALAY ADVISORY';
  for (const section of document.querySelectorAll('[data-page]')) {
    section.hidden = !section.dataset.page.split(' ').includes(page);
  }
  const mainPage = aiPages.includes(page) ? 'ai' : page;
  for (const link of document.querySelectorAll('.modes a, .ai-nav a')) {
    const active = link.closest('.modes') ? mainPage : page;
    if (link.hash === '#' + active) link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  }
  byId('to-top').href = '#' + page;
  byId('listing-title').textContent = serviceTitles[page] || '';
  if (page === 'catalog') {
    filterBy(currentFilter);
  } else renderList();
  const faq = questions[page] || [];
  byId('faq').hidden = !faq.length;
  byId('questions').innerHTML = faq.map(([title,text]) => '<details><summary>' + title + '</summary><p>' + text + '</p></details>').join('');
  const [title,brief] = briefs[page] || briefs.home;
  byId('outro').textContent = title;
  byId('brief').textContent = brief;
  refreshContacts();
}

function showStory(data) {
  const body = byId('story-body');
  body.innerHTML = `<p class="eyebrow">${data.tag}</p>
    <h2 id="story-title">${data.title}</h2><p>${data.lead}</p>
    ${data.parts.map(([title,text]) => '<h3>' + title + '</h3><p>' + text + '</p>').join('')}
    <div class="actions"><a class="button red">Обсудить задачу ${arrow}</a>${extraLink(data.link)}</div>`;
  setContact(body.querySelector('.button'),data.topic,data.source || 'ai');
}
function route() {
  const key = location.hash.slice(1);
  const target = Object.hasOwn(aliases,key) ? aliases[key] : key;
  const isStory = Object.hasOwn(stories,target);
  const modal = isStory ? byId('story') : target === 'calculator' ? byId('calculator') : null;
  document.querySelectorAll('dialog[open]').forEach(dialog => {
    if (dialog !== modal) dialog.close();
  });
  if (modal) {
    if (!currentPage) renderPage(stories[target]?.source ? 'home' : 'ai');
    if (isStory) showStory(stories[target]);
    if (!modal.open) modal.showModal();
    modal.scrollTop = 0;
    modal.querySelector('.close').focus({preventScroll:true});
    return;
  }
  const service = Object.hasOwn(services,target) ? services[target] : null;
  const isPage = Object.hasOwn(pageTitles,target);
  let page = 'home';
  if (isPage) page = target;
  else if (service) page = service.group;
  else if (Object.hasOwn(pageAnchors,target)) page = pageAnchors[target];
  else if (['main','contact','services','faq'].includes(target)) page = currentPage || 'home';
  renderPage(page);
  if (service) {
    if (byId(target).hidden) selectSkill('all');
    byId(target).open = true;
  }
  const section = !isPage && target ? byId(target) : null;
  if (section && !section.hidden && !section.closest('[hidden]')) {
    section.scrollIntoView({block:'start'});
    if (service) section.querySelector('summary').focus({preventScroll:true});
  } else {
    window.scrollTo(0,0);
    if (page === 'catalog') byId('search').focus({preventScroll:true});
  }
}

function closeDialog(dialog) {
  dialog.close();
  if (history.state?.overlay) {
    history.back();
  } else {
    history.replaceState(null,'','#' + currentPage);
  }
}
function setupNavigation() {
  const toggle = document.querySelector('.menu-toggle');
  const menu = byId('mobile-menu');
  function setMenu(open) {
    menu.hidden = !open;
    toggle.setAttribute('aria-expanded',String(open));
  }
  toggle.addEventListener('click',() => setMenu(menu.hidden));
  document.addEventListener('keydown',event => {
    if (event.key === 'Escape' && !menu.hidden) {
      setMenu(false);
      toggle.focus();
    }
  });
  for (const dialog of document.querySelectorAll('dialog')) {
    dialog.querySelector('.close').addEventListener('click',() => closeDialog(dialog));
    dialog.addEventListener('cancel',event => {
      event.preventDefault();
      closeDialog(dialog);
    });
    dialog.addEventListener('click',event => {
      if (event.target === dialog) closeDialog(dialog);
    });
  }
  document.addEventListener('click',event => {
    if (!toggle.contains(event.target)) setMenu(false);
    const link = event.target.closest('a[href^="#"]');
    if (!link || event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
    event.preventDefault();
    const id = link.hash.slice(1);
    const overlay = Object.hasOwn(stories,id) || id === 'calculator';
    if (id === 'catalog') {
      byId('search').value = '';
      currentFilter = 'all';
      if (currentPage === 'catalog') filterBy('all');
    }
    if (location.hash !== link.hash) {
      history.replaceState({...history.state,scroll:window.scrollY},'');
      history.pushState({overlay},'',link.hash);
    }
    route();
  });
  window.addEventListener('popstate',event => {
    route();
    if (typeof event.state?.scroll === 'number') window.scrollTo(0,event.state.scroll);
  });
  history.scrollRestoration = 'manual';
}

const numberFormat = new Intl.NumberFormat('ru-RU',{maximumFractionDigits:2});
function calculate() {
  const form = byId('costs');
  const showMoney = byId('economy').open;
  const fields = Array.from(form.querySelectorAll('input')).slice(0,showMoney ? 6 : 3);
  const valid = fields.every(input => input.validity.valid);
  const heading = byId('hours');
  const note = byId('payback');
  note.textContent = '';
  byId('caveat').hidden = true;
  if (!valid) {
    heading.textContent = 'Проверьте выделенные поля';
    return;
  }
  const [count,before,after,hour,setup,running] = fields.map(input => input.valueAsNumber);
  const hours = count * (before - after) / 60;
  const amount = Math.abs(hours) < 0.01 ? 'менее 0,01' : numberFormat.format(Math.abs(hours));
  heading.textContent = hours === 0 ? 'Время не изменится' :
    (hours > 0 ? 'Освободится ' : 'Понадобится ещё ') + amount + ' ч в месяц';
  if (!showMoney) return;
  const net = hours * hour - running;
  if (net <= 0) {
    note.textContent = 'При этих условиях экономия времени не покроет затраты.';
    return;
  }
  const months = Math.ceil(setup / net);
  note.textContent = 'За вычетом расходов — ' + numberFormat.format(net) + ' BYN в месяц. ' +
    (setup ? 'Расчётная окупаемость — ' + numberFormat.format(months) + ' мес.' : 'Разовых затрат нет.');
  byId('caveat').hidden = false;
}

showGoals();
setupSearch();
setupNavigation();
byId('list').addEventListener('toggle',refreshContacts,true);
byId('costs').addEventListener('submit',event => event.preventDefault());
byId('costs').addEventListener('input',calculate);
byId('costs').addEventListener('reset',() => requestAnimationFrame(calculate));
byId('economy').addEventListener('toggle',calculate);
const calcContact = document.querySelector('#calculator [data-topic]');
setContact(calcContact,calcContact.dataset.topic,'ai');
calculate();
route();
