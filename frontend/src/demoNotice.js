import './demo-notice.css';

if(import.meta.env.VITE_PUBLIC_DEMO==='true'){
  const notice=document.createElement('aside');
  notice.className='hosted-demo-notice';
  notice.setAttribute('aria-label','Public demonstration');
  const tag=document.createElement('strong');tag.textContent='PUBLIC DEMO';
  const copy=document.createElement('span');copy.textContent='Use public test services only. Monitoring history, accounts and shareable pages may reset; scheduled monitoring is disabled.';
  notice.append(tag,copy);
  document.body.prepend(notice);
}
