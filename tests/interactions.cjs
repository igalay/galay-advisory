const {chromium,webkit}=require('playwright');
const fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{
  const b=process.argv.includes('--webkit')?await webkit.launch():await chromium.launch({channel:'chrome'});
  try{
    const p=await b.newPage({viewport:{width:320,height:750}});
    const base='https://preview.invalid/';
    await p.route('**/*',r=>{
      const url=new URL(r.request().url());
      return url.origin+'/'===base?r.fulfill({path:'dist'+url.pathname}):r.abort();
    });
    p.setDefaultTimeout(4500);
    const errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    const files=fs.readdirSync('dist',{recursive:true}).filter(f=>f.endsWith('.html')&&f!=='404.html');
    let total=0;
    for(const file of files){
      await p.goto(base+file);
      const issues=await p.evaluate(async()=>{
        await document.fonts.ready;
        const links=[...document.links];
        const broken=links.filter(a=>a.pathname.endsWith('/contact.html') && !location.pathname.endsWith('/contact.html') && !new URL(a.href).searchParams.get('topic'));
        return {bad:broken.map(a=>a.textContent),bot:links.some(a=>a.href==='https://t.me/galayaibot'),forms:links.filter(a=>a.pathname.endsWith('/contact.html')).length};
      });
      assert.ok(issues.bot,file);
      assert.deepEqual(issues.bad,[],file);
      total+=issues.forms;
      await p.click('.menu-toggle');
      assert.ok(await p.isVisible('#main-nav'),file);
      assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),file);
      await p.keyboard.press('Escape');
      assert.ok(await p.locator('.menu-toggle').evaluate(el=>el===document.activeElement && el.ariaExpanded==='false'),file);
    }
    console.log(files.length,'menus and Telegram links,',total,'contact links');
    for (const reducedMotion of ['no-preference','reduce']){
      await p.emulateMedia({reducedMotion});
      await p.goto(base+'index.html');
      const normal=reducedMotion==='no-preference';
      assert.equal(await p.locator('.signature').evaluate(el=>getComputedStyle(el,'::after').animationName),normal?'write-accent':'none');
      await p.click('.menu-toggle');
      assert.equal(await p.locator('#main-nav').evaluate(el=>getComputedStyle(el).animationName),normal?'appear':'none');
      await p.setViewportSize({width:1280,height:840});
      await p.waitForSelector('.menu-toggle[aria-expanded=false]',{state:'attached'});
      await p.setViewportSize({width:390,height:844});
      assert.ok(await p.isHidden('#main-nav'));
      await p.goto(base+'ai/index.html');
      const dots=p.locator('.dots button');
      assert.ok(await dots.count()>1);
      for(const dot of await dots.all()){
        await dot.click();
        assert.equal(await dot.getAttribute('aria-current'),'true');
        assert.equal(await p.locator('.slide:visible').count(),1);
      }
      const tabs=p.locator('[data-tabs] [role=tab]');
      assert.ok(await tabs.count()>1);
      await tabs.first().focus();await p.keyboard.press('ArrowRight');
      assert.equal(await tabs.nth(1).getAttribute('aria-selected'),'true');
      assert.equal(await p.locator('[role=tabpanel]:visible').count(),1);
      await p.goto(base+'contact.html');
      assert(await p.locator('.ask-platon strong').isVisible());
      assert.equal(await p.getAttribute('.ask-platon a','href'),'https://t.me/galayaibot');
      await p.fill('#name','Тест');await p.fill('#reply','@example_user');await p.fill('#task','Проверка');
      await p.check('[name=consent]');await p.click('[type=submit]');
      assert.ok(await p.isVisible('#backup'));
      assert.match(await p.inputValue('#draft'),/Проверка/);
      assert.equal(await p.locator('#backup').evaluate(el=>getComputedStyle(el).animationName),normal?'appear':'none');
      await p.fill('#task','Изменено');
      assert.ok(await p.isHidden('#backup'));
      console.log(reducedMotion,'OK');
    }
    assert.deepEqual(errors,[]);
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
