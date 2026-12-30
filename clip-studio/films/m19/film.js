// m19 «كم رسالة قبل طلب واحد؟»: the written words over the 3D take (show.py)
const T = { ask: 0, answer: 3.0, pick: 6.55, order: 9.3, end: 12.3, logo: 12.35 };
window.CAPS = [
  [T.ask - .3, 2.46, 'كم رسالة قبل *طلب واحد؟*', 84],
  [T.answer, 6.2, 'موقعك *يرد عنك*', 100],
  [T.pick, 8.25, 'والعميل *يختار ويطلب*', 88],
  [T.order, 11.8, 'ويوصلك واتساب *جاهز*', 88],
  [T.end, 99, 'نصممه *لك*', 104]];
window.T = T; window.SCRIM = t => t > 12.1 ? .1 : .3; window.DIM = t => t > 12.1 ? .4 : 1;
