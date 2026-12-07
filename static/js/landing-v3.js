/**
 * SILO landing interactions: command copy, scroll reveal, count-up metrics,
 * and lazy-loaded console gallery. Theme mode, preset switching, navbar state,
 * and mobile drawer are owned by OINK.
 */

(function () {
  'use strict';

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ============================================
  // Copy buttons
  // ============================================
  function flashCopied(btn) {
    var icon = btn.innerHTML;
    btn.innerHTML = '<span aria-hidden="true">✓</span>';
    btn.classList.add('copied');
    setTimeout(function () {
      btn.innerHTML = icon;
      btn.classList.remove('copied');
    }, 1800);
  }

  function copyText(text, btn) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { flashCopied(btn); }).catch(function () {});
    }
  }

  function initCopyButtons() {
    document.querySelectorAll('[data-copy-text]').forEach(function (btn) {
      btn.addEventListener('click', function () { copyText(btn.dataset.copyText, btn); });
    });

    document.querySelectorAll('.step-cmd-copy').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var cmd = btn.closest('.step-cmd');
        var el = cmd && cmd.querySelector('.step-cmd-text');
        if (!el) return;
        copyText(el.dataset.copy || el.textContent, btn);
      });
    });
  }

  // ============================================
  // Scroll reveal
  // ============================================
  function initScrollReveal() {
    var els = document.querySelectorAll('[data-reveal]');
    if (!els.length) return;

    if (!('IntersectionObserver' in window) || reduceMotion) {
      els.forEach(function (el) { el.classList.add('revealed'); });
      return;
    }

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('revealed');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });

    els.forEach(function (el) { observer.observe(el); });
  }

  // ============================================
  // Counter animation
  // ============================================
  function animateCounter(el, target, duration) {
    duration = duration || 1600;
    var startTime = performance.now();
    function update(now) {
      var p = Math.min((now - startTime) / duration, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.floor(target * eased).toLocaleString('en-US');
      if (p < 1) requestAnimationFrame(update);
      else el.textContent = target.toLocaleString('en-US');
    }
    requestAnimationFrame(update);
  }

  function initCounters() {
    var els = document.querySelectorAll('[data-count]');
    if (!els.length || reduceMotion || !('IntersectionObserver' in window)) return;

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          animateCounter(entry.target, parseInt(entry.target.dataset.count, 10));
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.5 });

    els.forEach(function (el) { observer.observe(el); });
  }

  // ============================================
  // Dashboard gallery lazy loading
  // ============================================
  function initDashboardGallery() {
    var slides = document.querySelectorAll('.dashboard-gallery-slide');
    if (!slides.length) return;

    var load = function (slide) {
      var src = slide.dataset.src;
      if (!src || slide.querySelector('img')) return;
      var img = document.createElement('img');
      img.src = src;
      img.alt = slide.dataset.alt || 'SILO interface';
      img.loading = 'lazy';
      img.onload = function () { slide.classList.add('loaded'); };
      img.onerror = function () { slide.style.display = 'none'; };
      slide.appendChild(img);
    };

    if (!('IntersectionObserver' in window)) {
      slides.forEach(load);
      return;
    }

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          load(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: '300px 600px', threshold: 0 });

    slides.forEach(function (slide) { observer.observe(slide); });
  }

  // ============================================
  // Init
  // ============================================
  function init() {
    initCopyButtons();
    initScrollReveal();
    initCounters();
    initDashboardGallery();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
