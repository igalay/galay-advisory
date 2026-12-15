const { chromium,webkit }=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{
 const browser=process.argv.includes('--webkit')?await webkit.launch():await chromium.launch({channel:'chrome'});
 try{
 const p=await browser.newPage({reducedMotion:'reduce'});
 const base='https://preview.invalid/';
 await p.route('**/*',r=>{
   const u=new URL(r.request().url());
   if(u.origin+'/'!==base)return r.abort();
   return r.fulfill({path:'dist'+u.pathname+(u.pathname.endsWith('/')?'index.html':'')});
 });
 p.setDefaultTimeout(3000);
 const errors=[];
 for (const width of [390,1440,320,820]){
  await p.setViewportSize({width,height:850});
  let ref;
  for(const file of ['index.html','about.html','contact.html','ai/business.html','programs/nego/index.html','strategy.html','404.html']){
   await p.goto(base+file);
   await p.evaluate(()=>document.fonts.ready);
   const metrics=await p.evaluate(()=>{
     const result=[];
     for(const sel of ['.masthead','.wordmark','.modes','.search-nav','.discuss','footer','.directory','.footer-end']){
      const el=document.querySelector(sel),r=el.getBoundingClientRect(),cs=getComputedStyle(el);
      result.push([sel,Math.round(r.left),Math.round(r.width),cs.fontFamily,cs.fontSize,cs.backgroundColor,sel==='footer'?0:r.height]);
     }
     return result;
   });
   if(file==='about.html' && process.env.SNAP)console.log(width,await p.evaluate(()=>[getComputedStyle(document.documentElement).getPropertyValue('--gutter'),document.documentElement.scrollWidth,...[...document.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,4).map(e=>[e.className,e.getBoundingClientRect().right])]));
   if(!ref)ref=metrics;
   for(const [i,row] of metrics.entries())if(row.some((v,j)=>typeof v==="number"?Math.abs(v-ref[i][j])>1:v!==ref[i][j]))errors.push([width,file,row,ref[i]]);
   if(width===390 && file==='about.html' && process.env.SNAP)await p.screenshot({path:'/tmp/galay-audit/frame23.png'});
   if(width<=960){
    await p.click('.menu-toggle');
    assert(await p.isVisible('#mobile-menu'));
    await p.keyboard.press('Escape');
    assert(!(await p.isVisible('#mobile-menu')));
   }
   if(file==='programs/nego/index.html'){
    if(await p.isVisible('.search-nav'))await p.click('.search-nav');
    else {await p.click('.menu-toggle');await p.click('#mobile-menu a[href$="#catalog"]');}
    assert.equal(await p.locator('.service').count(),21);
   }
  }
 }
 console.log(errors.length,JSON.stringify(errors.slice(0,5)));
 assert.equal(errors.length,0);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
