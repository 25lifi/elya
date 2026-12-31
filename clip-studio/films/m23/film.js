// m23 «ليش كل المواقع تتشابه؟»: the written words over the 3D take (show.py)
const T = { ask: .10, ruby: 2.62, silk: 5.55, drop: 8.45, logo: 11.75, end: 12.30 };
window.CAPS = [
  [T.ask, 2.06, 'ليش كل المواقع *تتشابه؟*', 82],
  [T.ruby, 4.88, '*ألوان* من منتجك', 104],
  [T.silk, 7.78, '*خط* يشبه اسمك', 104],
  [T.drop, 10.42, '*حركة* تخطف العين', 104],
  [T.end, 99, 'موقع ما يشبه *غيرك*', 96]];
window.T = T; window.SCRIM = t => t > 11.95 ? .1 : t > 2.2 ? .46 : .15; window.DIM = t => t > 11.95 ? .6 : 1;
