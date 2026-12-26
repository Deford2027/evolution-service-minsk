// Поведение главной: меню, маска телефона, согласие, отправка заявок в Telegram, ленты, таб-бар, окно «Связаться», фото в окне, появление блоков.
(function () {
  // приём заявок: на хостинге (hoster.by) – свой /lead.php рядом с админкой /admin; копия на GitHub Pages – прежний сервис FirstVDS
  var LEADS = /github\.io$/.test(location.hostname) ? 'https://ev-leads.168.113.179.49.nip.io/lead' : '/lead.php';
  // Для админки заявок: откуда пришёл (первый заход вкладки), метки ссылки, путь по сайту (последние 15 страниц)
  // и номер визита. Хранится только в этом браузере и уходит на сервер лишь вместе с заявкой.
/* EvolutionCar site lead attribution 20261216. No network, no new cookies. */
(function ecCapture(w, service) {
  'use strict';
  var params = ['utm_source','utm_medium','utm_campaign','utm_term','utm_content','utm_id',
    'utm_referer','gclid','fbclid','yclid','gbraid','wbraid','utm_adgroup','utm_keyword','utm_campaign_id','utm_adset','utm_ad'];
  var ymNumber = service ? 97350250 : 98499004;
  var stream = service ? 'G-XMPNCJPL5Y' : 'G-TGNJ6VM7TQ';
  var ids = {}, touch = {}, saved = null, now = Date.now();
  function analytics() {
    try { if (typeof w.ym === 'function') w.ym(ymNumber,'getClientID',function(id) {
      if (/^[0-9]{5,32}$/.test(String(id))) ids.ymid = String(id);
    }); } catch (_) {}
    try { if (typeof w.gtag === 'function') w.gtag('get',stream,'client_id',function(id) {
      if (/^[0-9]{1,24}\.[0-9]{1,16}$/.test(String(id))) ids.gaid = String(id);
    }); } catch (_) {}
  }
  function clean(raw) {
    var m = {};
    params.forEach(function (k) {
      if (raw && typeof raw[k] === 'string' && raw[k]) m[k] = Array.from(raw[k]).slice(0,512).join('');
    });
    return m;
  }
  function valid(t) { return t && t.at <= Date.now() && Date.now() - t.at < 2592000000; }
  function serviceTouch() {
    var raw = {}, ref = '';
    try { new URLSearchParams(location.search).forEach(function(v,k){raw[k.toLowerCase()] = v;}); } catch (_) {}
    try {
      var u = new URL(document.referrer);
      if (u.hostname.replace(/^www\./,'') !== location.hostname.replace(/^www\./,''))
        ref = (u.origin + u.pathname).slice(0,400);
    } catch (_) {}
    try { saved = JSON.parse(w.localStorage.getItem('evm-source-v1')); } catch (_) {}
    var marks = clean(raw);
    if (valid(saved) && !Object.keys(marks).length && (!ref || Object.keys(saved.marks || {}).length)) return saved;
    var active = {at:now,marks:marks,referrer:ref};
    try { w.localStorage.setItem('evm-source-v1',JSON.stringify(active)); } catch (_) {}
    return active;
  }
  if (service) touch = serviceTouch();
  analytics();
  w.addEventListener('load',analytics,{once:true});
  document.addEventListener('focusin', analytics,{once:true,capture:true});
  w.ecLeadCapture = function (marks) {
    analytics();
    var found = service ? (valid(touch) ? touch.marks : {}) : marks;
    var m = clean(found);
    if (service) {
      var q = new URLSearchParams();
      Object.keys(m).forEach(function (key) { q.set(key, m[key]); });
      return {utm:q.toString(),referrer:valid(touch) ? touch.referrer : '',ec:Object.assign({},ids)};
    }
    return Object.assign(m,ids);
  };
})(window, true);

  var trail = {};
  try {
    var ss = window.sessionStorage, ls = window.localStorage;
    trail = JSON.parse(ss.getItem('evm-trail') || 'null');
    if (!trail) {
      var ref = document.referrer && document.referrer.indexOf(location.host) < 0 ? document.referrer : '';
      var utm = window.ecLeadCapture().utm;
      var v = (parseInt(ls.getItem('evm-visits'), 10) || 0) + 1; ls.setItem('evm-visits', v);
      trail = { referrer: ref.slice(0, 400), utm: utm, visits: v, journey: [] };
    }
    if (trail.journey[trail.journey.length - 1] !== location.pathname) trail.journey = trail.journey.concat(location.pathname).slice(-15);
    ss.setItem('evm-trail', JSON.stringify(trail));
  } catch (e) { trail = {}; }
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // Мега-меню: вкладки «Услуги / Марки / Компания», справа – подробности
  var hdr = $('.hdr'), burger = $('.menu-btn'), mg = $('#mg');
  var wide = window.matchMedia('(min-width: 901px)');
  function mgSet(o) {
    if (!mg) return;
    mg.hidden = !o; hdr.classList.toggle('open', o);
    if (burger) burger.setAttribute('aria-expanded', o);
    document.body.classList.toggle('mg-lock', o);
  }
  if (burger && mg) burger.addEventListener('click', function (e) { e.stopPropagation(); mgSet(mg.hidden); });
  if (mg) {
    mg.addEventListener('click', function (e) { if (e.target === mg) mgSet(false); });
    var mgTabs = $$('[data-tab]', mg);
    mgTabs.forEach(function (t) { t.addEventListener('click', function () {
      mgTabs.forEach(function (x) { x.classList.toggle('is-on', x === t); document.getElementById(x.dataset.tab).hidden = x !== t; });
    }); });
    $$('.mg-tab', mg).forEach(function (tab) {
      var rows = $$('[data-pane]', tab), tmr;
      function show(r) { rows.forEach(function (x) { x.classList.toggle('is-on', x === r); document.getElementById(x.dataset.pane).hidden = x !== r; }); }
      rows.forEach(function (r) {
        r.addEventListener('mouseenter', function () { if (!wide.matches) return; clearTimeout(tmr); tmr = setTimeout(function () { show(r); }, 70); });
        r.addEventListener('focus', function () { if (wide.matches) show(r); });
        r.addEventListener('click', function (e) { if (wide.matches) return; e.preventDefault(); show(r); tab.classList.add('is-deep'); $('.mg-detail', tab).scrollTop = 0; });
      });
      $$('.mg-back', tab).forEach(function (b) { b.addEventListener('click', function () { tab.classList.remove('is-deep'); }); });
    });
  }
  // Марки и модели: вкладки-логотипы и поиск модели
  var mk = $('.mk');
  if (mk) {
    var mkTabs = $$('.mk-tab', mk), mkBar = $('.mk-tabs', mk), mkPanels = $$('.mk-panel', mk);
    var mkRes = $('#mk-res'), mkItems = $$('.mk-r', mk), mkN = $('.mk-res__n', mk), mkNone = $('.mk-none', mk);
    var mkQ = $('#mk-q'), mkX = $('.mk-find__x');
    var mkSel = function (t, focus) {
      mkTabs.forEach(function (x) { var on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; document.getElementById(x.getAttribute('aria-controls')).hidden = !on; });
      if (focus) t.focus();
      if (t.scrollIntoView && mkBar.scrollWidth > mkBar.clientWidth) mkBar.scrollTo({ left: t.offsetLeft - mkBar.clientWidth / 2 + t.offsetWidth / 2, behavior: 'smooth' });
    };
    mkTabs.forEach(function (t, i) {
      t.addEventListener('click', function () { mkSel(t); });
      t.addEventListener('keydown', function (e) {
        var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return;
        e.preventDefault(); mkSel(mkTabs[(i + d + mkTabs.length) % mkTabs.length], true);
      });
    });
    // кириллица → латиница, чтобы «л7», «с05», «ех5» находили L7, S05, EX5
    var tr = { 'а':'a','в':'b','е':'e','к':'k','м':'m','н':'h','о':'o','р':'p','с':'s','т':'t','у':'y','х':'x','л':'l','д':'d','и':'i','п':'p','г':'g','з':'z','ф':'f','ю':'yu','я':'ya','ц':'c','ч':'ch','ш':'sh','б':'b','ь':'','ъ':'','й':'i','ы':'y','э':'e','ж':'j','ё':'e' };
    var norm = function (s) { return s.toLowerCase().replace(/[\s\-–_.,]+/g, ''); };
    var lat = function (s) { return s.replace(/[а-яё]/g, function (c) { return tr[c] != null ? tr[c] : c; }); };
    mkItems.forEach(function (a) {
      a._t = a.getAttribute('data-q').toLowerCase().split(/\s+/).filter(Boolean);
      var br = a.querySelector('.mk-rl').textContent, md = a.querySelector('b').textContent;
      a._m = [norm(md), norm(br + md)];
    });
    // слово запроса совпадает с началом любого слова (марка, модель, русское написание),
    // либо весь запрос без пробелов – часть названия модели («ex 5» → EX5)
    var hit = function (a, words, whole) {
      var pre = function (w) { return a._t.some(function (x) { return x.indexOf(w) === 0; }); };
      if (words.every(function (w) { var w1 = norm(w); return pre(w1) || pre(lat(w1)); })) return true;
      return [whole, lat(whole)].some(function (q) { return q.length > 1 && a._m.some(function (m) { return m.indexOf(q) > -1; }); });
    };
    var mkFind = function () {
      var raw = mkQ.value.trim().toLowerCase();
      var words = raw.split(/\s+/).filter(Boolean);
      mkX.hidden = !raw;
      if (!words.length) { mkRes.hidden = true; mkBar.hidden = false; mkTabs.forEach(function (t) { if (t.getAttribute('aria-selected') === 'true') mkSel(t); }); return; }
      mkBar.hidden = true; mkPanels.forEach(function (p) { p.hidden = true; }); mkRes.hidden = false;
      var n = 0;
      mkItems.forEach(function (a) {
        var ok = hit(a, words, norm(raw));
        a.hidden = !ok; if (ok) n++;
      });
      mkNone.hidden = n > 0;
      mkN.textContent = n ? 'Нашли: ' + n + ' ' + (n % 10 === 1 && n % 100 !== 11 ? 'модель' : (n % 10 > 1 && n % 10 < 5 && (n % 100 < 12 || n % 100 > 14)) ? 'модели' : 'моделей') : '';
    };
    mkQ.addEventListener('input', mkFind);
    mkQ.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { mkQ.value = ''; mkFind(); }
      if (e.key === 'Enter') { var f = mkItems.filter(function (a) { return !a.hidden; }); if (f.length === 1) location.href = f[0].href; }
    });
    mkX.addEventListener('click', function () { mkQ.value = ''; mkFind(); mkQ.focus(); });
    if (mkQ.value) mkFind();
  }

  // Шапка – стекло на первом экране, тёмное стекло ниже; прячется при прокрутке вниз, появляется при прокрутке вверх
  var lastY = window.scrollY;
  function solid() {
    var y = window.scrollY, d = y - lastY;
    hdr.classList.toggle('solid', y > 120);
    if (y < 120 || hdr.classList.contains('open')) hdr.classList.remove('hide');
    else if (d > 6) hdr.classList.add('hide');
    else if (d < -6) hdr.classList.remove('hide');
    if (Math.abs(d) > 6 || y < 120) lastY = y;
  }
  window.addEventListener('scroll', solid, { passive: true }); solid();
  hdr.addEventListener('focusin', function () { hdr.classList.remove('hide'); });

  // Заявка во всплывающем окне: все ссылки на #zapis открывают копию формы этой страницы
  var zapForm = $('#zapis form[data-form]'), pop = null, popBox = null, popBack = null;
  if (zapForm) {
    pop = document.createElement('div'); pop.className = 'pop'; pop.setAttribute('aria-hidden', 'true');
    pop.innerHTML = '<div class="pop__bg" data-pop-close></div><div class="pop__box" role="dialog" aria-modal="true" aria-labelledby="pop-h"><button class="pop__x" type="button" data-pop-close aria-label="Закрыть">×</button><span class="pop__tag"><i></i>Black Friday · до 31 декабря</span><b class="pop__h" id="pop-h"></b><p class="pop__sub"></p><p class="pop__timer">Предложение на этой странице действует ещё <b>1:00</b></p>'
      + '<ul class="pop__promo"><li>Компьютерная диагностика, ТО, текущий ремонт, запчасти</li><li><b>Бесплатно:</b> диагностика подвески и проверка жидкостей</li>'
      + '<li><b>−5 % навсегда</b> на дальнейшее обслуживание</li><li>Сертификат на зарядку <b>FOREVO</b> первым 50 владельцам электромобилей</li></ul>'
      + '<p class="pop__ruls"><a href="/evolution-service-minsk/terms-of-use/#akcii" target="_blank" rel="noopener">Условия акции</a></p></div>';
    popBox = $('.pop__box', pop);
    var pf = zapForm.cloneNode(true);
    pf.classList.remove('w-form', 'form--row'); pf.classList.add('pop__form');
    $$('h2', pf).forEach(function (h) { h.parentNode.removeChild(h); });
    $$('[id]', pf).forEach(function (el) { el.id += '-pop'; });
    $$('label[for]', pf).forEach(function (l) { l.htmlFor += '-pop'; });
    popBox.appendChild(pf);
    var popCall = document.createElement('p'); popCall.className = 'pop__call';
    popCall.innerHTML = 'Или позвоните: <a href="tel:+375291358888">+375 29 135-88-88</a>';
    popBox.appendChild(popCall);
    document.body.appendChild(pop);
  }
  // Окно акции Black Friday (все ссылки из полосы .bf-top): свой заголовок, условия списком, пометка в заявке
  var POP_SUB = 'Оставьте телефон – перезвоним, уточним машину и подберём удобное время.';
  // Тема страницы для баннера акции: «на замену масла BYD», «на работы по обслуживанию Zeekr 001».
  // Берём из хлебных крошек: Главная / Услуги / Замена масла / BYD / Song Plus.
  var BF_USL = {
    'Лобовое стекло': 'на замену лобового стекла',
    'Редуктор и мотор': 'на ремонт редуктора и мотора', 'Проверка перед покупкой': 'на проверку перед покупкой',
    'Кондиционер': 'на обслуживание кондиционера', 'Приложения': 'на установку приложений',
    'Кузов': 'на кузовной ремонт', 'Тормоза': 'на тормоза', 'Диагностика': 'на диагностику',
    'Батарея': 'на работы по высоковольтной батарее', 'ТО': 'на ТО', 'Мастер-аккаунт': 'на мастер-аккаунт',
    'Замена масла': 'на замену масла', 'Pandora': 'на установку Pandora', 'Запчасти': 'на запчасти',
    'Ремонт': 'на ремонт', 'Русификация': 'на русификацию', 'SIM и интернет': 'на SIM и интернет',
    'Прошивка': 'на прошивку', 'Подвеска': 'на подвеску'
  };
  function bfTema() {
    var vse = 'на все виды работ', c = $('.w-crumbs');
    if (!c) return vse;
    var p = c.textContent.split('/').map(function (x) { return x.replace(/\s+/g, ' ').trim(); }).filter(Boolean);
    if (p[0] === 'Главная') p.shift();
    var razdel = p.shift();
    if (!p.length) return vse;
    if (razdel === 'Марки') return 'на работы по обслуживанию ' + p.join(' ');
    if (razdel === 'Услуги') {
      var u = BF_USL[p[0]];
      return u ? u + (p.length > 1 ? ' ' + p.slice(1).join(' ') : '') : vse;
    }
    return vse;
  }
  function popSet(o, title, bf) {
    if (!pop) return;
    if (o) {
      popBack = document.activeElement; pop.classList.toggle('pop--bf', !!bf); pop.classList.toggle('pop--auto', bf === 'auto');
      pop.classList.toggle('pop--exit', bf === 'exit');
      $('#pop-h').textContent = bf === 'exit' ? '−20 % ' + bfTema()
        : bf ? '−20 % на все виды работ в выходные' : (title || 'Записаться на сервис');
      $('.pop__sub', pop).textContent = bf ? 'Запишитесь на субботу или воскресенье – перезвоним и подтвердим время.' : POP_SUB;
      var pb = $('.pop__form button[type=submit]', pop);
      if (pb && pb.textContent !== 'Отправляем…') { pb.dataset.t = pb.dataset.t || pb.textContent; pb.textContent = bf ? 'Записаться на выходной' : pb.dataset.t; }
    }
    pop.classList.toggle('open', o); pop.setAttribute('aria-hidden', !o);
    document.documentElement.classList.toggle('pop-lock', o);
    if (o) setTimeout(function () { var i = $('input:not([type=checkbox])', pop); if (i && !$('.sent', pop)) i.focus({ preventScroll: true }); }, 80);
    else if (popBack && popBack.focus) popBack.focus({ preventScroll: true });
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href="#zapis"], a[href="/evolution-service-minsk/#zapis"]');
    if (a && pop && !a.closest('.pop') && !a.closest('#zapis')) {
      e.preventDefault(); mgSet(false);
      var t = a.textContent.replace(/\s+/g, ' ').trim(), bf = !!a.closest('.bf-top');
      if (t.length > 60) t = '';
      setTimeout(function () { popSet(true, t, bf); }, 0);
      return;
    }
    if (e.target.closest('[data-pop-close]')) popSet(false);
  });
  // Окно Black Friday открывается само через 10 с: не чаще раза в сутки, не поверх меню, другого окна или заполняемой формы.
  // До 31.12.2026 включительно, потом не показывается.
  (function () {
    if (!pop || Date.now() >= Date.parse('2027-01-01T00:00:00+03:00')) return;
    var K = 'bf-auto', DAY = 864e5;
    try { if (Date.now() - (+localStorage.getItem(K) || 0) < DAY) return; } catch (e) {}
    var tries = 0;
    function show() {
      var ae = document.activeElement, busy = pop.classList.contains('open') || hdr.classList.contains('open')
        || (ae && /^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName)) || document.visibilityState === 'hidden';
      if (busy) { if (++tries < 12) setTimeout(show, 5000); return; }
      popSet(true, '', 'auto');
      try { localStorage.setItem(K, String(Date.now())); } catch (e) {}
      if (window.evmGoal) evmGoal('formavspliv', { form: 'black-friday' });
    }
    setTimeout(show, 10000);
  })();

  // Баннер акции при уходе со страницы: на компьютере – увод курсора за верхний край окна,
  // на телефоне – кнопка «назад» (первое нажатие показывает баннер, второе уводит).
  // Раз в сутки, не поверх меню, другого окна и заполняемой формы.
  // Заголовок – со своей страницы: «−20 % на замену масла BYD». До 31.12.2026 включительно.
  (function () {
    if (!pop || Date.now() >= Date.parse('2027-01-01T00:00:00+03:00')) return;
    var K = 'bf-exit', DAY = 864e5, MIN = 1, pokazan = false;
    // ?bftest=1 в адресе – показывать каждый раз, без ограничения «раз в сутки». Для проверки.
    var proverka = /[?&]bftest=1/.test(location.search);
    try { if (!proverka && Date.now() - (+localStorage.getItem(K) || 0) < DAY) return; } catch (e) {}

    // Таймер: минута, после нуля строка прячется, но акция и форма остаются.
    function timer() {
      var el = $('.pop__timer b', pop), str = $('.pop__timer', pop), do_ = 0;
      if (!el) return;
      try { do_ = +sessionStorage.getItem('bf-exit-do') || 0; } catch (e) {}
      if (!do_ || do_ < Date.now()) {
        do_ = Date.now() + MIN * 60000;
        try { sessionStorage.setItem('bf-exit-do', String(do_)); } catch (e) {}
      }
      (function tick() {
        var ost = Math.round((do_ - Date.now()) / 1000);
        if (ost <= 0) { str.style.display = 'none'; return; }
        el.textContent = Math.floor(ost / 60) + ':' + ('0' + (ost % 60)).slice(-2);
        setTimeout(tick, 1000);
      })();
    }

    function mozhno() {
      var ae = document.activeElement, pr;
      if (pokazan) pr = 'уже показан';
      else if (pop.classList.contains('open')) pr = 'открыто другое окно';
      else if (hdr.classList.contains('open')) pr = 'открыто меню';
      else if ($('form.sent')) pr = 'заявка уже отправлена';
      else if (ae && /^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName)) pr = 'человек заполняет форму';
      if (pr && proverka && window.console) console.log('[баннер при уходе] не показан: ' + pr);
      return !pr;
    }
    function show(src) {
      if (!mozhno()) return false;
      pokazan = !proverka;
      if (!proverka) try { localStorage.setItem(K, String(Date.now())); } catch (e) {}
      popSet(true, '', 'exit');
      timer();
      if (window.evmGoal) evmGoal('formavspliv', { form: 'black-friday-uhod', istochnik: src });
      return true;
    }
    // Курсор ушёл за пределы окна вверх: relatedTarget пустой – значит вышли из документа, а не к своей шапке.
    document.addEventListener('mouseout', function (e) {
      if (e.clientY <= 10 && !e.relatedTarget) show('kursor');
    });
    document.documentElement.addEventListener('mouseleave', function (e) {
      if (e.clientY <= 10) show('kursor');
    });
    window.addEventListener('blur', function () { if (proverka && window.console) console.log('[баннер при уходе] окно браузера потеряло фокус'); });
    if (matchMedia('(hover: none)').matches) {
      try { history.pushState({ bfExit: 1 }, '', location.href); } catch (e) {}
      addEventListener('popstate', function () { if (!show('nazad')) history.back(); });
    }
  })();
  // Плавающий шар с подарком справа внизу – на телефоне и на десктопе. Открывает окно акции Black Friday.
  // Появляется, только пока полоса акции активна (body.bf-on): та же дата окончания и то же закрытие.
  (function () {
    if (!pop || !document.body.classList.contains('bf-on')) return;
    var K = 'bf-gift-closed';
    try { if (sessionStorage.getItem(K)) return; } catch (e) {}
    var g = document.createElement('aside');
    g.className = 'gift';
    g.setAttribute('aria-label', 'Акция Black Friday');
    g.innerHTML = '<button class="gift__open" type="button" aria-label="Акция Black Friday: −20 % на все виды работ">'
      + '<img src="/evolution-service-minsk/img/gift-bf.webp" width="360" height="360" alt="" decoding="async"></button>'
      + '<button class="gift__x" type="button" aria-label="Скрыть">×</button>';
    // Нажали на шар: конфети разлетается из центра экрана и осыпается, окно акции открывается следом.
    var cvet = ['#136a66', '#1f8f87', '#f5c451', '#9fd8c7', '#0c0f10'];
    function konfeti() {
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) return 0;
      var box = document.createElement('div'),
          R = Math.min(innerWidth, innerHeight);
      box.className = 'konf';
      box.setAttribute('aria-hidden', 'true');
      for (var i = 0; i < 70; i++) {
        var p = document.createElement('i'),
            ug = Math.random() * Math.PI * 2,
            dl = R * (0.18 + Math.random() * 0.34);
        p.style.setProperty('--dx', Math.round(Math.cos(ug) * dl) + 'px');
        p.style.setProperty('--dy', Math.round(Math.sin(ug) * dl * 0.75) + 'px');
        p.style.setProperty('--fall', Math.round(R * (0.2 + Math.random() * 0.3)) + 'px');
        p.style.setProperty('--rot', Math.round(Math.random() * 900 - 450) + 'deg');
        p.style.animationDelay = Math.round(Math.random() * 120) + 'ms';
        p.style.background = cvet[i % cvet.length];
        if (i % 3 === 0) { p.style.width = '7px'; p.style.height = '13px'; }
        if (i % 4 === 0) p.style.borderRadius = '50%';
        box.appendChild(p);
      }
      document.body.appendChild(box);
      setTimeout(function () { box.remove(); }, 1600);
      return 620;
    }
    g.querySelector('.gift__open').addEventListener('click', function () {
      var pauza = konfeti();
      setTimeout(function () { popSet(true, '', 'bf'); }, pauza);
      if (window.evmGoal) evmGoal('formavspliv', { form: 'black-friday-shar' });
    });
    g.querySelector('.gift__x').addEventListener('click', function () {
      try { sessionStorage.setItem(K, '1'); } catch (e) {}
      g.remove();
    });
    document.body.appendChild(g);
    // Поднимаем шар, когда снизу выезжает липкая панель действий, чтобы они не наезжали друг на друга.
    var bar = $('.tab.w-sticky');
    if (bar && window.MutationObserver) {
      var sync = function () { document.body.classList.toggle('gift-up', bar.classList.contains('show')); };
      new MutationObserver(sync).observe(bar, { attributes: true, attributeFilter: ['class'] });
      sync();
    }
  })();

  document.addEventListener('keydown', function (e) {
    if (!pop || !pop.classList.contains('open')) return;
    if (e.key === 'Escape') popSet(false);
    if (e.key === 'Tab') {
      var f = $$('a[href], button:not([disabled]), input', popBox).filter(function (x) { return x.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });

  // Маска телефона Беларуси: +375 (XX) XXX-XX-XX
  function mask(v) {
    var d = v.replace(/\D/g, '');
    while (d.indexOf('375') === 0) d = d.slice(3);
    if (d.indexOf('80') === 0) d = d.slice(2);
    d = d.slice(0, 9);
    var out = '+375';
    if (d.length) out += ' (' + d.slice(0, 2);
    if (d.length >= 2) out += ')';
    if (d.length > 2) out += ' ' + d.slice(2, 5);
    if (d.length > 5) out += '-' + d.slice(5, 7);
    if (d.length > 7) out += '-' + d.slice(7, 9);
    return { text: out, full: d.length === 9, d: d };
  }
  $$('form[data-form]').forEach(function (f) {
    var tel = $('[data-mask]', f), agree = $('[data-agree]', f), btn = $('button[type=submit]', f);
    function check() { btn.disabled = !(agree.checked && mask(tel.value).full); btn.title = btn.disabled ? 'Введите номер полностью и отметьте согласие' : ''; }
    var prev = '';
    tel.addEventListener('focus', function () { if (!tel.value) tel.value = '+375 ('; });
    tel.addEventListener('input', function (e) {
      var m = mask(tel.value);
      if (e && e.inputType === 'deleteContentBackward' && m.text === prev) m = mask('+375' + m.d.slice(0, -1));
      tel.value = prev = m.text; check();
    });
    tel.addEventListener('blur', function () { if (tel.value === '+375 (' || tel.value === '+375') tel.value = ''; });
    agree.addEventListener('change', check);
    // Заявка → посредник на сервере → Telegram-бот @ev_service_leads_bot (токен только на сервере)
    var btnText = btn.textContent;
    f.addEventListener('submit', function (e) {
      e.preventDefault(); if (btn.disabled) return;
      var nm = $('input[name=name]', f), fields = {};
      $$('input:not([type=checkbox]):not([type=hidden]), select, textarea', f).forEach(function (el) {
        if (el === tel || el === nm || el.name === 'website' || !el.value.trim()) return;
        var l = el.closest('label'); fields[el.getAttribute('aria-label') || el.placeholder || (l && l.textContent.trim()) || el.name] = el.value.trim();
      });
      var hp = $('input[name=website]', f), popH = f.closest('.pop') && $('#pop-h');
      if (popH && pop.classList.contains('pop--exit')) {
        fields['Акция'] = 'Black Friday: ' + popH.textContent + ' при записи на Сб / Вс';
        fields['Окно'] = 'баннер при уходе со страницы';
      } else if (popH && pop.classList.contains('pop--bf')) fields['Акция'] = 'Black Friday: −20 % при записи на Сб / Вс';
      if (popH && pop.classList.contains('pop--auto')) fields['Окно'] = 'всплыло само через 10 секунд';
      var data = { form: (popH ? (pop.classList.contains('pop--bf') ? 'Black Friday: запись на выходной' : popH.textContent) + ' (окно)' : btnText.trim()), name: nm ? nm.value.trim() : '', phone: tel.value,
        fields: fields, title: document.title, url: location.href, website: hp ? hp.value : '',
        referrer: trail.referrer || '', utm: trail.utm || '', visits: trail.visits || 1, journey: (trail.journey || []).join('|') };
      var err = $('.send-err', f); if (err) err.remove();
      btn.disabled = true; btn.textContent = 'Отправляем…';
      if (LEADS === '/lead.php') Object.assign(data,window.ecLeadCapture());
      fetch(LEADS, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); })
        .then(function () {
          btn.textContent = btnText; f.classList.add('sent');
          if (window.evmGoal) evmGoal('zayavka', { form: data.form });
          var ok = $('.ok', f); if (ok) { ok.tabIndex = -1; ok.focus({ preventScroll: true }); ok.scrollIntoView({ block: 'center' }); }
        })
        .catch(function () {
          btn.textContent = btnText; check();
          err = document.createElement('p'); err.className = 'send-err'; err.setAttribute('role', 'alert');
          err.style.cssText = 'margin:8px 0 0;color:#e5484d;font-size:14px';
          err.innerHTML = 'Не получилось отправить заявку. Попробуйте ещё раз или позвоните: <a href="tel:+375291358888" style="color:inherit">+375 29 135-88-88</a>';
          btn.insertAdjacentElement('afterend', err);
        });
    });
  });

  // Слайдер отзывов: стрелки листают на одну карточку
  $$('.revs--slide').forEach(function (l) {
    var nav = l.parentNode.querySelector('.revs-nav'); if (!nav) return;
    var bs = $$('button', nav);
    function step() { var c = l.children[0]; return c ? c.getBoundingClientRect().width + 15 : 300; }
    function upd() { bs[0].disabled = l.scrollLeft < 5; bs[1].disabled = l.scrollLeft + l.clientWidth > l.scrollWidth - 5; }
    bs.forEach(function (b) { b.addEventListener('click', function () { l.scrollBy({ left: step() * +b.dataset.revs, behavior: 'smooth' }); }); });
    l.addEventListener('scroll', upd, { passive: true }); window.addEventListener('resize', upd); upd();
  });

  // Ленты вбок: счётчик «N / всего» и точки
  $$('.lenta').forEach(function (l) {
    var c = l.nextElementSibling;
    if (!c || !c.classList.contains('cnt')) return;
    var dots = $$('b', c), span = $('span', c), n = l.children.length;
    function upd() {
      var w = l.children[0].getBoundingClientRect().width + 12;
      var i = Math.min(n - 1, Math.round(l.scrollLeft / w));
      span.textContent = (i + 1) + ' / ' + n + ' · листайте вбок';
      dots.forEach(function (d, k) { d.classList.toggle('on', k === i); });
    }
    l.addEventListener('scroll', upd, { passive: true }); upd();
  });

  // Таб-бар показывается, когда первый экран ушёл вверх
  var tab = $('.tab'), hero = $('.hero');
  if (tab && hero && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { tab.classList.toggle('show', !es[0].isIntersecting); }, { threshold: 0.05 }).observe(hero);
  }

  // Окно «Связаться»
  var sheet = $('.sheet');
  function sheetSet(o) { sheet.classList.toggle('open', o); sheet.setAttribute('aria-hidden', !o); document.body.style.overflow = o ? 'hidden' : ''; }
  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-sheet-open]')) sheetSet(true);
    else if (e.target.closest('[data-sheet-close]')) sheetSet(false);
  });

  // Контентные фото – окном с крестиком, Esc закрывает
  var lb = $('.lb'), lbImg = $('img', lb);
  function lbSet(src, alt) { if (src) { lbImg.src = src; lbImg.alt = alt || ''; } lb.classList.toggle('open', !!src); lb.setAttribute('aria-hidden', !src); document.body.style.overflow = src ? 'hidden' : ''; }
  $$('[data-zoom]').forEach(function (img) { img.addEventListener('click', function () { lbSet(img.currentSrc || img.src, img.alt); }); });
  lb.addEventListener('click', function (e) { if (e.target !== lbImg) lbSet(null); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { lbSet(null); sheetSet(false); mgSet(false); } });

  // Лёгкие анимации на всех страницах: блоки появляются при прокрутке, карточки в ряду – по очереди
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reduce && 'IntersectionObserver' in window) {
    var AN = '.w-block h2, .w-block .w-title, .w-block .w-lead, .w-grid > *, .w-steps > li, .w-table-wrap, .w-fold-ul, .w-two > *, .w-faq > *, .w-block details, .w-links, .w-actions, .w-trust, .w-cta, .w-models, .ftr__in, .ff__in';
    var an = $$(AN).filter(function (el) { return !el.closest('.rv, .hero, .hero--in, .pop, .sheet') && !el.parentNode.closest('.w-grid > *, .w-two > *'); });
    document.documentElement.classList.add('anim');
    an.forEach(function (el) {
      el.classList.add('a-in');
      var sib = Array.prototype.indexOf.call(el.parentNode.children, el);
      if (/w-grid|w-steps|w-two|w-faq/.test(el.parentNode.className)) el.style.setProperty('--d', Math.min(sib, 6) * 70 + 'ms');
    });
    var aio = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) {
      if (e.target.hasAttribute('data-strip')) $$(':scope > .a-in', e.target).forEach(function (c) { c.classList.add('is-in'); });
      else e.target.classList.add('is-in');
      aio.unobserve(e.target); } }); }, { rootMargin: '0px 0px -6% 0px' });
    // Горизонтальные ленты (телефон): карточки за краем экрана не выезжают во время свайпа – вся лента появляется разом
    an.forEach(function (el) {
      var p = el.parentNode;
      if (/auto|scroll/.test(getComputedStyle(p).overflowX)) { if (!p.hasAttribute('data-strip')) { p.setAttribute('data-strip', ''); aio.observe(p); } }
      else aio.observe(el);
    });
  }

  var reduceFaq = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Вопросы: плавное открытие и закрытие ответа
  $$('.faq details, .w-faq details').forEach(function (d) {
    var s = $('summary', d);
    if (!s) return;
    s.addEventListener('click', function (e) {
      if (reduceFaq || !Element.prototype.animate) return;
      e.preventDefault();
      if (d._busy) return;
      var body = Array.prototype.filter.call(d.children, function (c) { return c !== s; });
      var opening = !d.open;
      if (opening) d.open = true;
      d.classList.toggle('is-open', opening);
      d._busy = true;
      if (!body.length) { d.open = opening; d._busy = false; return; }
      body.forEach(function (c) {
        var cs = getComputedStyle(c), h = c.scrollHeight, pt = cs.paddingTop, pb = cs.paddingBottom;
        var shut = { height: '0px', paddingTop: '0px', paddingBottom: '0px', opacity: 0 };
        var full = { height: h + 'px', paddingTop: pt, paddingBottom: pb, opacity: 1 };
        c.style.overflow = 'hidden';
        var a = c.animate(opening ? [shut, full] : [full, shut], { duration: opening ? 320 : 240, easing: 'cubic-bezier(.2,.7,.2,1)' });
        a.onfinish = a.oncancel = function () { c.style.overflow = ''; };
      });
      // завершаем по таймеру – не зависим от событий анимации
      clearTimeout(d._t);
      d._t = setTimeout(function () { if (!opening) d.open = false; d._busy = false; }, opening ? 330 : 250);
    });
    if (d.open) d.classList.add('is-open');
  });

  // Анимация 2: заголовки и фото со своим эффектом, параллакс первого экрана
  if (!reduce) {
    $$('.h2, .w-block h2, .w-block .w-title').forEach(function (h) { if (!h.closest('.hero, .hero--in, .pop')) h.classList.add('a-ttl'); });
    $$('.w-photo, .work__ph, .split__img, .why__img').forEach(function (p) { if (!p.closest('.hero, .pop')) p.classList.add('a-pic'); });
    if ('IntersectionObserver' in window) {
      var tio = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); tio.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
      $$('.a-ttl, .a-pic').forEach(function (el) { tio.observe(el); });
    }
    var heroEl = $('.hero'), heroImg = heroEl && $('.hero__img', heroEl), ticking = false;
    if (heroEl && heroImg) {
      var par = function () {
        ticking = false;
        var y = window.scrollY, h = heroEl.offsetHeight;
        if (y > h) return;
        heroEl.style.setProperty('--py', (y * .3).toFixed(1) + 'px');
        heroEl.style.setProperty('--ho', Math.max(0, 1 - y / (h * .8)).toFixed(3));
      };
      window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(par); } }, { passive: true });
      par();
    }
  }

  // Появление блоков: только прозрачность и сдвиг, вёрстка не прыгает
  var rv = $$('.rv');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });
})();
