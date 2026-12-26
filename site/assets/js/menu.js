/* =========================================================
   جتر جكن — menu.js: فلترة أصناف المنيو
   ========================================================= */
(function () {
  var cats = document.getElementById('cats');
  if (!cats) return;

  var groups = document.querySelectorAll('[data-group]');

  cats.addEventListener('click', function (e) {
    var btn = e.target.closest('.cat-pill');
    if (!btn) return;

    cats.querySelectorAll('.cat-pill').forEach(function (b) { b.classList.remove('active'); });
    btn.classList.add('active');

    var cat = btn.dataset.cat;
    groups.forEach(function (el) {
      if (cat === 'all' || el.dataset.group === cat) {
        el.classList.remove('hide');
      } else {
        el.classList.add('hide');
      }
    });
  });
})();
