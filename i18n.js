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
      if (v !== null) n.nodeValue = v;
    });

    var all = root.querySelectorAll ? root.querySelectorAll('*') : [];
    var nodes = [root].concat(Array.prototype.slice.call(all));
    nodes.forEach(function (el) {
      if (!el.getAttribute) return;
      ATTRS.forEach(function (a) {
        var v = el.getAttribute(a);
        if (!v) return;
        var t = tr(v);
        if (t !== null) el.setAttribute(a, t);
      });
    });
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

  function apply() {
    d.documentElement.lang = lang;
    markSwitch();
    if (lang === 'ru') return;
    walk(d.body);
    var title = tr(d.title);
    if (title !== null) d.title = title;
    keepLang();
  }

  /* Ссылки внутри сайта уводили бы обратно на русский адрес. */
  function keepLang() {
    if (lang === 'ru') return;
    Array.prototype.forEach.call(d.querySelectorAll('a[href]'), function (a) {
      var href = a.getAttribute('href');
      if (!href || href[0] === '#' || /^(https?:|mailto:|tel:|javascript:)/i.test(href)) return;
      if (/[?&]lang=/.test(href)) return;
      a.setAttribute('href', href + (href.indexOf('?') === -1 ? '?' : '&') + 'lang=en');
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
        keepLang();
      });
    }).observe(d.documentElement, { childList: true, subtree: true, characterData: true });
  }

  function set(next) {
    if (LANGS.indexOf(next) === -1 || next === lang) return;
    try { localStorage.setItem(KEY, next); } catch (e) { /* ничего */ }
    var u = new URL(location.href);
    u.searchParams.set('lang', next);
    location.href = u.toString();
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
