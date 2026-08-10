document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.alert').forEach((el) => {
    setTimeout(() => { if (el && el.parentNode) el.classList.remove('show'); }, 4500);
  });

  // Hero carousel
  const carousel = document.querySelector('[data-hero-carousel]');
  if (carousel) {
    const slides = [...carousel.querySelectorAll('.hero-v5-slide')];
    const dots = [...carousel.querySelectorAll('[data-hero-dot]')];
    let index = slides.findIndex((s) => s.classList.contains('active'));
    if (index < 0) index = 0;
    let timer;
    const show = (next) => {
      index = (next + slides.length) % slides.length;
      slides.forEach((slide, i) => slide.classList.toggle('active', i === index));
      dots.forEach((dot, i) => dot.classList.toggle('active', i === index));
    };
    const restart = () => { clearInterval(timer); timer = setInterval(() => show(index + 1), 5000); };
    carousel.querySelector('[data-hero-prev]')?.addEventListener('click', () => { show(index - 1); restart(); });
    carousel.querySelector('[data-hero-next]')?.addEventListener('click', () => { show(index + 1); restart(); });
    dots.forEach((dot) => dot.addEventListener('click', () => { show(Number(dot.dataset.heroDot)); restart(); }));
    carousel.addEventListener('mouseenter', () => clearInterval(timer));
    carousel.addEventListener('mouseleave', restart);
    restart();
  }

  document.querySelectorAll('form[data-confirm]').forEach((form) => {
    form.addEventListener('submit', (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  const getCookie = (name) => document.cookie.split('; ').find(row => row.startsWith(name + '='))?.split('=')[1];
  const csrf = () => decodeURIComponent(getCookie('csrftoken') || document.querySelector('input[name="csrfmiddlewaretoken"]')?.value || '');
  const ajaxHeaders = {'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': csrf()};

  // Save/collection: AJAX only, so the page never jumps or reloads.
  document.querySelectorAll('[data-save-form]').forEach((form) => {
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      event.stopPropagation();
      const button = form.querySelector('button');
      if (!button || button.disabled) return;
      button.disabled = true;
      try {
        const response = await fetch(form.action, {method: 'POST', headers: ajaxHeaders, body: new FormData(form), credentials: 'same-origin'});
        const data = await response.json();
        if (!data.ok) return;
        button.classList.toggle('saved', data.saved);
        const icon = button.querySelector('i');
        if (icon) icon.className = `bi ${data.saved ? 'bi-bookmark-fill' : 'bi-bookmark'}`;
      } catch (error) {
        console.error('Save action failed', error);
      } finally {
        button.disabled = false;
      }
    });
  });

  const renderMenuControl = (article, quantity, cartItemId) => {
    const bottom = article.querySelector('.menu-bottom-v5');
    if (!bottom) return;
    const csrfToken = csrf();
    const itemId = article.dataset.itemId;
    const itemName = article.dataset.itemName || 'item';
    const addUrl = article.dataset.addUrl;
    if (quantity > 0 && cartItemId) {
      bottom.innerHTML = `
        <span class="menu-note-v5"><i class="bi bi-check-circle"></i> Added to cart</span>
        <div class="qty-stepper-v7" aria-label="Quantity for ${itemName}">
          <button type="button" data-qty-action="decrease" data-cart-item-id="${cartItemId}"><i class="bi bi-dash"></i></button>
          <b>${quantity}</b>
          <button type="button" data-qty-action="increase" data-cart-item-id="${cartItemId}"><i class="bi bi-plus"></i></button>
        </div>`;
    } else {
      bottom.innerHTML = `<span class="menu-note-v5"><i class="bi bi-check-circle"></i> Freshly prepared</span><form method="post" action="${addUrl}" data-menu-action><input type="hidden" name="csrfmiddlewaretoken" value="${csrfToken}"><button class="add-food-v5" type="submit">ADD <i class="bi bi-plus"></i></button></form>`;
    }
  };

  // Add/update menu item: AJAX keeps the user exactly where they clicked.
  document.addEventListener('submit', async (event) => {
    const form = event.target.closest('form[data-menu-action]');
    if (!form) return;
    event.preventDefault();
    event.stopPropagation();
    const article = form.closest('[data-menu-item]');
    if (!article) return;
    const submit = form.querySelector('button');
    if (submit) submit.disabled = true;
    try {
      const response = await fetch(form.action, {method: 'POST', headers: ajaxHeaders, body: new FormData(form), credentials: 'same-origin'});
      const data = await response.json();
      if (!data.ok) return;
      article.dataset.cartItemId = data.cart_item_id || '';
      renderMenuControl(article, data.quantity, data.cart_item_id);
      const badge = document.querySelector('#nav-cart-count');
      if (badge) badge.textContent = data.cart_count;
      else if (data.cart_count > 0) {
        const cart = document.querySelector('.cart-nav');
        if (cart) { const b = document.createElement('b'); b.id='nav-cart-count'; b.textContent=data.cart_count; cart.appendChild(b); }
      }
    } catch (error) {
      console.error('Cart action failed', error);
    } finally {
      if (submit) submit.disabled = false;
    }
  });

  document.addEventListener('click', async (event) => {
    const button = event.target.closest('[data-qty-action]');
    if (!button) return;
    event.preventDefault();
    event.stopPropagation();
    const article = button.closest('[data-menu-item]');
    if (!article || button.disabled) return;
    button.disabled = true;
    const cartItemId = button.dataset.cartItemId;
    const action = button.dataset.qtyAction;
    const formData = new FormData();
    formData.append('csrfmiddlewaretoken', csrf());
    formData.append('action', action);
    formData.append('next', window.location.pathname + '#menu-' + article.dataset.itemId);
    try {
      const response = await fetch(`/orders/cart/item/${cartItemId}/update/`, {method:'POST', headers:ajaxHeaders, body:formData, credentials:'same-origin'});
      const data = await response.json();
      if (!data.ok) return;
      article.dataset.cartItemId = data.cart_item_id || '';
      renderMenuControl(article, data.quantity, data.cart_item_id);
      const badge = document.querySelector('#nav-cart-count');
      if (badge) badge.textContent = data.cart_count;
    } catch (error) {
      console.error('Quantity action failed', error);
    } finally {
      button.disabled = false;
    }
  });

  // Prevent image links from being activated by a save button.
  document.querySelectorAll('[data-save-form]').forEach(form => form.addEventListener('click', e => e.stopPropagation()));
});
