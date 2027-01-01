// m25 «هَشّ»: the written words over the laptop in the dark room (room.py --play). They say the spoken sentence in two or three words, never another thing
const T = { ask: .10, but: 3.10, close: 5.15, layers: 8.45, press: 11.6, sent: 13.75, logo: 16.0, end: 19 };
window.CAPS = [
  [T.ask, 2.75, 'عميلك ما يقدر *يذوق*', 88],
  [T.but, 4.72, 'بس يقدر *يشتهي*', 104],
  [T.close, 7.64, 'منتجك *قريب وواضح*', 96],
  [T.layers, 10.95, '*طبقة طبقة*', 116],
  [T.press, 13.32, 'يعجبه؟ *يضغط*', 104],
  [T.sent, 15.45, 'وطلبه *يوصلك*', 104],
  [T.logo, 99, 'موقع *يفتح النفس*', 100, 'elyaweb']];
window.T = T; const near = t => (t >= 5.05 && t < 7.95) || (t >= 11.25 && t < 13.6); window.SCRIM = t => near(t) ? 0 : .3; window.DIM = t => near(t) ? 0 : .8; window.INK = n => n == 2 || n == 4 ? '#3a1606' : '';      // on the cream page the words are brown, with nothing dark behind them
window.HALO = 'drop-shadow(0 0 3px #f2dfba) drop-shadow(0 0 5px #f2dfba) drop-shadow(0 0 10px #f2dfba90)';      // the caramel falls behind these words: a cream edge keeps every letter whole
