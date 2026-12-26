/* =========================================================
   جتر جكن — main.js: تفاعلات عامة
   ========================================================= */
(function () {
  // السنة في الفوتر
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();

  // قائمة الجوال
  var toggle = document.getElementById('navToggle');
  var links = document.getElementById('navlinks');
  if (toggle && links) {
    toggle.addEventListener('click', function () {
      links.classList.toggle('open');
    });
    links.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') links.classList.remove('open');
    });
  }

  // ظل الهيدر عند التمرير
  var hdr = document.getElementById('hdr');
  function onScroll() {
    if (!hdr) return;
    if (window.scrollY > 10) hdr.classList.add('scrolled');
    else hdr.classList.remove('scrolled');
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // ظهور العناصر عند التمرير
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.12 });
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('in'); });
  }
})();
