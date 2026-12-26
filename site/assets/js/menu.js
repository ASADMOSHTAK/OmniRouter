/* =========================================================
   جتر جكن — menu.js: فلترة الأصناف + سلة الطلب عبر واتساب
   ========================================================= */
(function () {
  /* ---------- فلترة أصناف المنيو ---------- */
  var cats = document.getElementById('cats');
  if (cats) {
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
  }

  /* ---------- سلة الطلب (واتساب) ---------- */
  var WA = '9647855446610'; // 07855446610 — فرع البصرة
  var cart = {}; // name -> {price, qty}

  var bar = document.createElement('div');
  bar.className = 'cart-bar';
  bar.setAttribute('role', 'region');
  bar.setAttribute('aria-label', 'سلة الطلب');
  document.body.appendChild(bar);

  function fmt(n) {
    return n.toLocaleString('ar-IQ');
  }

  function render() {
    var names = Object.keys(cart);
    if (!names.length) {
      bar.classList.remove('show');
      return;
    }
    var count = 0, total = 0;
    names.forEach(function (n) { count += cart[n].qty; total += cart[n].qty * cart[n].price; });
    bar.innerHTML =
      '<div class="cart-info"><span class="cart-total">🛒 ' + fmt(count) + ' صنف · ' + fmt(total) + ' د.ع</span></div>' +
      '<div class="cart-actions">' +
      '<button type="button" class="clear">إفراغ</button>' +
      '<a class="btn btn-primary" target="_blank" rel="noopener" href="https://wa.me/' + WA + '?text=' +
      encodeURIComponent(buildMsg()) + '">أكمل الطلب عبر واتساب 💬</a></div>';
    bar.classList.add('show');
    bar.querySelector('.clear').addEventListener('click', function () {
      cart = {};
      render();
    });
  }

  function buildMsg() {
    var lines = ['مرحباً جتر جكن فرع البصرة 👋', 'أبغى أطلب:', ''];
    Object.keys(cart).forEach(function (n) {
      var it = cart[n];
      lines.push('• ' + n + ' ×' + it.qty + ' — ' + fmt(it.qty * it.price) + ' د.ع');
    });
    var total = 0;
    Object.keys(cart).forEach(function (n) { total += cart[n].qty * cart[n].price; });
    lines.push('', 'المجموع: ' + fmt(total) + ' د.ع', '', '📍 توصيل مجاني — حي الخضراء، تقاطع الجمهورية مقابل ريان سنتر');
    return lines.join('\n');
  }

  document.querySelectorAll('.dish .add').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var name = btn.dataset.name;
      var price = parseInt(btn.dataset.price, 10) || 0;
      if (!cart[name]) cart[name] = { price: price, qty: 0 };
      cart[name].qty++;
      btn.classList.add('added');
      var old = btn.textContent;
      btn.textContent = '✓';
      setTimeout(function () { btn.classList.remove('added'); btn.textContent = old; }, 800);
      render();
    });
  });
})();
