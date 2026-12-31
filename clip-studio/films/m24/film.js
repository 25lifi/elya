// m24 «عندك 500 منتج؟»: the written words over the 3D take (show.py)
const T = { ask: .10, but: 1.42, sort: 3.30, filter: 5.95, type: 7.05, found: 8.55, logo: 11.7, end: 12.05 };
window.CAPS = [
  [T.ask, 1.26, 'عندك *500* منتج؟', 112],
  [T.but, 2.66, 'وعميلك يبي *واحد*', 108],
  [T.sort, 5.16, '*يرتّبها* بضغطة', 112],
  [T.filter, 6.86, '*يفلتر* اللي يبيه', 112],
  [T.type, 7.92, 'يكتب *اسمه…*', 112],
  [T.found, 11.0, '*ويلقاه*', 150],
  [T.end, 99, 'متجرك نرتّبه *لك*', 90]];
window.T = T; window.SCRIM = t => t < 7.95 ? .5 : 0; window.DIM = t => t < 8.2 ? .95 : 0;
