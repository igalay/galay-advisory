<?php
// Run once from the private release directory on the account. No web access.
if(PHP_SAPI!=='cli')exit;
chdir(__DIR__);
ini_set('display_errors','0');
$base=dirname(__DIR__);
$live=$base.'/igalay.com';
$old=__DIR__.'/previous-wordpress';
$next=__DIR__.'/public';
if(file_exists($old)||!is_dir($next)||!is_file($live.'/wp-config.php')||!is_file($live.'/wp-admin/index.php'))exit(1);
$lock=fopen(__DIR__.'/publish.lock','c');
if(!$lock||!flock($lock,LOCK_EX|LOCK_NB))exit(1);
function stopRelease(string $stage):never{
    file_put_contents(__DIR__.'/STOP-'.$stage.'.txt',$stage);
    exit(1);
}
if(!is_file($live.'/wp-includes/version.php')||is_link($live)||realpath($live)!==$live)stopRelease('source');
$files=json_decode(file_get_contents('sha256.json'),true,512,JSON_THROW_ON_ERROR);
if(count($files)<170)stopRelease('manifest');
foreach($files as $name=>$hash){
    if(!is_file($next.'/'.$name)||is_link($next.'/'.$name)||hash_file('sha256',$next.'/'.$name)!==$hash)stopRelease('integrity');
}
foreach(new RecursiveIteratorIterator(new RecursiveDirectoryIterator($next,FilesystemIterator::SKIP_DOTS)) as $file){
    if($file->isLink()||!isset($files[substr($file->getPathname(),strlen($next)+1)]))stopRelease('extra');
}
foreach(['curl','sqlite3','mbstring'] as $ext)if(!extension_loaded($ext))stopRelease('php-'.$ext);
$cfg=require $base.'/ai.igalay.com/galay-ai-telegram.php';
if(empty($cfg['token'])||empty($cfg['chat_id']))stopRelease('telegram');
unset($cfg);
$carry=[];
foreach(scandir($live) as $name){
    if(in_array($name,['.','..','.gitignore','.htaccess','index.php','xmlrpc.php','readme.html','license.txt','wp-admin','wp-content','wp-includes'],true)
        ||preg_match('/^(?:wp-[a-z-]+[.]php|[.]htaccess .*)$/D',$name))continue;
    if(file_exists($next.'/'.$name))stopRelease('conflict');
    $carry[]=$name;
}
foreach(['msl60','aparton-erp-demo','razbory','yandex_a46e14d9e140eae7.html'] as $n)if(!in_array($n,$carry,true))stopRelease('missing');
file_put_contents('kept.json',json_encode($carry,JSON_THROW_ON_ERROR));
if(!rename($live,$old))stopRelease('move');
if(!rename($next,$live)){
    rename($old,$live);
    stopRelease('activate');
}
$moved=[];
foreach($carry as $name){
    if(!rename($old.'/'.$name,$live.'/'.$name)){
        foreach(array_reverse($moved) as $item)rename($live.'/'.$item,$old.'/'.$item);
        rename($live,$next);
        rename($old,$live);
        stopRelease('restore');
    }
    $moved[]=$name;
}
file_put_contents('PUBLISHED.txt',gmdate('c').' '.count($files).' verified');
