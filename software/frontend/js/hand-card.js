// One hand card: 3D model, three readouts, five finger bars, three switches, and the
// slim strip it collapses into. Built from the server's state; holds no hand logic.
import { $, bi, setHTML, setPressed } from './dom.js';
import { createHandView } from './hand-view.js';
import { TH } from './theme.js';
import { send } from './transport.js';

export const HAND_LABEL = {
  left:  { ko: '왼손', en: 'Left hand' },
  right: { ko: '오른손', en: 'Right hand' },
};
const FINGER_LABEL = {
  thumb: ['엄지', 'Thumb'], index: ['검지', 'Index'], middle: ['중지', 'Middle'],
  ring: ['약지', 'Ring'], pinky: ['소지', 'Pinky'],
};
const HOT_C = 50, HIGH_AMPS = 6, HIGH_GAP = 0.12;   // thresholds for the amber LEDs: placeholders until tested on hardware

const ICON = {
  temp: '<path d="M10 5a2 2 0 1 1 4 0v8.6a4 4 0 1 1-4 0z"/><path d="M12 10v6"/>',
  amp: '<path d="M13 3 5 13.5h6L10 21l8-10.5h-6z"/>',
  gap: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="2.6"/>',
};
const tile = (key, ko, en, unit) => `
  <div class="tile"><span class="k">${bi(ko, en)}</span><i class="led" data-led="${key}"></i>
    <b class="v"><span data-v="${key}">–</span><span class="u">${unit}</span></b>
    <svg class="ic" viewBox="0 0 24 24">${ICON[key]}</svg></div>`;

