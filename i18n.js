/*
 * Английская версия сайта.
 *
 * Вёрстка написана по-русски, и переводить её построчно значило бы переписать
 * пять страниц целиком. Вместо этого здесь словарь «русская строка → английская»
 * и небольшой проход по готовому дереву страницы: что нашлось в словаре —
 * подменяется, остальное остаётся как есть. Страницы перерисовываются на лету,
 * поэтому за изменениями следит MutationObserver.
 *
 * Тексты из базы — названия игр, описания, заголовки разделов — переводятся не
 * здесь, а своими полями «(EN)» в админке.
 */
(function (w, d) {
  var KEY = 'illu_lang';
  var LANGS = ['ru', 'en'];

  function pick() {
    try {
      var q = new URLSearchParams(location.search).get('lang');
      if (LANGS.indexOf(q) !== -1) {
        localStorage.setItem(KEY, q);
        return q;
      }
      var saved = localStorage.getItem(KEY);
      if (LANGS.indexOf(saved) !== -1) return saved;
    } catch (e) { /* приватный режим — просто остаёмся на русском */ }
    return 'ru';
  }

  var lang = pick();

  /*
   * Сервер собирает <title> и теги для мессенджеров по адресу страницы, а язык
   * мы помним в браузере. Чтобы они не расходились, адрес без ?lang на
   * английской версии сразу заменяем на адрес с ним — до того, как страница
   * начнёт рисоваться.
   */
  if (lang === 'en' && !/[?&]lang=/.test(location.search)) {
    var fix = new URL(location.href);
    fix.searchParams.set('lang', 'en');
    location.replace(fix.toString());
  }

  var DICT = w.ILLU_EN || {};
  var PARTS = w.ILLU_EN_PARTS || {};

  /* Слова из PARTS меняем целыми словами: иначе «игр» поменялось бы внутри
     «игральный», а «час» — внутри «частично». */
  var partsRe = (function () {
    var keys = Object.keys(PARTS).sort(function (a, b) { return b.length - a.length; })
      .map(function (k) { return k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); });
    if (!keys.length) return null;
    return new RegExp('(^|[^А-Яа-яЁё])(' + keys.join('|') + ')(?![А-Яа-яЁё])', 'g');
  })();

  function tr(s) {
    var t = s.trim();
    if (!t) return null;
    var hit = DICT[t];
    if (hit !== undefined) {
      /* Пробелы вокруг держим: иначе слипаются соседние куски строки. */
      return s.replace(t, hit);
    }
    if (partsRe && /[А-Яа-яЁё]/.test(t)) {
      var out = s.replace(partsRe, function (all, before, word) { return before + PARTS[word]; });
      if (out !== s) return out;
    }
    return null;
  }

  var SKIP = { SCRIPT: 1, STYLE: 1, TEXTAREA: 1, 'X-DC': 0 };
  var ATTRS = ['placeholder', 'aria-label', 'title', 'alt'];

  function walk(root) {
    if (!root || lang === 'ru') return;
    if (root.nodeType === 3) {
      var one = tr(root.nodeValue);
      if (one !== null) root.nodeValue = one;
      return;
    }
    if (root.nodeType !== 1) return;

    var tw = d.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        return SKIP[n.parentNode && n.parentNode.nodeName] ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
      }
    });
    var node, list = [];
    while ((node = tw.nextNode())) list.push(node);
    list.forEach(function (n) {
      var v = tr(n.nodeValue);
      if (v === null) return;
      /* Русский оригинал держим на самом узле: по нему возвращаемся обратно,
         не перезагружая страницу. Узел уберут — уйдёт вместе с ним. */
      n.__illuRu = n.nodeValue;
      n.nodeValue = v;
    });

    var all = root.querySelectorAll ? root.querySelectorAll('*') : [];
    var nodes = [root].concat(Array.prototype.slice.call(all));
    nodes.forEach(function (el) {
      if (!el.getAttribute) return;
      ATTRS.forEach(function (a) {
        var v = el.getAttribute(a);
        if (!v) return;
        var t = tr(v);
        if (t === null) return;
        el.__illuRuAttrs = el.__illuRuAttrs || {};
        el.__illuRuAttrs[a] = v;
        el.setAttribute(a, t);
      });
    });
  }

  /* Возврат на русский: ставим обратно то, что запомнили при переводе. */
  function restore() {
    var tw = d.createTreeWalker(d.body, NodeFilter.SHOW_TEXT, null);
    var node, list = [];
    while ((node = tw.nextNode())) list.push(node);
    list.forEach(function (n) {
      if (n.__illuRu === undefined) return;
      n.nodeValue = n.__illuRu;
      delete n.__illuRu;
    });
    Array.prototype.forEach.call(d.querySelectorAll('*'), function (el) {
      if (!el.__illuRuAttrs) return;
      Object.keys(el.__illuRuAttrs).forEach(function (a) { el.setAttribute(a, el.__illuRuAttrs[a]); });
      delete el.__illuRuAttrs;
    });
    if (titleRu !== null) { d.title = titleRu; titleRu = null; }
  }

  /*
   * Нажатие ловим на документе, а не вешаем обработчик на кнопку: шапку
   * перерисовывает шаблонизатор страницы, и обработчик, повешенный на узел,
   * пропал бы вместе с ним. Атрибут onclick в разметке он тоже не пропускает.
   */
  d.addEventListener('click', function (e) {
    var b = e.target && e.target.closest && e.target.closest('#lang-switch button');
    if (!b) return;
    e.preventDefault();
    set((b.getAttribute('data-lang') || b.textContent || '').trim().toLowerCase());
  });

  /* Активный язык в переключателе подсвечиваем здесь, чтобы разметка в пяти
     шапках осталась одинаковой и ничего не знала про текущий язык. */
  function markSwitch() {
    var box = d.getElementById('lang-switch');
    if (!box) return;
    Array.prototype.forEach.call(box.querySelectorAll('button'), function (b) {
      var on = b.textContent.trim().toLowerCase() === lang;
      b.style.background = on ? '#F21C7C' : 'transparent';
      b.style.color = on ? '#FFFFFF' : '#A8949F';
      b.setAttribute('aria-current', on ? 'true' : 'false');
    });
  }

  var titleRu = null;

  function apply() {
    d.documentElement.lang = lang;
    markSwitch();
    syncLinks();
    if (lang === 'ru') return;
    walk(d.body);
    var title = tr(d.title);
    if (title !== null) {
      if (titleRu === null) titleRu = d.title;
      d.title = title;
    }
  }

  /*
   * Ссылки внутри сайта должны вести на страницу того же языка: иначе переход
   * возвращал бы на русский. На русском метку, наоборот, убираем.
   */
  function syncLinks() {
    Array.prototype.forEach.call(d.querySelectorAll('a[href]'), function (a) {
      var href = a.getAttribute('href');
      if (!href || href[0] === '#' || /^(https?:|mailto:|tel:|javascript:)/i.test(href)) return;
      var clean = href.replace(/([?&])lang=[a-z]*&?/, '$1').replace(/[?&]$/, '');
      if (lang === 'ru') {
        if (clean !== href) a.setAttribute('href', clean);
        return;
      }
      a.setAttribute('href', clean + (clean.indexOf('?') === -1 ? '?' : '&') + 'lang=en');
    });
  }

  /*
   * Страницы перерисовываются после загрузки данных. Следим и на русском:
   * подсветку активного языка иначе стирало бы вместе с шапкой.
   */
  function watch() {
    if (!w.MutationObserver) return;
    var pending = false;
    new MutationObserver(function (list) {
      if (pending) return;
      pending = true;
      requestAnimationFrame(function () {
        pending = false;
        markSwitch();
        if (lang === 'ru') return;
        list.forEach(function (m) {
          Array.prototype.forEach.call(m.addedNodes, walk);
          if (m.type === 'characterData') walk(m.target);
        });
        /* Перерисовка могла заменить и уже переведённые узлы — и ссылки. */
        walk(d.body);
        syncLinks();
      });
    }).observe(d.documentElement, { childList: true, subtree: true, characterData: true });
  }

  /*
   * Переключаем прямо на странице. Перезагрузка возвращала бы заставку и
   * заново тянула всё содержимое — ради смены подписей это слишком дорого.
   * Адрес правим без перехода, чтобы ссылкой поделились уже на нужном языке
   * и сервер собрал для неё правильные теги.
   */
  function set(next) {
    if (LANGS.indexOf(next) === -1 || next === lang) return;
    lang = next;
    w.ILLU_LANG.now = lang;
    try { localStorage.setItem(KEY, lang); } catch (e) { /* ничего */ }

    var u = new URL(location.href);
    if (lang === 'ru') u.searchParams.delete('lang'); else u.searchParams.set('lang', lang);
    try { history.replaceState(null, '', u.toString()); } catch (e) { /* ничего */ }

    if (lang === 'ru') restore();
    /* Заголовок вкладки собирает сервер; он же кладёт рядом подпись на втором
       языке — просто меняем их местами. */
    var alt = d.querySelector('meta[name="illu-title-alt"]');
    if (alt && alt.content) {
      var was = d.title;
      d.title = alt.content;
      alt.content = was;
      titleRu = null;
    }
    apply();
    /* Тексты из базы приходят на обоих языках сразу — страницам остаётся
       перерисоваться с нужным полем. */
    if (typeof w.ILLU_RELANG === 'function') w.ILLU_RELANG();
  }

  w.ILLU_LANG = {
    now: lang,
    is: function (x) { return lang === x; },
    set: set,
    t: function (s) { var v = tr(s); return v === null ? s : v; }
  };

  if (d.readyState === 'loading') {
    d.addEventListener('DOMContentLoaded', function () { apply(); watch(); });
  } else {
    apply();
    watch();
  }
})(window, document);
