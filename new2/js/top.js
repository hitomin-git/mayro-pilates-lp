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
