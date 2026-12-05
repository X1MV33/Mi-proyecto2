// Inserta la barra de contacto (datos iguales a las lonas anteriores)
const ICON_PHONE = (c) => `<svg viewBox="0 0 24 24" width="1em" height="1em"><path fill="${c}" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2z"/></svg>`;
const ICON_WA = (c, bg) => `<svg viewBox="0 0 32 32" width="1.1em" height="1.1em"><path fill="${c}" d="M16 2.5A13.4 13.4 0 0 0 4.4 22.6L2.6 29.4l7-1.8A13.4 13.4 0 1 0 16 2.5z"/><path fill="${bg}" d="M11.5 9.3c-.3-.6-.6-.6-.9-.6h-.8c-.3 0-.7.1-1.1.5-.4.4-1.4 1.4-1.4 3.4s1.5 3.9 1.7 4.2c.2.3 2.9 4.6 7.1 6.3 3.5 1.4 4.2 1.1 5 1 .8-.1 2.4-1 2.7-1.9.3-.9.3-1.7.2-1.9-.1-.2-.4-.3-.8-.5l-2.8-1.4c-.4-.1-.6-.2-.9.2l-1.2 1.5c-.2.3-.4.3-.8.1-.4-.2-1.7-.6-3.2-2-1.2-1-2-2.3-2.2-2.7-.2-.4 0-.6.2-.8l.6-.7c.2-.2.3-.4.4-.7.1-.3.1-.5 0-.7l-1.8-3.3z"/></svg>`;

document.querySelectorAll('[data-contacto]').forEach(el => {
  const c = el.dataset.color || '#000';
  const bg = el.dataset.bg || '#fff';
  const ic = el.dataset.icon || c;
  el.classList.add('contacto');
  el.innerHTML = `
    <span class="dir">Carr. Nacional 1076, Col. María Luisa, 65240 Sabinas Hidalgo, N.L.</span>
    <span class="tel">${ICON_WA(ic, bg)}81-82-07-77-91</span>
    <span class="tel">${ICON_PHONE(ic)}824-100-99-44</span>`;
  el.style.color = c;
});

// Pie compacto para flyers: solo teléfonos
document.querySelectorAll('[data-foot]').forEach(el => {
  const c = el.dataset.color || '#fff', bg = el.dataset.bg || '#000', ic = el.dataset.icon || c;
  el.classList.add('foot'); el.style.color = c;
  el.innerHTML = `<span class="t">${ICON_WA(ic, bg)}81-82-07-77-91</span><span class="t">${ICON_PHONE(ic)}824-100-99-44</span>`;
});
