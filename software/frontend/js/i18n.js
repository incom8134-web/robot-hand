// Korean / English switch. The language is a class on <body>; see css/base.css (.ko, .en).
import { $, setPressed } from './dom.js';

const listeners = new Set();
export const onLanguage = fn => listeners.add(fn);
export const isEnglish = () => document.body.classList.contains('en');

export function setLanguage(korean) {
  document.body.classList.toggle('ko-only', korean);
  document.body.classList.toggle('en', !korean);
  document.documentElement.lang = korean ? 'ko' : 'en';
  setPressed($('#lko'), korean);
  setPressed($('#len'), !korean);
  listeners.forEach(fn => fn(korean));
}

export function initLanguage() {
  $('#lko').addEventListener('click', () => setLanguage(true));
  $('#len').addEventListener('click', () => setLanguage(false));
}
