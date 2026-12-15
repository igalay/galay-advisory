const toggle=document.querySelector('.menu-toggle');
const nav=document.querySelector('#main-nav');
if (toggle && nav) {
  document.documentElement.classList.add('js');
  toggle.hidden = false;
  const setMenu = open => {
    toggle.setAttribute('aria-expanded',String(open));
    toggle.textContent = open ? 'Закрыть' : 'Меню';
    nav.classList.toggle('is-open',open);
  };
  toggle.addEventListener('click',()=>setMenu(!nav.classList.contains('is-open')));
  document.addEventListener('keydown',event=>{
    if (event.key==='Escape' && nav.classList.contains('is-open')) {
      setMenu(false);
      toggle.focus();
    }
  });
  document.addEventListener('click',e=>{
    if (nav.classList.contains('is-open') && !toggle.contains(e.target)
        && (!nav.contains(e.target) || e.target.closest('a'))) setMenu(false);
  });
  matchMedia('(max-width:1024px)').addEventListener('change',()=>setMenu(false));
}

// Only the public programme title / offer is carried over to the contact page.
function prepareContact(link) {
  if (!link || link.dataset.fixed || location.pathname.endsWith('/contact.html')) return;
  const url = new URL(link.href);
  const heading = document.querySelector('h1')?.innerText.replace(/\s+/g,' ').trim() || '';
  const offer = link.closest('.price-item')?.querySelector('.price-item-title')?.textContent.trim()
    || link.closest('.ai-content .card')?.querySelector('h2,h3')?.textContent.trim()
    || link.closest('.ai-content section')?.querySelector('h2')?.textContent.trim();
  const label = link.dataset.topic || offer || link.textContent.trim();
  let topic = heading+' — '+label;
  if (link.closest('header')) topic = heading;
  if (document.querySelector('.cover')) topic = link.dataset.topic || 'Задача для GALAY ADVISORY';
  if (document.querySelector('.quiz-result')) topic = 'GALAY AI — '+heading;
  if (['education','finance','strategy','projects'].includes(sectionName()) && link.dataset.topic) topic = link.dataset.topic;
  if (link.dataset.service) topic=link.dataset.service;
  url.searchParams.set('from',sectionName());
  url.searchParams.set('topic',topic.replace(/\s+/g,' ').slice(0,120));
  link.href=url;
}
document.querySelectorAll('a[href*="contact.html"]').forEach(prepareContact);
document.addEventListener('click',e=>prepareContact(e.target.closest('a[href*="contact.html"]')));
const form = document.querySelector('#inquiry-form');
if (form) {
  const field = key => form.elements.namedItem(key);
  const topic = new URLSearchParams(location.search).get('topic');
  if (topic) field('topic').defaultValue = topic.replace(/[\x00-\x1f]/g,' ').trim().slice(0,120);
  const params = new URLSearchParams(location.search);
  const source = params.get('from');
  const examples = {
    education:'Для кого нужен тренинг и что участники должны уметь после него?',
    programs:'Сколько будет участников и какой формат вам подходит?',
    ai:'Какую операцию хотите поручить ИИ и как проверяете результат сейчас?',
    finance:'Какие отчёты вы получаете и каких данных не хватает для решения?',
    strategy:'Какое решение нужно принять, кто будет на встрече и когда её планируете?',
    sales:'На каком этапе чаще всего останавливаются сделки?',
    inventory:'На каких условиях поставщик предлагает увеличить заказ?',
    interim:'Что предстоит изменить и к какому сроку?',
    projects:'Что в вашей компании происходит похожим образом?'
  };
  if (Object.hasOwn(examples,source)) field('task').placeholder = examples[source];
  const send = form.querySelector('[type=submit]');
  const status = document.querySelector('#form-status');
  const backup = document.querySelector('#backup');
  const draft = document.querySelector('#draft');
  const direct = form.dataset.endpoint;
  form.hidden = false;
  if (direct) {
    send.textContent = 'Отправить заявку';
    document.querySelector('#delivery').textContent = 'Отправим Евгению в Telegram ваше имя, контакт, тему и описание задачи.';
  }
  form.oninput = event => {
    event.target.setCustomValidity('');
    status.textContent = '';
    delete form.dataset.state;
    backup.hidden = true;
  };
  document.querySelector('#copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText(draft.value);
      status.textContent = 'Заявка скопирована. Можно вставить её в чат с Платоном.';
    } catch {
      draft.focus();
      draft.select();
      status.textContent = 'Текст выделен. Скопируйте его вручную.';
    }
  };
  form.onsubmit = async event => {
    event.preventDefault();
    if (send.disabled) return;
    const data = Object.fromEntries(new FormData(form));
    for (const key of ['topic','name','reply','task']) {
      data[key] = data[key].trim();
      if (!data[key]) {
        field(key).setCustomValidity('Заполните поле.');
        field(key).reportValidity();
        return;
      }
    }
    const handle = /^@[a-z][a-z0-9_]{4,31}$/i;
    const phone = /^\+?[0-9 ()-]+$/;
    const address = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
    const digits = data.reply.replace(/\D/g,'').length;
    if (!(handle.test(data.reply) || address.test(data.reply) || (phone.test(data.reply) && digits>=7 && digits<=15))) {
      field('reply').setCustomValidity('Укажите @username, телефон с кодом страны или email.');
      field('reply').reportValidity();
      return;
    }
    const message = data.task + '\n\n' + data.name + '\n' + data.reply;
    draft.value = data.topic + '\n\n' + message;
    if (!direct) {
      form.dataset.state='draft';
      backup.hidden = false;
      status.textContent = 'Предпросмотр. Заявка не отправлена. Скопируйте текст для Telegram.';
      countEvent('draft');
      return;
    }
    form.querySelectorAll('input,textarea').forEach(input=>input.disabled=true);
    send.disabled = true;
    form.dataset.state='pending';
    send.textContent='Отправляем…';
    status.textContent = 'Отправляем…';
    const controller = new AbortController();
    const timer = setTimeout(()=>controller.abort(),20000);
    try {
      const result = await fetch(direct,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:controller.signal});
      if (!result.ok || (await result.json()).accepted !== true) throw Error();
      form.reset();
      form.dataset.state='sent';
      backup.hidden = true;
      draft.value = '';
      status.textContent = 'Telegram принял заявку для Евгения. Евгений свяжется с вами по указанному контакту.';
      document.dispatchEvent(new CustomEvent('galay:inquiry'));
    } catch {
      form.dataset.state='failed';
      countEvent('failed');
      status.textContent = 'Отправку подтвердить не удалось. Напишите Евгению напрямую или позвоните.';
      backup.hidden = false;
    } finally {
      clearTimeout(timer);
      form.querySelectorAll('input,textarea').forEach(input=>input.disabled=false);
      send.disabled = false;
      send.textContent='Отправить заявку';
    }
  };
}

