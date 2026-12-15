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
