import React from 'react';
import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';
import timing from './timing.json';

export const T = timing as unknown as {
  fps: number;
  frames: number;
  total: number;
  lines: Record<string, {start: number; end: number; caps: {s: number; e: number; toks: {w: string; s: number; e: number}[]}[]}>;
};

const fonts: [string, string, string][] = [
  ['Unbounded', 'unbounded-latin-700-normal.woff2', '700'],
  ['Unbounded', 'unbounded-latin-800-normal.woff2', '800'],
  ['Unbounded', 'unbounded-latin-900-normal.woff2', '900'],
  ['JetBrains Mono', 'jetbrains-mono-latin-400-normal.woff2', '400'],
  ['JetBrains Mono', 'jetbrains-mono-latin-600-normal.woff2', '600'],
  ['Inter', 'inter-latin-500-normal.woff2', '500'],
  ['Inter', 'inter-latin-600-normal.woff2', '600'],
  ['Inter', 'inter-latin-700-normal.woff2', '700'],
];
for (const [family, file, weight] of fonts) {
  loadFont({family, url: staticFile(`fonts/${file}`), weight});
}

export const C = {
  void: '#05030B',
  night: '#0E0A1C',
  dusk: '#1E1636',
  star: '#F2F7FF',
  haze: '#A49DC4',
  mag: '#FF2FD0',
  uv: '#B05CFF',
  cyan: '#22E6FF',
  pink: '#FF5ADF',
};
export const GRAD = 'linear-gradient(90deg, #FF2FD0 0%, #B05CFF 50%, #22E6FF 100%)';
export const DISPLAY = 'Unbounded, "Arial Black", sans-serif';
export const MONO = '"JetBrains Mono", ui-monospace, monospace';
export const TEXT = 'Inter, system-ui, sans-serif';

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lin = (t: number, t0: number, t1: number) => clamp((t - t0) / (t1 - t0));
const sg = (v: number) => 1 / (1 + Math.exp(-v));
/** logistic easing: slow start, fast middle, settles at the end (brand motion rule) */
export const logi = (x: number, k = 10) => {
  const c = clamp(x);
  return (sg(k * (c - 0.5)) - sg(-k / 2)) / (sg(k / 2) - sg(-k / 2));
};
export const easeOut = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const backOut = (x: number) => {
  const c = clamp(x);
  const s = 1.6;
  return 1 + (s + 1) * Math.pow(c - 1, 3) + s * Math.pow(c - 1, 2);
};
export const appear = (t: number, t0: number, d = 0.35) => easeOut(lin(t, t0, t0 + d));

export const S = (id: string) => T.lines[id].start;
export const E = (id: string) => T.lines[id].end;
/** time a caption word starts, by its index among the line's words (0-based) or by text match */
export const W = (id: string, word: string | number, end = false) => {
  const toks = T.lines[id].caps.flatMap((c) => c.toks);
  const tok =
    typeof word === 'number'
      ? toks[word]
      : toks.find((k) => k.w.toLowerCase().replace(/[^a-z0-9-]/g, '').startsWith(word.toLowerCase()));
  if (!tok) throw new Error(`word ${word} not in ${id}`);
  return end ? tok.e : tok.s;
};

/** opacity of a scene living between s and e, with short fades */
export const win = (t: number, s: number, e: number, fi = 0.22, fo = 0.22) =>
  Math.min(easeOut(lin(t, s, s + fi)), 1 - lin(t, e - fo, e));

export const glow = (hex: string, a = 1, b = 1) =>
  `drop-shadow(0 0 ${6 * a}px ${hex}d9) drop-shadow(0 0 ${22 * b}px ${hex}73)`;

/** seeded random */
export const rng = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
};

export const Abs: React.FC<{style?: React.CSSProperties; children?: React.ReactNode}> = ({style, children}) => (
  <div style={{position: 'absolute', ...style}}>{children}</div>
);

export const Chip: React.FC<{children: React.ReactNode; color?: string; style?: React.CSSProperties; size?: number}> = ({
  children,
  color = C.haze,
  style,
  size = 26,
}) => (
  <div
    style={{
      display: 'inline-block',
      fontFamily: MONO,
      fontWeight: 600,
      fontSize: size,
      letterSpacing: '0.2em',
      textTransform: 'uppercase',
      color,
      background: C.night,
      border: `2px solid ${C.dusk}`,
      borderRadius: 14,
      padding: `${size * 0.45}px ${size * 0.75}px`,
      whiteSpace: 'nowrap',
      ...style,
    }}
  >
    {children}
  </div>
);

export const GradText: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <span
    style={{
      background: GRAD,
      WebkitBackgroundClip: 'text',
      backgroundClip: 'text',
      color: 'transparent',
      filter: 'drop-shadow(0 0 10px rgba(176,92,255,0.55)) drop-shadow(0 0 30px rgba(255,47,208,0.25))',
      ...style,
    }}
  >
    {children}
  </span>
);
