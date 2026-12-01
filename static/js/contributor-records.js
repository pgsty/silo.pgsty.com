(() => {
  if (!('showPopover' in HTMLElement.prototype)) return;

  let active;
  let preview;
  let timer;

  function place({ trigger, panel }) {
    const box = trigger.getBoundingClientRect();
    const margin = 12;
    const gap = 3;
    const height = window.innerHeight;
    const viewport = document.documentElement.clientWidth;
    const width = Math.min(520, viewport - 2 * margin);
    const below = height - box.bottom - gap - margin;
    const above = box.top - gap - margin;
    const upwards = below < 280 && above > below;
    panel.style.setProperty('--roster-width', width + 'px');
    panel.style.left = Math.max(margin, Math.min(box.left, viewport - width - margin)) + 'px';
    panel.style.top = upwards ? 'auto' : Math.max(margin, box.bottom + gap) + 'px';
    panel.style.bottom = upwards ? Math.max(margin, height - box.top + gap) + 'px' : 'auto';
    panel.style.setProperty('--roster-room', Math.min(440, Math.max(0, upwards ? above : below)) + 'px');
  }

  function leave() {
    clearTimeout(timer);
    timer = setTimeout(() => {
      if (preview && !preview.trigger.matches(':hover') && !preview.panel.matches(':hover')) {
        preview.panel.hidePopover();
      }
    }, 200);
  }

  for (const details of document.querySelectorAll('.contributor-roster .roster-entry')) {
    const summary = details.querySelector('summary');
    const panel = details.querySelector('.roster-panel');
    const close = panel.querySelector('.roster-close');
    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = summary.className;
    trigger.append(...summary.childNodes);
    // Keep the disclosure and its sources in the Tab sequence on macOS WebKit.
    trigger.tabIndex = 0;
    close.tabIndex = 0;
    for (const link of panel.querySelectorAll('a[href]')) link.tabIndex = 0;
    trigger.setAttribute('popovertarget', panel.id);
    trigger.setAttribute('aria-expanded', 'false');
    close.setAttribute('popovertarget', panel.id);
    close.setAttribute('popovertargetaction', 'hide');
    close.hidden = false;
    panel.popover = 'auto';
    details.replaceWith(trigger, panel);
    const entry = { trigger, panel };

    panel.addEventListener('beforetoggle', event => {
      trigger.setAttribute('aria-expanded', String(event.newState === 'open'));
      if (event.newState === 'open') {
        active = entry;
        const excerpt = trigger.firstElementChild;
        panel.querySelector('.roster-full-summary').hidden = excerpt.scrollHeight <= excerpt.clientHeight + 1;
        place(entry);
      } else {
        if (active === entry) active = null;
        if (preview === entry) preview = null;
      }
    });
    trigger.addEventListener('pointerenter', event => {
      clearTimeout(timer);
      if (event.pointerType !== 'mouse' || active === entry || (active && !preview)) return;
      timer = setTimeout(() => {
        preview = entry;
        panel.showPopover({ source: trigger });
      }, 120);
    });
    trigger.addEventListener('pointerleave', leave);
    panel.addEventListener('pointerenter', () => clearTimeout(timer));
    panel.addEventListener('pointerleave', leave);
    trigger.addEventListener('click', event => {
      clearTimeout(timer);
      if (preview === entry) {
        event.preventDefault();
        preview = null;
      }
    });
    panel.addEventListener('focusin', () => { preview = null; });
    close.addEventListener('click', () => trigger.focus({ preventScroll: true }));
    const onFocusOut = event => {
      const next = event.relatedTarget;
      if (active === entry && next && next !== trigger && !panel.contains(next)) panel.hidePopover();
    };
    trigger.addEventListener('focusout', onFocusOut);
    panel.addEventListener('focusout', onFocusOut);
  }

  function reposition(event) {
    if (!active || (event.type === 'scroll' && active.panel.contains(event.target))) return;
    const box = active.trigger.getBoundingClientRect();
    if (box.bottom < 0 || box.top > window.innerHeight) active.panel.hidePopover();
    else place(active);
  }
  window.addEventListener('resize', reposition);
  document.addEventListener('scroll', reposition, { capture: true, passive: true });
})();
