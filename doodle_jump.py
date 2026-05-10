import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Doodle Jump", page_icon="🐸", layout="centered")

st.markdown("""
<style>
    body, .stApp { background: #1a1a2e; }
    .block-container { padding: 1rem 1rem 0; max-width: 520px; }
    header, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

GAME_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Doodle Jump</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');

  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    background: #1a1a2e;
    display: flex;
    justify-content: center;
    align-items: flex-start;
    font-family: 'Press Start 2P', monospace;
    overflow: hidden;
  }

  #gameWrapper {
    position: relative;
    width: 400px;
    user-select: none;
  }

  #hud {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 6px 6px;
    color: #00ffcc;
    font-size: 10px;
    text-shadow: 0 0 8px #00ffcc88;
  }

  canvas {
    display: block;
    width: 400px;
    height: 580px;
    border-left: 2px solid #00ffcc33;
    border-right: 2px solid #00ffcc33;
    border-bottom: 2px solid #00ffcc33;
    background: #0d0d1a;
    image-rendering: pixelated;
  }

  #overlay {
    position: absolute;
    top: 36px;
    left: 0; right: 0; bottom: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 18px;
    background: rgba(10,10,26,0.88);
    backdrop-filter: blur(4px);
    z-index: 10;
  }

  #overlay h1 {
    font-size: 22px;
    color: #00ffcc;
    text-shadow: 0 0 20px #00ffcc, 0 0 40px #00ffcc66;
    text-align: center;
    line-height: 1.6;
    letter-spacing: 2px;
  }

  #overlay .sub {
    font-size: 8px;
    color: #88ddcc;
    text-align: center;
    line-height: 2;
  }

  #overlay .score-display {
    font-size: 11px;
    color: #ffdd44;
    text-shadow: 0 0 10px #ffdd44;
  }

  #startBtn {
    background: transparent;
    border: 2px solid #00ffcc;
    color: #00ffcc;
    font-family: 'Press Start 2P', monospace;
    font-size: 11px;
    padding: 12px 28px;
    cursor: pointer;
    text-shadow: 0 0 8px #00ffcc;
    box-shadow: 0 0 16px #00ffcc44, inset 0 0 16px #00ffcc11;
    transition: all 0.2s;
    letter-spacing: 1px;
  }
  #startBtn:hover {
    background: #00ffcc22;
    box-shadow: 0 0 28px #00ffcc88, inset 0 0 20px #00ffcc22;
    transform: scale(1.05);
  }

  #controls {
    padding: 8px 6px 4px;
    display: flex;
    justify-content: center;
    gap: 12px;
  }

  .ctrl-btn {
    background: transparent;
    border: 2px solid #00ffcc44;
    color: #00ffcc99;
    font-size: 20px;
    width: 64px;
    height: 42px;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.1s;
    line-height: 1;
  }
  .ctrl-btn:active, .ctrl-btn.pressed {
    background: #00ffcc22;
    border-color: #00ffcc;
    color: #00ffcc;
    transform: scale(0.95);
  }
</style>
</head>
<body>
<div id="gameWrapper">
  <div id="hud">
    <span id="scoreDisplay">SCORE: 0</span>
    <span id="highDisplay">BEST: 0</span>
  </div>
  <canvas id="canvas" width="400" height="580"></canvas>
  <div id="controls">
    <button class="ctrl-btn" id="leftBtn">◀</button>
    <button class="ctrl-btn" id="rightBtn">▶</button>
  </div>
  <div id="overlay">
    <h1>DOODLE<br>JUMP</h1>
    <p class="sub">← → KEYS or BUTTONS to move<br>Avoid falling • Reach the stars!</p>
    <button id="startBtn">START GAME</button>
  </div>
</div>

<script>
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const W = 400, H = 580;

// Colors
const C = {
  bg: '#0d0d1a',
  bgLine: '#1a1a3a',
  platform: '#00ffcc',
  platformBreak: '#ff6644',
  platformMove: '#44aaff',
  platformSpring: '#ffdd44',
  player: '#00ffcc',
  playerEye: '#0d0d1a',
  spring: '#ffdd44',
  star: '#ffdd4488',
  particle: '#00ffcc',
  text: '#00ffcc',
};

let score = 0, highScore = 0, gameState = 'idle';
let keys = { left: false, right: false };

// Player
let p = {};
// Platforms
let platforms = [];
// Particles
let particles = [];
// Camera
let camY = 0;

// Stars (bg)
let stars = [];
for (let i = 0; i < 60; i++) {
  stars.push({ x: Math.random()*W, y: Math.random()*H*4, r: Math.random()*1.5+0.3, twinkle: Math.random()*Math.PI*2 });
}

function resetGame() {
  score = 0;
  camY = 0;
  particles = [];
  p = {
    x: W/2 - 20,
    y: H - 100,
    w: 40, h: 40,
    vx: 0, vy: 0,
    facing: 1,
    jumpStretch: 1,
  };
  platforms = [];
  // Starting solid platform under player
  platforms.push({ x: W/2-50, y: H-60, w: 100, h: 12, type: 'normal', hit: false, moveDir: 1, alpha: 1 });
  // Generate initial set
  let yy = H - 120;
  for (let i = 0; i < 18; i++) {
    yy -= randomBetween(48, 90);
    addPlatform(yy);
  }
  jump();
  updateHUD();
}

function randomBetween(a, b) { return a + Math.random()*(b-a); }

function addPlatform(y) {
  let r = Math.random();
  let type = 'normal';
  if (score > 1000 && r < 0.12) type = 'break';
  else if (score > 500 && r < 0.18) type = 'moving';
  else if (score > 300 && r < 0.10) type = 'spring';

  let w = type === 'spring' ? 70 : randomBetween(60, 100);
  let x = randomBetween(10, W - w - 10);
  platforms.push({
    x, y, w, h: 12,
    type,
    hit: false,
    moveDir: Math.random() < 0.5 ? 1 : -1,
    moveSpeed: randomBetween(1, 2.5),
    alpha: 1,
    hasSpring: type === 'spring' ? true : (Math.random() < 0.06 && type === 'normal'),
  });
}

function jump(boost = false) {
  p.vy = boost ? -22 : -14;
  p.jumpStretch = 0.6;
  spawnParticles(p.x + p.w/2, p.y + p.h, C.platform, 6);
}

function spawnParticles(x, y, color, n) {
  for (let i = 0; i < n; i++) {
    particles.push({
      x, y,
      vx: randomBetween(-3, 3),
      vy: randomBetween(-4, -1),
      life: 1,
      color,
    });
  }
}

function updateHUD() {
  document.getElementById('scoreDisplay').textContent = 'SCORE: ' + score;
  document.getElementById('highDisplay').textContent = 'BEST: ' + highScore;
}

function update() {
  if (gameState !== 'playing') return;

  // Input
  let ax = 0;
  if (keys.left) ax = -0.8;
  if (keys.right) ax = 0.8;

  p.vx += ax;
  p.vx *= 0.82;
  p.vy += 0.45; // gravity

  p.x += p.vx;
  p.y += p.vy;

  // Wrap horizontal
  if (p.x + p.w < 0) p.x = W;
  if (p.x > W) p.x = -p.w;

  // Facing
  if (p.vx > 0.3) p.facing = 1;
  if (p.vx < -0.3) p.facing = -1;

  // Stretch/squash
  p.jumpStretch += (1 - p.jumpStretch) * 0.15;

  // Camera follows player up
  let screenY = p.y - camY;
  if (screenY < H * 0.35) {
    let diff = H * 0.35 - screenY;
    camY -= diff;
    score += Math.floor(diff * 0.5);
    updateHUD();
  }

  // Platform collision (only when falling)
  if (p.vy > 0) {
    for (let pl of platforms) {
      let plScreenY = pl.y - camY;
      if (
        p.x + p.w > pl.x && p.x < pl.x + pl.w &&
        p.y + p.h >= pl.y && p.y + p.h <= pl.y + pl.h + p.vy + 2 &&
        !pl.hit
      ) {
        if (pl.type === 'break') {
          pl.hit = true;
          spawnParticles(pl.x + pl.w/2, plScreenY + camY, C.platformBreak, 10);
        } else if (pl.hasSpring) {
          jump(true);
          spawnParticles(pl.x + pl.w/2, plScreenY + camY, C.platformSpring, 8);
        } else {
          jump();
        }
        p.y = pl.y - p.h;
        p.jumpStretch = 0.6;
        break;
      }
    }
  }

  // Move moving platforms
  for (let pl of platforms) {
    if (pl.type === 'moving') {
      pl.x += pl.moveDir * pl.moveSpeed;
      if (pl.x < 5 || pl.x + pl.w > W - 5) pl.moveDir *= -1;
    }
    // Fade broken
    if (pl.hit) pl.alpha -= 0.05;
  }

  // Remove off-screen platforms (below camera)
  platforms = platforms.filter(pl => pl.y - camY < H + 80 && pl.alpha > 0);

  // Generate new platforms above
  let topY = Math.min(...platforms.map(pl => pl.y));
  while (topY > camY - 40) {
    topY -= randomBetween(50, 90);
    addPlatform(topY + camY);
  }

  // Particles
  for (let pt of particles) {
    pt.x += pt.vx;
    pt.y += pt.vy;
    pt.vy += 0.2;
    pt.life -= 0.04;
  }
  particles = particles.filter(pt => pt.life > 0);

  // Death check
  if (p.y - camY > H + 60) {
    if (score > highScore) highScore = score;
    gameState = 'dead';
    showOverlay(true);
  }
}

function drawBg() {
  ctx.fillStyle = C.bg;
  ctx.fillRect(0, 0, W, H);

  // Grid lines
  ctx.strokeStyle = C.bgLine;
  ctx.lineWidth = 0.5;
  let gridOffset = (-camY * 0.3) % 40;
  for (let y = gridOffset; y < H; y += 40) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }
  for (let x = 0; x < W; x += 40) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
  }
}

function drawStars() {
  let t = Date.now() / 1000;
  for (let s of stars) {
    let sy = ((s.y - camY * 0.15) % (H * 1.2) + H * 1.2) % (H * 1.2) - H * 0.1;
    let tw = 0.4 + 0.6 * Math.sin(t * 2 + s.twinkle);
    ctx.fillStyle = `rgba(200,240,255,${tw * 0.5})`;
    ctx.beginPath();
    ctx.arc(s.x, sy, s.r, 0, Math.PI*2);
    ctx.fill();
  }
}

function drawPlatforms() {
  for (let pl of platforms) {
    let sy = pl.y - camY;
    if (sy > H + 20 || sy < -30) continue;

    let color = pl.type === 'break' ? C.platformBreak
              : pl.type === 'moving' ? C.platformMove
              : C.platform;

    ctx.globalAlpha = pl.alpha;

    // Glow
    ctx.shadowColor = color;
    ctx.shadowBlur = 10;
    ctx.fillStyle = color + '33';
    ctx.fillRect(pl.x - 2, sy - 2, pl.w + 4, pl.h + 4);

    ctx.fillStyle = color;
    ctx.fillRect(pl.x, sy, pl.w, pl.h);

    // Top shine
    ctx.fillStyle = '#ffffff44';
    ctx.fillRect(pl.x + 4, sy + 2, pl.w - 8, 3);

    ctx.shadowBlur = 0;

    // Spring
    if (pl.hasSpring && !pl.hit) {
      let sx = pl.x + pl.w/2 - 6;
      let sy2 = sy - 14;
      ctx.fillStyle = C.platformSpring;
      ctx.shadowColor = C.platformSpring;
      ctx.shadowBlur = 6;
      ctx.fillRect(sx, sy2, 12, 14);
      ctx.fillStyle = '#ffff88';
      ctx.fillRect(sx+2, sy2, 8, 5);
      ctx.shadowBlur = 0;
    }

    ctx.globalAlpha = 1;
  }
}

function drawPlayer() {
  let sx = p.x;
  let sy = p.y - camY;

  ctx.save();
  ctx.translate(sx + p.w/2, sy + p.h/2);

  let scaleX = p.facing * (p.jumpStretch > 1 ? 1 + (p.jumpStretch-1)*0.3 : 1);
  let scaleY = p.jumpStretch < 1 ? p.jumpStretch + (1 - p.jumpStretch) * 0.4 : 1;
  ctx.scale(scaleX, scaleY);

  // Glow
  ctx.shadowColor = C.player;
  ctx.shadowBlur = 18;

  // Body
  ctx.fillStyle = C.player + 'cc';
  ctx.beginPath();
  ctx.ellipse(0, 2, p.w/2 - 2, p.h/2 - 2, 0, 0, Math.PI*2);
  ctx.fill();

  ctx.fillStyle = C.player;
  ctx.beginPath();
  ctx.ellipse(0, 0, p.w/2 - 4, p.h/2 - 4, 0, 0, Math.PI*2);
  ctx.fill();

  // Nose
  ctx.fillStyle = '#ff8844';
  ctx.beginPath();
  ctx.ellipse(12, 0, 6, 4, 0.3, 0, Math.PI*2);
  ctx.fill();

  // Eyes
  ctx.fillStyle = '#0d0d1a';
  ctx.beginPath();
  ctx.ellipse(6, -5, 4, 5, 0, 0, Math.PI*2);
  ctx.fill();
  ctx.fillStyle = '#fff';
  ctx.beginPath();
  ctx.arc(7, -6, 1.5, 0, Math.PI*2);
  ctx.fill();

  ctx.shadowBlur = 0;
  ctx.restore();

  // Trail
  if (p.vy < -4) {
    for (let i = 1; i <= 3; i++) {
      ctx.globalAlpha = 0.08 * i;
      ctx.fillStyle = C.player;
      ctx.beginPath();
      ctx.ellipse(sx + p.w/2, sy + p.h + i*8, p.w/2 - 4 - i*2, 4, 0, 0, Math.PI*2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }
}

function drawParticles() {
  for (let pt of particles) {
    let py = pt.y - camY;
    ctx.globalAlpha = pt.life;
    ctx.fillStyle = pt.color;
    ctx.beginPath();
    ctx.arc(pt.x, py, 3, 0, Math.PI*2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

function drawScore() {
  ctx.fillStyle = C.text + '55';
  ctx.font = "8px 'Press Start 2P'";
  ctx.fillText('↑ JUMP HIGHER', 10, H - 10);
}

function render() {
  ctx.clearRect(0, 0, W, H);
  drawBg();
  drawStars();
  drawPlatforms();
  drawParticles();
  if (gameState === 'playing' || gameState === 'dead') drawPlayer();
  drawScore();
}

let lastTime = 0;
function loop(ts) {
  let dt = ts - lastTime;
  lastTime = ts;
  update();
  render();
  requestAnimationFrame(loop);
}

function showOverlay(dead = false) {
  let overlay = document.getElementById('overlay');
  overlay.innerHTML = '';

  if (dead) {
    let h = document.createElement('h1');
    h.textContent = 'GAME OVER';
    h.style.color = '#ff6644';
    h.style.textShadow = '0 0 20px #ff6644, 0 0 40px #ff664466';
    overlay.appendChild(h);

    let sc = document.createElement('p');
    sc.className = 'score-display';
    sc.textContent = 'SCORE: ' + score;
    overlay.appendChild(sc);

    if (score >= highScore && score > 0) {
      let hs = document.createElement('p');
      hs.style.cssText = 'font-size:8px;color:#88ddcc;';
      hs.textContent = '★ NEW HIGH SCORE! ★';
      overlay.appendChild(hs);
    }
  } else {
    let h = document.createElement('h1');
    h.innerHTML = 'DOODLE<br>JUMP';
    overlay.appendChild(h);

    let sub = document.createElement('p');
    sub.className = 'sub';
    sub.innerHTML = '← → KEYS or BUTTONS to move<br>Avoid falling • Reach the stars!';
    overlay.appendChild(sub);
  }

  let btn = document.createElement('button');
  btn.id = 'startBtn';
  btn.textContent = dead ? 'PLAY AGAIN' : 'START GAME';
  btn.onclick = startGame;
  overlay.appendChild(btn);

  overlay.style.display = 'flex';
}

function startGame() {
  document.getElementById('overlay').style.display = 'none';
  gameState = 'playing';
  resetGame();
}

// Keyboard
document.addEventListener('keydown', e => {
  if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = true;
  if (e.key === 'ArrowRight' || e.key === 'd') keys.right = true;
});
document.addEventListener('keyup', e => {
  if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = false;
  if (e.key === 'ArrowRight' || e.key === 'd') keys.right = false;
});

// Touch / Button controls
function setupBtn(id, dir) {
  let btn = document.getElementById(id);
  let set = (v) => { keys[dir] = v; btn.classList.toggle('pressed', v); };
  btn.addEventListener('mousedown', () => set(true));
  btn.addEventListener('mouseup', () => set(false));
  btn.addEventListener('mouseleave', () => set(false));
  btn.addEventListener('touchstart', e => { e.preventDefault(); set(true); });
  btn.addEventListener('touchend', e => { e.preventDefault(); set(false); });
}
setupBtn('leftBtn', 'left');
setupBtn('rightBtn', 'right');

// Start loop
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=680, scrolling=False)
