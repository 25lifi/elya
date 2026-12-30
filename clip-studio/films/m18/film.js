// m18 «موقع واحد، كل الشاشات»: the written words over the 3D take (show.py)
const T = { small: 0, right: 1.95, all: 4.55, edit: 8.75, one: 12.55, end: 15.2, logo: 12.85 };
window.CAPS = [
  [T.small - .3, 1.42, 'عميلك يشوف موقعك *كذا؟*', 76],
  [T.right, 4.2, 'المفروض *كذا*', 100],
  [T.all, 8.35, 'ويرتّب نفسه *على كل شاشة*', 76],
  [T.edit, 10.62, 'تعدّل *مرة وحدة*', 96],
  [10.86, 12.2, 'وتتغيّر *كلها*', 96],
  [T.one, 99, 'موقع واحد *لكل الشاشات*', 78]];
window.T = T; window.SCRIM = t => t > 12.4 ? .2 : .35; window.DIM = t => t > 12.4 ? .5 : 1;
