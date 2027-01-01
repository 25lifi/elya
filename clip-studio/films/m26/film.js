// m26 «هفيف»: the written words over the dark room. They say the spoken sentence in two or three words, never another thing
const T = { ask: .15, let: 2.95, press: 5.25, feel: 8.90, order: 11.65, sent: 13.55, logo: 16.0, end: 19.2 };
window.CAPS = [
  [T.ask, 2.72, 'كل يوم: *فيه لون ثاني؟*', 88],
  [T.let, 4.82, 'خلّ موقعك *يجاوب*', 104],
  [T.press, 8.46, 'تضغط… *ويتغيّر*', 104],
  [T.feel, 11.26, 'كأنها *بيدها*', 116],
  [T.order, 12.96, 'وتطلب *بضغطة*', 104],
  [T.sent, 15.65, 'ويوصلك *كل شي*', 104],
  [T.logo, 99, 'موقع *يجاوب عنك*', 104, 'elyaweb']];
window.T = T; window.SCRIM = t => t > 11.5 && t < 13.2 ? .04 : .34; window.DIM = t => .85;
