const { chromium, webkit } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
(async()=>{
 const browser = process.argv.includes('--webkit') ? await webkit.launch() : await chromium.launch({channel:'chrome'});
 try {
  const p = await browser.newPage({reducedMotion:'reduce'});
  const errors = [];
  p.on('pageerror', e=>errors.push(e.message));
  p.setDefaultTimeout(3500);
  const base='https://preview.invalid/';
  await p.route('**/*', r=>{
   const url=new URL(r.request().url());
   if(url.origin+'/'!==base) return r.abort();
   return r.fulfill({path:'dist'+url.pathname+(url.pathname.endsWith('/')?'index.html':'')});
  });
  await p.goto(base);
  assert.equal(await p.locator('.offer a').count(),18);
  for (const width of [1440,1024,781,768,390,320]) {
   await p.setViewportSize({width,height:880});
   for (const hash of ['home','catalog','consulting','education','ai','training','personal','strategy','denis','calculator']) {
    await p.evaluate(id=>{history.replaceState(null,'','#'+id);route()},hash);
    await p.evaluate(()=>document.fonts.ready);
    if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1)) errors.push([width,hash,'overflow']);
    if(hash==='catalog') assert.equal(await p.locator('.service').count(),21);
    if(hash==='strategy') assert.equal(await p.locator('#strategy[open]').count(),1);
   }
  }
  await p.goto(base+'?test=1#catalog');
  for (const href of await p.locator('.service .text-action').evaluateAll(links=>links.map(a=>a.href))){
   const u=new URL(href);
   const path='dist'+u.pathname+(u.pathname.endsWith('/')?'index.html':'');
   if(!fs.existsSync(path)||(u.hash && u.pathname!=='/' && !fs.readFileSync(path,'utf8').includes('id="'+u.hash.slice(1)+'"')))errors.push(href);
  }
  await p.fill('#search','хочу обучиться менеджменту');
  assert.equal(await p.locator('#manager').count(),1);
  await p.click('#manager strong');
  assert(p.url().includes('/programs/menedzher4k/'));
  await p.click('.card-footer .btn[data-topic]');

  assert.equal(await p.inputValue('[name=topic]'),new URL(p.url()).searchParams.get('topic'));
  for(const width of [320,375,390,430,768,781,960,970,1024,1121,1241,1440]){
   await p.setViewportSize({width,height:900});
   await p.goto(base+'?w='+width);
   await p.evaluate(()=>document.fonts.ready);
   assert.equal(await p.locator('.nav-logo,.division-logo').evaluateAll(imgs=>imgs.filter(i=>i.naturalWidth&&i.clientHeight).length),6);
   if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))errors.push([width,'overflow']);
   if(!await p.locator('.shortcuts').isVisible())await p.click('.menu-toggle');
   await p.getByRole('link',{name:'О Евгении',exact:true}).click();
   assert.equal(p.url(),base+'about.html#founder');
   assert(await p.locator('#founder').isVisible());
  }
  for(const width of [390,1440]){
   await p.setViewportSize({width,height:900});
   for(const entry of ['#education','education.html']){
    for(let i=0;i<7;i++){
     await p.goto(base+entry);
     const links=p.locator('#programs a[data-course]');
     assert.equal(await links.count(),7);
     const link=links.nth(i);
     const target=await link.evaluate(a=>a.href);
     assert(target.includes('/programs/'));
     if(target.includes('/prodazhi-eto-sex/')) assert.match(await link.innerText(),/онлайн и офлайн/i);
     assert(await link.locator('.training-open').isVisible());
     await link.locator('strong').click();
     assert.equal(p.url(),target);
     assert(await p.locator('h1').isVisible());
    }
   }
  }
  await p.goto(base+'education.html');
  await p.selectOption('#skill','nego');
  assert.match(await p.locator('#recommend a').first().innerText(),/NEGO/);
  await p.goto(base+'#nego');
  await p.waitForURL('**/programs/nego/**');
  console.log(errors);assert.deepEqual(errors,[]);
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
