// Execute against an offline build. Browser dependency versions are in QA.md.
const {chromium,webkit}=require('playwright');
const fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{
  const browser=process.argv.includes('--webkit') ? await webkit.launch() : await chromium.launch({channel:'chrome'});
  const page=await browser.newPage();
  const base=process.argv.includes('--webkit')?'https://preview.invalid/':'file://'+process.cwd()+'/dist/';
  if (base.startsWith('https')) await page.route('**/*',r=>{
    const url=new URL(r.request().url());
    if(url.origin+'/'!==base)return r.abort();
    return r.fulfill({path:'dist'+url.pathname});
  });
  const pages=fs.readdirSync('dist',{recursive:true}).filter(f=>f.endsWith('.html'));
  const errors=[];
  page.on('pageerror',e=>errors.push([page.url(),e.message]));
  const widths=[1440,1024,768,390,320];
  for (const width of widths){
    await page.setViewportSize({width,height:900});
    for (const path of pages){
      await page.goto(base+path);
      const issues=await page.evaluate(async()=>{
        const images=[...document.images];
        for (const i of images) i.loading='eager';
        await Promise.allSettled(images.map(i=>i.decode()));
        await document.fonts.ready;
        const result=images.filter(i=>!i.naturalWidth).map(i=>i.src);
        if (document.documentElement.scrollWidth>innerWidth+1) result.push('overflow');
        if (document.querySelectorAll('h1').length!==1) result.push('h1');
        return result;
      });
      if (issues.length) errors.push([width,path,issues]);
      if ([1440,390].includes(width)){
        await page.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
        const violations=await page.evaluate(async()=> (await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','best-practice']}})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)]));
        if (violations.length) errors.push([width,path,violations]);
      }
    }
    console.log(width,pages.length,'pages tested');
  }
  await browser.close();
  assert.deepEqual(errors,[]);
})().catch(e=>{console.error(e);process.exit(1)});