const skill = document.querySelector('#skill');
if (skill) {
  skill.parentElement.hidden = false;
  const suggest = () => {
    const box = document.querySelector('#recommend');
    box.replaceChildren();
    if (!skill.value) return;
    const program = document.querySelector('.programs a[href*="/'+skill.value+'/"]');
    if (!program) return;
    const anchor = document.createElement('a');
    anchor.href = program.href;
    anchor.textContent = (program.querySelector('strong')?.textContent || program.innerText.split('\n')[0]).trim()+' →';
    const exercises = {
      executive4k:'Разделите решения по уровням полномочий на примере своего отдела.',
      menedzher4k:'Поставьте задачу и согласуйте с сотрудником критерии результата.',
      nego:'Отработайте ответ закупщику, который требует скидку.',
      'prodazhi-eto-sex':'Проведите разговор от выяснения потребности до согласования следующего шага.',
      creativenost:'Измените постановку задачи и сравните несколько вариантов продукта.',
      'iskrennij-servis':'Разберите претензию клиента и составьте ответ от лица компании.',
      feedback:'Дайте обратную связь по конкретному поступку сотрудника.'
    };
    const task=document.createElement('p');
    task.textContent=exercises[skill.value];
    const cta=document.createElement('a');
    cta.href='contact.html';cta.textContent='Запросить программу для команды →';
    cta.dataset.service='Тренинг для команды · '+anchor.textContent.replace(' →','');
    box.append('Подойдёт программа ', anchor, task, cta);
    prepareContact(cta);
  };
  skill.addEventListener('change',suggest);
  suggest();
}
for (const calculator of document.querySelectorAll('.estimator')) {
  calculator.hidden = false;
  const fields = [...calculator.querySelectorAll('input')];
  const output = calculator.querySelector('output');
  const format = number => number.toLocaleString('ru-RU',{maximumFractionDigits:2});
  const compute = () => {
    if (fields.some(f=>!f.value || !f.validity.valid)) {
      output.textContent = 'Проверьте значения. Заполните все поля в допустимом диапазоне.';
      return;
    }
    const [a,b,c,d,e,f] = fields.map(i=>i.valueAsNumber);
    if (calculator.dataset.model === 'break-even') {
      const contribution = Math.round(b*100)-Math.round(c*100);
      const units = Math.ceil(Math.round(a*100)/contribution);
      output.textContent = !a ? 'При нулевых продажах расходы уже покрыты.'+(contribution<0?' Каждая продажа приносит убыток.':'') :
        contribution<=0 ? 'При такой цене продажи не покроют постоянные расходы. Цена должна превышать переменные расходы на единицу.' :
        'Минимум за месяц — '+format(units)+' шт. Выручка при этом объёме — '+format(units*b)+' BYN. Вклад каждой продажи — '+format(contribution/100)+' BYN.';
    } else if (calculator.dataset.model === 'inventory') {
      const total = c*b*(1-d/100);
      const change = Math.round((total-a*b)*100)/100;
      const effect = change>0?'Доплата':change<0?'Снижение платежа':'Изменение платежа';
      output.textContent = 'Первый заказ — '+format(a*b)+' BYN, новый — '+format(total)+' BYN. '+effect+' — '+format(Math.abs(change))+' BYN. Скидка на весь новый объём — '+format(c*b*d/100)+' BYN.';
      const net = Math.round(c*b*d - e*100)/100;
      output.textContent += net===0?' Расходы полностью поглотят скидку.':
        (net>0?' Выгода после расходов — ':'Потери после расходов — ')+format(Math.abs(net))+' BYN.';
    } else {
      const hours = a*(b-c)/60;
      const effect = hours*d-f;
      output.textContent = (hours<0?'Дополнительная нагрузка':'Освободится')+' — '+format(Math.abs(hours))+' ч в месяц. Эффект за вычетом поддержки — '+format(effect)+' BYN в месяц. За первый год с учётом запуска — '+format(effect*12-e)+' BYN. '+
        (effect<=0?'При этих условиях окупаемости нет.':e===0?'Начальных вложений нет.':'Расчётная окупаемость — '+format(Math.ceil(e/effect*100)/100)+' мес.');
    }
  };
  calculator.addEventListener('input',compute);
  calculator.addEventListener('input',()=>countEvent('estimate'),{once:true});
  calculator.querySelector('button').onclick=()=>{fields.forEach(i=>i.value=i.defaultValue);compute()};
  compute();
}

