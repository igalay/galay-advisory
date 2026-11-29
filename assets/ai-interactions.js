// Local-only examples. No analytics, storage or network requests.
document.querySelectorAll('.hero-slider').forEach(box=>{
 const slides=[...box.querySelectorAll('.slide')],dots=[...box.querySelectorAll('.dots button')];
 if(!slides.length)return;
 let current=0;
 const show=n=>{current=(n+slides.length)%slides.length;slides.forEach((s,i)=>s.hidden=i!==current);dots.forEach((b,i)=>{b.textContent=String(i+1);b.setAttribute('aria-current',String(i===current));});const label=slides[current].getAttribute('aria-label')||'';box.querySelector('.slide-tag').textContent=label.replace(/^\d+ из \d+: /,'');box.querySelector('.slide-badge').textContent=slides[current].dataset.badge||'';};
 dots.forEach((button,i)=>button.addEventListener('click',()=>show(i)));
 box.querySelector('.slides').addEventListener('keydown',event=>{if(event.key==='ArrowRight'||event.key==='ArrowLeft'){event.preventDefault();show(current+(event.key==='ArrowRight'?1:-1));}});
 show(0);
});

document.querySelectorAll('[data-filter]').forEach(button=>button.addEventListener('click',()=>{
 document.querySelectorAll('[data-filter]').forEach(b=>b.setAttribute('aria-pressed',String(button===b)));
 document.querySelectorAll('[data-category]').forEach(a=>a.hidden=button.dataset.filter!=='Все' && a.dataset.category!==button.dataset.filter);
}));

document.querySelectorAll('[data-tabs]').forEach(box=>{
 const tabs=[...box.querySelectorAll('[role=tab]')],panels=[...box.querySelectorAll('[role=tabpanel]')];
 function show(i){tabs.forEach((t,k)=>{t.setAttribute('aria-selected',String(k===i));t.tabIndex=k===i?0:-1});panels.forEach((p,k)=>p.hidden=k!==i)}
 tabs.forEach((t,i)=>{t.addEventListener('click',()=>show(i));t.addEventListener('keydown',e=>{const d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(d){const n=(i+d+tabs.length)%tabs.length;show(n);tabs[n].focus()}})});
 box.classList.add('ready');show(0);
});