<?php
// Self-contained receiver for the existing PHP host. Build with hosting/build_bot.py.
declare(strict_types=1);
ini_set('display_errors','0');
date_default_timezone_set('Europe/Minsk');

function knowledge(): array {
    static $kb;
    return $kb ??= json_decode(<<<'DOCUMENTS'
__KNOWLEDGE__
DOCUMENTS
    ,true,512,JSON_THROW_ON_ERROR);
}

function telegram(array $cfg,string $method,array $args=[]): array {
    $ch=curl_init('https://api.telegram.org/bot'.$cfg['token'].'/'.$method);
    curl_setopt_array($ch,[CURLOPT_RETURNTRANSFER=>true,CURLOPT_CONNECTTIMEOUT=>4,CURLOPT_TIMEOUT=>8,
        CURLOPT_POST=>true,CURLOPT_HTTPHEADER=>['Content-Type: application/json'],
        CURLOPT_POSTFIELDS=>json_encode($args,JSON_THROW_ON_ERROR)]);
    $data=json_decode((string)curl_exec($ch),true);
    if(empty($data['ok']) || curl_getinfo($ch,CURLINFO_RESPONSE_CODE)!==200)throw new RuntimeException('Telegram unavailable');
    return $data;
}

function normalized(string $s): string {
    return trim(preg_replace('~[^а-яa-z0-9]+~u',' ',str_replace('ё','е',mb_strtolower($s))));
}

function words(string $q): array {
    $terms=[];
    foreach(explode(' ',normalized($q)) as $w){
        if(mb_strlen($w)<4 || in_array($w,['хочу','могу','можно','нужно','меня','сколько','хотел','какой','ваши','какие','есть','подскажите'],true))continue;
        $terms[mb_substr($w,0,5)]=1;
    }
    return $terms;
}

function schedule(string $path): string {
    $kb=knowledge();
    $dates=$kb['dates'];
    $file=dirname(__DIR__).'/igalay.com/assets/dates.js';
    if(is_readable($file) && filesize($file)<200000){
        $src=trim(file_get_contents($file));
        if(preg_match('~^window\.GALAY_DATES\s*=\s*(\[.*\]);?$~s',$src,$m)){
            $items=json_decode($m[1],true);
            if(is_array($items))$dates=$items;
        }
    }
    $lines=[];
    foreach($dates as $e){
        $course='programs/'.($e['program']??'').'/index.html';
        if(($e['status']??'')==='draft'||($e['start']??'')<date('Y-m-d')||(str_starts_with($path,'programs/')&&$path!==$course))continue;
        $name=$kb['pages'][$course]['title']??($e['name']??'Тренинг');
        $when=date('d.m.Y',strtotime($e['start']));
        if(!empty($e['end'])&&$e['end']!==$e['start'])$when.=' – '.date('d.m.Y',strtotime($e['end']));
        $lines[$e['start'].($e['time']??'') . count($lines)]=implode(' · ',array_filter([$name,$when,$e['place'],$e['time']??'',($e['status']??'')==='wait'?'Лист ожидания':'Набор открыт']));
    }
    ksort($lines);
    return $lines?implode("\n",array_slice($lines,0,6)):"Ближайшие даты пока не объявлены. Можно заказать корпоративное обучение.";
}

