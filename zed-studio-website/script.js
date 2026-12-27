// ===== Preloader =====
(function(){
  var fill = document.getElementById('preloaderFill');
  var pre = document.getElementById('preloader');
  var p = 0;
  var iv = setInterval(function(){
    p = Math.min(p + Math.random() * 22, 100);
    fill.style.width = p + '%';
    if(p >= 100){
      clearInterval(iv);
      setTimeout(function(){ pre.classList.add('done'); }, 250);
    }
  }, 140);
})();

// ===== Nav scroll state =====
var nav = document.getElementById('nav');
window.addEventListener('scroll', function(){
  nav.classList.toggle('scrolled', window.scrollY > 40);
}, {passive:true});

// ===== Mobile menu =====
var burger = document.getElementById('burger');
var navLinks = document.getElementById('navLinks');
burger.addEventListener('click', function(){
  navLinks.classList.toggle('open');
  burger.classList.toggle('active');
});
navLinks.querySelectorAll('a').forEach(function(a){
  a.addEventListener('click', function(){
    navLinks.classList.remove('open');
    burger.classList.remove('active');
  });
});

// ===== Reveal on scroll =====
var revealObserver = new IntersectionObserver(function(entries){
  entries.forEach(function(e){
    if(e.isIntersecting){
      e.target.classList.add('visible');
      revealObserver.unobserve(e.target);
    }
  });
}, {threshold: 0.12});
document.querySelectorAll('.reveal').forEach(function(el){ revealObserver.observe(el); });

