(() => {
  const course = document.querySelector('[data-course]');
  if (!course) return;
  const button = (label, cls) => {
    const b = document.createElement('button');
    b.type='button';
    b.className=cls;
    b.textContent=label;
    return b;
  };
  const modules = [...course.querySelectorAll('.plan-item')];
  const bulk = button('Раскрыть всё','expand-plan');
  const controls = modules.map(item => {
    const title=item.querySelector('h3');
    const panel=item.querySelector('.plan-item-content');
    const trigger=button(title.textContent,'open-module');
    const caption=document.createElement('span');
    caption.className='module-label';
    caption.setAttribute('aria-hidden','true');
    title.replaceChildren(trigger);
    item.querySelector('.module-intro').append(caption);
    trigger.setAttribute('aria-controls',panel.id);
    function show(open){
      trigger.setAttribute('aria-expanded',String(open));
      panel.hidden=!open;
      item.classList.toggle('expanded',open);
      caption.textContent=open?'Свернуть':'Подробнее';
    }
    show(location.hash==='#'+panel.id);
    trigger.addEventListener('click',()=>{show(panel.hidden);sync()});
    return {panel,show};
  });
  const allOpen=()=>controls.every(c=>!c.panel.hidden);
  function sync(){ bulk.textContent=allOpen()?'Свернуть всё':'Раскрыть всё' }
  bulk.addEventListener('click',()=>{
    const open=!allOpen();
    controls.forEach(c=>c.show(open));
    sync();
  });
  bulk.setAttribute('aria-controls',controls.map(c=>c.panel.id).join(' '));
  course.querySelector('.plan-block .section-title').append(bulk);
  sync();

  const strip=course.querySelector('#participants');
  const buttons=document.createElement('div');
  buttons.className='client-buttons';
  const prev=button('←','previous'),next=button('→','next-client');
  for(const [b,label,direction] of [[prev,'Предыдущие компании',-1],[next,'Следующие компании',1]]){
    b.setAttribute('aria-label',label);
    b.setAttribute('aria-controls',strip.id);
    b.addEventListener('click',()=>{
      const step=strip.children[1].offsetLeft-strip.children[0].offsetLeft;
      strip.scrollBy({left:direction*step*Math.max(1,Math.round(strip.clientWidth/step))});
    });
    buttons.append(b);
  }
  function edges(){
    prev.disabled=strip.scrollLeft<2;
    next.disabled=strip.scrollLeft+strip.clientWidth>=strip.scrollWidth-2;
  }
  course.querySelector('.clients-section .section-title').append(buttons);
  strip.addEventListener('scroll',edges,{passive:true});
  new ResizeObserver(edges).observe(strip);
  edges();
})();
