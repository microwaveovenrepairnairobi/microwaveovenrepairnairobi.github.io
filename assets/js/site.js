/* Microwave Oven Repair Nairobi — shared behaviour for every page.
   No dependencies. Each feature only runs if its markup exists on the page. */
(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  var nav = $("#tkNav");
  var tabBar = $("#svTabBar");
  var burger = $("#tkHamburger");
  var menu = $("#tkMobileMenu");

  function offset() {
    return (nav ? nav.offsetHeight : 0) + (tabBar ? tabBar.offsetHeight : 0);
  }
  function scrollToEl(el) {
    var top = el.getBoundingClientRect().top + window.pageYOffset - offset();
    window.scrollTo({ top: top, behavior: "smooth" });
  }

  /* ── Mobile menu ── */
  function setMenu(open) {
    if (!menu || !burger) return;
    menu.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", open ? "true" : "false");
    burger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    var use = $("use", burger);
    if (use) use.setAttribute("href", open ? "#ic-close" : "#ic-menu");
  }
  if (burger && menu) {
    burger.addEventListener("click", function () { setMenu(!menu.classList.contains("open")); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });
    $$("a", menu).forEach(function (a) { a.addEventListener("click", function () { setMenu(false); }); });
  }

  /* ── Nav shadow on scroll ── */
  if (nav) {
    var onScroll = function () { nav.classList.toggle("scrolled", window.scrollY > 10); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ── Smooth scroll for same-page anchors (incl. /#section links while on the home page) ── */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var url;
    try { url = new URL(a.getAttribute("href"), location.href); } catch (err) { return; }
    if (url.origin !== location.origin || url.pathname.replace(/index\.html$/, "") !== location.pathname.replace(/index\.html$/, "") || !url.hash || url.hash === "#") return;
    var target = document.getElementById(decodeURIComponent(url.hash.slice(1)));
    if (!target) return;
    e.preventDefault();
    scrollToEl(target);
    history.pushState(null, "", url.hash);
    setMenu(false);
  });

  /* ── Home page tab bar ── */
  if (tabBar) {
    var tabs = $$(".sv-tab", tabBar);
    tabs.forEach(function (t) {
      t.addEventListener("click", function () {
        var el = document.getElementById(t.getAttribute("data-goto"));
        if (el) scrollToEl(el);
        tabs.forEach(function (x) { x.classList.remove("active"); });
        t.classList.add("active");
      });
    });
    if ("IntersectionObserver" in window) {
      var obs = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          tabs.forEach(function (t) {
            t.classList.toggle("active", t.getAttribute("data-goto") === en.target.id);
          });
        });
      }, { rootMargin: "-140px 0px -55% 0px", threshold: 0 });
      tabs.forEach(function (t) {
        var el = document.getElementById(t.getAttribute("data-goto"));
        if (el) obs.observe(el);
      });
    }
  }

  /* ── FAQ accordion (home + any inner page that uses .sv-faq-q) ── */
  $$(".sv-faq-q").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var wasOpen = btn.classList.contains("open");
      var list = btn.closest(".sv-faq-list") || document;
      $$(".sv-faq-q", list).forEach(function (b) {
        b.classList.remove("open");
        b.setAttribute("aria-expanded", "false");
        if (b.nextElementSibling) b.nextElementSibling.classList.remove("open");
        var u = $(".sv-faq-arrow use", b);
        if (u) u.setAttribute("href", "#ic-chevron-down");
      });
      if (!wasOpen) {
        btn.classList.add("open");
        btn.setAttribute("aria-expanded", "true");
        if (btn.nextElementSibling) btn.nextElementSibling.classList.add("open");
        var u2 = $(".sv-faq-arrow use", btn);
        if (u2) u2.setAttribute("href", "#ic-chevron-up");
      }
    });
  });

  /* ── Land on a #hash from another page: correct for the fixed header ── */
  if (location.hash.length > 1) {
    window.addEventListener("load", function () {
      var t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (t) setTimeout(function () { scrollToEl(t); }, 60);
    });
  }
})();
