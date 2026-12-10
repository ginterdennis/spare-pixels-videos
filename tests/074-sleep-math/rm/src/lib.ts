import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';
import TJ from './timing.json';

export const TM: any = TJ;
export const FPS = 30;
export const END: number = TM.end;
export const T: Record<string, number> = TM.T;
export const D: Record<string, number> = TM.D;
export const lineEnd = (k: string) => T[k] + D[k];

const fontFiles: [string, string, string][] = [
  ['Fredoka', 'fredoka-latin-500-normal.woff2', '500'],
  ['Fredoka', 'fredoka-latin-600-normal.woff2', '600'],
  ['Fredoka', 'fredoka-latin-700-normal.woff2', '700'],
  ['Nunito', 'nunito-latin-700-normal.woff2', '700'],
  ['Nunito', 'nunito-latin-800-normal.woff2', '800'],
  ['Nunito', 'nunito-latin-900-normal.woff2', '900'],
];
for (const [family, file, weight] of fontFiles) {
  loadFont({family, url: staticFile(file), weight});
}

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9.]/g, '').replace(/^\.+|\.+$/g, '');

/** absolute time of a spoken word (start, or end with end=true) */
export function wt(k: string, word: string, occ = 0, end = false): number {
  const ws: [string, number, number][] = TM.W[k] || [];
  const want = norm(word);
  let hits = ws.filter((w) => norm(w[0]) === want);
  if (hits.length <= occ) hits = ws.filter((w) => norm(w[0]).startsWith(want));
  if (hits.length > occ) return end ? hits[occ][2] : hits[occ][1];
  return T[k] ?? 0;
}

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const eio = (x: number) => {
  x = clamp(x);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const eout = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const smooth = (x: number) => {
  x = clamp(x);
  return x * x * (3 - 2 * x);
};
export const prog = (t: number, t0: number, dur: number) => clamp((t - t0) / dur);
/** springy 0 -> 1 with a little overshoot */
export const pop = (t: number, t0: number, k = 1.6) => {
  const x = (t - t0) * k;
  if (x <= 0) return 0;
  return 1 - Math.exp(-7 * x) * Math.cos(12 * x);
};
export const mod = (a: number, n: number) => ((a % n) + n) % n;

/** piecewise eased keyframes [[t, v], ...] */
export function keys(t: number, kf: [number, number][], ease = eio): number {
  if (t <= kf[0][0]) return kf[0][1];
  for (let i = 0; i < kf.length - 1; i++) {
    const [t0, v0] = kf[i];
    const [t1, v1] = kf[i + 1];
    if (t <= t1) return t1 <= t0 ? v1 : lerp(v0, v1, ease((t - t0) / (t1 - t0)));
  }
  return kf[kf.length - 1][1];
}

// ------------------------------------------------------------------ colour
export const C = {
  ink: '#2D2763',
  sleep: '#7B6CF6',
  sleepD: '#5546D6',
  sleepL: '#B7AEFF',
  awake: '#FFC23D',
  awakeD: '#F5A300',
  awakeL: '#FFE49A',
  mint: '#38C99A',
  mintL: '#B9F3DE',
  coral: '#FF6F7D',
  coralL: '#FFD0D5',
  cream: '#FFF8EF',
  pink: '#FFB0C0',
  sky: '#7CCBFF',
  white: '#FFFFFF',
};

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export function mixc(a: string, b: string, t: number): string {
  const A = hex(a);
  const B = hex(b);
  t = clamp(t);
  return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], t))).join(',')})`;
}

const SKY: [number, string, string][] = [
  [0, '#151A47', '#2C2A6B'],
  [4.6, '#181F52', '#383276'],
  [5.6, '#3F4495', '#C98BB0'],
  [6.4, '#6F8FE0', '#FFB7A0'],
  [7.3, '#79BDF7', '#FFE2B8'],
  [9, '#6CC4FF', '#CDEFFF'],
  [16, '#6CC4FF', '#D6F2FF'],
  [17.6, '#8D86DE', '#FFC59A'],
  [18.6, '#5B4FA8', '#FF9C8E'],
  [19.6, '#2D2A73', '#8E5FA6'],
  [20.6, '#171C4C', '#302B6E'],
  [24, '#151A47', '#2C2A6B'],
];

export function skyAt(h: number): [string, string] {
  h = mod(h, 24);
  for (let i = 0; i < SKY.length - 1; i++) {
    const [h0, a0, b0] = SKY[i];
    const [h1, a1, b1] = SKY[i + 1];
    if (h <= h1) {
      const u = smooth((h - h0) / (h1 - h0));
      return [mixc(a0, a1, u), mixc(b0, b1, u)];
    }
  }
  return [SKY[0][1], SKY[0][2]];
}

/** 1 at night, 0 by day */
export function nightAt(h: number): number {
  h = mod(h, 24);
  if (h < 5) return 1;
  if (h < 7) return 1 - smooth((h - 5) / 2);
  if (h < 18) return 0;
  if (h < 20.2) return smooth((h - 18) / 2.2);
  return 1;
}

export function rng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const fmtH = (h: number) => {
  const H = Math.floor(h + 1e-6);
  const m = Math.round((h - H) * 60);
  return m ? `${H}h ${m}m` : `${H}h`;
};

/** clock label for an absolute hour, e.g. 22 -> "10 PM", 25 -> "1 AM" */
export const clockLabel = (h: number) => {
  const hh = mod(Math.round(h * 4) / 4, 24);
  const H = Math.floor(hh);
  const m = Math.round((hh - H) * 60);
  const ap = H < 12 ? 'AM' : 'PM';
  const h12 = H % 12 === 0 ? 12 : H % 12;
  return m ? `${h12}:${String(m).padStart(2, '0')} ${ap}` : `${h12} ${ap}`;
};
