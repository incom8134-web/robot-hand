// The camera well. With a real camera the server streams video (an <img> on top) and this
// canvas stays empty. Without one it draws a 21-point demo skeleton per connected hand,
// animated from that hand's curl values.
import { isEnglish } from './i18n.js';

const LINKS = [[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[9,10],[10,11],[11,12],
               [13,14],[14,15],[15,16],[0,17],[17,18],[18,19],[19,20],[5,9],[9,13],[13,17]];
const SPEC = [
  { x: 0, y: -46 },
  { base: { x: -27, y: -24 }, ang: -54, len: [21, 17, 14] },
  { base: { x: -24, y: 8 },   ang: -8,  len: [31, 20, 14] },
  { base: { x: -7,  y: 10 },  ang: -1,  len: [33, 21, 15] },
  { base: { x: 8,   y: 7 },   ang: 5,   len: [30, 19, 14] },
  { base: { x: 24,  y: 2 },   ang: 13,  len: [25, 16, 12] },
];
const LEAN = [16, 26, 22], SHRINK = [0.42, 0.72, 0.82];

function landmarks(curl) {
  const pts = [{ x: SPEC[0].x, y: SPEC[0].y }];
  for (let f = 0; f < 5; f++) {
    const s = SPEC[f + 1], c = curl[f];
    let x = s.base.x, y = s.base.y, a = s.ang;
    pts.push({ x, y });
    for (let i = 0; i < 3; i++) {
      a += (f === 0 ? 1 : -1) * c * LEAN[i];
      const r = (a - 90) * Math.PI / 180, len = s.len[i] * (1 - c * SHRINK[i]);
      x += len * Math.cos(r); y -= len * Math.sin(r);
      pts.push({ x, y });
    }
  }
  return pts;
}

export function createCameraView(canvas) {
  const ctx = canvas.getContext('2d');
  let drift = 0;

  /**
   * @param hands  [{ side: 'left'|'right', curl: number[5] }] for connected hands
   * @param opts   { on: boolean, skeleton: boolean, theme }
   */
  return function draw(hands, { on, skeleton, theme }) {
    const dpr = Math.min(devicePixelRatio, 2), w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) { canvas.width = w * dpr; canvas.height = h * dpr; }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    if (!on) {
      ctx.fillStyle = theme.off; ctx.font = '400 14px Outfit,"Noto Sans KR",sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(isEnglish() ? 'Camera off' : '카메라 꺼짐', w / 2, h / 2 + 30);
      return;
    }
    if (!skeleton) return;

    drift += 0.012;
    const n = hands.length || 1;
    const sc = Math.min(w / (n === 1 ? 260 : 420), h / 230);
    hands.forEach(({ side, curl }, i) => {
      const mir = side === 'left' ? -1 : 1;
      const ox = w * (n === 1 ? 0.5 : (i === 0 ? 0.27 : 0.73)) + Math.sin(drift + i) * 10;
      const oy = h * 0.60 + Math.cos(drift * 0.8 + i) * 7;
      const rot = Math.sin(drift * 0.6 + i) * 0.06;
      const P = landmarks(curl).map(p => {
        const px = p.x * mir;
        return { x: ox + (px * Math.cos(rot) - p.y * Math.sin(rot)) * sc, y: oy - (px * Math.sin(rot) + p.y * Math.cos(rot)) * sc };
      });
      const xs = P.map(p => p.x), ys = P.map(p => p.y);
      const x0 = Math.min(...xs) - 18, x1 = Math.max(...xs) + 18, y0 = Math.min(...ys) - 18, y1 = Math.max(...ys) + 18;

      ctx.strokeStyle = theme.box; ctx.lineWidth = 1.6; ctx.lineCap = 'round';
      [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]].forEach(([bx, by, sx, sy]) => {
        ctx.beginPath(); ctx.moveTo(bx + 16 * sx, by); ctx.lineTo(bx, by); ctx.lineTo(bx, by + 16 * sy); ctx.stroke();
      });
      ctx.fillStyle = theme.label; ctx.font = '500 11px "IBM Plex Mono",monospace'; ctx.textAlign = 'left';
      ctx.fillText(side === 'left' ? 'L' : 'R', x0 + 2, y0 - 7);
      ctx.strokeStyle = theme.bone; ctx.lineWidth = 3.2;
      LINKS.forEach(([a, b]) => { ctx.beginPath(); ctx.moveTo(P[a].x, P[a].y); ctx.lineTo(P[b].x, P[b].y); ctx.stroke(); });
      P.forEach((p, k) => {
        ctx.beginPath(); ctx.arc(p.x, p.y, k === 0 ? 5 : 3.5, 0, 7);
        ctx.fillStyle = theme.joint; ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = theme.edge; ctx.stroke();
      });
    });
  };
}
