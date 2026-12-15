'use strict';
const $=id=>document.getElementById(id);
const fmt=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:2});
function element(type,text){
 const node=document.createElement(type); node.textContent=text; return node;
}
function result(id,title,text){
 $(id).replaceChildren(element('strong',title),element('p',text));
}
if($('products')){
 const sample=[['Кофе',24000,17500],['Чай',12500,13800],['Какао',8000,7400]];
 function analyze(){
  let plan=0,actual=0,gap=0,product='';
  for(const row of $('products').children){
   const [name,p,f]=row.children;
   if(!p.value||!f.value||!p.validity.valid||!f.validity.valid)return result('analysis','Проверьте суммы','Введите числа от 0 до 1 млрд BYN.');
   const delta=+p.value-f.value;
   if(delta>gap){gap=delta;product=name.textContent}
   plan+=+p.value;actual+=+f.value;
  }
  const delta=Math.round((actual-plan)*100)/100;
  result('analysis',plan?fmt(actual/plan*100)+' %':'План равен нулю',
   'Выручка '+fmt(actual)+' BYN. '+(delta<0?'До плана не хватает '+fmt(-delta)+' BYN. ':delta>0?'Сверх плана '+fmt(delta)+' BYN. ':'План выполнен точно. ')+
   (gap?'Самое большое отставание у позиции «'+product+'» — '+fmt(gap)+' BYN. Проверьте объём продаж, цены и наличие товара.':'Отстающих позиций нет.'));
 }
 function render(rows){
  $('products').replaceChildren();
  for(const [name,p,f] of rows){
   const row=element('div','');row.className='line';row.append(element('span',name));
   for(const [label,value] of [['План',p],['Факт',f]]){
    const field=document.createElement('input');
    Object.assign(field,{type:'number',min:0,max:1e9,step:'0.01',value,required:true});
    field.setAttribute('aria-label',label+' — '+name);row.append(field);
   }
   $('products').append(row);
  }
  analyze();
 }
 render(sample);
 $('products').oninput=analyze;
 $('reset').onclick=()=>{render(sample);$('file').value='';$('notice').textContent='';};
 $('file').onchange=async function(){
  const file=this.files[0];if(!file)return;
  try{
   if(file.size>102400)throw Error();
   const lines=(await file.text()).trim().split(/\r?\n/);
   if(lines.length<2||lines.length>101||lines.shift().toLowerCase().replace(/\s/g,'')!=='товар;план;факт')throw Error();
   const rows=lines.map(line=>{
    const [name,...cells]=line.split(';').map(x=>x.trim());
    if(!name||name.length>100||cells.length!==2)throw Error();
    return [name,...cells.map(s=>{
     const n=Number(s.replace(',','.'));
     if(!/^\d+([.,]\d{1,2})?$/.test(s)||n>1e9)throw Error();
     return n;
    })];
   });
   if(this.files[0]!==file)return;
   render(rows);$('notice').textContent='Строк в отчёте — '+rows.length+'.';
  }catch{$('notice').textContent='Отчёт не загружен. Проверьте размер, заголовки и суммы. В таблице остались прежние данные.'}
 };
 $('unpack').onclick=function(){
  const open=$('tasks').hidden;$('tasks').hidden=!open;
  this.setAttribute('aria-expanded',String(open));this.textContent=open?'Скрыть поручения':'Показать поручения';
 };
 function savings(){
  const inputs=['times','before','after'].map($);
  if(inputs.some(i=>!i.value||!i.validity.valid))return result('saving','Проверьте данные','Введите целые числа в указанных пределах.');
  const [n,a,b]=inputs.map(i=>+i.value);
  result('saving',fmt(Math.abs(n*(a-b)/60))+' ч в месяц',a>b?'Столько времени может освободиться у команды.':a===b?'Затраты времени одинаковы.':'Столько дополнительного времени потребуется с ИИ.');
 }
 $('inputs').oninput=savings;savings();
}
if($('quiz')){
 const quiz=$('quiz');
 const options={
  start:['Для кого выбираете?',['Для себя','personal'],['Для команды','team']],
  personal:['Что хотите получить?',['Освоить инструмент на первой задаче','basic'],['Регулярно готовить письма, сводки и отчёты','lux'],['Настроить помощника под свои материалы','first'],['Разобрать конкретный вопрос с экспертом','consultation']],
  team:['Что сейчас важнее?',['Научить сотрудников пользоваться ИИ','skills'],['Автоматизировать повторяющийся процесс','process']],
  skills:['Уже выбрали рабочие задачи для обучения?',['Да, хотим их отработать','practicum'],['Пока ищем, где ИИ полезен','teamOffer']],
  process:['Есть примеры входных данных и критерии проверки?',['Да, готовы проверить решение на примерах','agents'],['Пока нужно выбрать процесс и оценить эффект','audit']]
 };
 const answers={
  basic:['Старт с ИИ','Начните с одной задачи, которую уже умеете проверять.'],
  lux:['ИИ для работы','Соберите повторяемые сценарии для своих регулярных задач.'],
  first:['Личный ИИ-помощник','Настройте помощника на своих источниках и проверьте его ответы.'],
  consultation:['Персональная консультация','Подготовьте конкретный вопрос и один обезличенный пример.'],
  practicum:['Практикум для команды','Отработайте на занятии реальные задачи своего отдела.'],
  teamOffer:['Старт для команды','Определите первые сценарии и правила проверки результата.'],
  agents:['Автоматизация с ИИ','Проверьте пилот на примерах и сравните результат с ручной работой.'],
  audit:['Диагностика процессов','Сравните затраты времени и оцените, какой процесс стоит взять первым.']
 };
 function show(key,focus=true){
  quiz.replaceChildren();
  const button=(text,to)=>{const b=element('button',text);b.onclick=()=>show(to);quiz.append(b)};
  if(options[key]){
   const [title,...choices]=options[key];quiz.append(element('h2',title));
   choices.forEach(pair=>button(...pair));
  }else{
   const [name,desc]=answers[key];quiz.append(element('h2',name),element('p',desc));
   const link=element('a','Посмотреть условия →');link.className='btn';
   link.href='https://igalay.com/'+(key==='audit'?'audit.html':'ai.html#'+(key==='teamOffer'?'team':key));quiz.append(link);
  }
  if(key!=='start')button('Начать заново','start');
  if(focus)quiz.focus();
 }
 show(new URLSearchParams(location.search).get('for')==='team'?'team':'start',false);
}
