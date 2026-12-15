<?php
define('GALAY_TEST',true);
require $argv[1];
$a=['name'=>'Тест','reply'=>'@test_user','task'=>'Программа','topic'=>'Заявка','consent'=>'yes'];
if(!str_contains(message($a),'Программа'))throw new Exception();
foreach(['reply'=>'123','consent'=>'','name'=>[], 'task'=>' ', 'website'=>'spam','topic'=>"A\nB"] as $k=>$v) {
    try {message([$k=>$v]+$a);throw new Exception($k);}
    catch (InvalidArgumentException $e) {}
}
$db=new SQLite3(':memory:');
for($i=0;$i<6;$i++)if(available($db,'a')!==($i<5))throw new Exception('limit');
if(!available($db,'b'))throw new Exception('ip');
echo "Message, consent, validation and rate limits OK\n";
