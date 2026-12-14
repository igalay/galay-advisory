const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome'}), p=await browser.newPage({viewport:{width:390,height:844},reducedMotion:'reduce'});
 const base='file://'+process.cwd()+'/dist/',errors=[];
 p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(3000);
 let n=0;
 for(const file of fs.readdirSync('dist',{recursive:true}).filter(x=>x.endsWith('.html'))){
   await p.goto(base+file);
   assert.equal(await p.locator('[data-calendar]:visible,[data-open-group]:visible').count(),0);
   assert(!/открыт(ая|ые|ую|ой) групп|следующий набор/i.test(await p.locator('body').innerText()));
   const result=await p.evaluate(async()=>{
     await document.fonts.ready;
     return [...new Set([...document.querySelectorAll('h1,h2,h3,p,summary,input,button,textarea,select')].filter(i=>i.getClientRects().length&&!getComputedStyle(i).fontFamily.includes('Manrope')).map(i=>i.tagName+'.'+i.className))];
   });
   if(result.length)errors.push([file,result]);
   for(const q of await p.locator('main details summary').all()){
     assert(await q.evaluate(s=>!s.parentNode.open && getComputedStyle(s,'::after').content!=='none'));
     await q.click();
     assert(await q.evaluate(s=>s.parentNode.open && s.nextElementSibling.getBoundingClientRect().height>0));
     await q.press('Enter');assert(await q.evaluate(s=>!s.parentNode.open));n++;
   }
 }
 console.log(n,'FAQ',errors);assert(n>=71);
 await p.goto(base+'../tools/calendar.html');
 assert(await p.isHidden('#preview'));
 await p.selectOption('[name=program]','nego');
 await p.fill('[name=start]','2099-05-17');await p.fill('[name=place]','Минск');await p.click('#add');
 await p.click('.entry-row button:first-of-type');await p.selectOption('[name=status]','wait');await p.click('#add');
 assert.equal(await p.innerText('.enrol'),'В лист ожидания');
 const [download]=await Promise.all([p.waitForEvent('download'),p.click('#download')]);
 const [event]=JSON.parse(fs.readFileSync(await download.path(),'utf8').split('=')[1].trim().slice(0,-1));
 assert.equal(event.status,'wait');
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.evaluate(()=>window.onbeforeunload=null);
 await p.addInitScript(e=>window.GALAY_DATES=[e],event);
 for(const file of ['index.html','education.html','programs/nego/index.html']){
   await p.goto(base+file);
   assert.equal(await p.locator('[data-calendar],[data-open-group],a[href="#calendar"],.price-section').count(),0);
 }
 await browser.close();assert.deepEqual(errors,[]);console.log('Standalone editor preserved, public enrolment disabled');
})().catch(e=>{console.error(e);process.exit(1)});
