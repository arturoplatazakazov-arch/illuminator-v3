/* Каталог для отдельных страниц — /games и /game.
   Главная держит свою копию внутри index.html: она собирается в редакторе и
   трогать её незачем. Здесь тот же список, те же поля и тот же приём: сайт
   открывается без сервера на этих данных, а если бэкенд отвечает — он их
   заменяет своими. */
(function (w) {
  'use strict';

  /* Где лежат готовые демо-сборки. Админка может перебить ссылку у любой игры
     полем play_url — тогда берётся она. */
  var DEMOS = 'https://arturoplatazakazov-arch.github.io/demo-slot/';

  w.ILLU = {
    acc: '#F21C7C',

    games: [
      { id: 'volt', name: 'Volt Coins', mech: 'Coin Collector', rtp: '96.4%', max: 'x5 000', vol: 4, tags: ['new', 'high'], grid: '5×3', lines: '25 линий', release: 'Октябрь 2026', play: DEMOS + 'volt-coins-v3.html',
        desc: 'Электрические монеты копятся на барабанах, а коллектор забирает их номинал разом — и может выйти дважды за бонус.\n\nМонеты приходят с номиналами от ×1 до ×500 ставки и держатся на поле до конца раунда. Коллектор выходит на пятом барабане, снимает всё, что успело накопиться, и обнуляет счётчик: длинная серия без него не пропадает, а только копится.\n\nТри скаттера и больше открывают восемь фриспинов, где коллектор появляется чаще, а монеты приходят с множителями. Потолок раунда — ×5 000 ставки, волатильность высокая, и основной вес выплат лежит на бонусе.' },
      { id: 'joker', name: 'Neon Joker Spins', mech: 'Hold & Win inside Free Spins', rtp: '96.1%', max: 'x4 000', vol: 3, tags: ['new'], grid: '5×3', lines: '20 линий', release: 'Ноябрь 2026', play: DEMOS + 'neon-joker-spins-r1.html',
        desc: 'Неоновый джокер запускает Hold & Win прямо внутри фриспинов — бонус внутри бонуса, без возврата в базовую игру.\n\nВо фриспинах любой джокер превращается в монету, закрепляется на месте и даёт три респина. Каждая новая монета возвращает счётчик к трём, а сами фриспины на это время замирают и продолжаются после того, как поле закроется.\n\nПолностью закрытое поле отдаёт Grand, частично заполненное — сумму номиналов. Двадцать линий и средняя волатильность держат ровный ритм в базе, а весь размах игры собран в бонусе внутри бонуса.' },
      { id: 'savannah', name: 'Savannah Kings', mech: 'Persistent Jackpot Pots', rtp: '96.2%', max: 'x10 000', vol: 5, tags: ['new', 'high'], grid: '6×4', lines: '4 096 способов', release: 'Декабрь 2026', play: DEMOS + 'savannah-r2.html',
        desc: 'Три сосуда у водопоя копят прогресс от спина к спину. Собрать все три за бонус — забрать Grand.\n\nСосуды наполняются символами воды, и прогресс виден прямо на экране: он не сбрасывается между спинами и не сгорает при выходе из игры. Заполненный сосуд отдаёт свой джекпот — Mini, Major или Grand — и начинает копиться заново.\n\nПоле 6×4 с 4 096 способами выигрыша плюс три накопительных джекпота дают очень высокую волатильность и потолок ×10 000. Игра рассчитана на длинную сессию: ценность накопления раскрывается не на первых вращениях.' },
      { id: 'olympus', name: 'Olympus Thunder', mech: 'The Shakedown', rtp: '96.3%', max: 'x15 000', vol: 5, tags: ['high'], grid: '6×5', lines: 'Кластеры', release: 'Январь 2027', play: DEMOS + 'olympus-thunder-v2.html',
        desc: 'Зевс бьёт по автомату, поле встряхивается — и проигрышный спин оборачивается выигрышным.\n\nВыплаты считаются кластерами от восьми символов: отработавшие исчезают, сверху падают новые, и серия идёт, пока складываются совпадения. Если спин закончился пустым, срабатывает удар молнии и поле пересобирается заново.\n\nМножитель серии растёт с каждым обвалом, а во фриспинах не сбрасывается до конца раунда. Отсюда и потолок ×15 000 — самый высокий в каталоге — и очень высокая волатильность.' },
      { id: 'sugar', name: 'Sugar Blast', mech: 'Smash ’n’ Stash', rtp: '96.5%', max: 'x5 000', vol: 3, tags: [], grid: '7×7', lines: 'Кластеры', release: 'Февраль 2027', play: '',
        desc: 'Конфеты взрываются кластерами: разгоняйте множитель дальше или забирайте сладкое, пока оно не сгорело.\n\nПоле 7×7 работает без линий: взорванные конфеты пропадают, сверху падают новые, серия продолжается, пока есть совпадения. Каждая ступень краш-бонуса поднимает множитель и вместе с ним риск потерять накопленное.\n\nЗабрать сумму можно на любой ступени — решение остаётся за игроком, а не за математикой. RTP 96,5% самый высокий в линейке, волатильность средняя: игра про частые решения, а не про редкие крупные заносы.' },
      { id: 'koi', name: 'Golden Koi Fortune', mech: 'Hold & Win inside Free Spins', rtp: '96.6%', max: 'x3 000', vol: 2, tags: [], grid: '5×3', lines: '10 линий', release: 'Март 2027', play: '',
        desc: 'Карпы остаются на поле, и Hold & Win разворачивается, не прерывая фриспины.\n\nПопавший на поле карп закрепляется и запускает респины, не тратя оставшиеся вращения. Номиналы на рыбах складываются, а четыре занятых угла поля открывают дополнительные ряды.\n\nНизкая волатильность и десять линий держат ровный ритм: выплаты приходят часто, потолок скромнее — ×3 000. Удобный вход в линейку для аудитории, которой важна длина сессии.' },
      { id: 'boom', name: 'Boom Shaft', mech: 'Smash ’n’ Stash', rtp: '96.2%', max: 'x12 000', vol: 5, tags: ['soon', 'high'], grid: '6×5', lines: 'Кластеры', release: 'Q2 2027', play: '',
        desc: 'Шахта и динамит: взрывайте дальше ради множителя или поднимайтесь с накопленным, пока забой не обвалился.\n\nКаждый заряд обрушивает часть забоя: символы осыпаются, множитель поднимается на ступень, а порода открывает следующий уровень шахты. Чем глубже спуск, тем выше множитель и тем ближе обвал.\n\nПодняться с накопленным можно на любой ступени. Потолок ×12 000 и очень высокая волатильность: игра построена на редких, но крупных спусках до самого низа.' },
      { id: 'rocket', name: 'Rocket Rush 243', mech: 'The Shakedown', rtp: '96.3%', max: 'x6 000', vol: 4, tags: ['soon', 'high'], grid: '5×3', lines: '243 способа', release: 'Q2 2027', play: '',
        desc: '243 способа выигрыша, а если спин пустой — старт ракеты встряхивает барабаны и переворачивает результат.\n\nСовпадения считаются слева направо без линий: достаточно одинаковых символов на соседних барабанах. Пустой спин запускает старт ракеты — барабаны встряхиваются, пересобираются, и результат пересчитывается заново, один раз за вращение.\n\nВстряска работает и в базовой игре, и во фриспинах, где к ней добавляется растущий множитель. Высокая волатильность, потолок ×6 000 и быстрый ритм без длинных пауз.' },
      { id: 'pots', name: 'Pots of Gold', mech: 'Persistent Jackpot Pots', rtp: '96.5%', max: 'x2 500', vol: 2, tags: ['soon'], grid: '5×3', lines: '20 линий', release: 'Q3 2027', play: '',
        desc: 'Радуга ведёт к трём горшкам: у каждого свой джекпот, а все три разом дают Grand.\n\nГоршки копят прогресс от спина к спину и не обнуляются, когда игрок выходит из игры. Каждый заполненный отдаёт свой джекпот, а все три, собранные за один бонус, открывают Grand.\n\nНизкая волатильность и двадцать линий дают частые небольшие выплаты при потолке ×2 500. Самая спокойная игра линейки: вся интрига в том, насколько заполнены горшки.' },
      { id: 'samba', name: 'Samba Goal', mech: 'Coin Collector', rtp: '96.4%', max: 'x4 000', vol: 3, tags: ['soon'], grid: '5×4', lines: '40 линий', release: 'Q3 2027', play: '',
        desc: 'Футбольный карнавал: мяч собирает монеты по полю, а коллектор забивает их номинал одним ударом.\n\nМяч идёт по полю и подбирает монеты с номиналами, коллектор забирает собранное разом. Во фриспинах мяч остаётся на поле между вращениями, и маршрут продолжается с того места, где закончился.\n\nПоле 5×4 и сорок линий дают больше совпадений, чем классические 5×3, при средней волатильности и потолке ×4 000. Карнавальная подача и понятная механика — расчёт на широкую аудиторию.' }
    ],

    mechs: ['Coin Collector', 'Hold & Win inside Free Spins', 'Persistent Jackpot Pots', 'Smash ’n’ Stash', 'The Shakedown'],
    mechShort: { 'Hold & Win inside Free Spins': 'H&W in Free Spins', 'Persistent Jackpot Pots': 'Jackpot Pots' },

    /* Что механика даёт игроку — короткой строкой под характеристиками игры. */
    mechAbout: {
      'Coin Collector': 'Монеты с номиналами держатся на поле, а коллектор забирает их все разом. За бонус он может выйти дважды.',
      'Hold & Win inside Free Spins': 'Hold & Win запускается прямо внутри фриспинов: бонус внутри бонуса, без возврата в базовую игру.',
      'Persistent Jackpot Pots': 'Три сосуда копят прогресс между спинами, у каждого свой джекпот. Заполнить все три за бонус — выпадет Grand.',
      'Smash ’n’ Stash': 'В краш-бонусе можно идти дальше и разгонять множитель или забрать накопленное, пока оно не сгорело.',
      'The Shakedown': 'Автомат встряхивается — и проигрышный спин превращается в выигрышный.'
    },

    api: w.ILLUMINATOR_API ? String(w.ILLUMINATOR_API).replace(/\/$/, '') + '/api/v1' : '',

    /* Файл из админки лежит на домене бэкенда, сайт — на своём: склеиваем. */
    media: function (u) {
      return u && u.charAt(0) === '/' ? String(w.ILLUMINATOR_API || '').replace(/\/$/, '') + u : u;
    },
    land: function (g) { return w.ILLU.media(g.coverL) || 'assets/games/' + g.id + '-l.jpg'; },
    port: function (g) { return w.ILLU.media(g.coverP) || 'assets/games/' + g.id + '-p.jpg'; },

    by: function (id) {
      var all = w.ILLU.games;
      for (var i = 0; i < all.length; i++) if (all[i].id === id) return all[i];
      return null;
    },

    /* Тексты разделов приходят из админки. Пока бэкенда нет или поле пустое,
       остаётся то, что написано в вёрстке. */
    settings: {},
    vacancies: [],
    /* На английской версии сначала смотрим поле «ключ_en»: не заполнено —
       показываем русское, это лучше пустого места. */
    en: function () { return !!(w.ILLU_LANG && w.ILLU_LANG.now === 'en'); },
    pickLang: function (ru, en) {
      return (w.ILLU.en() && en) ? en : ru;
    },
    txt: function (key, def) {
      var v = w.ILLU.settings[key];
      if (w.ILLU.en()) {
        var e = w.ILLU.settings[key + '_en'];
        if (e) return e;
      }
      return (v === undefined || v === null || v === '') ? def : v;
    },

    /* Описание хранится одним полем, абзацы разделены пустой строкой. */
    paras: function (d) {
      return String(d || '').split(/\n{2,}/).map(function (t) { return t.trim(); }).filter(Boolean);
    },

    /* Набор блоков по умолчанию. Пустой список у игры значит «как обычно»:
       игры, заведённые до появления настройки, ничего не теряют. */
    defBlocks: ['demo', 'mech', 'promo', 'docs', 'certs'],
    has: function (g, key) {
      var b = (g && g.blocks && g.blocks.length) ? g.blocks : w.ILLU.defBlocks;
      return b.indexOf(key) !== -1;
    },

    segs: function (v) {
      return [1, 2, 3, 4, 5].map(function (i) {
        return { op: i <= v ? 1 : 0.28, f: i <= v ? 'none' : 'grayscale(1) brightness(.55)' };
      });
    },
    volWord: function (v) {
      return ['', 'Очень низкая', 'Низкая', 'Средняя', 'Высокая', 'Очень высокая'][v] || 'Средняя';
    },

    /* Ответ сервера переносим в те же поля, которыми страницы пользовались до
       бэкенда: ни одна карточка не знает, откуда взялись данные. */
    /* Последний ответ сервера. Нужен, чтобы при смене языка разложить его
       заново — вместо перезагрузки страницы. */
    _last: null,
    relang: function () { if (w.ILLU._last) w.ILLU.apply(w.ILLU._last); },

    apply: function (d) {
      w.ILLU._last = d;
      if (Array.isArray(d.games) && d.games.length) {
        w.ILLU.games = d.games.map(function (g) {
          var L = w.ILLU.pickLang;
          return {
            id: g.slug, name: L(g.name, g.name_en), mech: g.mech, rtp: g.rtp, max: g.max_win, vol: g.volatility,
            tags: g.tags || [], grid: g.grid, lines: L(g.lines || '', g.lines_en),
            release: L(g.release, g.release_en), desc: L(g.description, g.description_en),
            play: g.play_url || '', coverL: g.cover_landscape, coverP: g.cover_portrait, video: g.video,
            videoP: g.video_portrait || '', blocks: g.blocks || [],
            promo: g.promo_url || '', docs: g.docs_url || '', certs: g.certs_url || ''
          };
        });
      }
      if (Array.isArray(d.mechanics) && d.mechanics.length) {
        var L = w.ILLU.pickLang;
        /* Название механики — ключ, по которому игры с ней связаны, поэтому
           переводим и ключ, и игры разом. */
        w.ILLU.mechs = d.mechanics.map(function (m) { return L(m.name, m.name_en); });
        w.ILLU.mechShort = {};
        d.mechanics.forEach(function (m) {
          var name = L(m.name, m.name_en);
          var short = L(m.short_name, m.short_name_en);
          if (short) w.ILLU.mechShort[name] = short;
          var about = L(m.description, m.description_en);
          if (about) w.ILLU.mechAbout[name] = about;
        });
        if (Array.isArray(d.games) && d.games.length) {
          var byRu = {};
          d.mechanics.forEach(function (m) { byRu[m.name] = L(m.name, m.name_en); });
          w.ILLU.games.forEach(function (g, i) { g.mech = byRu[d.games[i].mech] || g.mech; });
        }
      }
      /* Открытые вакансии: нужны только странице карьеры, но приходят в общем ответе. */
      w.ILLU.vacancies = Array.isArray(d.vacancies) ? d.vacancies : [];
      w.ILLU.settings = d.settings || {};
    },

    /* Молчит при любой ошибке: страница обязана открыться и без бэкенда. */
    load: async function () {
      if (!w.ILLU.api) return false;
      try {
        var r = await fetch(w.ILLU.api + '/content', { headers: { Accept: 'application/json' } });
        if (!r.ok) return false;
        w.ILLU.apply(await r.json());
        return true;
      } catch (e) { return false; }
    }
  };
})(window);
