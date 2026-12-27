/* =========================================================
   جتر جكن — Builder: اصنع برغرك بنفسك
   مكونات فوتوغرافية حقيقية تتكدس بشكل واقعي
   ========================================================= */
(function () {
  const stack = document.getElementById('stack');
  const priceVal = document.getElementById('priceVal');
  const creationName = document.getElementById('creationName');
  const nameInput = document.getElementById('nameInput');
  const orderBtn = document.getElementById('orderBtn');
  const resetBtn = document.getElementById('resetBtn');

  const BASE_PRICE = 2000;             // سعر الصمون العادي الأساس
  const ORDER_PHONE = '9647855446610'; // واتساب فرع البصرة
  const IMG = 'assets/img/ingredients/';

  const CAT_ORDER = ['protein', 'cheese', 'veg', 'sauce', 'extra'];

  /* مواصفات كل طبقة: الصورة + عرضها نسبة لعرض الستاك + كم تغترس بالطبقة اللي فوقها (% من العرض) */
  const LAYERS = {
    bun_top:        { src: IMG + 'top_bun.webp',        wf: 1.02, ov: 15 },
    bun_bottom:     { src: IMG + 'bottom_bun.webp',     wf: 1.00, ov: 8  },
    patty:          { src: IMG + 'patty.webp',          wf: 0.94, ov: 12 },
    chicken:        { src: IMG + 'chicken.webp',        wf: 0.96, ov: 12 },
    cheese_cheddar: { src: IMG + 'cheese_cheddar.webp', wf: 0.98, ov: 16 },
    cheese_mozz:    { src: IMG + 'cheese_mozz.webp',    wf: 0.92, ov: 14 },
    lettuce:        { src: IMG + 'lettuce.webp',        wf: 1.06, ov: 18 },
    tomato:         { src: IMG + 'tomato.webp',         wf: 0.84, ov: 20 },
    onion:          { src: IMG + 'onion.webp',          wf: 0.80, ov: 14 },
    pickle:         { src: IMG + 'pickle.webp',         wf: 0.72, ov: 12 },
    /* صور مؤقتة — تنضاف صورها الخاصة بأقرب فرصة */
    mushroom:       { src: IMG + 'patty.webp',          wf: 0.70, ov: 10, tmp: true },
    sauce_white:    { src: IMG + 'cheese_mozz.webp',    wf: 0.88, ov: 14, tmp: true },
    sauce_red:      { src: IMG + 'tomato.webp',         wf: 0.86, ov: 16, tmp: true },
    egg:            { src: IMG + 'cheese_cheddar.webp', wf: 0.86, ov: 12, tmp: true },
    bacon:          { src: IMG + 'patty.webp',          wf: 0.88, ov: 10, tmp: true },
  };

  const multiChips = Array.from(document.querySelectorAll('.chip[data-cat]'));
  const chipById = {};
  multiChips.forEach((c) => (chipById[c.dataset.id] = c));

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

  /* ترتيب الطبقات داخل البرغر: بروتين → جبن → خضار → صوص → إضافات */
  function orderedSelected() {
    const out = [];
    CAT_ORDER.forEach((cat) => {
      state.selected.forEach((id) => {
        const c = chipById[id];
        if (c.dataset.cat === cat) out.push(c.dataset.layer);
      });
    });
    return out;
  }

  function renderStack() {
    stack.innerHTML = '';

    /* نبني من فوق لتحت: خبز علوي → الطبقات معكوسة → خبز سفلي */
    const sequence = ['bun_top', ...orderedSelected().reverse(), 'bun_bottom'];

    sequence.forEach((key, i) => {
      const spec = LAYERS[key];
      if (!spec) return;
      const img = document.createElement('img');
      img.src = spec.src;
      img.alt = key;
      img.className = 'layer' + (i === 0 ? ' l-top' : '') + (i === sequence.length - 1 ? ' l-bottom' : '');
      img.style.width = (spec.wf * 100).toFixed(1) + '%';
      /* الخبز العلوي يغطي الكل، والطبقات ترتفع بالترتيب، والخبز السفلي تحت الكل */
      img.style.zIndex = i === 0 ? '50' : i === sequence.length - 1 ? '0' : String(i);

      /* تداخل بكسلي دقيق: كل طبقة تغترس بنسبة محددة من عرض الستاك */
      const applyMargin = () => {
        const w = stack.clientWidth || 320;
        if (i > 0 && spec.ov) img.style.marginTop = '-' + Math.round((spec.ov / 100) * w) + 'px';
      };
      applyMargin();
      if (!img.complete) img.addEventListener('load', applyMargin, { once: true });

      if (!state.prevIds.has(key) && i !== 0 && i !== sequence.length - 1) img.classList.add('pop');
      stack.appendChild(img);
    });

    state.prevIds = new Set(state.selected);
  }

  /* إعادة حساب التداخل عند تغيير حجم الشاشة */
  let resizeT;
  window.addEventListener('resize', () => {
    clearTimeout(resizeT);
    resizeT = setTimeout(renderStack, 120);
  });

  function refresh() {
    priceVal.textContent = fmt(computePrice());
    const autoName = generateName();
    if (!state.nameTouched) {
      nameInput.value = autoName;
      creationName.textContent = autoName;
    } else {
      creationName.textContent = nameInput.value || autoName;
    }
    renderStack();
  }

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

  bunChips.forEach((chip) => {
    chip.addEventListener('click', () => {
      bunChips.forEach((c) => c.classList.remove('on'));
      chip.classList.add('on');
      state.bun = chip.dataset.id;
      refresh();
    });
  });

  nameInput.addEventListener('input', () => {
    state.nameTouched = true;
    creationName.textContent = nameInput.value || generateName();
  });

  resetBtn.addEventListener('click', () => {
    state.selected.clear();
    state.nameTouched = false;
    state.prevIds = new Set();
    state.bun = 'bun_plain';
    multiChips.forEach((c) => c.classList.remove('on'));
    bunChips.forEach((c) => c.classList.toggle('on', c.dataset.id === 'bun_plain'));
    refresh();
  });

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

  refresh();
})();