function consult(string $value,string &$page): string {
    $kb=knowledge();$q=normalized($value);$pages=$kb['pages'];
    $has=static fn(string $pattern)=>preg_match('~'.$pattern.'~u',$q)===1;
    if($has('^(start|help|привет|меню|здравствуйте|добрый день|начать|reset)( |$)') && count(explode(' ',$q))<=2){
        $page='';
        return 'Здравствуйте! Я Платон, помощник Евгения Галая. Помогу выбрать тренинг, обсудить задачу для консалтинга или найти применение ИИ в вашей работе. С чего начнём?';
    }
    if(isset($kb['faq'][$q])){
        $matches=$kb['faq'][$q];$page=isset($matches[$page])?$page:array_key_first($matches);
        return $matches[$page];
    }
    if($has('контакт|позвонить|телефон|как связаться'))return 'Евгений Галай · +375 29 692 0617. Можно также нажать «Оставить заявку» прямо здесь.';
    if($has('стратег|стратсесси')){
        $page='strategy.html';
        return 'На стратегической сессии Евгений поможет руководителям выбрать приоритеты и договориться, кто за что отвечает и в какие сроки. Какое решение вы хотите принять и кто будет участвовать?';
    }
    $course='';
    foreach($kb['routes'] as $slug=>$pattern)if($has($pattern)){$course="programs/$slug/index.html";break;}
    if($has('менеджмент|учиться управлять|управлени[еяю] людьми'))$course='programs/menedzher4k/index.html';
    $ai=$has('(^| )(ии|ai)( |$)|нейросет|chatgpt|автоматизац');
    if($has('календар|ближайш|расписан|когда (старт|набор|будет|тренинг)|открыт.{1,5}групп|(^| )дат[ыау]( |$)')){
        $page=$course?:($q==='календарь'?'education.html':$page);
        return schedule($page);
    }
    $path='';
    if($has('альтерини|alterini|этикетк'))$path='alterini.html';
    elseif($has('отчет') && ($has('кейс|проект|управленческ') || $page==='projects.html'))$path='report.html';
    elseif($ai || (str_starts_with($page,'ai') && $has('для себя|для команды|для компании'))){
        $path=match(true){
            $has('аудит')=>'audit.html',$has('пилот')=>'pilot.html',
            $has('команд|компани|сотрудник|отдел|бизнес')=>'ai/business.html',
            $has('для себя|личн|одному|помощник')=>'ai/personal.html',
            $has('обучен|научиться')=>'learn.html',default=>'ai.html'};
    } elseif($course)$path=$course;
    else $path=match(true){
        $has('запас|закуп|склад|оборотн')=>'inventory.html',
        $has('временн.{0,6}руковод|интерим')=>'interim.html',
        $has('тренинг|обучен|семинар|программ[ыау]|учиться')=>'education.html',
        $has('продаж|сделк|воронк')=>'sales.html',
        $has('консалт|консультац|бизнес')=>'consult.html',
        $has('проект|кейс')=>'projects.html',
        $has('евгени|о компании')=>'about.html',
        $has('свод.{0,20}отчет|отчетност')=>'report.html',
        $has('жалуют|грубят')=>'programs/iskrennij-servis/index.html',
        $has('сотрудник.{0,20}ошибк|критик')=>'programs/feedback/index.html',
        default=>''};
    if($has('сколько стоит|стоимост|(^| )цен[аыуе]|тариф|прайс|почем ')){
        $page=$path?:$page;
        if($page==='ai.html')return 'Уточните, выбираете для себя или для команды?';
        if(!empty($pages[$page]['prices']) && !(str_starts_with($page,'programs/')&&$has('команд|корпоратив|компани')))
            return $pages[$page]['title']."\n".implode("\n",$pages[$page]['prices'])."\n\nДля уточнения условий нажмите «Оставить заявку».";
        return 'Стоимость зависит от формата и задачи. Какая программа вас интересует и сколько человек будет участвовать?';
    }
    if($has('корпоратив|для компании|с коллегами')&&str_starts_with($course?:$page,'programs/')){
        $page=$course?:$page;
        return 'Для команды можно заказать отдельный тренинг. В заявке укажите город, число участников и задачу, которую хотите отработать.';
    }
    $terms=words($q);$best=0;$reply='';$match='';
    foreach($kb['faq'] as $question=>$choices){
        $w=words($question);$hits=count(array_intersect_key($terms,$w));
        if($hits<2 && !($hits===1&&count($w)===1))continue;
        $score=$hits/max(1,count($w))+(isset($choices[$page])?0.12:0);
        if($score>$best){$best=$score;$match=isset($choices[$page])?$page:array_key_first($choices);$reply=$choices[$match];}
    }
    if($best>=0.67){$page=$match;return $reply;}
    if(!$path){
        $best=1;
        foreach($pages as $key=>$item){
            $n=count(array_intersect_key($terms,words($item['title'])));
            if($n>$best){$best=$n;$path=$key;}
        }
    }
    if($path && !empty($pages[$path]['body'])){
        $page=$path;
        $link=str_starts_with($page,'ai/')?"\nhttps://ai.igalay.com/".substr($page,3):'';
        return $pages[$page]['body'].$link;
    }
    return 'Расскажите, пожалуйста, какой результат нужен и для кого. Если хотите обсудить задачу с Евгением лично, нажмите «Оставить заявку».';
}

