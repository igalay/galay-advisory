const ICO=()=>'';
const quiz=document.querySelector('[data-quiz]');
if(quiz){
 const data=JSON.parse(document.getElementById('quiz-data').textContent);
 const body=quiz.querySelector('.quiz-body'),bar=quiz.querySelector('.quiz-bar i'),wrap=document.querySelector('.quiz-form');
 const Q={
  who:{t:'Для кого подбираем?',o:['Для себя','Для команды или компании']},
  level:{t:'Как часто вы пользуетесь ИИ?',o:['Ни разу','Пробовал пару раз','Иногда, для простых задач','Каждый день']},
  pains:{t:'Что мешает?',m:1,o:['Не знаю, с чего начать','Не могу оплатить или скачать','Ответы слишком общие','Не понимаю, какой сервис выбрать','Нет времени разбираться','Боюсь за данные']},
  tasks:{t:'Что вы хотите поручить ИИ?',m:1,o:['Письма и тексты','Встречи и протоколы','Отчёты и таблицы','Картинки и презентации','Поиск по документам','Почту и сообщения']},
  count:{t:'Сколько задач нужно решить?',o:['1–2','3–5','Хочу помощника под себя целиком']},
  links:{t:'Нужно, чтобы помощник работал с почтой, календарём, диском или CRM?',o:['Нет','Да','Не знаю']},
  size:{t:'Сколько человек в команде?',o:['До 6','7–12','Больше 12']},
  stage:{t:'Где вы сейчас?',o:['Почти не пользуются','Пользуются кто как','Был пилот, не прижился','Есть операция, которую хотим автоматизировать']},
  prio:{t:'Что важнее?',o:['Научить команду базе','Чтобы каждый ушёл с помощниками под свои задачи','Автоматизировать процесс']}
 };
 const LEVEL={'Ни разу':'Вы только начинаете.','Пробовал пару раз':'Вы уже пробовали ИИ.','Иногда, для простых задач':'Вы пользуетесь AI для простых задач.','Каждый день':'Вы пользуетесь AI каждый день.'};
 let A={},step=0,started=false;
 const flow=()=>A.who==='Для команды или компании'?['who','size','stage','prio']:['who','level','pains','tasks','count','links'];
 const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const focusH=()=>{const h=body.querySelector('h1');h.setAttribute('tabindex','-1');h.focus({preventScroll:false})};
 function render(){
  const path=flow(),key=path[step],q=Q[key],multi=!!q.m,cur=A[key]||(multi?[]:null);
  bar.style.width=Math.round(step/path.length*100)+'%';
  body.innerHTML=`<p class="quiz-count">Вопрос ${step+1} из ${path.length}</p><h1>${q.t}</h1>${multi?'<p class="dim">Можно выбрать несколько</p>':''}<div class="quiz-options">${q.o.map(o=>`<button type="button" aria-pressed="${multi?cur.includes(o):cur===o}">${esc(o)}</button>`).join('')}</div><div class="quiz-nav">${step?`<button type="button" class="btn ghost" data-back>${ICO('l')} Назад</button>`:''}${multi?`<button type="button" class="btn" data-next ${cur.length?'':'disabled'}>Дальше ${ICO('r')}</button>`:''}</div>`;
  body.querySelectorAll('.quiz-options button').forEach(b=>b.onclick=()=>{
   if(!started){started=true;}
   const v=b.textContent;
   if(multi){const arr=A[key]=A[key]||[];const i=arr.indexOf(v);i<0?arr.push(v):arr.splice(i,1);b.setAttribute('aria-pressed',String(i<0));body.querySelector('[data-next]').disabled=!arr.length}
   else{A[key]=v;next()}
  });
  const nb=body.querySelector('[data-next]');if(nb)nb.onclick=next;
  const bb=body.querySelector('[data-back]');if(bb)bb.onclick=()=>{step--;render();focusH()};
  wrap.hidden=true;
 }
 function next(){if(step<flow().length-1){step++;render();focusH()}else result()}
 function pick(){
  if(A.who==='Для команды или компании'){
   if(A.prio==='Автоматизировать процесс'||A.stage==='Есть операция, которую хотим автоматизировать')return['Автоматизация с ИИ'];
   if(A.size==='Больше 12')return['Практикум для команды','Для большей группы рассчитаем индивидуально.'];
   if(A.size==='7–12'||A.prio==='Чтобы каждый ушёл с помощниками под свои задачи')return['Практикум для команды'];
   return['Старт для команды'];
  }
  // Личный ИИ-помощник — только когда человек явно готов к помощнику под себя, а не по одному признаку
  const whole=A.count==='Хочу помощника под себя целиком',links=A.links==='Да';
  if(A.level==='Ни разу')return(A.count==='1–2'||!A.count)?['Старт с ИИ']:['ИИ для работы'];
  if(A.level==='Каждый день')return(whole||links)?['Личный ИИ-помощник']:['ИИ для работы'];
  if(whole&&links)return['Личный ИИ-помощник'];
  if(A.level==='Пробовал пару раз'&&A.count==='1–2'&&!links)return['Старт с ИИ'];
  return['ИИ для работы'];
 }
 function result(){
  const [name,note]=pick(),p=data.packs[name],team=A.who==='Для команды или компании';
  bar.style.width='100%';;
  const lvl=!team&&LEVEL[A.level]?LEVEL[A.level]+' ':'';
  let extra='';
  const fit={'ИИ для работы':{'1–2':'Вы выбрали 1–2 задачи — их разберём глубже, а ещё три сценария подберём там, где у вас уходит больше всего времени.','Хочу помощника под себя целиком':'Начнём с пяти сценариев под вашу работу — это первый шаг к помощнику под себя целиком.'},'Личный ИИ-помощник':{'3–5':'Для трёх приоритетных задач настроим автоматизацию. Для остальных подготовим сценарии работы.'}};
  const fitText=!team&&fit[name]&&fit[name][A.count]||'';
  if(!team&&(A.tasks||[]).length)extra=`Вы хотите поручить ИИ следующие задачи — ${A.tasks.join(', ').toLowerCase()}.`+((A.pains||[]).length?` Мешает: ${A.pains.join(', ').toLowerCase()} — решим на первой встрече.`:'');
  const pg=team?'business':'personal';
  const price=name=>esc(data.packs[name].price);
  const ALT={'Личный ИИ-помощник':`Пока не готовы перейти к помощнику, который работает сам? Начните с <a class="jump" href="personal.html#lux">пакета «ИИ для работы» — ${price('ИИ для работы')}</a>, а Личный ИИ-помощник подключим, когда освоитесь.`, 'ИИ для работы':`Хватит одной встречи, чтобы начать? Есть <a class="jump" href="personal.html#basic">Старт с ИИ — ${price('Старт с ИИ')}</a>.`, 'Старт с ИИ':'Есть один конкретный вопрос? Можно начать с <a class="jump" href="personal.html#consultation">личной консультации — 400 BYN за 60–90 минут</a>.', 'Автоматизация с ИИ':`Хотите сначала научить команду? Начните с <a class="jump" href="business.html#practicum">Практикума — ${price('Практикум для команды')}</a>.`};
  const alt=ALT[name]||'';
  body.innerHTML=`<p class="quiz-count">Результат</p><h1>${lvl}Вам подойдёт «${esc(name)}»</h1><div class="quiz-result"><strong>${esc(p.price)}</strong><p class="q-role">${esc(p.role)}</p><p>${esc(data.why[name])}${fitText?' '+esc(fitText):''}</p>${extra?`<p>${esc(extra)}</p>`:''}${note?`<p><b>${esc(note)}</b></p>`:''}${alt?`<p class="quiz-alt">${alt}</p>`:''}<ul class="gets">${p.gets.map(g=>`<li>${esc(g)}</li>`).join('')}</ul>${p.bonus.length?`<div class="bonus"><b>Бонусы</b><ul>${p.bonus.map(g=>`<li>${esc(g)}</li>`).join('')}</ul></div>`:''}<p class="quiz-links"><a class="jump" href="${pg}.html#${p.id}">Подробнее о пакете ${ICO('ne')}</a><a class="jump" href="${pg}.html">Посмотреть все пакеты ${ICO('ne')}</a><button type="button" class="jump" data-restart>Пройти заново</button></p></div>`;
  body.querySelector('[data-restart]').onclick=()=>{A={};step=0;render();focusH()};
  wrap.querySelector('a').dataset.service='GALAY AI — '+name;
  wrap.hidden=false;focusH();
 }
 if(new URLSearchParams(location.search).get('for')==='team'){A.who='Для команды или компании';step=1}
 render();
}

