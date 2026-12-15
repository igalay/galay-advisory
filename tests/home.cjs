const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
  const browser=process.argv.includes('--webkit')?await webkit.launch():await chromium.launch({channel:'chrome'});
  try{
    for (const javaScriptEnabled of [true,false]){
      const p=await browser.newPage({javaScriptEnabled,reducedMotion:'reduce'});
      p.setDefaultTimeout(4000);
      const base='https://preview.invalid/';
      const errors=[];
      p.on('pageerror',e=>errors.push(e.message));
      await p.route('**/*',r=>{
        const url=new URL(r.request().url());
        return url.origin+'/'===base?r.fulfill({path:'dist'+url.pathname}):r.abort();
      });
      for(const width of javaScriptEnabled?[390,1440,320,768,820,1024]:[768]){
        await p.setViewportSize({width,height:800});
        await p.goto(base+'index.html');
        if(!javaScriptEnabled){
          assert.equal(await p.locator('.advice:visible').count(),6);
          continue;
        }
        await p.locator('.cover a[href="#goals"]').click();
        const buttons=p.locator('#goals button');
        assert.equal(await buttons.count(),6);
        for(let i=0;i<6;i++){
          const b=buttons.nth(i);
          if(i%2)await b.press('Enter');else await b.click();
          const panel=p.locator('.advice:visible');
          assert.equal(await panel.count(),1);
          assert.equal(await panel.getAttribute('id'),await b.getAttribute('aria-controls'));
          assert.equal(await panel.locator('li a strong').count(),3);
          assert.equal(await panel.locator('h4').innerText(),'Подходящие услуги');
          if(i===4 && [390,1440].includes(width)){
            for(const [j,name] of ['Стратегическая сессия','Сравнение стратегий роста','Сопровождение стратегии'].entries()){
              await panel.locator('li a').nth(j).click();
              await p.locator('[data-topic="'+name+'"]').first().click();
              assert.equal(await p.inputValue('#topic'),name);
              await p.goBack();
              await p.goBack();
              await p.waitForSelector('#answer-strategy:visible');
            }
          }
          assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
          const topic=await panel.locator('.button').getAttribute('data-topic');
          assert.ok((await b.innerText()).includes(topic));
          await panel.locator('.button').click();
          assert.equal(await p.locator('#inquiry-form [name=topic]').inputValue(),topic);
          await p.goBack();
          await p.waitForSelector('.advice:visible');
          assert.equal(await b.getAttribute('aria-expanded'),'true');
        }
        if(width<=800){
          await buttons.last().press('Space');
          assert.equal(await p.locator('.advice:visible').count(),0);
        }
        assert.deepEqual(errors,[]);
        console.log(width,'OK');
      }
      await p.close();
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
