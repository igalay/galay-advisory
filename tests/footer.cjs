const {chromium,webkit}=require('playwright');
const fs=require('node:fs'), assert=require('node:assert/strict');
(async()=>{
 const b=process.argv.includes('--webkit')?await webkit.launch():await chromium.launch({channel:'chrome'});
 try{
  const p=await b.newPage();
  await p.route('**/*',r=>{
   const url=new URL(r.request().url());
   return url.origin==='https://preview.invalid'?r.fulfill({path:'dist'+url.pathname}):r.abort();
  });
  const pages=fs.readdirSync('dist',{recursive:true}).filter(s=>s.endsWith('.html')&&s!=='404.html');
  let cases=0;
  for(const path of pages){
   await p.goto('https://preview.invalid/'+path);
   await p.evaluate(()=>document.fonts.ready);
   const footer=p.locator('footer.company-footer');
   assert.equal(await footer.locator('.company-intro p').innerText(),'Управленческий консалтинг, корпоративное обучение, внедрение ИИ для бизнеса.',path);
   assert.equal(await footer.locator('a.company-pdf[download]').evaluate(a=>new URL(a.href).pathname),'/assets/galay-advisory.pdf',path);
   assert.equal(await footer.locator('.credit a').getAttribute('href'),'https://ai.igalay.com/',path);
   assert.equal(await footer.locator('[rel=privacy-policy]').evaluate(a=>new URL(a.href).pathname),'/privacy.html',path);
   for(const width of [1440,1024,961,960,801,768,390,320]){
    await p.setViewportSize({width,height:800});
    const result=await footer.evaluate(f=>{
      const boxes=[...f.querySelectorAll('.footer-bottom .wrapper>*')].map(el=>{
        const range=document.createRange();
        range.selectNodeContents(el.firstChild);
        const rect=range.getBoundingClientRect();
        return [rect.x,rect.y,rect.height,el.getBoundingClientRect().height];
      });
      return {boxes,overflow:f.scrollWidth-f.clientWidth};
    });
    const {boxes,overflow}=result;
    assert.equal(boxes.length,3,path);
    const axis=width>800?1:0;
    assert.ok(overflow<=1&&boxes.every(t=>Math.abs(t[axis]-boxes[0][axis])<1 && t[3]<49),JSON.stringify([width,path,result]));
    cases++;
   }
  }
  console.log(cases,'footer layout checks OK');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
