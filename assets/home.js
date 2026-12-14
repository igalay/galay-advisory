(() => {
  const list = document.querySelector('#goals .goal-list');
  const headings = [...list.querySelectorAll('h3')];
  const narrow = matchMedia('(max-width: 800px)');
  const buttons = headings.map(h => {
    const b = document.createElement('button');
    b.type = 'button';
    b.append(...h.childNodes);
    h.append(b);
    b.setAttribute('aria-controls', h.nextElementSibling.id);
    b.addEventListener('click', () => {
      const collapse = narrow.matches && b.getAttribute('aria-expanded') === 'true';
      select(collapse ? null : h);
      if (narrow.matches && h.getBoundingClientRect().top < 0)
        h.scrollIntoView({block:'start'});
      history.replaceState(history.state, '', collapse ? '#goals' : '#'+h.id);
    });
    return b;
  });
  function select(target) {
    headings.forEach((h,i) => {
      buttons[i].setAttribute('aria-expanded', String(h === target));
      h.nextElementSibling.hidden = h !== target;
    });
  }
  function restore() {
    select(headings.find(h => '#'+h.id === location.hash) || (narrow.matches ? null : headings[0]));
  }
  list.classList.add('interactive');
  restore();
  window.addEventListener('hashchange',restore);
  narrow.addEventListener('change',()=>{
    if (!narrow.matches && buttons.every(b=>b.getAttribute('aria-expanded')==='false')) select(headings[0]);
  });
  list.addEventListener('click',e=>{
    if(e.target.closest('button') && typeof countEvent==='function') countEvent('recommend');
  });
})();
