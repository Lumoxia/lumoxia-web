/* Menu behaviour. The language menu and the section menu (narrow screens) are <details> elements of real links, so
   both work without this file; this adds Escape / outside click / arrow keys to each, keeps one open at a time,
   remembers the language choice, keeps the #hash and sets the footer year. */
(function () {
  var KEY = 'lumoxia.lang';
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  // Shared by both menus: close on outside click, focus leaving, Escape; arrow keys, Home and End move between links.
  // Returns the function that closes the menu.
  function wireMenu(menu, links) {
    var button = menu.querySelector('summary');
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
    return close;
  }

  var langMenu = document.querySelector('[data-lang-menu]');
  var navMenu = document.querySelector('[data-nav-menu]');
  var langLinks = langMenu ? Array.prototype.slice.call(langMenu.querySelectorAll('a[data-lang]')) : [];

  if (navMenu) {
    var navButton = navMenu.querySelector('summary');
    var navLinks = Array.prototype.slice.call(navMenu.querySelectorAll('a'));
    var closeNav = wireMenu(navMenu, navLinks);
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
    navLinks.forEach(function (a) {
      a.addEventListener('click', function () { closeNav(false); });
    });
  }

  if (!langMenu) return;
  wireMenu(langMenu, langLinks);
  langMenu.addEventListener('toggle', function () {
    if (langMenu.hasAttribute('open') && langLinks.length) {
      var current = langMenu.querySelector('[aria-current]') || langLinks[0];
      current.focus();
    }
  });
  langLinks.forEach(function (a) {
    a.addEventListener('click', function () {
      try { localStorage.setItem(KEY, a.getAttribute('data-lang')); } catch (e) { /* storage blocked: the link still works */ }
      if (location.hash && a.href.indexOf('#') < 0) a.href += location.hash;
    });
  });
})();
