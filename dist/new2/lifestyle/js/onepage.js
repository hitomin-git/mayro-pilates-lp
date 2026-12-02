// プライバシーポリシー（#privacy）を開く。ヘッダー/フッターのリンクからも直接開けるようにする
const policy = document.querySelector('.op-policy');
const openPolicy = () => { if (policy && location.hash === '#privacy') policy.open = true; };
openPolicy();
addEventListener('hashchange', openPolicy);
document.addEventListener('click', e => {
  if (e.target.closest('a[href="#privacy"]') && policy) policy.open = true;
});
