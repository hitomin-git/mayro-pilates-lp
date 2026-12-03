const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
const frames = Array.from(document.querySelectorAll('.frame'));
const frameButtons = Array.from(document.querySelectorAll('[data-frame]'));
const toggle = document.querySelector('#film-toggle');
let frame = 0, playing = !reduceMotion.matches, timer;
function showFrame(i){
  frame = i;
  frames.forEach((f, n) => f.classList.toggle('active', n === i));
  frameButtons.forEach((b, n) => n === i ? b.setAttribute('aria-current','true') : b.removeAttribute('aria-current'));
}
function schedule(){
  clearInterval(timer);
  toggle.setAttribute('aria-label', playing ? '一時停止' : '再生');
  toggle.firstElementChild.textContent = playing ? 'Ⅱ' : '▶';
  if (playing && !document.hidden) timer = setInterval(() => showFrame((frame + 1) % frames.length), 4500);
}
toggle.addEventListener('click', () => { playing = !playing; schedule(); });
frameButtons.forEach((b,i) => b.addEventListener('click', () => { showFrame(i); schedule(); }));
document.addEventListener('visibilitychange', schedule);
schedule();

const navToggle = document.querySelector('.nav-toggle');
const siteNav = document.getElementById('site-nav');
const setNav = open => {
  siteNav.classList.toggle('is-open', open);
  navToggle.setAttribute('aria-expanded', String(open));
  navToggle.setAttribute('aria-label', open ? 'メニューを閉じる' : 'メニューを開く');
};
navToggle.addEventListener('click', () => setNav(!siteNav.classList.contains('is-open')));
siteNav.addEventListener('click', e => { if (e.target.closest('a')) setNav(false); });

// ホバー用パネルの写真を、カードの写真の位置から動かし始めるための座標を測る
const grid = document.getElementById('service-cards');
const cards = Array.from(grid.querySelectorAll('.card'));
function measureCards(){
  const g = grid.getBoundingClientRect();
  cards.forEach(card => {
    const src = card.querySelector('.card-photo').getBoundingClientRect();
    const ph = card.querySelector('.ex-photo');
    if (!src.width) return;
    ph.style.setProperty('--sx', (src.left - g.left) + 'px');
    ph.style.setProperty('--sy', (src.top - g.top) + 'px');
    ph.style.setProperty('--sw', src.width + 'px');
    ph.style.setProperty('--sh', src.height + 'px');
  });
}
measureCards();
addEventListener('resize', measureCards);
addEventListener('load', measureCards);
if (document.fonts) document.fonts.ready.then(measureCards);
if ('ResizeObserver' in window) new ResizeObserver(measureCards).observe(grid);
