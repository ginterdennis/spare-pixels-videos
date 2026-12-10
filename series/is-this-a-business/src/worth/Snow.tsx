import React from 'react';
import {BRAND, C, lerp, nc} from '../theme';
import {rnd} from '../Case4P1';

// "Worth paying for?" episode 2 (snow): falling snow and snow layers, paper look. Same drawing as case 8's
// Flakes / SnowBand (not exported there), without the retired neon glow. Colours only via C.*, BRAND.* or nc().
export const SNOW = nc('#FFFFFF', BRAND.starlight);
export const SNOW_SHADE = nc('#DCE6EF', '#3A3366');

/** Falling snow, periodic over `period` seconds (pass the video length / an integer so the loop point is seamless). */
export const Flakes: React.FC<{t: number; period: number; n?: number; o?: number; speed?: number}> = ({t, period, n = 110, o = 1, speed = 1}) => {
  const tt = ((t % period) + period) % period;
  return (
    <g opacity={o}>
      {Array.from({length: n}, (_, i) => {
        const x0 = rnd(i) * 1180 - 50;
        const ph = rnd(i + 300);
        const cyc = Math.max(1, Math.round((0.6 + 0.8 * rnd(i + 600)) * 2 * speed));   // integer cycles keep it periodic
        const u = ((tt / period) * cyc + ph) % 1;
        const y = lerp(-40, 1980, u);
        const x = x0 + 26 * Math.sin(u * Math.PI * 2 * cyc + i);
        const r = 3 + 5 * rnd(i + 900);
        return <circle key={i} cx={x} cy={y} r={r} fill={SNOW} stroke={C.ink} strokeWidth={1.5} opacity={0.55 + 0.4 * rnd(i + 50)} />;
      })}
    </g>
  );
};

/** A snow layer: a soft lumpy band sitting on y (its top at y - h). */
export const SnowBand: React.FC<{x0: number; x1: number; y: number; h: number; seed?: number; o?: number; sw?: number}> = ({x0, x1, y, h, seed = 1, o = 1, sw = 3}) => {
  if (h <= 0.5 || x1 - x0 < 2) return null;
  const n = Math.max(4, Math.round((x1 - x0) / 60));
  let d = `M ${x0} ${y + 4} L ${x0} ${y - h * 0.6}`;
  for (let k = 0; k <= n; k++) {
    const x = lerp(x0, x1, k / n);
    const yy = y - h * (0.85 + 0.3 * rnd(k + seed * 17));
    d += ` Q ${x - (x1 - x0) / n / 2} ${yy - h * 0.25} ${x} ${yy}`;
  }
  d += ` L ${x1} ${y + 4} Z`;
  return <path d={d} fill={SNOW} opacity={0.97 * o} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />;
};
