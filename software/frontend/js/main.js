// Wires the pieces together: server link -> state -> cards, camera well and dock.
import { $, $$, bi, setHTML, setPressed } from './dom.js';
import { initLanguage } from './i18n.js';
import { initTheme, onTheme, TH } from './theme.js';
import { connect, send } from './transport.js';
import { createHandCard } from './hand-card.js';
import { createCameraView } from './camera-view.js';
import { createLayout } from './layout.js';

const notice = $('#notice');
const cards = {};
let hello = null, layout = null, link = 'closed', last = null, activeGesture = null, camOn = true;
const drawCamera = createCameraView($('#cam'));

initLanguage();
initTheme();

/* ---------- notice ---------- */
function renderNotice() {
  if (link !== 'open') {
    notice.className = 'notice err'; notice.hidden = false;
    setHTML(notice, bi('제어 서버에 연결되지 않았습니다. 터미널에서 <b>python -m robothand</b> 를 실행하세요.',
                       'Not connected to the control server. Run <b>python -m robothand</b> in a terminal.'));
  } else if (hello?.simulated) {
    notice.className = 'notice'; notice.hidden = false;
    setHTML(notice, bi('<b>데모 모드</b> · 가상 손입니다. 실제 하드웨어에는 연결되어 있지 않습니다.',
                       '<b>Demo mode</b> · simulated hand. Not connected to real hardware.'));
  } else notice.hidden = true;
}

/* ---------- first message from the server: build the hand cards ---------- */
function onHello(msg) {
  hello = msg;
  $('#hz').textContent = `${msg.control_hz} Hz`;
  if (!layout) {      // a reconnect sends hello again: keep the cards, they hold WebGL contexts
    for (const side of msg.hands) cards[side] = createHandCard(side, $(`#card-${side}`), msg);
    layout = createLayout($('#stage'), cards);
  }
  const feed = $('#feed');
  if (msg.mode === 'camera') feed.src = '/camera.mjpg';
  setHTML($('#cammode'), msg.mode === 'camera' ? bi('카메라 연결됨', 'Camera live') : bi('데모 추적', 'Demo tracking'));
  renderNotice();
}

/* ---------- state stream ---------- */
let firstState = true;
function onState(msg) {
  last = msg;
  if (firstState) {   // now we know which hands are connected: collapse the ones that are not
    firstState = false;
    layout.init(Object.fromEntries(Object.entries(msg.hands).map(([s, h]) => [s, h.connected])));
  }
  let connected = 0, anyTracking = false;
  for (const [side, hs] of Object.entries(msg.hands)) {
    cards[side]?.update(hs);
    if (hs.connected) { connected++; anyTracking ||= hs.tracking; }
  }
  if (anyTracking) { activeGesture = null; $$('[data-g]').forEach(b => setPressed(b, false)); }

  $('#conncount').textContent = `${connected} / ${Object.keys(msg.hands).length}`;
  $('#dot').classList.toggle('off', connected === 0);

  const sys = msg.system;
  $('#volt').textContent = sys.volts.toFixed(1) + ' V';
  $('#amps').textContent = sys.amps.toFixed(2) + ' A';
  $('#lat').textContent = sys.latency_ms == null ? '—' : `${Math.round(sys.latency_ms)} ms`;
  setHTML($('#fault'), sys.fault === 'user_stop' ? bi('사용자 정지', 'User stop') : bi('없음', 'None'));
  renderCameraTiles(msg.hands);
}

function renderCameraTiles(hands) {
  const host = $('#camtiles');
  if (!host.children.length) {
    for (const side of hello.hands) {
      const t = document.createElement('div');
      t.className = 'tile'; t.dataset.side = side;
      t.innerHTML = `<span class="k">${bi(side === 'left' ? '왼손' : '오른손', side === 'left' ? 'Left hand' : 'Right hand')}</span>` +
        '<i class="led"></i><div><div class="state"></div><div class="note"></div></div>';
      host.appendChild(t);
    }
  }
  for (const t of host.children) {
    const hs = hands[t.dataset.side];
    const state = !hs.connected ? bi('연결 안 됨', 'Disconnected') : hs.tracking ? bi('추종 중', 'Following') : bi('대기', 'Standby');
    const note = !hs.connected ? bi('보드를 연결하세요', 'Connect the board')
      : hs.tracking ? bi('손동작을 따라갑니다', 'Mirroring your hand') : bi('동작 명령을 기다립니다', 'Waiting for a gesture');
    setHTML($('.state', t), state); setHTML($('.note', t), note);
    const led = $('.led', t);
    led.classList.toggle('idle', !hs.connected);
    led.classList.toggle('warn', hs.connected && !hs.tracking);
  }
}

/* ---------- dock and top bar ---------- */
$$('[data-g]').forEach(b => b.addEventListener('click', () => {
  send({ type: 'gesture', name: b.dataset.g });
  activeGesture = b.dataset.g;
  $$('[data-g]').forEach(x => setPressed(x, x === b));
}));
$('#zero').addEventListener('click', () => {
  send({ type: 'zero' });
  activeGesture = null; $$('[data-g]').forEach(b => setPressed(b, false));
});
$('#estop').addEventListener('click', () => send({ type: 'stop' }));
$('#camtoggle').addEventListener('click', function () {
  camOn = !camOn; setPressed(this, camOn); $('#feed').hidden = !camOn || hello?.mode !== 'camera';
});

onTheme(look => Object.values(cards).forEach(c => c.setLook(look)));

/* ---------- animation loop ---------- */
function frame() {
  if (hello && last) {
    for (const [side, card] of Object.entries(cards)) if (!layout.isMinimized(side)) card.frame();
    const hands = Object.entries(last.hands)
      .filter(([, hs]) => hs.connected)
      .map(([side]) => ({ side, curl: cards[side].curl }));
    drawCamera(hands, { on: camOn, skeleton: hello.mode !== 'camera', theme: TH });
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

connect({
  onHello,
  onState,
  onError: m => console.warn('server:', m),
  onStatus: s => { link = s; if (s === 'closed') { firstState = true; } renderNotice(); },
});
