/**
 * SILO download page interactions:
 * accessible install-method tabs, copy controls, and platform hinting.
 */
(function () {
  'use strict';

  function writeClipboard(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }

    return new Promise(function (resolve, reject) {
      var textarea = document.createElement('textarea');
      textarea.value = text;
      textarea.setAttribute('readonly', '');
      textarea.style.position = 'fixed';
      textarea.style.opacity = '0';
      document.body.appendChild(textarea);
      textarea.select();

      try {
        if (!document.execCommand('copy')) throw new Error('copy failed');
        resolve();
      } catch (error) {
        reject(error);
      } finally {
        document.body.removeChild(textarea);
      }
    });
  }

  function flashCopied(button) {
    var original = button.innerHTML;
    button.classList.add('copied');
    button.innerHTML = '<i class="fas fa-check" aria-hidden="true"></i><b>' +
      (document.documentElement.lang.indexOf('zh') === 0 ? '已复制' : 'Copied') +
      '</b>';

    window.setTimeout(function () {
      button.innerHTML = original;
      button.classList.remove('copied');
    }, 1500);
  }

  function initCopyControls() {
    document.querySelectorAll('[data-copy-command]').forEach(function (button) {
      button.addEventListener('click', function () {
        var block = button.closest('.download-code');
        var code = block && block.querySelector('pre code');
        if (!code) return;
        writeClipboard(code.textContent.trim()).then(function () {
          flashCopied(button);
        }).catch(function () {});
      });
    });

    document.querySelectorAll('[data-copy-inline]').forEach(function (button) {
      button.addEventListener('click', function () {
        var row = button.closest('.client-quick-command');
        var code = row && row.querySelector('code');
        if (!code) return;
        writeClipboard(code.textContent.trim()).then(function () {
          flashCopied(button);
        }).catch(function () {});
      });
    });
  }

  // Tab groups can nest (e.g. image-variant sub-tabs inside an install-method
  // panel), so every lookup is scoped to elements whose nearest group is the
  // group being operated on - descendants owned by a nested group are ignored.
  function ownedBy(group, selector) {
    return Array.prototype.filter.call(group.querySelectorAll(selector), function (el) {
      return el.closest('[data-download-tabs]') === group;
    });
  }

  function activateTab(group, targetId, updateHash) {
    var button = ownedBy(group, '[data-download-tab="' + targetId + '"]')[0];
    var panel = ownedBy(group, '[role="tabpanel"]').filter(function (el) {
      return el.id === targetId;
    })[0];
    if (!button || !panel) return false;

    ownedBy(group, '[data-download-tab]').forEach(function (item) {
      var active = item === button;
      item.setAttribute('aria-selected', active ? 'true' : 'false');
      item.setAttribute('tabindex', active ? '0' : '-1');
    });

    ownedBy(group, '[role="tabpanel"]').forEach(function (item) {
      item.hidden = item !== panel;
    });

    if (updateHash && window.history && window.history.replaceState) {
      window.history.replaceState(null, '', '#' + targetId);
    }
    return true;
  }

  function initTabs() {
    var groups = Array.prototype.slice.call(document.querySelectorAll('[data-download-tabs]'));

    groups.forEach(function (group) {
      var buttons = ownedBy(group, '[data-download-tab]');

      buttons.forEach(function (button, index) {
        button.addEventListener('click', function () {
          activateTab(group, button.dataset.downloadTab, true);
        });

        button.addEventListener('keydown', function (event) {
          var nextIndex = null;
          if (event.key === 'ArrowRight') nextIndex = (index + 1) % buttons.length;
          if (event.key === 'ArrowLeft') nextIndex = (index - 1 + buttons.length) % buttons.length;
          if (event.key === 'Home') nextIndex = 0;
          if (event.key === 'End') nextIndex = buttons.length - 1;
          if (nextIndex === null) return;

          event.preventDefault();
          var next = buttons[nextIndex];
          activateTab(group, next.dataset.downloadTab, true);
          next.focus();
        });
      });
    });

    // A copied link can point to a nested tab or an archive inside a hidden panel.
    function showLinkedPanel() {
      var target = document.getElementById(window.location.hash.slice(1));
      var panel = target && target.closest('[role="tabpanel"]');
      if (!panel) return;

      var scrollTarget = target;
      while (panel) {
        var group = panel.closest('[data-download-tabs]');
        if (!group || !activateTab(group, panel.id, false)) return;
        if (panel === target) scrollTarget = group;
        panel = group.parentElement && group.parentElement.closest('[role="tabpanel"]');
      }

      window.requestAnimationFrame(function () {
        scrollTarget.scrollIntoView({ block: 'start' });
      });
    }

    window.addEventListener('hashchange', showLinkedPanel);
    showLinkedPanel();
  }

  function initPlatformHint() {
    var source = ((navigator.userAgent || '') + ' ' + (navigator.platform || '')).toLowerCase();
    var platform = '';

    if (source.indexOf('win') !== -1) platform = 'windows';
    else if (source.indexOf('mac') !== -1) platform = 'macos';
    else if (source.indexOf('linux') !== -1) platform = 'linux';

    if (!platform) return;
    document.querySelectorAll('[data-platform="' + platform + '"]').forEach(function (card) {
      card.classList.add('detected-platform');
    });
  }

  function init() {
    initTabs();
    initCopyControls();
    initPlatformHint();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
