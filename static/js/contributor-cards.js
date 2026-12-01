(() => {
  const root = document.getElementById('contributor-cards');
  if (!root) return;

  const zh = root.dataset.lang === 'zh';
  const t = (en, cn) => zh ? cn : en;
  const form = root.querySelector('.cc-lookup');
  const input = form.querySelector('input');
  const card = root.querySelector('.cc-card');
  const status = root.querySelector('.cc-status');
  const shareField = root.querySelector('.cc-share-url');
  const action = name => root.querySelector('[data-action="' + name + '"]');
  const claim = action('claim');
  const options = Array.from(form.querySelectorAll('option'));
  const byNumber = new Map(options.map(o => [o.dataset.number, o]));
  const byHandle = new Map(options.map(o => [o.value.slice(1).toLowerCase(), o]));
  const byPath = new Map(options.map(o => [new URL(o.dataset.src, location.href).pathname, o]));
  const key = 'silo.contributor.card';
  let mine;
  try { mine = byNumber.get(localStorage.getItem(key)); } catch { /* Storage may be disabled. */ }
  let current;

  function find(value) {
    const query = value.trim().toLowerCase();
    if (query.startsWith('@')) return byHandle.get(query.slice(1));
    const number = /^#?(\d{1,4})$/.exec(query);
    return (number && byNumber.get(number[1].padStart(4, '0'))) || byHandle.get(query);
  }

  function link(option) {
    const url = new URL(location.href);
    url.searchParams.set('card', option.dataset.number);
    url.hash = 'contributor-cards';
    return url;
  }

  function announce(message, screenReaderOnly = false) {
    status.classList.toggle('visually-hidden', screenReaderOnly);
    status.textContent = message;
  }

  function show(option, updateURL = true) {
    current = option;
    const {number, src} = option.dataset;
    card.src = src;
    card.alt = option.dataset.alt;
    input.value = option.value;
    input.setCustomValidity('');
    action('download').href = src;
    action('download').download = 'SILO-' + number + '-' + option.value.slice(1) + '.svg';
    action('mine').hidden = !mine || mine === option;
    claim.disabled = mine === option;
    claim.textContent = claim.disabled ? t('Claimed', '已认领') : t('Claim this card', '认领这张卡');
    shareField.hidden = true;
    announce(updateURL ? card.alt : '', true);
    if (updateURL) history.replaceState(history.state, '', link(option));
    if (updateURL && card.animate && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      card.animate([{ transform: 'perspective(650px) rotateY(-9deg) scale(.98)' }, { transform: 'none' }], { duration: 280 });
    }
  }

  function restore() {
    const param = new URL(location.href).searchParams.get('card');
    const requested = param && find(param);
    show(requested || mine || options[0], false);
    if (!requested && !mine) input.value = '';
    if (param && !requested) announce(t('Unknown card number. Search by username or number.', '未找到此卡号，请按用户名或卡号查找。'));
  }
  restore();
  for (const element of [form, root.querySelector('.cc-browse'), claim, action('share')]) element.hidden = false;

  input.addEventListener('input', () => input.setCustomValidity(''));
  input.addEventListener('focus', () => input.select());
  form.addEventListener('submit', event => {
    event.preventDefault();
    const option = find(input.value);
    if (option) return show(option);
    const message = t('No matching contributor. Check the username or card number.', '未找到贡献者，请检查用户名或卡号。');
    input.setCustomValidity(message);
    announce(message);
    input.reportValidity();
  });
  action('draw').addEventListener('click', () => {
    const pool = options.filter(o => o !== current);
    show(pool[Math.floor(Math.random() * pool.length)] || current);
  });
  action('mine').addEventListener('click', () => show(mine));
  claim.addEventListener('click', () => {
    try {
      localStorage.setItem(key, current.dataset.number);
      mine = current;
      show(current, false);
      announce(t('Saved in this browser', '已在当前浏览器认领') + ' · ' + current.value + ' #' + current.dataset.number);
    } catch {
      announce(t('Browser storage is unavailable. Download the SVG to keep your card.', '当前浏览器无法保存认领记录，可下载 SVG 留存卡片。'));
    }
  });
  action('share').addEventListener('click', async () => {
    const url = link(current).href;
    try {
      await navigator.clipboard.writeText(url);
      announce(t('Card link copied.', '已复制卡片链接。'));
    } catch {
      shareField.value = url;
      shareField.hidden = false;
      shareField.focus();
      shareField.select();
      announce(t('Copy the selected link.', '请复制已选中的链接。'));
    }
  });
  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const anchor = event.target.closest('a[href]');
    if (!anchor || anchor.hasAttribute('download') || anchor.origin !== location.origin) return;
    const option = byPath.get(anchor.pathname);
    if (!option) return;
    event.preventDefault();
    show(option);
    root.scrollIntoView({ block: 'start' });
    input.focus({ preventScroll: true });
  });
  window.addEventListener('popstate', restore);
})();
