(() => {
  const button=document.querySelector('.masthead .menu-toggle');
  const menu=document.getElementById('mobile-menu');
  if(!button || !menu)return;
  const set=open=>{
    button.setAttribute('aria-expanded',String(open));
    menu.hidden=!open;
  };
  button.addEventListener('click',()=>set(menu.hidden));
  document.addEventListener('click',e=>{if(!button.contains(e.target))set(false)});
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && !menu.hidden){set(false);button.focus()}
  });
  matchMedia('(max-width:960px)').addEventListener('change',()=>set(false));
})();
