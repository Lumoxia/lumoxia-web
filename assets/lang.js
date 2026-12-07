/* Language control behaviour. The menu is a <details> of real links, so it works without this file; this adds
   Escape / outside click / arrow keys, remembers the choice, keeps the #hash and sets the footer year. */
(function () {
  var KEY = 'lumoxia.lang';
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  // The section menu (narrow screens) is a details element like the language menu; this keeps one open at a time,
  // closes it when a link is chosen and mirrors its state for assistive technology.
  var navMenu = document.querySelector('[data-nav-menu]');
  if (navMenu) {
    var navButton = navMenu.querySelector('summary');
    var navLinks = navMenu.querySelectorAll('a');
    var langMenu = document.querySelector('[data-lang-menu]');
    var closeNav = function (refocus) {
      navMenu.removeAttribute('open');
      if (refocus) navButton.focus();
    };
    navButton.setAttribute('aria-expanded', 'false');
    navMenu.addEventListener('toggle', function () {
      var open = navMenu.hasAttribute('open');
      navButton.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open && langMenu) langMenu.removeAttribute('open');
    });
    if (langMenu) langMenu.addEventListener('toggle', function () {
      if (langMenu.hasAttribute('open')) closeNav(false);
    });
    // widening past the breakpoint hides the menu; close it so it is not still open when the screen narrows again
    if (window.matchMedia) {
      var wide = window.matchMedia('(min-width: 761px)');
      var onWide = function (e) { if (e.matches) closeNav(false); };
      if (wide.addEventListener) wide.addEventListener('change', onWide);
      else if (wide.addListener) wide.addListener(onWide);
    }
    Array.prototype.forEach.call(navLinks, function (a) {
      a.addEventListener('click', function () { closeNav(false); });
    });
    document.addEventListener('click', function (e) {
      if (navMenu.hasAttribute('open') && !navMenu.contains(e.target)) closeNav(false);
    });
    navMenu.addEventListener('focusout', function (e) {
      if (navMenu.hasAttribute('open') && e.relatedTarget && !navMenu.contains(e.relatedTarget)) closeNav(false);
    });
    navMenu.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && navMenu.hasAttribute('open')) {
        e.preventDefault();
        closeNav(true);
      }
    });
  }

  var menu = document.querySelector('[data-lang-menu]');
  if (!menu) return;
  var button = menu.querySelector('summary');
  var links = Array.prototype.slice.call(menu.querySelectorAll('a[data-lang]'));

  function close(refocus) {
    menu.removeAttribute('open');
    if (refocus) button.focus();
  }

  document.addEventListener('click', function (e) {
    if (menu.hasAttribute('open') && !menu.contains(e.target)) close(false);
  });
  menu.addEventListener('focusout', function (e) {
    if (menu.hasAttribute('open') && e.relatedTarget && !menu.contains(e.relatedTarget)) close(false);
  });
  menu.addEventListener('toggle', function () {
    if (menu.hasAttribute('open') && links.length) {
      var current = menu.querySelector('[aria-current]') || links[0];
      current.focus();
    }
  });
  menu.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && menu.hasAttribute('open')) {
      e.preventDefault();
      close(true);
      return;
    }
    var i = links.indexOf(document.activeElement);
    var next = null;
    if (e.key === 'ArrowDown') next = links[(i + 1) % links.length];
    else if (e.key === 'ArrowUp') next = links[(i - 1 + links.length) % links.length];
    else if (e.key === 'Home' && i > -1) next = links[0];
    else if (e.key === 'End' && i > -1) next = links[links.length - 1];
    if (next && menu.hasAttribute('open')) {
      e.preventDefault();
      next.focus();
    }
  });

  links.forEach(function (a) {
    a.addEventListener('click', function () {
      try { localStorage.setItem(KEY, a.getAttribute('data-lang')); } catch (e) { /* storage blocked: the link still works */ }
      if (location.hash && a.href.indexOf('#') < 0) a.href += location.hash;
    });
  });
})();
