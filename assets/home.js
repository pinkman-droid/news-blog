// 첫 화면 '지난 글' 필터와 더 보기. 스크립트가 꺼져 있으면 모든 글이 그대로 보인다.
{
  const STEP = 8;
  const items = [...document.querySelectorAll('#rows li')];
  const more = document.getElementById('more');
  const tabs = document.querySelector('.tabs');
  const buttons = [...tabs.querySelectorAll('button')];
  let kind = '';
  let limit = STEP;
  const draw = () => {
    const shown = items.filter((li) => !kind || li.dataset.k === kind);
    items.forEach((li) => { li.hidden = true; });
    shown.slice(0, limit).forEach((li) => { li.hidden = false; });
    more.hidden = shown.length <= limit;
    more.textContent = `더 보기 (${shown.length - limit}개 남음)`;
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.f === kind)));
  };
  buttons.forEach((b) => b.addEventListener('click', () => { kind = b.dataset.f; limit = STEP; draw(); }));
  more.addEventListener('click', () => { limit += 20; draw(); });
  tabs.hidden = false;
  draw();
}
