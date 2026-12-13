const toggle=document.querySelector('.menu-toggle');
const nav=document.querySelector('#main-nav');
if(toggle&&nav){toggle.hidden=false;document.documentElement.classList.add('js');toggle.addEventListener('click',()=>{const open=toggle.getAttribute('aria-expanded')==='true';toggle.setAttribute('aria-expanded',String(!open));nav.classList.toggle('is-open',!open);});document.addEventListener('keydown',event=>{if(event.key==='Escape'&&nav.classList.contains('is-open')){toggle.setAttribute('aria-expanded','false');nav.classList.remove('is-open');toggle.focus();}});}

// Only pass the public page title / offer, never visitor details.
document.addEventListener('click', event => {
  const link = event.target.closest('main a[href*="contact.html"]');
  if (!link) return;
  const url = new URL(link.href);
  const offer = link.closest('.price-item')?.querySelector('.price-item-title')?.textContent.trim();
  const label = (offer || link.textContent).trim().replace(/\s+/g,' ');
  const heading = document.querySelector('h1')?.innerText.replace(/\s+/g,' ');
  const topic = document.querySelector('.cover') ? 'Задача для GALAY ADVISORY' :
    (heading + ' — ' + label).slice(0,120);
  url.searchParams.set('topic', topic.replace(/\s+/g,' '));
  link.href = url;
});
const form = document.querySelector('#inquiry-form');
if (form) {
  const field = key => form.elements.namedItem(key);
  const topic = new URLSearchParams(location.search).get('topic');
  if (topic) field('topic').value = topic.slice(0,120);
  const send = form.querySelector('[type=submit]');
  const status = document.querySelector('#form-status');
  const backup = document.querySelector('#backup');
  const draft = document.querySelector('#draft');
  const direct = form.dataset.endpoint;
  form.hidden = false;
  if (direct) {
    send.textContent = 'Отправить заявку';
    document.querySelector('#delivery').textContent = 'Используем ваше имя, адрес и описание задачи для ответа на обращение.';
  }
  form.oninput = event => {
    event.target.setCustomValidity('');
    status.textContent = '';
    backup.hidden = true;
  };
  document.querySelector('#copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText(draft.value);
      status.textContent = 'Письмо скопировано. Вставьте его в сообщение для evgeniy@igalay.com.';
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
    for (const key of ['topic','name','email','task']) {
      data[key] = data[key].trim();
      if (!data[key]) {
        field(key).setCustomValidity('Заполните поле.');
        field(key).reportValidity();
        return;
      }
    }
    const message = data.task + '\n\n' + data.name + '\n' + data.email;
    draft.value = data.topic + '\n\n' + message;
    if (!direct) {
      backup.hidden = false;
      status.textContent = 'Если почта не открылась, скопируйте текст ниже.';
      location.href = 'mailto:evgeniy@igalay.com?subject=' + encodeURIComponent(data.topic) + '&body=' + encodeURIComponent(message);
      return;
    }
    send.disabled = true;
    status.textContent = 'Отправляем…';
    const controller = new AbortController();
    const timer = setTimeout(()=>controller.abort(),20000);
    try {
      const result = await fetch(direct,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:controller.signal});
      if (!result.ok || (await result.json()).accepted !== true) throw Error();
      form.reset();
      backup.hidden = true;
      draft.value = '';
      status.textContent = 'Почтовый сервер принял заявку. Ответ придёт на указанный email.';
      document.dispatchEvent(new CustomEvent('galay:inquiry'));
    } catch {
      status.textContent = 'Отправку подтвердить не удалось. Напишите Евгению напрямую или позвоните.';
      backup.hidden = false;
    } finally {
      clearTimeout(timer);
      send.disabled = false;
    }
  };
}
