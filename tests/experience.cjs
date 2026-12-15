// Offline end-to-end checks for the decision tools and on-page guide.
const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
(async()=>{
  const b=process.argv.includes('--webkit')?await webkit.launch():await chromium.launch({channel:'chrome'});
  try {
    const p=await b.newPage({viewport:{width:375,height:820},reducedMotion:'reduce'});
    p.setDefaultTimeout(4000);
    const origin='https://preview.invalid/';
    const errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    await p.route('**/*',r=>{
      const u=new URL(r.request().url());
      if(u.origin+'/'!==origin||r.request().method()!=='GET'){errors.push(u.pathname);return r.abort()}
      return r.fulfill({path:'dist'+u.pathname});
    });
    const go=file=>p.goto(origin+file+'.html');
    const value=async()=> (await p.innerText('output')).replace(/\s/g,'');
    const input=(n,v)=>p.locator('.estimator input').nth(n).fill(v);
    await go('consult');
    await p.click('.platon-guide summary');
    await p.click('.platon-guide details a');
    assert.match(p.url(),/#diagnostic$/);
    const options=p.locator('#checkup select');
    for (const a of ['people','rules','ok']) for (const b of ['cash','ok']) for (const c of ['plan','ok']) {
      for (const [i,v] of [a,b,c].entries()) await options.nth(i).selectOption(v);
      await p.click('#checkup [type=submit]');
      const links=await p.locator('#diagnosis a').evaluateAll(list=>list.map(i=>i.getAttribute('href')));
      assert.equal(links.length,Math.max(1,[a,b,c].filter(x=>x!=='ok').length));
      if (b==='cash') assert.equal(links[0],'finance.html');
    }
    await p.click('#checkup [type=reset]');
    assert.equal(await p.innerText('#diagnosis'),'');
    await go('finance');
    assert.match(await value(),/400шт.*32000BYN/);
    await input(0,'12000.01');assert.match(await value(),/401шт/);
    await input(2,'80');assert.match(await value(),/непокроют/);
    await input(0,'-1');assert.match(await value(),/Проверьте/);
    await go('inventory');assert.match(await value(),/450BYN/);
    await input(4,'850');assert.match(await value(),/Потерипослерасходов—100BYN/);
    await input(4,'750');assert.match(await value(),/полностью/);
    await go('audit');assert.match(await value(),/4800BYN.*4мес/);
    await input(2,'60');assert.match(await value(),/окупаемостинет/);
    await go('education');
    for(let i=1;i<=7;i++){
      await p.selectOption('#skill',{index:i});
      assert.ok((await p.innerText('#recommend p')).length>20);
      assert.match(await p.getAttribute('#recommend a:last-child','href'),/topic=/);
    }
    await p.click('#recommend a:last-child');
    assert.match(await p.inputValue('#topic'),/Тренинг для команды/);
    await go('strategy');
    assert.equal(await p.locator('.agenda dt').count(),6);
    assert.match(await p.getAttribute('#sample a','href'),/decision.txt/);
    await p.click('.service-head a.button');
    assert.equal(await p.inputValue('#topic'),'Стратегическая сессия');
    await go('index');
    assert.equal(await p.locator('.project-grid a').count(),3);
    assert.equal(await p.locator('.spot-art').first().evaluate(i=>i.getAnimations().length),0);
    await p.click('.project-link[href="restaurant.html"]');
    assert.match(await p.innerText('main'),/втрое/);
    assert.deepEqual(errors,[]);
    console.log('Decision tools, guide, programme requests, session plan and cases OK');
  } finally {await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
