<?php
if(PHP_SAPI!=='cli')exit;
chdir(__DIR__);
$live=dirname(__DIR__).'/igalay.com';
$old=__DIR__.'/previous-wordpress';
$failed=__DIR__.'/reverted';
if(!file_exists('PUBLISHED.txt')||file_exists($failed)||!is_file($old.'/wp-config.php')||!is_file($live.'/inquiry.php'))exit(1);
$items=json_decode(file_get_contents('kept.json'),true,512,JSON_THROW_ON_ERROR);
foreach($items as $item)if(!file_exists($live.'/'.$item)||file_exists($old.'/'.$item))exit(1);
if(!rename($live,$failed))exit(1);
if(!rename($old,$live)){rename($failed,$live);exit(1);}
$moved=[];
foreach($items as $item){
    if(!rename($failed.'/'.$item,$live.'/'.$item)){
        foreach(array_reverse($moved) as $done)rename($live.'/'.$done,$failed.'/'.$done);
        rename($live,$old);
        rename($failed,$live);
        exit(1);
    }
    $moved[]=$item;
}
file_put_contents('RETURNED.txt',gmdate('c'));