// ===== Animated counters (supports decimals & plain years) =====
function animateCount(el){
  var target = parseFloat(el.getAttribute('data-target'));
  var decimal = el.getAttribute('data-decimal') === '1';
  var plain = el.getAttribute('data-plain') === '1';
  var dur = plain ? 1600 : 1400, start = null;
  function step(ts){
    if(!start) start = ts;
    var prog = Math.min((ts - start) / dur, 1);
    var eased = 1 - Math.pow(1 - prog, 3);
    var val = target * eased;
    el.textContent = decimal ? val.toFixed(1) : Math.round(val);
    if(prog < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}
var countObserver = new IntersectionObserver(function(entries){
  entries.forEach(function(e){
    if(e.isIntersecting){
      animateCount(e.target);
      countObserver.unobserve(e.target);
    }
  });
}, {threshold: 0.5});
document.querySelectorAll('.count').forEach(function(el){ countObserver.observe(el); });

// ===== Shopping cart & on-site checkout =====
(function(){
  'use strict';

  // Store WhatsApp number in international format, without '+'.
  var WHATSAPP_NUMBER = '9647740703611';
  var STORAGE_KEY = 'zeze-studio-cart-v1';
  var cart = [];

  try {
    var saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    if (Array.isArray(saved)) {
      cart = saved.filter(function(item){
        return item && typeof item.product === 'string' && Number(item.qty) > 0;
      }).map(function(item){
        return {
          product: item.product,
          price: item.price === null || item.price === '' || typeof item.price === 'undefined' ? null : Number(item.price),
          qty: Math.max(1, parseInt(item.qty, 10) || 1)
        };
      });
    }
  } catch (error) {
    cart = [];
  }

  var cartToggle = document.getElementById('cartToggle');
  var cartDrawer = document.getElementById('cartDrawer');
  var cartOverlay = document.getElementById('cartOverlay');
  var cartClose = document.getElementById('cartClose');
  var cartItems = document.getElementById('cartItems');
  var cartEmpty = document.getElementById('cartEmpty');
  var cartCount = document.getElementById('cartCount');
  var cartTotal = document.getElementById('cartTotal');
  var checkoutButton = document.getElementById('checkoutButton');
  var checkoutForm = document.getElementById('checkoutForm');
  var checkoutItems = document.getElementById('checkoutItems');
  var checkoutCount = document.getElementById('checkoutCount');
  var checkoutEmpty = document.getElementById('checkoutEmpty');
  var checkoutTotal = document.getElementById('checkoutTotal');
  var checkoutStatus = document.getElementById('checkoutStatus');
  var paymentInfo = document.getElementById('paymentInfo');
  var orderResult = document.getElementById('orderResult');
  var orderSummaryText = document.getElementById('orderSummaryText');
  var copyOrder = document.getElementById('copyOrder');
  var whatsappOrder = document.getElementById('whatsappOrder');
  var toast = document.getElementById('toast');
  var toastTimer;

  function escapeHTML(value){
    return String(value).replace(/[&<>"']/g, function(character){
      return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[character];
    });
  }

  function formatPrice(value){
    if (value === null || typeof value === 'undefined' || value === '') return 'حسب الطلب';
    try {
      return new Intl.NumberFormat('ar-IQ').format(value) + ' د.ع';
    } catch (error) {
      return value + ' د.ع';
    }
  }

  function itemCount(){
    return cart.reduce(function(total, item){ return total + item.qty; }, 0);
  }

  function knownTotal(){
    return cart.reduce(function(total, item){
      return total + (item.price === null ? 0 : item.price * item.qty);
    }, 0);
  }

  function hasUnknownPrice(){
    return cart.some(function(item){ return item.price === null; });
  }

  function totalLabel(){
    if (!cart.length) return formatPrice(0);
    var unknown = hasUnknownPrice();
    var total = knownTotal();
    if (unknown && total === 0) return 'حسب الطلب';
    return formatPrice(total) + (unknown ? ' + حسب الطلب' : '');
  }

  function saveCart(){
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(cart)); } catch (error) { /* Storage is optional. */ }
  }

  function showToast(message){
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function(){ toast.classList.remove('show'); }, 2800);
  }

  function openCart(){
    cartDrawer.classList.add('open');
    cartOverlay.classList.add('open');
    cartDrawer.setAttribute('aria-hidden', 'false');
    document.body.classList.add('cart-open');
  }

  function closeCart(){
    cartDrawer.classList.remove('open');
    cartOverlay.classList.remove('open');
    cartDrawer.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('cart-open');
  }

  function renderCheckout(){
    var count = itemCount();
    checkoutCount.textContent = count + ' قطعة';
    checkoutEmpty.classList.toggle('visible', count === 0);
    checkoutItems.innerHTML = cart.map(function(item){
      var linePrice = item.price === null ? 'حسب الطلب' : formatPrice(item.price * item.qty);
      return '<div class="checkout-item">' +
        '<div><span class="checkout-item-name">' + escapeHTML(item.product) + '</span>' +
        '<span class="checkout-item-meta">الكمية: ' + item.qty + '</span></div>' +
        '<span class="checkout-item-price">' + linePrice + '</span></div>';
    }).join('');
    checkoutTotal.textContent = totalLabel();
  }

  function renderCart(){
    cartCount.textContent = itemCount();
    cartTotal.textContent = totalLabel();
    cartEmpty.style.display = cart.length ? 'none' : 'block';
    checkoutButton.disabled = cart.length === 0;
    cartItems.innerHTML = cart.map(function(item, index){
      var linePrice = item.price === null ? 'حسب الطلب' : formatPrice(item.price * item.qty);
      return '<div class="cart-item">' +
        '<div class="cart-item-info"><span class="cart-item-name">' + escapeHTML(item.product) + '</span>' +
        '<span class="cart-item-price">' + linePrice + '</span></div>' +
        '<div class="cart-item-controls">' +
        '<button class="qty-button" type="button" data-action="decrease" data-index="' + index + '" aria-label="تقليل الكمية">−</button>' +
        '<span class="qty-value">' + item.qty + '</span>' +
        '<button class="qty-button" type="button" data-action="increase" data-index="' + index + '" aria-label="زيادة الكمية">+</button>' +
        '</div><button class="cart-remove" type="button" data-action="remove" data-index="' + index + '">إزالة</button></div>';
    }).join('');
    orderResult.hidden = true;
    checkoutStatus.textContent = '';
    checkoutStatus.classList.remove('success');
    renderCheckout();
  }

  document.querySelectorAll('.add-to-cart').forEach(function(button){
    button.addEventListener('click', function(){
      var product = button.getAttribute('data-product');
      var rawPrice = button.getAttribute('data-price');
      var price = rawPrice === '' || rawPrice === null ? null : Number(rawPrice);
      var existing = cart.find(function(item){ return item.product === product; });
      if (existing) existing.qty += 1;
      else cart.push({product: product, price: price, qty: 1});
      saveCart();
      renderCart();
      var originalLabel = button.innerHTML;
      button.textContent = 'تمت الإضافة ✓';
      button.disabled = true;
      setTimeout(function(){
        button.innerHTML = originalLabel;
        button.disabled = false;
      }, 1200);
    });
  });

  cartItems.addEventListener('click', function(event){
    var button = event.target.closest('button[data-action]');
    if (!button) return;
    var index = Number(button.getAttribute('data-index'));
    if (!cart[index]) return;
    var action = button.getAttribute('data-action');
    if (action === 'increase') cart[index].qty += 1;
    if (action === 'decrease') {
      cart[index].qty -= 1;
      if (cart[index].qty <= 0) cart.splice(index, 1);
    }
    if (action === 'remove') cart.splice(index, 1);
    saveCart();
    renderCart();
  });

  cartToggle.addEventListener('click', openCart);
  cartClose.addEventListener('click', closeCart);
  cartOverlay.addEventListener('click', closeCart);
  document.addEventListener('keydown', function(event){
    if (event.key === 'Escape') closeCart();
  });

  checkoutButton.addEventListener('click', function(){
    if (!cart.length) {
      showToast('أضف منتجاً إلى السلة أولاً');
      return;
    }
    closeCart();
    document.getElementById('order').scrollIntoView({behavior: 'smooth'});
    setTimeout(function(){
      var nameField = checkoutForm.querySelector('input[name="customerName"]');
      if (nameField) nameField.focus({preventScroll: true});
    }, 450);
  });

  function selectedPayment(){
    var selected = checkoutForm.querySelector('input[name="paymentMethod"]:checked');
    return selected ? selected.value : 'electronic';
  }

  function updatePaymentInfo(){
    if (selectedPayment() === 'whatsapp') {
      paymentInfo.innerHTML = '<b>الواتساب</b><p>بعد مراجعة الطلب، ستظهر لك رسالة جاهزة لإرسالها مباشرة إلى زيزي ستوديو عبر الواتساب.</p>';
    } else {
      paymentInfo.innerHTML = '<b>الدفع الإلكتروني</b><p>اخترت الدفع الإلكتروني. بعد مراجعة الطلب سيتم تزويدك بتعليمات الدفع المعتمدة.</p>';
    }
  }

  checkoutForm.querySelectorAll('input[name="paymentMethod"]').forEach(function(radio){
    radio.addEventListener('change', updatePaymentInfo);
  });

  checkoutForm.addEventListener('submit', function(event){
    event.preventDefault();
    if (!cart.length) {
      checkoutStatus.textContent = 'سلتك فارغة — أضف منتجاً أولاً.';
      checkoutStatus.classList.remove('success');
      return;
    }
    if (!checkoutForm.reportValidity()) return;

    var data = new FormData(checkoutForm);
    var payment = selectedPayment();
    var paymentName = payment === 'whatsapp' ? 'الواتساب' : 'الدفع الإلكتروني';
    var lines = [
      'طلب جديد من Zeze Studio',
      '',
      'الاسم: ' + data.get('customerName'),
      'الهاتف: ' + data.get('customerPhone'),
      'العنوان: ' + data.get('customerAddress')
    ];
    if (data.get('orderNotes')) lines.push('ملاحظات: ' + data.get('orderNotes'));
    lines.push('', 'المنتجات:');
    cart.forEach(function(item){
      var linePrice = item.price === null ? 'حسب الطلب' : formatPrice(item.price * item.qty);
      lines.push('• ' + item.product + ' — الكمية: ' + item.qty + ' — ' + linePrice);
    });
    lines.push('', 'الإجمالي: ' + totalLabel(), 'طريقة الدفع: ' + paymentName);
    var message = lines.join('\n');

    orderSummaryText.textContent = message;
    orderResult.hidden = false;
    var encodedMessage = encodeURIComponent(message);
    whatsappOrder.href = WHATSAPP_NUMBER
      ? 'https://wa.me/' + WHATSAPP_NUMBER + '?text=' + encodedMessage
      : 'https://wa.me/?text=' + encodedMessage;
    checkoutStatus.textContent = payment === 'whatsapp'
      ? 'تم تجهيز رسالة الطلب — اضغط «إرسال عبر الواتساب» لإرسالها إلى زيزي ستوديو.'
      : 'تم تجهيز طلبك — راجع التفاصيل ونسخها لإكمال الدفع.';
    checkoutStatus.classList.add('success');
    showToast('تم تجهيز تفاصيل طلبك');
  });

  function copyText(text){
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function(resolve, reject){
      var area = document.createElement('textarea');
      area.value = text;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      try {
        document.execCommand('copy') ? resolve() : reject(new Error('Copy failed'));
      } catch (error) {
        reject(error);
      } finally {
        area.remove();
      }
    });
  }

  copyOrder.addEventListener('click', function(){
    copyText(orderSummaryText.textContent).then(function(){
      showToast('تم نسخ تفاصيل الطلب');
    }).catch(function(){
      showToast('تعذر النسخ — يمكنك تحديد النص ونسخه يدوياً');
    });
  });

  updatePaymentInfo();
  renderCart();
})();