function dialog(string $value,array &$state,callable $forward): array {
    $menu=[['Консалтинг','Обучение','GALAY AI'],['Календарь','Оставить заявку']];
    $cancel=[['Отмена']];
    $confirm='Подтверждаю отправку';
    $controls=[[$confirm],['Изменить заявку','Отмена']];
    $q=normalized($value);
    $state['page']??='';
    if(in_array($q,['отмена','cancel','start','reset','меню'],true)){
        $active=isset($state['step']);$state=['page'=>''];
        return [$active?'Черновик удалён. Заявка не отправлена.':consult('start',$state['page']),$menu];
    }
    if(in_array($q,['оставить заявку','изменить заявку','request','записаться','хочу записаться'],true)){
        $state=['page'=>$state['page'],'step'=>'task'];
        return ['Опишите задачу одним сообщением. Для тренинга укажите название, дату и число участников. Не присылайте конфиденциальные сведения или чужие контакты.',$cancel];
    }
    if(!isset($state['step'])){
        if($value===$confirm)return ['Нет активной заявки. Выберите «Оставить заявку».',$menu];
        return [consult($value,$state['page']),$menu];
    }
    if($state['step']==='task'){
        if(mb_strlen($value)<5 || mb_strlen($value)>1000 || $value===$confirm)return ['Опишите задачу в пределах 5–1000 символов.',$cancel];
        $state['task']=$value;$state['step']='contact';
        return ['Как с вами связаться? Напишите свой @username в Telegram, телефон или email.',$cancel];
    }
    if($state['step']==='contact'){
        if(mb_strlen($value)>254 || !(filter_var($value,FILTER_VALIDATE_EMAIL)||preg_match('~^@[a-zA-Z][a-zA-Z0-9_]{4,31}$~D',$value)||
            (preg_match('~^\+?[0-9 ()-]+$~D',$value)&&preg_match('~^[0-9]{7,15}$~D',preg_replace('~\D~','',$value)))))
            return ['Проверьте контакт. Подойдёт @username, телефон с кодом страны или email.',$cancel];
        $state['contact']=$value;$state['step']='confirm';
    }
    $summary=$state['task']."\n\nКонтакт для ответа — ".$state['contact'];
    if($state['page'])$summary.="\nРаздел — ".knowledge()['pages'][$state['page']]['title'];
    if($value!==$confirm)return ["Проверьте заявку\n\n".$summary."\n\nПодтверждая отправку, вы соглашаетесь передать эти данные Евгению через Telegram для ответа по заявке. https://ai.igalay.com/privacy.html",$controls];
    try{$forward("Заявка через Платона\n\n".$summary);}
    catch(Throwable $e){return ['Не удалось подтвердить отправку. Уточните статус по номеру +375 29 692 0617. Повтор может создать копию.',$controls];}
    $state=['page'=>$state['page']];
    return ['Отправлено Евгению. Участие и дату нужно согласовать отдельно.',$menu];
}

function secretFor(array $cfg): string {
    return hash_hmac('sha256','igalay.com/platon/webhook-v1',$cfg['token']);
}