// Aggregate counts only. No visitor ID, full URLs, free text or calculation inputs.
function sectionName() {
  const path = location.pathname;
  if (path.includes('/programs/')) return 'programs';
  if (path.includes('/ai/')) return 'ai';
  const name = path.split('/').pop().replace(/\.html$/,'');
  if (['alterini','report'].includes(name)) return 'projects';
  if (['audit','pilot','learn'].includes(name)) return 'ai';
  if (['contact','inventory','interim','sales','finance','strategy','projects','education','ai','consult','about'].includes(name)) return name;
  return path==='/' || path==='/index.html' ? 'home' : 'other';
}
function countEvent(eventName) {
  if (!document.querySelector('meta[name="metrics"]') || navigator.doNotTrack==='1' || navigator.globalPrivacyControl) return;
  let section = sectionName();
  if (section==='contact' && eventName!=='view') {
    const source = new URLSearchParams(location.search).get('from');
    if (['home','inventory','interim','sales','finance','strategy','projects','programs','education','ai','consult','about'].includes(source)) section=source;
  }
  fetch('/api/metrics',{method:'POST',body:JSON.stringify({section,event:eventName}),
    headers:{'Content-Type':'application/json'},keepalive:true,credentials:'omit',referrerPolicy:'origin'}).catch(()=>{});
}
countEvent('view');
document.addEventListener('galay:inquiry',()=>countEvent('accepted'));
document.addEventListener('click',e=>{
  const a=e.target.closest('a');
  if(!a) return;
  if(a.protocol==='tel:') countEvent('phone');
  else if(a.protocol==='mailto:') countEvent('email');
  else if(a.pathname.endsWith('/contact.html')) countEvent('contact');
});
if (form) form.addEventListener('input',()=>countEvent('started'),{once:true});
if (skill) skill.addEventListener('change',()=>countEvent('recommend'),{once:true});

const checkup = document.getElementById('checkup');
if (checkup) {
  const advice = {
    people:['Передайте руководителю одно повторяющееся решение. Определите предел расходов и назначьте дату разбора.','interim.html','Как передать управление'],
    rules:['Согласуйте, что руководитель решает сам, а когда подключает вас. Отработайте это на недавней ситуации.','programs/executive4k/index.html','Тренинг для руководителей'],
    cash:['Составьте календарь поступлений и обязательных платежей на ближайший месяц. Начните с дат, когда остаток может стать отрицательным.','finance.html','Настроить финансовый контроль'],
    plan:['Разберите последнее совещание. У каждого решения должны быть ответственный, первый шаг и дата проверки.','strategy.html#sample','Открыть образец решения'],
    ok:['По ответам явных затруднений в этих трёх областях нет. Проверьте, совпадают ли приоритеты руководителей на следующий квартал.','strategy.html#agenda','Пример сессии']
  };
  const result = document.getElementById('diagnosis');
  checkup.hidden=false;
  for (const action of ['change','reset']) checkup.addEventListener(action,()=>result.replaceChildren());
  checkup.addEventListener('submit',e=>{
    e.preventDefault();
    const answers = Array.from(checkup.querySelectorAll('select'), s=>s.value);
    const codes = ['cash','people','rules','plan'].filter(key=>answers.includes(key));
    result.replaceChildren();
    for (const key of codes.length ? codes : ['ok']) {
      const [copy,href,label] = advice[key];
      const p=document.createElement('p'),a=document.createElement('a');
      a.href=href;a.textContent=label+' →';
      p.append(copy+' ',a);result.append(p);
    }
    result.focus();
  });
}
if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
  const observer=new IntersectionObserver(items=>{
    for (const {target,isIntersecting} of items) if(isIntersecting) {
      observer.unobserve(target);
      target.animate([{opacity:.55,transform:'translateY(13px)'},{opacity:1,transform:'none'}],{duration:420,easing:'ease-out'});
    }
  });
  document.querySelectorAll('.spot-art,.brand-board img,.founder-note img,.platon-guide img').forEach(img=>observer.observe(img));
}
