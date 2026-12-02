// Minimize / expand for the two hand cards. The stage grid is one CSS variable, --cols:
// a minimized hand is a 72 px strip, and the camera and the other hand share the rest.
import { $ } from './dom.js';

const STRIP = '72px';

export function createLayout(stage, cards) {
  const sides = Object.keys(cards);
  const minimized = {};
  const saved = side => {
    try { const v = localStorage.getItem(`rh-min-${side}`); return v === null ? null : v === '1'; } catch (e) { return null; }
  };

  function apply() {
    const col = side => (minimized[side] ? STRIP : 'minmax(0,1fr)');
    const open = sides.filter(s => !minimized[s]).length;
    const camera = open === 2 ? 'minmax(0,1.15fr)' : open === 1 ? 'minmax(0,1.5fr)' : 'minmax(0,1fr)';
    stage.style.setProperty('--cols', `${col('left')} ${camera} ${col('right')}`);
    sides.forEach(s => cards[s].root.classList.toggle('collapsed', !!minimized[s]));
  }

  function set(side, on, { focus = false } = {}) {
    minimized[side] = on;
    try { localStorage.setItem(`rh-min-${side}`, on ? '1' : '0'); } catch (e) { /* storage can be blocked */ }
    apply();
    if (focus) (on ? $('[data-expand]', cards[side].root) : $('[data-min]', cards[side].root)).focus({ preventScroll: true });
  }

  sides.forEach(side => {
    $('[data-min]', cards[side].root).addEventListener('click', () => set(side, true, { focus: true }));
    $('[data-expand]', cards[side].root).addEventListener('click', () => set(side, false, { focus: true }));
  });

  return {
    isMinimized: side => !!minimized[side],
    /** First layout: a saved choice wins; otherwise a hand that is not connected starts minimized. */
    init(connectedByHand) {
      sides.forEach(s => { minimized[s] = saved(s) ?? !connectedByHand[s]; });
      apply();
    },
  };
}
