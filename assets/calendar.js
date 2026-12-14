(() => {
  const programs = {
    executive4k:['EXECUTIVE4K','Управление и делегирование'],
    menedzher4k:['МЕНЕДЖЕР4К','Практика управления командой'],
    nego:['NEGO','Переговоры с клиентами и партнёрами'],
    'prodazhi-eto-sex':['ПРОДАЖИ — ЭТО SEX','Технология продаж'],
    creativenost:['CREATIVEНОСТЬ','Поиск идей и новых решений'],
    'iskrennij-servis':['ИСКРЕННИЙ СЕРВИС','Работа с клиентами и претензиями'],
    feedback:['FEEDBACK','Обратная связь и сложные разговоры']
  };
  const dayKey = () => new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Minsk'}).format(new Date());
  const date = d => new Date(d+'T12:00:00Z');
  const validDate = d => typeof d==='string' && /^\d{4}-\d{2}-\d{2}$/.test(d) && Number.isFinite(+date(d)) && date(d).toISOString().slice(0,10)===d;
  const valid = e => e && typeof e.program==="string" && (Object.hasOwn(programs,e.program) ||
    (e.program==='custom' && typeof e.name==='string' && e.name.trim() && e.name.length<=70)) && validDate(e.start) &&
    (!e.end || (validDate(e.end) && e.end>=e.start)) &&
    typeof e.place==='string' && e.place.trim() && e.place.length<=60 &&
    (!e.time || (typeof e.time==='string' && e.time.length<=40)) &&
    (!e.status || ['open','wait','draft'].includes(e.status));
  const label = e => {
    const fmt = new Intl.DateTimeFormat('ru-RU',{day:'numeric',month:'long',year:'numeric',timeZone:'Europe/Minsk'});
    return (e.end && e.end!==e.start?fmt.formatRange(date(e.start),date(e.end)):fmt.format(date(e.start))).replace(/\s*г\.$/,'').replace(/\s*–\s*/g,'–');
  };
  const order = (a,b) => a.start.localeCompare(b.start) || (a.time||'').localeCompare(b.time||'');
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if(text) node.textContent=text;
    if(cls) node.className=cls;
    return node;
  };
  const link = (text,href,cls) => {
    const node=el('a',text,cls);
    node.href=href;
    return node;
  };
  function render(box,events,today=dayKey()){
    const id=box.dataset.calendar;
    const home=id==='home', edu=id==='education', single=!home&&!edu;
    const prefix=single?'../../':'';
    const publicEvents=events.filter(e=>valid(e) && e.status!=='draft' && e.start>=today && (!single||e.program===id)).sort(order);
    box.replaceChildren();
    box.hidden=home && !publicEvents.length;
    if(box.hidden)return;
    const heading=el('div',null,'agenda-head');
    heading.append(el('h2',home?'Ближайшие тренинги':edu?'Календарь тренингов':'Открытая группа'));
    if(home) heading.append(link('Все даты →','education.html#calendar'));
    box.append(heading);
    const ask=(text,subject)=>{
      const params=new URLSearchParams({from:single?'programs':home?'home':'education',topic:subject.slice(0,120)});
      const a=link(text,prefix+'contact.html?'+params,'enrol');
      a.dataset.fixed='true';
      return a;
    };
    if(!publicEvents.length){
      const empty=el('div',null,'agenda-empty');
      empty.append(el('p','Новые даты пока не объявлены. Оставьте заявку, и мы сообщим, когда откроется набор.'),
        ask('Узнать о наборе →',(single?programs[id][0]+' · ':'')+'Открытая группа — следующий набор'));
      box.append(empty);
      return;
    }
    for (const item of home?publicEvents.slice(0,3):publicEvents){
      const row=el('article',null,'session');
      const when=el('div'),where=el('div');
      const dateText=label(item);
      const stamp=el('time',dateText);
      stamp.dateTime=item.start;
      when.append(stamp,el('small',[item.place,item.time].filter(Boolean).join(' · ')));
      const [name,subtitle]=programs[item.program]||[item.name,'Открытый тренинг'];
      const title=el('h3');
      if (single) title.textContent=subtitle;
      else if(item.program==='custom') title.textContent=name;
      else title.append(link(name,'programs/'+item.program+'/'+(location.protocol==='file:'?'index.html':'')));
      where.append(title,el('small',single?name:subtitle));
      const wait=item.status==='wait';
      const target=ask(wait?'В лист ожидания':'Записаться', [name,wait?'Лист ожидания':'Открытая группа',dateText,item.time,item.place].filter(Boolean).join(' · '));
      target.setAttribute('aria-label',target.textContent+' · '+name+' · '+dateText);
      row.append(when,where,target);
      box.append(row);
    }
  }
  window.GalayCalendar={programs,valid,dayKey,label,order,render};
  if(document.body.hasAttribute('data-editor'))return;
  const box=document.querySelector('main [data-calendar]');
  if(!box)return;
  let last='';
  const refresh=()=>{
    const today=dayKey();
    if(last===today) return;
    last=today;
    render(box,Array.isArray(window.GALAY_DATES)?window.GALAY_DATES:[],today);
  };
  refresh();
  document.addEventListener('visibilitychange',refresh);
  setInterval(refresh,60000);
})();
