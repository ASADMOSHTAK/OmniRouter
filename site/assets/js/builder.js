/* =========================================================
   جتر جكن — Builder: اصنع برغرك بنفسك
   ========================================================= */
(function () {
  const stack = document.getElementById('stack');
  const priceVal = document.getElementById('priceVal');
  const creationName = document.getElementById('creationName');
  const nameInput = document.getElementById('nameInput');
  const orderBtn = document.getElementById('orderBtn');
  const resetBtn = document.getElementById('resetBtn');

  const BASE_PRICE = 2000;            // سعر الصمون العادي الأساس
  const ORDER_PHONE = '9647855446610'; // واتساب فرع البصرة

  const CAT_ORDER = ['protein', 'cheese', 'veg', 'sauce', 'extra'];

  // جمع كل المكونات متعددة الاختيار
  const multiChips = Array.from(document.querySelectorAll('.chip[data-cat]'));
  const chipById = {};
  multiChips.forEach((c) => (chipById[c.dataset.id] = c));

  // الصمون (اختيار واحد)
  const bunChips = Array.from(document.querySelectorAll('[data-single="bun"] .chip'));

  const state = {
    bun: 'bun_plain',
    selected: new Set(),
    nameTouched: false,
    prevIds: new Set(),
  };

  const fmt = (n) => n.toLocaleString('en-US');

  function getBunChip() {
    return bunChips.find((c) => c.dataset.id === state.bun);
  }

  function computePrice() {
    let total = BASE_PRICE;
    const bun = getBunChip();
    total += Number(bun.dataset.price);
    state.selected.forEach((id) => (total += Number(chipById[id].dataset.price)));
    return total;
  }

  function generateName() {
    const parts = [];
    CAT_ORDER.forEach((cat) => {
      state.selected.forEach((id) => {
        const c = chipById[id];
        if (c.dataset.cat === cat) parts.push(c.dataset.name);
      });
    });
    if (parts.length === 0) return 'برغرك السري 🍔';
    return 'برغر ' + parts.join(' و ');
  }

  function renderStack() {
    // أعد بناء الطبقات: قاع البان + الحشوة + قمة البان
    stack.innerHTML = '';
    const bottom = document.createElement('div');
    bottom.className = 'layer l-bun-bottom';
    stack.appendChild(bottom);

    CAT_ORDER.forEach((cat) => {
      state.selected.forEach((id) => {
        const c = chipById[id];
        if (c.dataset.cat !== cat) return;
        const layer = document.createElement('div');
        layer.className = 'layer ' + c.dataset.layer;
        if (!state.prevIds.has(id)) layer.classList.add('pop');
        stack.appendChild(layer);
      });
    });

    const top = document.createElement('div');
    top.className = 'layer l-bun-top';
    stack.appendChild(top);

    state.prevIds = new Set(state.selected);
  }

  function refresh() {
    const price = computePrice();
    priceVal.textContent = fmt(price);
    const autoName = generateName();
    if (!state.nameTouched) {
      nameInput.value = autoName;
      creationName.textContent = autoName;
    } else {
      creationName.textContent = nameInput.value || autoName;
    }
    renderStack();
  }

  // أحداث المكونات المتعددة
  multiChips.forEach((chip) => {
    chip.addEventListener('click', () => {
      const id = chip.dataset.id;
      if (state.selected.has(id)) {
        state.selected.delete(id);
        chip.classList.remove('on');
      } else {
        state.selected.add(id);
        chip.classList.add('on');
      }
      refresh();
    });
  });

  // أحداث الصمون (اختيار واحد)
  bunChips.forEach((chip) => {
    chip.addEventListener('click', () => {
      bunChips.forEach((c) => c.classList.remove('on'));
      chip.classList.add('on');
      state.bun = chip.dataset.id;
      refresh();
    });
  });

  // تعديل الاسم يدوياً
  nameInput.addEventListener('input', () => {
    state.nameTouched = true;
    creationName.textContent = nameInput.value || generateName();
  });

  // إعادة
  resetBtn.addEventListener('click', () => {
    state.selected.clear();
    state.nameTouched = false;
    state.prevIds = new Set();
    state.bun = 'bun_plain';
    multiChips.forEach((c) => c.classList.remove('on'));
    bunChips.forEach((c) => c.classList.toggle('on', c.dataset.id === 'bun_plain'));
    refresh();
  });

  // إرسال الطلب واتساب
  orderBtn.addEventListener('click', () => {
    const name = (nameInput.value || generateName()).trim();
    const bun = getBunChip();
    const lines = ['🍔 *طلب جديد — جتر جكن (فرع البصرة)*', ''];
    lines.push('*الاسم:* ' + name);
    lines.push('*المكونات:*');
    lines.push('• صمون: ' + bun.dataset.label);
    CAT_ORDER.forEach((cat) => {
      const names = [];
      state.selected.forEach((id) => {
        const c = chipById[id];
        if (c.dataset.cat === cat) names.push(c.dataset.label);
      });
      if (names.length) lines.push('• ' + catLabel(cat) + ': ' + names.join(' + '));
    });
    if (state.selected.size === 0) lines.push('• (بدون إضافات — صمون فقط)');
    lines.push('');
    lines.push('*السعر:* ' + fmt(computePrice()) + ' د.ع');
    lines.push('📍 حي الخضراء، تقاطع الجمهورية مقابل ريان سنتر');

    const url = 'https://wa.me/' + ORDER_PHONE + '?text=' + encodeURIComponent(lines.join('\n'));
    window.open(url, '_blank');
  });

  function catLabel(cat) {
    return { protein: 'البروتين', cheese: 'الجبن', veg: 'خضار', sauce: 'صوصات', extra: 'إضافات' }[cat] || cat;
  }

  // أول عرض
  refresh();
})();
