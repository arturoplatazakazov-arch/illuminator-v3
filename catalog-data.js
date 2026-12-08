/* Каталог для отдельных страниц — games.html и game.html.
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
        desc: 'Электрические монеты копятся на барабанах, а коллектор забирает их номинал разом — и может выйти дважды за бонус.' },
      { id: 'joker', name: 'Neon Joker Spins', mech: 'Hold & Win inside Free Spins', rtp: '96.1%', max: 'x4 000', vol: 3, tags: ['new'], grid: '5×3', lines: '20 линий', release: 'Ноябрь 2026', play: DEMOS + 'neon-joker-spins-r1.html',
        desc: 'Неоновый джокер запускает Hold & Win прямо внутри фриспинов — бонус внутри бонуса, без возврата в базовую игру.' },
      { id: 'savannah', name: 'Savannah Kings', mech: 'Persistent Jackpot Pots', rtp: '96.2%', max: 'x10 000', vol: 5, tags: ['new', 'high'], grid: '6×4', lines: '4 096 способов', release: 'Декабрь 2026', play: DEMOS + 'savannah-r2.html',
        desc: 'Три сосуда у водопоя копят прогресс от спина к спину. Собрать все три за бонус — забрать Grand.' },
      { id: 'olympus', name: 'Olympus Thunder', mech: 'The Shakedown', rtp: '96.3%', max: 'x15 000', vol: 5, tags: ['high'], grid: '6×5', lines: 'Кластеры', release: 'Январь 2027', play: DEMOS + 'olympus-thunder-v2.html',
        desc: 'Зевс бьёт по автомату, поле встряхивается — и проигрышный спин оборачивается выигрышным.' },
      { id: 'sugar', name: 'Sugar Blast', mech: 'Smash ’n’ Stash', rtp: '96.5%', max: 'x5 000', vol: 3, tags: [], grid: '7×7', lines: 'Кластеры', release: 'Февраль 2027', play: '',
        desc: 'Конфеты взрываются кластерами: разгоняйте множитель дальше или забирайте сладкое, пока оно не сгорело.' },
      { id: 'koi', name: 'Golden Koi Fortune', mech: 'Hold & Win inside Free Spins', rtp: '96.6%', max: 'x3 000', vol: 2, tags: [], grid: '5×3', lines: '10 линий', release: 'Март 2027', play: '',
        desc: 'Карпы остаются на поле, и Hold & Win разворачивается, не прерывая фриспины.' },
      { id: 'boom', name: 'Boom Shaft', mech: 'Smash ’n’ Stash', rtp: '96.2%', max: 'x12 000', vol: 5, tags: ['soon', 'high'], grid: '6×5', lines: 'Кластеры', release: 'Q2 2027', play: '',
        desc: 'Шахта и динамит: взрывайте дальше ради множителя или поднимайтесь с накопленным, пока забой не обвалился.' },
      { id: 'rocket', name: 'Rocket Rush 243', mech: 'The Shakedown', rtp: '96.3%', max: 'x6 000', vol: 4, tags: ['soon', 'high'], grid: '5×3', lines: '243 способа', release: 'Q2 2027', play: '',
        desc: '243 способа выигрыша, а если спин пустой — старт ракеты встряхивает барабаны и переворачивает результат.' },
      { id: 'pots', name: 'Pots of Gold', mech: 'Persistent Jackpot Pots', rtp: '96.5%', max: 'x2 500', vol: 2, tags: ['soon'], grid: '5×3', lines: '20 линий', release: 'Q3 2027', play: '',
        desc: 'Радуга ведёт к трём горшкам: у каждого свой джекпот, а все три разом дают Grand.' },
      { id: 'samba', name: 'Samba Goal', mech: 'Coin Collector', rtp: '96.4%', max: 'x4 000', vol: 3, tags: ['soon'], grid: '5×4', lines: '40 линий', release: 'Q3 2027', play: '',
        desc: 'Футбольный карнавал: мяч собирает монеты по полю, а коллектор забивает их номинал одним ударом.' }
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
    apply: function (d) {
      if (Array.isArray(d.games) && d.games.length) {
        w.ILLU.games = d.games.map(function (g) {
          return {
            id: g.slug, name: g.name, mech: g.mech, rtp: g.rtp, max: g.max_win, vol: g.volatility,
            tags: g.tags || [], grid: g.grid, lines: g.lines || '', release: g.release, desc: g.description,
            play: g.play_url || '', coverL: g.cover_landscape, coverP: g.cover_portrait, video: g.video
          };
        });
      }
      if (Array.isArray(d.mechanics) && d.mechanics.length) {
        w.ILLU.mechs = d.mechanics.map(function (m) { return m.name; });
        w.ILLU.mechShort = {};
        d.mechanics.forEach(function (m) {
          if (m.short_name) w.ILLU.mechShort[m.name] = m.short_name;
          if (m.description) w.ILLU.mechAbout[m.name] = m.description;
        });
      }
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
