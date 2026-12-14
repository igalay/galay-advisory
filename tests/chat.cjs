const {chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{
  const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:320,height:800}});
  p.setDefaultTimeout(4000);
  await p.goto('http://127.0.0.1:8769/');
  const send=async(q,expected,button=false)=>{
    const before=await p.locator('.bot').count();
    if(button)await p.getByRole('button',{name:q,exact:true}).click();
    else {await p.fill('input',q);await p.press('input','Enter')}
    await p.waitForFunction(n=>document.querySelectorAll('.bot').length>n,before);
    assert.match(await p.locator('.bot').last().innerText(),expected);
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  };
  await send('Переговоры',/NEGO/);
  await send('На цене',/скидку/);
  await send('Сколько стоит?',/1190 BYN/);
  await send('Оставить заявку',/Опишите/,true);
  await send('NEGO в Минске для отдела продаж',/связаться/);
  await send('@example_user',/Проверьте заявку/);
  await send('Подтверждаю отправку',/не отправлена/,true);
  console.log('Mobile preview, follow-up, chat request, simulated confirmation OK');
  await b.close()
})().catch(e=>{console.error(e);process.exit(1)})
