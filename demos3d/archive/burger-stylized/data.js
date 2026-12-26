// Bottom → top. `opt` layers can be switched in the builder; `h` is thickness in scene units.
export const LAYERS = [
  {id: 'bun_b', n: 'خبز بطاطس', d: 'نحمّصه بالزبدة على الصاج', h: 0.3},
  {id: 'sauce', n: 'صوص طبقة', d: 'سرّ البيت، مدخّن وفيه لمسة حلا', h: 0.07, opt: true, p: 0},
  {id: 'patty', n: 'لحم سماش', d: '١٢٠ غرام، نكبسه على صاج حامي', h: 0.24},
  {id: 'cheese', n: 'جبن شيدر', d: 'يذوب على اللحم مباشرة', h: 0.06, opt: true, p: 3},
  {id: 'patty2', n: 'لحمة ثانية', d: 'للّي جوعانة صدق', h: 0.24, opt: true, p: 9, off: true},
  {id: 'cheese2', n: 'جبن زيادة', d: 'شريحة فوق الثانية', h: 0.06, opt: true, p: 3, off: true},
  {id: 'tomato', n: 'طماطم', d: 'شرايح طازجة', h: 0.1, opt: true, p: 0},
  {id: 'jalapeno', n: 'هالبينو', d: 'للّي تحب الحرارة', h: 0.08, opt: true, p: 2, off: true},
  {id: 'lettuce', n: 'خس', d: 'مقرمش وبارد', h: 0.1, opt: true, p: 0},
  {id: 'bun_t', n: 'خبز بالسمسم', d: 'طري من فوق ومحمّص من تحت', h: 0.55},
];
export const BASE = 24;
export const STORY = ['bun_b', 'sauce', 'patty', 'cheese', 'tomato', 'lettuce', 'bun_t'];
export const COMBOS = [
  {n: 'كلاسيك', d: 'لحمة وجبن وصوص طبقة', p: 24, img: 'classic'}, {n: 'دبل سماش', d: 'لحمتين وجبنتين', p: 36, img: 'double'},
  {n: 'كومبو', d: 'برجر وبطاطس ومشروب', p: 39, img: 'combo'}, {n: 'بطاطس محمّلة', d: 'جبن وهالبينو وصوص', p: 16, img: 'fries'},
];
