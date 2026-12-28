// 대문: 최근 글 필터(최대 5개)와 밝은/어두운 화면 전환. 스크립트가 꺼져 있으면 목록이 그대로 보인다.
{
  const items = [...document.querySelectorAll('#rows li')];
  const tabs = document.querySelector('.tabs');
  const buttons = [...tabs.querySelectorAll('button')];
  const draw = (kind) => {
    let n = 0;
    items.forEach((li) => { li.hidden = !((!kind || li.dataset.k === kind) && n++ < 5); });
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.f === kind)));
  };
  buttons.forEach((b) => b.addEventListener('click', () => draw(b.dataset.f)));
  tabs.hidden = false;
  draw('');
  const root = document.documentElement;
  document.getElementById('theme').addEventListener('click', () => {
    const now = root.dataset.theme || 'dark';
    root.dataset.theme = now === 'light' ? 'dark' : 'light';
    try { localStorage.setItem('lab-theme', root.dataset.theme); } catch (e) { /* 저장이 막혀도 전환은 된다 */ }
  });
}