export function createHandCard(side, root, hello) {
  const L = HAND_LABEL[side];
  root.innerHTML = `
    <button type="button" class="rail" data-expand aria-label="${L.ko} 펼치기 · Expand ${L.en}">
      <span class="ibtn"><svg class="ic" viewBox="0 0 24 24"><path d="M9 4H4v5M15 4h5v5M9 20H4v-5M15 20h5v-5"/></svg></span>
      <span class="rname">${bi(L.ko, L.en)}</span>
      <i class="dot off" data-raildot></i>
      <span class="rstat" data-railstat></span>
    </button>
    <div class="body">
      <div class="hero">
        <canvas></canvas>
        <div class="loading" data-load>${bi('CAD 모델 불러오는 중', 'Loading CAD model')}</div>
        <div class="hero-top">
          <h2 class="display">${bi(L.ko, L.en)}</h2>
          <div style="display:flex;gap:8px;align-items:center">
            <span class="chip"><i class="dot off" data-livedot></i><span data-live>OFF</span></span>
            <button type="button" class="ibtn" data-min aria-label="${L.ko} 접기 · Minimize ${L.en}">
              <svg class="ic" viewBox="0 0 24 24"><path d="M5 12h14"/></svg></button>
          </div>
        </div>
        <div class="hero-bl">
          <button type="button" class="ibtn" data-reset aria-label="시점 초기화 · Reset view">
            <svg class="ic" viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4.5h4.5"/></svg></button>
          <span class="chip accent">${hello.control_hz} Hz</span>
        </div>
        <div class="tech">
          <div>STS3215 × 5 · ID ${hello.servo_ids[0]}–${hello.servo_ids.at(-1)}</div>
          <div>12 V rail</div>
          <div>${bi('마디 각도는 모델 추정', 'joint angles estimated')}</div>
        </div>
      </div>
      <div class="tiles">
        ${tile('temp', '최고 온도', 'Max temp', '°C')}
        ${tile('amp', '전류', 'Current', 'A')}
        ${tile('gap', '최대 오차', 'Max gap', '%')}
      </div>
      <div class="strip" data-strip></div>
      <div class="chips">
        <button type="button" class="chip" data-tracking aria-pressed="false">${bi('추적 따라가기', 'Follow tracking')}</button>
        <button type="button" class="chip" data-torque aria-pressed="false">${bi('토크', 'Torque')}</button>
        <button type="button" class="chip" data-connect aria-pressed="false"></button>
      </div>
    </div>`;

  // finger bars
  const rows = hello.fingers.map((name, i) => {
    const row = document.createElement('div');
    row.className = 'frow';
    row.innerHTML = `<span class="fname">${bi(...FINGER_LABEL[name])}</span><span class="fid">ID${hello.servo_ids[i]}</span>` +
      '<span class="track smooth"><span class="act"></span><span class="cmd"></span></span><span class="fgap"></span>';
    $('[data-strip]', root).appendChild(row);
    return { act: $('.act', row), cmd: $('.cmd', row), gap: $('.fgap', row) };
  });

  const q = sel => $(sel, root);
  const led = (key, state) => {
    const el = q(`[data-led="${key}"]`);
    el.classList.toggle('warn', state === 'warn');
    el.classList.toggle('idle', state === 'idle');
  };

  let current = null;                       // last state of this hand
  const shown = { act: Array(5).fill(0), cmd: Array(5).fill(0) };   // smoothed values for the 3D view
  const target = { act: null, cmd: null };                          // latest values from the server
  let view = null;

  createHandView(q('canvas'), { mirror: side === 'left', accent: TH.ghost, rim: TH.rimStrength })
    .then(v => { view = v; v.setLook(TH); q('[data-load]').classList.add('gone'); })
    .catch(err => {
      console.error(err);
      q('[data-load]').innerHTML = bi('CAD 모델을 불러오지 못했습니다', 'CAD model failed to load');
    });

  q('[data-reset]').addEventListener('click', () => view?.resetView());
  q('[data-tracking]').addEventListener('click', () => current && send({ type: 'tracking', hand: side, on: !current.tracking }));
  q('[data-torque]').addEventListener('click', () => current && send({ type: 'torque', hand: side, on: !current.torque }));
  q('[data-connect]').addEventListener('click', () => current && send({ type: 'connect', hand: side, on: !current.connected }));

  return {
    side,
    root,

    update(hs) {
      current = hs;
      target.act = hs.fingers.map(f => f.act);
      target.cmd = hs.fingers.map(f => f.cmd);
      let tmax = 0, amps = 0, gmax = 0;
      hs.fingers.forEach((f, i) => {
        const r = rows[i], gap = f.cmd - f.act;
        r.act.style.width = (f.act * 100).toFixed(1) + '%';
        r.cmd.style.left = (f.cmd * 100).toFixed(1) + '%';
        r.gap.textContent = (Math.abs(gap) < 0.005 ? ' ' : gap > 0 ? '+' : '−') + Math.abs(gap).toFixed(2);
        r.gap.classList.toggle('hi', Math.abs(gap) > HIGH_GAP);
        tmax = Math.max(tmax, f.temp); amps += f.load; gmax = Math.max(gmax, Math.abs(gap));
      });
      q('[data-v="temp"]').textContent = tmax.toFixed(0);
      q('[data-v="amp"]').textContent = amps.toFixed(2);
      q('[data-v="gap"]').textContent = (gmax * 100).toFixed(0);
      const off = !hs.connected;
      led('temp', off ? 'idle' : tmax > HOT_C ? 'warn' : 'ok');
      led('amp', off ? 'idle' : amps > HIGH_AMPS ? 'warn' : 'ok');
      led('gap', off ? 'idle' : gmax > HIGH_GAP ? 'warn' : 'ok');

      setPressed(q('[data-tracking]'), hs.tracking);
      setPressed(q('[data-torque]'), hs.torque);
      setPressed(q('[data-connect]'), hs.connected);
      setHTML(q('[data-connect]'), hs.connected ? bi('연결됨', 'Connected') : bi('연결 끊김', 'Disconnected'));
      q('[data-live]').textContent = hs.connected ? 'LIVE' : 'OFF';
      q('[data-livedot]').classList.toggle('off', !hs.connected);
      q('[data-raildot]').classList.toggle('off', !hs.connected);
      setHTML(q('[data-railstat]'), hs.connected ? bi('연결됨', 'Live') : bi('연결 안 됨', 'Not connected'));
    },

    /** Called every animation frame: ease the 3D pose toward the latest values. */
    frame() {
      if (!view || !target.act) return;
      for (let i = 0; i < 5; i++) {
        shown.act[i] += (target.act[i] - shown.act[i]) * 0.35;
        shown.cmd[i] += (target.cmd[i] - shown.cmd[i]) * 0.35;
      }
      view.update(shown.act, shown.cmd);
    },

    /** Smoothed measured curl, used to animate the skeleton in demo mode. */
    get curl() { return shown.act; },
    setLook(look) { view?.setLook(look); },
  };
}
