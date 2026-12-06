import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Jet Flappy", page_icon="✈️", layout="centered")

st.title("✈️ Jet Flappy")
st.caption("Chạm vào màn hình, nhấn Space hoặc phím ↑ để tăng lực đẩy. Né các tháp thép và bay càng xa càng tốt.")

GAME_HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  html, body { margin:0; background:transparent; overflow:hidden; }
  body { display:flex; justify-content:center; }
  canvas { width:100%; max-width:400px; aspect-ratio:2/3; border-radius:14px;
           touch-action:none; cursor:pointer; outline:none; }
</style>
</head>
<body>
<canvas id="c" tabindex="0"></canvas>
<script>
const W = 400, H = 600, GROUND = 70;
const c = document.getElementById('c'), ctx = c.getContext('2d');
const dpr = window.devicePixelRatio || 1;
c.width = W * dpr; c.height = H * dpr; ctx.scale(dpr, dpr);

// --- Thông số chơi (chỉnh ở đây để đổi độ khó) ---
const GRAVITY = 0.42, THRUST = -7.2, GAP = 165, PIPE_W = 64, PIPE_SPACING = 215;
const BASE_SPEED = 2.6;

let state = 'ready', score = 0, best = 0, t = 0, overT = 0, groundX = 0;
try { best = +localStorage.getItem('jetbest') || 0; } catch (e) {}

const jet = { x: 100, y: H / 2, vy: 0, r: 13 };
let pipes = [], puffs = [];
const clouds = Array.from({ length: 5 }, (_, i) => ({
  x: Math.random() * W, y: 60 + Math.random() * 260,
  s: 0.6 + Math.random() * 0.8, v: 0.2 + Math.random() * 0.3
}));

function reset() { jet.y = H / 2; jet.vy = 0; pipes = []; puffs = []; score = 0; }

function thrust() {
  if (state === 'ready') state = 'play';
  if (state === 'play') jet.vy = THRUST;
  else if (state === 'over' && overT > 35) { reset(); state = 'ready'; }
}
c.addEventListener('pointerdown', e => { e.preventDefault(); c.focus(); thrust(); });
window.addEventListener('keydown', e => {
  if (['Space', 'ArrowUp', 'KeyW'].includes(e.code)) { e.preventDefault(); thrust(); }
});

function die() {
  state = 'over'; overT = 0;
  for (let i = 0; i < 24; i++) puffs.push({
    x: jet.x, y: jet.y, vx: (Math.random() - .5) * 6, vy: (Math.random() - .5) * 6,
    life: 1, big: true
  });
  if (score > best) { best = score; try { localStorage.setItem('jetbest', best); } catch (e) {} }
}

function hitsRect(rx, ry, rw, rh) {
  const cx = Math.max(rx, Math.min(jet.x, rx + rw));
  const cy = Math.max(ry, Math.min(jet.y, ry + rh));
  return (jet.x - cx) ** 2 + (jet.y - cy) ** 2 < jet.r ** 2;
}

function update() {
  t++;
  const speed = BASE_SPEED + Math.min(score * 0.04, 1.2);
  clouds.forEach(cl => { cl.x -= cl.v; if (cl.x < -80) cl.x = W + 80; });

  if (state !== 'over') groundX = (groundX - speed) % 24;

  if (state === 'ready') jet.y = H / 2 + Math.sin(t / 12) * 8;

  if (state === 'play') {
    jet.vy += GRAVITY; jet.y += jet.vy;

    const last = pipes[pipes.length - 1];
    if (!last || last.x < W - PIPE_SPACING) {
      pipes.push({ x: W, top: 90 + Math.random() * (H - GROUND - GAP - 180), passed: false });
    }
    for (const p of pipes) {
      p.x -= speed;
      if (!p.passed && p.x + PIPE_W < jet.x) { p.passed = true; score++; }
      if (hitsRect(p.x, 0, PIPE_W, p.top) || hitsRect(p.x, p.top + GAP, PIPE_W, H)) die();
    }
    pipes = pipes.filter(p => p.x > -PIPE_W - 10);

    if (jet.y > H - GROUND - jet.r) { jet.y = H - GROUND - jet.r; die(); }
    if (jet.y < jet.r) { jet.y = jet.r; jet.vy = 0; }

    if (t % 2 === 0) puffs.push({ x: jet.x - 26, y: jet.y + jet.vy * 0.5, vx: -speed, vy: 0, life: 1, big: false });
  }

  if (state === 'over') {
    overT++;
    if (jet.y < H - GROUND - jet.r) { jet.vy += GRAVITY; jet.y += jet.vy; }
    else jet.y = H - GROUND - jet.r;
  }

  puffs.forEach(p => { p.x += p.vx; p.y += p.vy; p.life -= p.big ? 0.025 : 0.04; });
  puffs = puffs.filter(p => p.life > 0);
}

