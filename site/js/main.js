/* main.js - small behaviour shared by every page. */
(function () {
  'use strict';

  // Image slots (.media) show a labelled placeholder until the real image file exists.
  // Hide an <img> that fails to load so the placeholder shows instead of a broken icon.
  function hideBroken(img) {
    img.style.display = 'none';
  }
  document.querySelectorAll('.media img').forEach(function (img) {
    if (img.complete && img.naturalWidth === 0) {
      hideBroken(img);
    } else {
      img.addEventListener('error', function () { hideBroken(img); }, { once: true });
    }
  });

  // Mobile menu: the button shows below 960px wide and opens the navigation as a panel.
  var header = document.querySelector('.site-header');
  var button = header && header.querySelector('.menu-btn');
  var nav = document.getElementById('site-nav');
  if (header && button && nav) {
    var setOpen = function (open) {
      header.classList.toggle('open', open);
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
      button.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    var isOpen = function () { return header.classList.contains('open'); };

    button.addEventListener('click', function () {
      setOpen(!isOpen());
      if (isOpen()) {
        var first = nav.querySelector('a');
        if (first) first.focus();
      }
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && isOpen()) {
        setOpen(false);
        button.focus();
      }
    });
    document.addEventListener('click', function (e) {
      if (isOpen() && !header.contains(e.target)) setOpen(false);
    });
    // Close when the window grows past the mobile breakpoint
    var wide = window.matchMedia('(min-width: 960px)');
    var onWide = function () { if (wide.matches) setOpen(false); };
    if (wide.addEventListener) wide.addEventListener('change', onWide);
    else if (wide.addListener) wide.addListener(onWide);
  }
})();
