// m17 «كل ميزة تطلع من الزجاج»: the written words over the 3D take (show.py). window.render(t) draws the moment t; everything else in the picture is geometry
const T = { hook: 0, book: 1.5, find: 3.6, lang: 5.62, map: 7.52, night: 9.7, all: 12.55, make: 13.95, end: 15.4, logo: 13.25 };
window.CAPS = [
  [T.hook - .3, 1.22, 'موقعك *يسوي كذا؟*', 104],
  [T.book, 3.34, 'عميلك *يحجز* بثواني', 88],
  [T.find, 5.38, 'يلقى *اللي يبيه*', 88],
  [T.lang, 7.18, 'ويقرا *بلغته*', 88],
  [T.map, 9.2, 'ويوصل *لبابك*', 88],
  [T.night, 11.95, 'ويطلب *وأنت نايم*', 88],
  [T.all, 13.78, 'كل هذا *بموقع واحد*', 88],
  [T.make, 99, '*نصممه لك*', 112]];
window.T = T; window.SCRIM = t => (t > 1 && t < 12 ? .55 : 0) * (t > T.night - .4 && t < 12.2 ? .45 : 1);
window.DIM = t => t > T.night - .4 && t < 12.2 ? .45 : 1;
