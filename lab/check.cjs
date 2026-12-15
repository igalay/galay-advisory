const {chromium,webkit}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
(async()=>{
 const browser=process.argv.includes('--webkit')?await webkit.launch():await chromium.launch({channel:'chrome'});
 try{
 const p=await browser.newPage(),errors=[],base='https://ai.igalay.com/';
 p.setDefaultTimeout(3500);
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',r=>{
  const u=new URL(r.request().url()),file='dist-lab'+(u.pathname==='/'?'/index.html':u.pathname);
  if(u.origin+'/'!==base||!fs.existsSync(file)){errors.push(file);return r.abort()}
  return r.fulfill({path:file});
 });
 for(const width of [320,390,768,1280]){
  await p.setViewportSize({width,height:860});
  for(const file of fs.readdirSync('dist-lab').filter(f=>f.endsWith('.html'))){
   await p.goto(base+file);
   if(await p.evaluate(async()=>{await document.fonts.ready;return document.documentElement.scrollWidth>innerWidth+1||document.querySelectorAll('h1').length!==1}))errors.push([width,file]);
   if(width===320) for(const url of await p.locator('a').evaluateAll(as=>as.map(a=>a.href))){
    const u=new URL(url);if(!['igalay.com','ai.igalay.com'].includes(u.hostname))continue;
    const path=(u.hostname==='igalay.com'?'dist':'dist-lab')+(u.pathname==='/'?'/index.html':u.pathname);
    if(!fs.existsSync(path)||(u.hash&&!fs.readFileSync(path,'utf8').includes('id="'+u.hash.slice(1)+'"')))errors.push(url);
   }
   if(file==='index.html')await p.screenshot({path:'/tmp/galay-audit/lab'+width+'.png'});
  }
 }
 await p.goto(base+'examples.html#sales');
 assert.match(await p.locator('#analysis').innerText(),/Кофе/);
 await p.locator('#file').setInputFiles({name:'sales.csv',mimeType:'text/csv',buffer:Buffer.from('Товар;План;Факт\nТест;500;250')});
 await p.getByText('50 %',{exact:true}).waitFor();
 await p.locator('#unpack').click();assert(await p.locator('#tasks').isVisible());
 await p.locator('#after').fill('60');assert.match(await p.locator('#saving').innerText(),/дополнительного/);
 for(const path of [[0,0],[0,1],[0,2],[0,3],[1,0,0],[1,0,1],[1,1,0],[1,1,1]]){
  await p.goto(base+'test.html');
  for(const i of path)await p.locator('#quiz button').nth(i).click();
  const target=new URL(await p.locator('#quiz a').getAttribute('href'));
  assert(fs.readFileSync('dist'+target.pathname,'utf8').includes('id="'+(target.hash.slice(1)||'main')+'"'));
 }
 console.log(errors);assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})();
