// Tiny DOM helpers shared by the modules.
export const $ = (q, root = document) => root.querySelector(q);
export const $$ = (q, root = document) => [...root.querySelectorAll(q)];

// Korean and English text live side by side; CSS shows the one that matches <body>.
export const bi = (ko, en) => `<span class="ko">${ko}</span><span class="en">${en}</span>`;

export const setPressed = (el, on) => el.setAttribute('aria-pressed', on ? 'true' : 'false');

// Write innerHTML only when it changed, so unchanged text is not re-laid-out 25 times a second.
export function setHTML(el, html) {
  if (el.__html !== html) { el.__html = html; el.innerHTML = html; }
}