function storage(): SQLite3 {
    umask(0077);
    $db=new SQLite3(dirname(__DIR__).'/.galay-platon-v1.sqlite');
    $db->enableExceptions(true);
    $db->busyTimeout(4500);
    $db->exec('CREATE TABLE IF NOT EXISTS dialogues (id TEXT PRIMARY KEY, updated INTEGER, data TEXT);
               CREATE TABLE IF NOT EXISTS received (id INTEGER PRIMARY KEY, time INTEGER, chat TEXT);
               CREATE INDEX IF NOT EXISTS received_time ON received(time)');
    return $db;
}

function receiveUpdate(array $update,array $cfg,SQLite3 $db,callable $send): void {
    $msg=$update['message']??[];$id=$update['update_id']??null;$chat=$msg['chat']['id']??null;
    if(!is_int($id)||!is_int($chat)||$chat<=0||($msg['chat']['type']??'')!=='private'||!empty($msg['from']['is_bot']))return;
    $text=is_string($msg['text']??null)?trim($msg['text']):'';
    $key=hash_hmac('sha256',(string)$chat,$cfg['token']);
    $now=time();
    $db->exec('BEGIN IMMEDIATE');
    $db->exec('DELETE FROM dialogues WHERE updated < '.($now-1800).'; DELETE FROM received WHERE time < '.($now-86400));
    if($db->querySingle("SELECT 1 FROM received WHERE id=$id")||
       $db->querySingle("SELECT count(*) FROM received WHERE chat='$key' AND time>".($now-60))>=20){
        $db->exec('COMMIT');return;
    }
    $state=json_decode((string)$db->querySingle("SELECT data FROM dialogues WHERE id='$key'"),true)?:[];
    $db->exec("INSERT INTO received VALUES($id,$now,'$key')");
    if(!$text || mb_strlen($text)>1200){
        $reply='Отправьте текстовое сообщение длиной до 1200 символов.';$keys=[['Меню']];
    }else{
        [$reply,$keys]=dialog($text,$state,static function($body)use($send,$cfg){$send((string)$cfg['chat_id'],$body,null);});
    }
    $stmt=$db->prepare('INSERT OR REPLACE INTO dialogues VALUES(:key,:ts,:data)');
    $stmt->bindValue(':key',$key);$stmt->bindValue(':ts',$now,SQLITE3_INTEGER);
    $stmt->bindValue(':data',json_encode($state,JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE));
    $stmt->execute();
    $db->exec('COMMIT');
    $send((string)$chat,mb_substr($reply,0,3000),['keyboard'=>$keys,'resize_keyboard'=>true]);
}

function serveBot(): void {
    header('Cache-Control: no-store');
    header('X-Robots-Tag: noindex, nofollow');
    if($_SERVER['REQUEST_METHOD']!=='POST'){http_response_code(404);return;}
    $cfg=require __DIR__.'/galay-ai-telegram.php';
    if(empty($cfg['token'])||empty($cfg['chat_id'])||!hash_equals(secretFor($cfg),$_SERVER['HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN']??'')){
        http_response_code(403);return;
    }
    if((int)($_SERVER['CONTENT_LENGTH']??0)>65536){http_response_code(413);return;}
    $update=json_decode(file_get_contents('php://input'),true);
    if(!is_array($update)){http_response_code(400);return;}
    receiveUpdate($update,$cfg,storage(),static function($id,$text,$keys)use($cfg){
        $payload=['chat_id'=>$id,'text'=>$text,'link_preview_options'=>['is_disabled'=>true]];
        if($keys)$payload['reply_markup']=$keys;
        $result=telegram($cfg,'sendMessage',$payload);
        if((string)($result['result']['chat']['id']??'')!==$id)throw new RuntimeException('Unexpected recipient');
    });
    echo 'ok';
}
if(realpath($_SERVER['SCRIPT_FILENAME']??'')===__FILE__)serveBot();
