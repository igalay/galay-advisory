const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const b=process.argv.includes('--webkit')?await webkit.launch():await chromium.launch({channel:'chrome'});
 try {
  const p=await b.newPage({reducedMotion:'reduce'});
  p.setDefaultTimeout(5000);
  const base='https://preview.invalid/';
  await p.route('**/*',r=>{
   const url=new URL(r.request().url());
   return url.origin+'/'===base?r.fulfill({path:'dist'+url.pathname}):r.abort();
  });
  for(const width of [375,1440]){
   await p.setViewportSize({width,height:880});
   for(const [file,count] of [['ai.html',12],['ai/index.html',7],['ai/personal.html',4],['ai/business.html',3],['finance.html',2]]){
    await p.goto(base+file);
    const buttons=p.locator('main a[data-service],main a[data-topic]');
    assert.equal(await buttons.count(),count,file);
    if(await p.locator('.solo').count()){
     assert.equal(await p.locator('.solo .price').innerText(),'600 BYN в час');
     assert.match(await p.locator('.solo .pick').getAttribute('data-service'),/600 BYN в час/);
     const center=async q=>{const box=await p.locator(q).boundingBox();return box.x+box.width/2};
     assert(Math.abs(await center('.solo .price')-await center('.solo .pick'))<1);
    }
    for(let i=0;i<count;i++){
     const cta=buttons.nth(i);
     const topic=await cta.evaluate(a=>a.dataset.service||a.dataset.topic);
     await cta.click();
     assert.equal(await p.inputValue('#topic'),topic);
     await p.goBack();
    }
   }
   await p.goto(base+'education.html');
   assert.equal(await p.locator('.team-library h3').count(),4);
   await p.goto(base+'about.html');
   assert.equal(await p.locator('#experience article').count(),7);
   console.log(width,'AI and finance forms, consultation alignment and section counts OK');
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
