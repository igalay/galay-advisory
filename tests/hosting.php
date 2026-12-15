<?php
require $argv[1];
function check($ok){if(!$ok)throw new Exception('Check failed');}
$kb=knowledge();check(count($kb['pages'])===49);
$n=0;
foreach($kb['faq'] as $question=>$matches){
    foreach($matches as $key=>$expected){
        $context=$key;
        check(consult($question,$context)===$expected);$n++;
    }
}
check($n===71);
$context='';
check(str_contains(consult('Стоимость персональной консультации по ИИ',$context),'600 BYN в час'));
$page='';
check(str_contains(consult('Проекты',$page),'ALTERINI') && $page==='projects.html');
check(str_contains(consult('Расскажи про Alterini',$page),'торговую марку') && $page==='alterini.html');
check(str_contains(consult('Ресторанный бизнес',$page),'втрое') && $page==='restaurant.html');
check(str_contains(consult('Кейс про отчёт',$page),'сводк') && $page==='report.html');
$page='';
echo consult('хочу обучиться менеджменту',$page)."\n";
check($page==='programs/menedzher4k/index.html');
check(str_contains(consult('Сколько стоит?',$page),'формата'));
check(str_contains(consult('Календарь',$page),'корпоративного обучения'));
check(str_contains(consult('Нужна стратегическая сессия',$page),'приоритеты') && $page==='strategy.html');
check(str_contains(consult('Финансовый контроль',$page),'управленческий') && $page==='finance.html');
$db=storage();$out=[];
$send=static function($id,$text,$kb)use(&$out){$out[]=[$id,$text];};
$messages=['/start','Обучение','NEGO','Оставить заявку','NEGO в городе Минск','@example_user','Подтверждаю отправку'];
foreach($messages as $i=>$text){
    $update=['update_id'=>$i,'message'=>['chat'=>['type'=>'private','id'=>123],'text'=>$text]];
    receiveUpdate($update,['chat_id'=>'45','token'=>'demo'],$db,$send);
    receiveUpdate($update,['chat_id'=>'45','token'=>'demo'],$db,$send);
}
check(count($out)===8);
check($out[6][0]==='45' && str_contains($out[6][1],'@example_user'));
check(!str_contains($db->querySingle('SELECT data FROM dialogues'),'example_user'));
echo "49 pages, 71 answers, courses, prices, dates and once-only forward OK\n";

function sayToBot(array &$state,string $input):string {
    [$answer,$keyboard]=dialog($input,$state,static function(){throw new Exception('Unexpected forward');});
    check(mb_strlen($answer)<3000 && count($keyboard)>0);
    return $answer;
}
check(count($kb['services'])===21);
foreach($kb['services'] as $id=>$item){
    $state=[];
    check(str_contains(sayToBot($state,$item['title']),'https://igalay.com/#'.$id));
    $price=sayToBot($state,'А сколько стоит?');
    check($state['service']===$id);
    if(str_contains($item['price']??'','BYN'))check(str_contains($price,$item['price']));
    else check(!str_contains($price,'BYN'));
    sayToBot($state,'Оставить заявку');
    sayToBot($state,'Обсудим на следующей неделе');
    check(str_contains(sayToBot($state,'@example_user'),$item['title']));
    sayToBot($state,'Отмена');
    check(!isset($state['contact']));
}
foreach($kb['goals'] as [$goal,$question,$options]){
    foreach($options as [$key,$problem]){
        $state=[];
        sayToBot($state,'Подобрать решение');
        check(str_contains(sayToBot($state,$goal),$question));
        sayToBot($state,$problem);
        check(($state['service']??null)===$key || isset($state['options']) && in_array($key,['education','training','personal']));
    }
}
foreach([
 'хочу обучиться менеджменту|лучше ставить задачи'=>'manager',
 'хочу обучиться менеджменту|дать самостоятельность'=>'executive',
 'GALAY AI|для себя|настроить на телефоне'=>'basic',
 'хочу обучить 5 сотрудников ИИ'=>'team',
 'ИИ для команды|10 человек'=>'practicum',
 'CRM теряет сделки'=>'sales',
 'тренинг по продажам'=>'selling',
 'продавцы дают скидки'=>'nego',
 'хочу внедрить управленческий учет'=>'finance',
 'Деньги застряли на складе'=>'inventory',
 'нужна стратегическая сессия'=>'strategy',
 'Автоматизировать отчеты'=>'pilot',
 'Что автоматизировать в компании'=>'audit',
 'пилот готов, нужна интеграция'=>'launch',
 'Сколько стоит личная консультация по ИИ'=>'consultation',
 'ИИ для себя|нужны шаблоны писем'=>'lux',
 'ИИ для себя|хочу помощника по расписанию'=>'first',
 'хочу обучить команду сервису'=>'service',
 'как давать обратную связь'=>'feedback',
 'новые идеи для продукта'=>'creative',
 'нужен временный директор'=>'interim'
] as $conversation=>$id){
    $state=[];
    foreach(explode('|',$conversation) as $line)$reply=sayToBot($state,$line);
    if(($state['service']??null)!==$id)throw new Exception($conversation.': '.$reply);
}
$state=[];
sayToBot($state,'ИИ для команды');
sayToBot($state,'а если нас 15?');
check(!str_contains(sayToBot($state,'Стоимость'),'7 990'));
echo "21 services, 18 choices, requests, natural queries and oversized team OK\n";

$state=[];
check(str_starts_with(sayToBot($state,'/start'),'Платон — ваш ИИндивидуальный помощник'));
foreach([
 'Прайс'=>'7 990 BYN за группу до 12 человек',
 'Какие у вас цены?'=>'600 BYN в час',
 'Сколько стоит консультация?'=>'600 BYN в час',
 'Сколько стоит Старт с ИИ?'=>'990 BYN',
 'Цена ИИ для работы'=>'1 590 BYN',
 'Почём личный ИИ-помощник?'=>'3 990 BYN',
 'Цена старта для команды по ИИ на 5 человек'=>'4 990 BYN',
 'ИИ для команды|А сколько стоит?'=>'4 990 BYN за группу',
 'Сколько стоит практикум для 10 человек?'=>'7 990 BYN',
 'Обучение ИИ для 19 человек|А по цене?'=>'отдельно',
 'Продажи это sex|А офлайн можно?'=>'очно и онлайн',
 'Цена тренинга по продажам'=>'всей группы',
 'Сколько стоит стратегическая сессия?'=>'подготовки',
 'Хочу обучить 10 сотрудников ИИ|Сколько будет стоить?'=>'7 990 BYN',
 'Внедрение ИИ цена'=>'источники данных',
 'Сколько стоит консалтинг?'=>'объёма работ'
] as $dialogue=>$expected){
    $state=[];
    foreach(explode('|',$dialogue) as $line)$reply=sayToBot($state,$line);
    if(!str_contains($reply,$expected))throw new Exception($dialogue.' => '.$reply);
}
echo "Pricing conversations OK\n";
