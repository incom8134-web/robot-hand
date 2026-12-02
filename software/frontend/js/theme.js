// Light / dark. CSS colours come from variables on <body>. Canvas and WebGL cannot read CSS
// variables, so the same colours for those are repeated in THEME below. Change both together.
import { $, setPressed } from './dom.js';

export const THEME = {
  dark:  { ghost: 0xA46BFF, rimColor: 0x9B5CFF, rimStrength: 1.25, bone: '#B98CFF', joint: '#FFFFFF',
           edge: 'rgba(20,8,36,.9)', box: 'rgba(185,140,255,.6)', label: 'rgba(255,255,255,.74)', off: 'rgba(255,255,255,.74)' },
  light: { ghost: 0x16A6B0, rimColor: 0xC9DBEE, rimStrength: 0.5, bone: '#0E8F99', joint: '#0F172A',
           edge: '#FFFFFF', box: 'rgba(14,143,153,.65)', label: 'rgba(15,23,42,.7)', off: '#46526A' },
};

export let TH = THEME.light;
const listeners = new Set();
export const onTheme = fn => listeners.add(fn);

export function setTheme(light) {
  TH = light ? THEME.light : THEME.dark;
  document.body.classList.toggle('dark', !light);
  setPressed($('#thlight'), light);
  setPressed($('#thdark'), !light);
  try { localStorage.setItem('rh-theme', light ? 'light' : 'dark'); } catch (e) { /* storage can be blocked */ }
  listeners.forEach(fn => fn(TH));
}

export function initTheme() {
  $('#thlight').addEventListener('click', () => setTheme(true));
  $('#thdark').addEventListener('click', () => setTheme(false));
  let light = true;
  try {
    const saved = localStorage.getItem('rh-theme');
    light = saved ? saved === 'light' : !matchMedia('(prefers-color-scheme: dark)').matches;
  } catch (e) { /* keep the default */ }
  setTheme(light);
}
