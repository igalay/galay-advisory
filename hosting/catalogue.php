<?php
function mainKeys(): array {
    return [['Подобрать решение','Все услуги'],['Консалтинг','Обучение','GALAY AI'],['Проекты','Оставить заявку']];
}
function serviceName(string $id): string {
    $s=knowledge()['services'][$id];
    return $s['title'].(isset($s['brand'])?' · '.$s['brand']:'');
}
function nextQuestion(string $id): string {
    return match($id){
        'strategy'=>'Какое решение должны принять участники сессии и кто будет за столом?',
        'finance'=>'Что важнее увидеть первым — прибыль каждого направления или хватит ли денег на ближайшие платежи?',
        'inventory'=>'Какой товар занимает больше всего места и на сколько недель хватает остатка?',
        'sales'=>'На каком этапе чаще пропадает клиент — после первого разговора или после предложения?',
        'interim'=>'Какой проект нужно взять под управление и к какому сроку?',
        'audit'=>'Какие операции занимают у отдела больше всего времени?',
        'pilot'=>'Как сейчас выполняют эту задачу и что важнее проверить — точность или скорость?',
        'launch'=>'Какие системы нужно связать и что уже проверили на пилоте?',
        'consultation','first','basic','lux'=>'Какую задачу хотите разобрать первой?',
        'team','practicum'=>'Сколько человек в команде и какие задачи хотите отработать?',
        default=>'Кого нужно обучить и какую ситуацию из работы команды стоит разобрать?'
    };
}
function choices(array &$state,string $text,array $options): array {
    $state=['page'=>'','options'=>$options];
    $keys=array_chunk(array_keys($options),2);
    $keys[]=['Меню','Оставить заявку'];
    return [$text,$keys];
}
function costFor(string $id,?int $size=null): string {
    $s=knowledge()['services'][$id];
    if($s['group']==='training'){
        if($size>12)return 'Для группы больше 12 человек стоимость рассчитывается отдельно.';
        if($size>6 && $id==='team')return 'Старт рассчитан на группу до 6 человек. Для вашей группы доступен практикум — '.costFor('practicum',$size);
        return $s['price'].' за группу до '.($id==='team'?6:12).' человек';
    }
    if(isset($s['price']) && $s['price']!=='По запросу')return $s['price'];
    return match($s['group']){
        'education'=>'Стоимость корпоративного обучения рассчитываем для всей группы. Учитываем формат, число участников и место проведения.',
        'ai'=>'Для расчёта проекта нужны описание процесса, источники данных и системы, с которыми будет работать ИИ.',
        default=>match($id){
            'strategy'=>'Стоимость сессии зависит от подготовки, продолжительности и числа участников.',
            'interim'=>'Стоимость зависит от срока проекта и объёма полномочий руководителя.',
            default=>'Стоимость рассчитываем индивидуально с учётом объёма анализа и участия во внедрении.'
        }
    };
}
function priceMenu(array &$state,array $groups): array {
    $lines=[];
    foreach(['consultation','basic','lux','first','team','practicum'] as $id)
        $lines[]=serviceName($id).' — '.costFor($id);
    return choices($state,"GALAY AI\n".implode("\n",$lines)."\n\nКорпоративные тренинги, консалтинг и внедрение ИИ рассчитываем индивидуально. Какое направление вас интересует?", $groups);
}
function groupList(array &$state,string $group,string $intro): array {
    $opts=[];$lines=[];
    foreach(knowledge()['services'] as $id=>$s){
        if(!in_array($s['group'],explode(' ',$group),true))continue;
        $opts[$s['title']]=$id;
        $lines[]=serviceName($id).(isset($s['price'])?' — '.($s['price']==='По запросу'?'по запросу':costFor($id)):'');
    }
    return choices($state,$intro."\n\n".implode("\n",$lines)."\n\nВыберите услугу кнопкой ниже или опишите задачу.",$opts);
}
function offer(array &$state,string $id,bool $price=false,?int $size=null): array {
    $s=knowledge()['services'][$id];
    $state=['page'=>$s['page'],'service'=>$id];
    if($size && $s['group']==='training')$state['size']=$size;
    $cost=costFor($id,$size);
    if($id==='selling' && !$price)$cost.="\nПроводим очно и онлайн. Онлайн-программа рассчитана на 24 часа.";
    $body=$price?$cost:$s['work']."\n\n".$s['result']."\n\n".$cost;
    $ask=nextQuestion($id);
    if($size && in_array($s['group'],['education','training'],true))$ask='Какую рабочую задачу должна научиться решать группа?';
    if($price && $s['group']==='education')$ask=$size?'В каком городе и когда планируете обучение?':'Сколько человек планируете обучить и в каком формате?';
    if($price && $id==='strategy')$ask='Сколько руководителей примут участие и какое решение нужно принять?';
    if(!$price && $id==='finance')$body="Поможем настроить управленческий учёт. ".$body;
    return [serviceName($id)."\n".$body."\nhttps://igalay.com/#".$id."\n\n".$ask,
        [['Стоимость','Подробнее'],['Оставить заявку','Меню']]];
}
function recommend(string $value,array &$state): array {
    $kb=knowledge();$q=normalized($value);
    $has=static fn($re)=>preg_match('~'.$re.'~u',$q)===1;
    $last=$state['service']??'';
    $opts=$state['options']??[];
    $pick='';
    foreach($opts as $label=>$key)if(normalized($label)===$q)$pick=$key;
    if(preg_match('~^[0-9]+$~D',$q) && !isset($opts['Старт для команды']))$pick=array_values($opts)[(int)$q-1]??'';
    foreach($kb['services'] as $id=>$s){
        if($q===normalized($s['title']) || $q===normalized($s['task']) || (isset($s['brand'])&&$q===normalized(explode(' · ',$s['brand'])[0])))$pick=$id;
    }
    foreach($kb['goals'] as $i=>[$goal,$question,$items]){
        if(normalized($goal)===$q)$pick='goal'.$i;
        foreach($items as [$id,$problem])if(normalized($problem)===$q)$pick=$id;
    }
    if(isset($kb['services'][$pick]))return offer($state,$pick);
    if(str_starts_with($pick,'goal')){
        [, $question,$items]=$kb['goals'][(int)substr($pick,4)];
        return choices($state,$question."\n\n".implode("\n",array_column($items,1)),array_column($items,0,1));
    }
    if($has('^(подобрать решение|помоги выбрать|не знаю|с чего начать|подбор)$'))
        return choices($state,'Что хотите изменить в бизнесе? Выберите задачу или опишите ситуацию своими словами.',array_combine(array_column($kb['goals'],0),array_map(fn($n)=>'goal'.$n,array_keys($kb['goals']))));
    $groups=['Консалтинг'=>'consulting','Обучение'=>'education','Автоматизация'=>'ai','ИИ для команды'=>'training','ИИ для себя'=>'personal'];
    if($has('^(спасибо|благодарю|спасибо большое)$'))return ['Пожалуйста! Если захотите обсудить детали с Евгением, нажмите «Оставить заявку».',mainKeys()];
    $price=$has('сколько|стоимост|стоит|стоят|(?:^| )цен[аыуе]?(?: |$)|тариф|почем|бюджет|прайс|расценк|во что обойд|во сколько обойд|скока|оплатить') && !$has('сколько (дней|часов|занятий|длится|времени|человек|участников)|защит.{0,5}цен|стоит ли');
    if($has('^(прайс лист|все цены|общий прайс|ваши цены|покажи прайс)$'))return priceMenu($state,$groups);
    if($price && $has('^(а |и |ну |подскажите |скажите )?(сколько|сколько это|сколько это стоит|сколько стоит|сколько будет стоить|сколько денег|сколько в рублях|цена|цены|по цене|что по цене|стоимость|какая цена|какие цены|почем|прайс|тарифы|расценки|какая стоимость|сколько с меня|сколько надо заплатить|сколько будет|ценник)$')){
        if($last)return offer($state,$last,true,$state['size']??null);
        if(in_array('training',$opts,true))return priceMenu($state,$groups);
        if(in_array('team',$opts,true))return groupList($state,'training','Стоимость обучения ИИ для команды. Сколько человек будет в группе?');
        if(in_array('basic',$opts,true))return groupList($state,'personal','Стоимость персональных услуг по ИИ.');
        if(in_array('strategy',$opts,true))return groupList($state,'consulting','Рассчитываем стоимость по объёму работ. Какая задача у компании?');
        if(in_array('nego',$opts,true))return groupList($state,'education',costFor('nego'));
        if(in_array('audit',$opts,true))return groupList($state,'ai',costFor('audit'));
        if(!$opts)return priceMenu($state,$groups);
    }
    if($has('^(все услуги|каталог)$') || !$last && $has('^(каталог|все услуги|что вы делаете|услуги|что умеешь|прайс|цены)$'))
        return choices($state,"В каталоге 21 услуга. Что вам интересно?\nhttps://igalay.com/#catalog",$groups);
    foreach($groups as $label=>$g)if(normalized($label)===$q)$pick=$g;
    if($pick==='training')return groupList($state,'training','Старт — до 6 участников, практикум — до 12. Напишите число участников, например «8 человек».');
    if($pick)return groupList($state,$pick,$pick==='education'?'Корпоративные программы для команд. Даты согласуем с компанией.':'Выберите подходящий формат.');
    if($has('контакт|позвонить|^телефон$|номер телефона|как связаться|кейс|^проекты$|альтерини|alterini|ресторанн|^о компании$|^расписание|ближайш|открыт.{0,8}групп|^календарь$|^дат[ыа]$') || isset($kb['faq'][$q])){
        $page=$state['page'];$text=consult($value,$page);
        if($page!==$state['page'])$state=['page'=>$page];
        return [$text,mainKeys()];
    }

    $ai=$has('(?:^| )(ии|ai|gpt)(?: |$)|нейросет|чатгпт|chatgpt|автоматиз|искусственн.{1,5}интеллект');
    $learn=$has('науч|обуч|тренинг|курс|практикум|семинар|воркшоп');
    $size=preg_match('~(?:^| )(\d{1,4}) *(?:чел|сотруд|участ|менедж|руковод|нас|$)~u',$q,$m)?(int)$m[1]:null;
    if($price && $last && $has('^(а |и )?(сколько стоит|сколько будет стоить|стоимость|цена|почем|сколько выйдет) (этот тренинг|этот курс|эта услуга|эта программа|за группу|за человека|для нас|для команды|с человека|такой проект)$')){
        if($has('за человека|с человека') && in_array($last,['team','practicum'],true))return offer($state,$last,true,$state['size']??null);
        if(!$ai && !in_array($last,['basic','consultation','first','lux'],true))return offer($state,$last,true,$state['size']??null);
    }
    if($price){
        foreach($kb['services'] as $key=>$item){
            $names=[$item['title']];
            if(isset($item['brand']))$names[]=explode(' · ',$item['brand'])[0];
            foreach($names as $name)if(str_contains(' '.$q.' ',' '.normalized($name).' '))
                return offer($state,$key,true,$size??($last===$key?($state['size']??null):null));
        }
        if($has('консультац|час с евгени|час евгени')&&!$has('консалтинг|стратег|финанс|управленческ|продаж|закуп'))return offer($state,'consultation',true);
        if($has('практикум'))return offer($state,'practicum',true,$size);
        if($has('обучен|тренинг|семинар')&&!$ai&&!$has('по |продаж|сервис|переговор|менеджмент|руководител|управлен|обратн|делегир'))return groupList($state,'education',costFor('nego'));
        if($ai && $has('внедр|автоматизац')&&!$learn)return offer($state,'launch',true);
        if($ai && !$learn && $has('^(а )?(сколько стоит|цены на|стоимость) (galay )?(ии|ai)$'))return priceMenu($state,$groups);
    }
    if($last==='selling' && $has('очно|офлайн|оффлайн|онлайн|формат')&&!$ai&&!$has('нейросет|переговор|сервис|другой тренинг'))return offer($state,'selling',$price,$size);
    $training=in_array('team',$opts,true)||in_array($last,['team','practicum'],true);
    $private=in_array('basic',$opts,true)||in_array($last,['basic','first','lux','consultation'],true);
    if(in_array('manager',$opts,true) && count($opts)===2){
        if($has('ставить|задач|онлайн|планир|перв|начинающ'))return offer($state,'manager',$price);
        if($has('решени|самостоятель|втор|контрол|опытн'))return offer($state,'executive',$price);
        if($price)return choices($state,'Обе программы рассчитываются для компании по формату и составу группы. Выберите программу для заявки.',$opts);
    }
    if($has('^(сколько стоит|стоимость|цена|подробнее|что входит|что получу|какая цена|а сколько стоит)$') && $last)
        return offer($state,$last,$price,$size);
    if($ai && $learn && $size)return offer($state,$size<=6?'team':'practicum',$price,$size);
    $id=match(true){
        $has('личн.{1,6}консультац|персональн.{1,6}консультац|консультац.{1,8}(личн|по ии)')||(($ai||$private)&&$has('консультац|разов.{1,5}вопрос'))=>'consultation',
        $has('стратег|стратсесси|приоритет.{0,15}партнер')=>'strategy',
        $has('кассов|управленческ.{1,6}учет|ддс|платежн.{1,6}календар|финанс|денег нет|нет денег|денег не хватает|не хватает денег|платить нечем|куда уходят деньги|прибыль.{0,15}направлен')=>'finance',
        $has('запас|склад|закуп|залежал|оборачиваем|больш.{1,6}парти')&&!$has('переговор')=>'inventory',
        $has('временн.{0,10}(директор|руковод)|интерим|некому руковод|взять управление')=>'interim',
        $has('практикум')&&($ai||$training)=>'practicum',
        $training&&$size=>($size<=6?'team':'practicum'),
        $has('пилот.{0,15}(готов|прош|успеш)|пилот уже есть|внедрение и передача|интеграц|подключить к crm|запустить в работу')=>'launch',
        $has('пилот|прототип|сверка документ|автоматиз.{0,25}(отчет|документ|заявк)|отчет.{0,25}вручную')=>'pilot',
        $has('аудит.{0,8}(ии|ai)|диагностик.{0,10}процесс|что автоматиз|ручн.{1,5}работ|что выгодно автоматиз')||($ai&&$has('аудит|диагност|окупаем'))=>'audit',
        ($ai||$private)&&$has('расписани|личн.{1,6}.*помощник|агент|каждое утро')=>'first',
        ($ai||$private)&&$has('шаблон|промпт|пять задач|доступный люкс')=>'lux',
        ($ai||$private)&&$has('телефон|установить|с нуля|настроить доступ')&&!$learn=>'basic',
        $has('него$|nego|переговор|скидк|торгуют|защита цены')=>'nego',
        $has('жалоб|сервис|грубят|претензи|недовольн.{1,6}клиент')=>'service',
        $has('feedback|фидб|обратн.{1,6}связ|сотрудник.{0,16}ошибк')=>'feedback',
        $has('креатив|creative|иде[июй].{0,12}продукт')=>'creative',
        $has('executive|экзекьютив|мотивац|самостоятельн.{0,10}решен|полномочи|все на мне')=>'executive',
        $has('менеджер ?4|делегир|постановк.{1,6}задач|переделыва|ставить задач')=>'manager',
        $has('возражен|продажи это|я подумаю')||($learn&&$has('продаж|продавц'))=>'selling',
        !$ai&&$has('продаж|воронк|теря.{0,8}клиент|заявк.{0,10}пропад|сделк')=>'sales',
        default=>''
    };
    if($id)return offer($state,$id,$price,$size);
    if($price && !$last && !$ai && !$learn && !$training && !$private && !$has('консалт|менеджмент|руководител'))return priceMenu($state,$groups);
    if($has('менеджмент|управля.{0,12}(людьми|команд)|управлени.{0,8}(людьми|команд)|обуч.{0,12}руководител'))
        return choices($state,"Для руководителей есть две корпоративные программы.\n\nМЕНЕДЖЕР4К — 14 онлайн-занятий. Как ставить задачи и проверять результат без переделок.\n\nEXECUTIVE4K — 3 дня. Как передать часть решений команде и сохранить контроль.\n\nЧто сейчас сложнее?",['Ставить задачи'=>'manager','Дать самостоятельность'=>'executive']);
    if($has('^для себя$') && (isset($opts['Ставить задачи']) || str_starts_with($state['page'],'programs/'))){
        return ['Сейчас тренинги проводим для корпоративных команд. Открытого набора нет. Если хотите обсудить свою ситуацию с Евгением, опишите её в заявке.',[['Оставить заявку','Меню']]];
    }
    if($ai||in_array('ai',$opts,true)||($training&&$has('для себя'))||($private&&$has('для команды'))){
        if($has('для себя|лично|индивидуал|один|самому'))return groupList($state,'personal','Что нужно лично вам?');
        if($learn||$has('для команды')){
            if($size)return offer($state,$size<=6?'team':'practicum',$price,$size);
            return groupList($state,'training','Сколько человек хотите обучить? Старт — до 6, практикум — до 12. Для большей группы рассчитаем отдельно.');
        }
        if($has('бизнес|внедр|компани|автоматиз|процесс|отдел'))return groupList($state,'ai','Аудит поможет выбрать процесс, пилот — проверить на ваших примерах, внедрение — подключить проверенное решение.');
        return choices($state,'Хотите автоматизировать процесс, обучить сотрудников или настроить ИИ для себя?',array_slice($groups,2));
    }
    if($learn||$has('корпоративное обучение'))return groupList($state,'education','Проводим корпоративные тренинги. Какой навык нужен команде?');
    if($has('консалтинг'))return groupList($state,'consulting','Стоимость зависит от объёма работ. Какую задачу нужно решить?');
    if($last && ($price||$has('подроб|результат|срок|формат|что получ|как проход|сколько длится|что входит')))
        return offer($state,$last,$price&&!$has('длится|времени|занятий'),$size??($state['size']??null));
    if($has('^кто (ведет|проводит|тренер)|евгени|денис')){
        return ['Евгений Галай ведёт консалтинговые проекты и корпоративное обучение. В проектах GALAY AI Евгений отвечает за бизнес-задачу и внедрение, Денис Елшин — за техническую часть. https://igalay.com/about.html',mainKeys()];
    }
    if($last && !$has('проект|евгени|денис|галай|кто ведет|о вас')){
        $tip=match($last){
            'sales'=>$has('предложен|коммерческ|после кп')?'Сравните несколько выигранных и потерянных сделок. Был ли заранее согласован следующий разговор и кто принимал решение о покупке?':'Начните с последних десяти обращений. Отметьте, где у клиента не было следующего согласованного шага. На аудите проверим эти места по CRM и переписке.',
            'finance'=>$has('прибыл|марж')?'Для начала разнесите выручку и прямые расходы по направлениям за один месяц. Общие расходы покажите отдельно. Так станет видно, какое направление покрывает расходы компании.':'Соберите остаток на сегодня, обязательные платежи и ожидаемые поступления по дням. Отдельно отметьте оплаты, дата которых ещё не подтверждена.',
            'strategy'=>'До встречи попросите каждого участника отдельно назвать главное решение и одну инициативу, от которой он готов отказаться. Расхождения станут основой повестки.',
            'inventory'=>'Для сравнения понадобятся цена обеих партий, отсрочка, скорость продаж и стоимость хранения. Можно начать с одной позиции. https://igalay.com/inventory.html#lot',
            'interim'=>'Полезно заранее определить, какие решения временный руководитель сможет принимать сам и кому передаст проект.',
            'audit','pilot','launch','first','lux','basic','consultation'=>'Возьмите один обезличенный пример и опишите, каким должен быть хороший результат. Замерьте, сколько минут сейчас уходит на работу и проверку. Это даст точку сравнения.',
            default=>'Для подготовки выберите один реальный эпизод. Что сделал сотрудник, какой результат получил и как должен поступить в следующий раз? Имена и контакты клиентов не нужны.'
        };
        return [$tip."\n\nЧтобы обсудить «".serviceName($last)."» с Евгением, нажмите «Оставить заявку». Услугу уже выбрал, детали вы сможете проверить до отправки.",[['Подробнее','Стоимость'],['Оставить заявку','Меню']]];
    }
    $page='';$reply=consult($value,$page);
    $state=['page'=>$page];
    return [$reply,mainKeys()];
}
