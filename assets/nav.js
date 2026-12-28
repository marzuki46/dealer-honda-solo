(function () {
  'use strict';
  var root = document.documentElement;
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.getElementById('primary-nav');
  if (!toggle || !nav) return;
  var mobile = window.matchMedia('(max-width: 720px)');

  function isOpen() {
    return toggle.getAttribute('aria-expanded') === 'true';
  }

  function setOpen(open, returnFocus) {
    if (isOpen() === open) return;
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    toggle.setAttribute('aria-label', open ? 'Tutup menu navigasi' : 'Buka menu navigasi');
    root.classList.toggle('nav-open', open);
    if (!open && returnFocus) toggle.focus();
  }

  toggle.addEventListener('click', function () {
    setOpen(!isOpen());
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && isOpen()) setOpen(false, true);
  });

  document.addEventListener('click', function (event) {
    if (!isOpen()) return;
    if (toggle.contains(event.target) || nav.contains(event.target)) return;
    setOpen(false);
  });

  nav.addEventListener('click', function (event) {
    var link = event.target.closest ? event.target.closest('a') : null;
    if (link && mobile.matches) setOpen(false);
  });

  document.addEventListener('focusin', function (event) {
    if (!isOpen()) return;
    if (toggle.contains(event.target) || nav.contains(event.target)) return;
    setOpen(false);
  });

  function onBreakpoint() {
    if (!mobile.matches) setOpen(false);
  }

  if (mobile.addEventListener) mobile.addEventListener('change', onBreakpoint);
  else if (mobile.addListener) mobile.addListener(onBreakpoint);
})();
