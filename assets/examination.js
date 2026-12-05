'use strict';
for (const details of document.querySelectorAll('.form-embed')) {
  const load = () => { const frame = details.querySelector('iframe[data-src]'); if (details.open && frame && !frame.hasAttribute('src')) frame.src = frame.dataset.src; };
  details.addEventListener('toggle', load); load();
}
