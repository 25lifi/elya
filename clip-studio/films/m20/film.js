// m20 «موقعك لسه يقول قريبًا؟»: the written words over the 3D take (show.py)
const T = { ask: 0, live: 3.05, pick: 5.3, book: 7.75, en: 10.3, end: 12.95, logo: 12.4 };
window.CAPS = [
  [T.ask - .3, 2.42, 'موقعك لسه يقول *قريبًا؟*', 84],
  [T.live, 4.58, 'ليش ما يكون *كذا؟*', 100],
  [T.pick, 7.3, 'تغيّر الصورة *بنفسك*', 96],
  [T.book, 9.85, 'وعميلك *يحجز يومه*', 96],
  [T.en, 11.9, 'ويقراه *بلغته*', 104],
  [T.end, 99, 'نفتحه *لك؟*', 108]];
window.T = T; window.SCRIM = t => t > 12.7 ? .12 : .34; window.DIM = t => t > 12.7 ? .5 : 1;
