const toggle=document.querySelector('.menu-toggle');
const nav=document.querySelector('#main-nav');
if(toggle&&nav){toggle.hidden=false;document.documentElement.classList.add('js');toggle.addEventListener('click',()=>{const open=toggle.getAttribute('aria-expanded')==='true';toggle.setAttribute('aria-expanded',String(!open));nav.classList.toggle('is-open',!open);});document.addEventListener('keydown',event=>{if(event.key==='Escape'&&nav.classList.contains('is-open')){toggle.setAttribute('aria-expanded','false');nav.classList.remove('is-open');toggle.focus();}});}
const form=document.querySelector('#inquiry-form');
if(form){form.addEventListener('submit',event=>{event.preventDefault();document.querySelector('#form-status').textContent='Поля заполнены корректно. Это тест: заявка не отправлена, данные не сохранены.';});form.querySelector('button').disabled=false;form.addEventListener('input',()=>{document.querySelector('#form-status').textContent='';});}
