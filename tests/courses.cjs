const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const counts={creativenost:[3,11],menedzher4k:[6,38],'iskrennij-servis':[3,24],nego:[4,25],feedback:[4,30],'prodazhi-eto-sex':[3,14],executive4k:[6,43]};
(async()=>{
  const browser=process.argv.includes('--webkit')?await webkit.launch():await chromium.launch({channel:'chrome'});
  try {
    for(const javaScriptEnabled of [true,false]){
      const p=await browser.newPage({javaScriptEnabled,reducedMotion:'reduce'});
      const errors=[];
      p.on('pageerror',e=>errors.push(e.message));
      p.setDefaultTimeout(3500);
      await p.route('**/*',r=>{
        const u=new URL(r.request().url());
        return u.origin==='https://preview.invalid'?r.fulfill({path:'dist'+u.pathname}):r.abort();
      });
      for(const width of javaScriptEnabled?[320,390,768,1024,1440]:[390]){
        await p.setViewportSize({width,height:900});
        for(const [slug,[modules,points]] of Object.entries(counts)){
          const context=slug+' '+width;
          await p.goto('https://preview.invalid/programs/'+slug+'/index.html');
          await p.evaluate(()=>document.fonts.ready);
          const visible=p.locator('.plan-item-content:visible');
          assert.equal(await p.locator('.plan-item-content li').count(),points,context);
          assert.equal(await visible.count(),javaScriptEnabled?0:modules,context);
          if(!javaScriptEnabled)continue;
          const targets=await p.locator('.target-item').evaluateAll(items=>items.map(i=>{
            const r=document.createRange();
            r.selectNodeContents(i);
            const a=r.getBoundingClientRect(),b=i.getBoundingClientRect();
            return getComputedStyle(i).alignItems==='center' && Math.abs(a.top+a.bottom-b.top-b.bottom)<6;
          }));
          assert.ok(targets.length && targets.every(Boolean),context+' markers');
          const buttons=p.locator('.open-module');
          assert.equal(await buttons.count(),modules,context);
          for(const b of await buttons.all()){
            await b.click();
            assert.equal(await b.getAttribute('aria-expanded'),'true',context);
            assert.equal(await visible.count(),1,context);
            await b.press('Enter');
            assert.equal(await visible.count(),0,context);
          }
          const bulk=p.locator('.expand-plan');
          await bulk.click();
          assert.equal(await visible.count(),modules,context);
          assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),context);
          await bulk.press('Space');
          assert.equal(await visible.count(),0,context);
          assert.equal(await p.locator('#participants img[alt]:not([alt=""])').count(),17,context);
          for(const name of ['.next-client','.previous']){
            const arrow=p.locator(name);
            let clicks=0;
            while(await arrow.isEnabled() && clicks<18){
              const x=await p.locator('#participants').evaluate(i=>i.scrollLeft);
              await arrow.click();
              await p.waitForFunction(old=>Math.abs(document.querySelector('#participants').scrollLeft-old)>1,x);
              await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true)))));
              clicks++;
            }
            assert.ok(clicks>0 && clicks<18,context+' '+name);
          }
          assert.deepEqual(errors,[],context);
        }
        console.log(width,javaScriptEnabled?'interactive':'no JS','OK');
      }
      await p.close();
    }
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
