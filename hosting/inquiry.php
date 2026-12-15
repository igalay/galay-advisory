<?php
declare(strict_types=1);
// Shared hosting adapter for the same-origin GALAY contact form.
ini_set('display_errors','0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
function finish(int $status): never {
    http_response_code($status);
    echo json_encode(['accepted'=>$status===200]);
    exit;
}
function message(array $data): string {
    if (($data['consent']??null)!=='yes' || ($data['website']??'')!=='') throw new InvalidArgumentException();
    foreach (['topic'=>120,'name'=>80,'reply'=>254,'task'=>1000] as $field=>$limit) {
        if (!is_string($data[$field]??null)) throw new InvalidArgumentException();
        $v=trim($data[$field]);
        if ($v==='' || mb_strlen($v)>$limit || preg_match($field==='task'?'/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/':'/[\x00-\x1f\x7f]/',$v)) throw new InvalidArgumentException();
        $data[$field]=$v;
    }
    $r=$data['reply'];
    if (!preg_match('/^@[A-Za-z][A-Za-z_0-9]{4,31}$/D',$r) && !preg_match('/^[^\s@]+@[^\s@]+\.[^\s@]+$/uD',$r) &&
        !(preg_match('/^\+?[0-9 ()-]+$/D',$r) && preg_match('/^[0-9]{7,15}$/D',preg_replace('/\D/','',$r)))) throw new InvalidArgumentException();
    return "Заявка с igalay.com\n\n".$data['topic']."\n\n".$data['name']."\n".$r."\n\n".$data['task'];
}
function available(SQLite3 $db,string $ip): bool {
    $db->enableExceptions(true);
    $db->busyTimeout(2500);
    $db->exec('CREATE TABLE IF NOT EXISTS attempts (k TEXT,t INTEGER)');
    $db->exec('BEGIN IMMEDIATE');
    $db->exec('DELETE FROM attempts WHERE t < '.(time()-600));
    $q=$db->prepare('SELECT count(*),coalesce(sum(k=:k),0) FROM attempts');
    $q->bindValue(':k',$ip,SQLITE3_TEXT);
    [$all,$local]=$q->execute()->fetchArray(SQLITE3_NUM);
    $q->close();
    $ok=$local<5 && $all<100;
    if ($ok) {
        $q=$db->prepare('INSERT INTO attempts VALUES (:k,:t)');
        $q->bindValue(':k',$ip,SQLITE3_TEXT);
        $q->bindValue(':t',time(),SQLITE3_INTEGER);
        $q->execute();
    }
    $db->exec('COMMIT');
    return $ok;
}
if(defined('GALAY_TEST'))return;
if (($_SERVER['REQUEST_METHOD']??'')!=='POST') finish(405);
if (($_SERVER['HTTP_ORIGIN']??'')!=='https://igalay.com') finish(403);
if (strtolower(trim(explode(';',$_SERVER['CONTENT_TYPE']??'')[0]))!=='application/json') finish(415);
if ((int)($_SERVER['CONTENT_LENGTH']??0)>16384) finish(413);
try {
    $data=json_decode(file_get_contents('php://input',false,null,0,16385),true,8,JSON_THROW_ON_ERROR);
    if (!is_array($data)) finish(400);
    $body=message($data);
} catch (Throwable $e) {finish(400);}
try {
    $base=dirname(__DIR__);
    $cfg=require $base.'/ai.igalay.com/galay-ai-telegram.php';
    if(empty($cfg['token']) || empty($cfg['chat_id']))finish(503);
    umask(0077);
    $db=new SQLite3($base.'/.igalay-inquiries.sqlite');
    if(!available($db,hash_hmac('sha256',$_SERVER['REMOTE_ADDR'],$cfg['token'])))finish(429);
    $db->close();
    $c=curl_init('https://api.telegram.org/bot'.$cfg['token'].'/sendMessage');
    curl_setopt_array($c,[CURLOPT_RETURNTRANSFER=>true,CURLOPT_CONNECTTIMEOUT=>4,CURLOPT_TIMEOUT=>12,
        CURLOPT_POST=>true,CURLOPT_HTTPHEADER=>['Content-Type: application/json'],
        CURLOPT_POSTFIELDS=>json_encode(['chat_id'=>$cfg['chat_id'],'text'=>$body,'link_preview_options'=>['is_disabled'=>true]],JSON_THROW_ON_ERROR)]);
    $sent=json_decode((string)curl_exec($c),true);
    if(curl_getinfo($c,CURLINFO_RESPONSE_CODE)!==200 || empty($sent['ok']) ||
       (string)($sent['result']['chat']['id']??'')!==(string)$cfg['chat_id'])finish(503);
    finish(200);
} catch(Throwable $e) {finish(503);}
