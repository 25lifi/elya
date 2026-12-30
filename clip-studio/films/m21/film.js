// m21: the written words over the 3D take (show.py): one line and a small one under it for each thing the page can do
const T = { hook: 0, site: 1.72, make: 3.5, pick: 7.02, tint: 8.7, sent: 10.22, out: 12.42, ours: 13.98, end: 15.4, logo: 12.75 };
window.CAPS = [
  [T.hook - .3, 1.22, 'انتبه… *جوالك!*', 108],
  [T.site, 3.2, 'لا تخاف، هذا *موقعك*', 86],
  [T.make, 5.62, 'عميلك *يضبط طلبه*', 88, 'ثلج؟ حليب؟ بضغطة'],
  [T.pick, 8.42, 'أو *يختار وردته*', 88, 'منتجاتك كأنها قدّامه'],
  [T.tint, 9.92, 'ويغيّر *اللون*', 88, 'ويشوفه قبل يطلب'],
  [T.sent, 11.8, 'ويوصلك *الطلب*', 88, 'برسالة جاهزة ومرتّبة'],
  [T.out, 13.78, 'موقعك *يطلع من الشاشة*', 72],
  [T.ours, 99, '*نصممه لك*', 112]];
window.T = T; window.SCRIM = t => t > 1 && t < 12 ? .45 : 0;
window.DIM = t => .85;
