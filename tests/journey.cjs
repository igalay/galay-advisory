const {chromium}=require('playwright'),assert=require('assert'), fs=require('fs')
;(async()=>{
const errors=[];const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:390,height:840}})
const url='https://igalay.com/'
let posts=0
p.on('pageerror',e=>errors.push(e.message))
await p.route('**/*',async r=>{
 const u=new URL(r.request().url())
 if(u.origin+'/'!==url)return r.abort()
 if(u.pathname.startsWith('/api/')){
  if (u.pathname==='/api/metrics') {
    const data=r.request().postDataJSON()
    assert.deepStrictEqual(Object.keys(data).sort(),['event','section'])
  } else {
  posts++
  assert.equal(r.request().postDataJSON().consent,'yes')
  if(posts===1)return r.fulfill({status:503,json:{accepted:false}})
  }
  const response=await fetch('http://127.0.0.1:'+process.argv[2]+u.pathname,{method:'POST',
    headers:{Origin:r.request().headers().origin,'Content-Type':'application/json'},body:r.request().postData()})
  return r.fulfill({status:response.status,json:await response.json()})
 }
 const file='dist'+u.pathname+(u.pathname.endsWith('/')?'index.html':'')
 if(!fs.existsSync(file))return r.fulfill({status:404,body:'missing'})
 return r.fulfill({path:file})
})
p.setDefaultTimeout(3500)
await p.goto(url)
await p.click('.menu-toggle')
await p.keyboard.press('Escape')
assert.equal(await p.locator('.menu-toggle').getAttribute('aria-expanded'),'false')
await p.click('.menu-toggle')
await p.click('#main-nav a[href="education.html"]')
await p.click('.programs a[href*="nego"]')
await p.click('.course-actions a[href*="contact"]')
console.log(await p.inputValue('#topic'))
assert.match(await p.inputValue('#topic'),/Корпоративное обучение/)
await p.click('[type=submit]')
assert.equal(posts,0)
await p.fill('#name','Test')
await p.fill('#reply','invalid')
await p.fill('#task','Тестовое обращение')
await p.check('[name=consent]')
await p.click('[type=submit]')
assert.equal(posts,0)
await p.fill('#reply','@example_user')
await p.click('[type=submit]')
await p.waitForSelector('#backup')
assert.equal(await p.inputValue('#task'),'Тестовое обращение')
await p.click('[type=submit]')
await p.waitForFunction(()=>document.querySelector('#form-status').textContent.includes('принял'))
assert.equal(await p.inputValue('#task'),'')
console.log('Mobile navigation, Корпоративное обучение, required fields, fallback, success OK')
for(const i of [0,1]){
 await p.goto(url+'ai/test.html')
 await p.locator('.quiz-options button').nth(i).click()
 for(let step=0;step<15 && !(await p.locator('[data-restart]').count());step++){
  await p.locator('.quiz-options button').first().click()
  if(await p.locator('[data-next]:enabled').count())await p.click('[data-next]')
 }
 console.log(await p.innerText('h1'))
 await p.click('[data-restart]')
 assert((await p.innerText('h1')).includes('кого'))
}
await p.goto(url+'ai/blog.html')
if(await p.locator('[data-filter]').count()){
 await p.locator('[data-filter]').nth(1).click()
 assert(await p.locator('[data-category]:visible').count())
 assert(await p.locator('[data-category][hidden]').count())
}
await p.goto(url+'inventory.html')
const val=async()=> (await p.innerText('output')).replace(/\s/g,'')
assert((await val()).includes('4250BYN'))
await p.fill('input[type=number]','1500')
assert((await val()).includes('Снижениеплатежа—750'))
await p.fill('input[type=number]','-1')
assert((await val()).startsWith('Проверьте'))
await p.click('.estimator button')
assert((await val()).includes('4250'))
await p.goto(url+'audit.html')
assert((await val()).includes('4мес.'))
await p.fill('.estimator label:nth-child(3) input','50')
assert((await val()).includes('окупаемостинет'))
await p.goto(url+'education.html')
for(let i=1;i<=7;i++){
 await p.selectOption('#skill',{index:i})
 const key=await p.inputValue('#skill')
 assert((await p.getAttribute('#recommend a','href')).includes('/'+key+'/'))
}
await p.goto(url+'ai/personal.html')
await p.click('#lux a.pick')
assert.match(await p.inputValue('#topic'),/Доступный люкс/)
assert.deepStrictEqual(errors,[])
await b.close()
})().catch(e=>{console.error(e);process.exit(1)})
