import {Easing, interpolate} from 'remotion';
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
export const backOut = Easing.bezier(0.34, 1.56, 0.64, 1);
/** 0→1 progress starting at frame `at` over `dur` frames */
export const prog = (f: number, at: number, dur = 14, ease = outExpo) => interpolate(f, [at, at + dur], [0, 1], {...clamp, easing: ease});
/** fade/scale out at the end of a scene of length `len` */
export const exitP = (f: number, len: number, dur = 10) => interpolate(f, [len - dur, len], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