function drawJet() {
  const ang = state === 'over' ? Math.min(jet.vy * 0.1, 1.4)
            : Math.max(-0.5, Math.min(jet.vy * 0.06, 0.8));
  ctx.save();
  ctx.translate(jet.x, jet.y); ctx.rotate(ang);

  // lửa phản lực
  if (state !== 'over') {
    const L = (state === 'play' && jet.vy < 0 ? 22 : 12) + Math.random() * 8;
    ctx.fillStyle = '#ff7a1a';
    ctx.beginPath(); ctx.moveTo(-20, -4); ctx.lineTo(-20 - L, 0); ctx.lineTo(-20, 4); ctx.fill();
    ctx.fillStyle = '#ffe27a';
    ctx.beginPath(); ctx.moveTo(-20, -2); ctx.lineTo(-20 - L * 0.55, 0); ctx.lineTo(-20, 2); ctx.fill();
  }
  // đuôi đứng
  ctx.fillStyle = '#3d4a63';
  ctx.beginPath(); ctx.moveTo(-20, -2); ctx.lineTo(-27, -15); ctx.lineTo(-14, -15); ctx.lineTo(-7, -2); ctx.fill();
  // cánh
  ctx.fillStyle = '#56667f';
  ctx.beginPath(); ctx.moveTo(-6, 2); ctx.lineTo(-17, 17); ctx.lineTo(-4, 17); ctx.lineTo(9, 2); ctx.fill();
  // thân
  const g = ctx.createLinearGradient(0, -8, 0, 8);
  g.addColorStop(0, '#f4f7fb'); g.addColorStop(1, '#a9b6c9');
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(26, 0); ctx.quadraticCurveTo(14, -9, -20, -6);
  ctx.lineTo(-20, 6); ctx.quadraticCurveTo(14, 9, 26, 0); ctx.fill();
  // sọc đỏ
  ctx.fillStyle = '#e8453c'; ctx.fillRect(-12, -1.5, 14, 3);
  // buồng lái
  ctx.fillStyle = '#4fc3f7';
  ctx.beginPath(); ctx.ellipse(8, -4, 7, 3.5, 0.1, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

function drawPipe(p) {
  const draw = (y, h, capY) => {
    const g = ctx.createLinearGradient(p.x, 0, p.x + PIPE_W, 0);
    g.addColorStop(0, '#3b4a63'); g.addColorStop(0.45, '#7e90ad'); g.addColorStop(1, '#2f3b50');
    ctx.fillStyle = g; ctx.fillRect(p.x, y, PIPE_W, h);
    ctx.fillStyle = '#26303f'; ctx.fillRect(p.x - 5, capY, PIPE_W + 10, 16);
    ctx.fillStyle = '#ff8a3d'; ctx.fillRect(p.x - 5, capY + 6, PIPE_W + 10, 3); // đèn cảnh báo
  };
  draw(0, p.top, p.top - 16);
  draw(p.top + GAP, H, p.top + GAP);
}

function text(s, x, y, size, color, align = 'center') {
  ctx.font = `800 ${size}px system-ui, sans-serif`;
  ctx.textAlign = align; ctx.lineWidth = size / 6; ctx.strokeStyle = 'rgba(10,14,30,.7)';
  ctx.strokeText(s, x, y); ctx.fillStyle = color; ctx.fillText(s, x, y);
}

function draw() {
  // bầu trời hoàng hôn
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, '#1b1f4b'); sky.addColorStop(0.55, '#7b4a8c'); sky.addColorStop(1, '#ff9a5a');
  ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);

  ctx.fillStyle = 'rgba(255,255,255,.14)';
  clouds.forEach(cl => {
    ctx.beginPath();
    ctx.ellipse(cl.x, cl.y, 46 * cl.s, 14 * cl.s, 0, 0, Math.PI * 2);
    ctx.ellipse(cl.x + 22 * cl.s, cl.y - 9 * cl.s, 28 * cl.s, 12 * cl.s, 0, 0, Math.PI * 2);
    ctx.fill();
  });

  pipes.forEach(drawPipe);

  puffs.forEach(p => {
    ctx.globalAlpha = Math.max(p.life, 0) * (p.big ? 0.9 : 0.5);
    ctx.fillStyle = p.big ? '#ff8a3d' : '#ffffff';
    ctx.beginPath(); ctx.arc(p.x, p.y, p.big ? 6 * p.life + 2 : 4 * p.life + 1, 0, Math.PI * 2); ctx.fill();
  });
  ctx.globalAlpha = 1;

  // mặt đất / đường băng
  ctx.fillStyle = '#242a38'; ctx.fillRect(0, H - GROUND, W, GROUND);
  ctx.fillStyle = '#f2c14e';
  for (let x = groundX; x < W; x += 24) ctx.fillRect(x, H - GROUND + 30, 12, 4);

  if (!(state === 'over' && overT < 20 && jet.y >= H - GROUND - jet.r - 1)) drawJet();

  if (state === 'play') text(score, W / 2, 90, 54, '#fff');
  if (state === 'ready') {
    text('JET FLAPPY', W / 2, 190, 40, '#fff');
    text('Chạm hoặc nhấn Space để bay', W / 2, 330, 18, '#ffe27a');
    text('Kỷ lục: ' + best, W / 2, 360, 16, '#fff');
  }
  if (state === 'over') {
    ctx.fillStyle = 'rgba(10,14,30,.6)'; ctx.fillRect(60, 200, 280, 170);
    text('Rơi rồi!', W / 2, 250, 34, '#ff8a3d');
    text('Điểm: ' + score, W / 2, 296, 24, '#fff');
    text('Kỷ lục: ' + best, W / 2, 328, 20, '#ffe27a');
    if (overT > 35) text('Chạm để chơi lại', W / 2, 358, 15, '#fff');
  }
}

// vòng lặp cố định 60 bước/giây (chạy đúng tốc độ trên màn 120Hz)
let last = 0, acc = 0;
function loop(ts) {
  acc += Math.min(ts - last, 100); last = ts;
  while (acc >= 1000 / 60) { update(); acc -= 1000 / 60; }
  draw(); requestAnimationFrame(loop);
}
requestAnimationFrame(ts => { last = ts; loop(ts); });
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=620, scrolling=False)
