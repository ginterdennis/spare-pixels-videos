import React from 'react';
import {backOut, C, FONT, lerp, nc, OW, tw} from '../theme';

// "Worth paying for?" (since 8 Dec 2026): the paper ledger look's shared bits. Colours only via C.*, BRAND.* or nc().

/** Ledger paper filling the frame: ruled lines, a double red margin, two money columns. Origin = top left. */
export const LedgerPaper: React.FC<{w?: number; h?: number; rule?: number; margin?: number; cols?: number[]; drift?: number}> = ({w = 1080, h = 1920, rule = 62, margin = 132, cols = [700, 860], drift = 0}) => (
  <g>
    <rect x={-200} y={-200} width={w + 400} height={h + 400} fill={C.white} />
    {Array.from({length: Math.ceil((h + 400) / rule)}, (_, i) => {
      const y = -200 + i * rule + (drift % rule);
      return <line key={i} x1={-200} y1={y} x2={w + 200} y2={y} stroke={C.sky} strokeWidth={3} opacity={0.42} />;
    })}
    <line x1={margin} y1={-200} x2={margin} y2={h + 200} stroke={C.coral} strokeWidth={3} opacity={0.55} />
    <line x1={margin + 10} y1={-200} x2={margin + 10} y2={h + 200} stroke={C.coral} strokeWidth={3} opacity={0.55} />
    {cols.map((x) => <line key={x} x1={x} y1={-200} x2={x} y2={h + 200} stroke={C.sky} strokeWidth={3} opacity={0.32} />)}
  </g>
);

/** A rubber stamp that slams in at `at`: double border, rotated, slightly see-through ink. Centre at (x, y). */
export const Stamp: React.FC<{t: number; at: number; x: number; y: number; lines: string[]; color?: string; rot?: number; size?: number; until?: number}> = ({t, at, x, y, lines, color = C.coral, rot = -7, size = 64, until}) => {
  if (t < at) return null;
  const k = tw(t, at, 0.22, backOut);
  const o = Math.min(1, tw(t, at, 0.08) * 1.2) * (until !== undefined ? 1 - tw(t, until - 0.15, 0.15) : 1);
  const wMax = Math.max(...lines.map((l) => l.length)) * size * 0.64 + 70;
  const hh = lines.length * size * 1.08 + 46;
  return (
    <g transform={`translate(${x},${y}) rotate(${rot}) scale(${lerp(2.1, 1, k)})`} opacity={0.93 * o}>
      <rect x={-wMax / 2} y={-hh / 2} width={wMax} height={hh} rx={18} fill={C.white} opacity={0.82} />
      <rect x={-wMax / 2} y={-hh / 2} width={wMax} height={hh} rx={18} fill="none" stroke={color} strokeWidth={10} />
      <rect x={-wMax / 2 + 14} y={-hh / 2 + 14} width={wMax - 28} height={hh - 28} rx={10} fill="none" stroke={color} strokeWidth={4} />
      {lines.map((l, i) => (
        <text key={i} x={0} y={-hh / 2 + 23 + size * 0.86 + i * size * 1.08} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={size} fill={color} letterSpacing={1}>{l}</text>
      ))}
    </g>
  );
};

/** A paper price tag on a string (hole on the left). Origin = the string's knot; the tag hangs to the right/down. */
export const PriceTag: React.FC<{x: number; y: number; top: string; big: string; rot?: number; s?: number; color?: string}> = ({x, y, top, big, rot = 0, s = 1, color = C.coral}) => (
  <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
    <path d="M 0 0 Q 18 22 34 40" stroke={C.ink} strokeWidth={4} fill="none" />
    <g transform="translate(34,40) rotate(28)">
      <path d="M 0 -46 L 190 -46 L 190 46 L 0 46 L -36 0 Z" fill={nc('#FFF6C8', '#221B44')} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <circle cx={-12} cy={0} r={8} fill={C.white} stroke={C.ink} strokeWidth={4} />
      <text x={96} y={-12} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={24} fill={C.ink} letterSpacing={1}>{top}</text>
      <text x={96} y={34} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={46} fill={color}>{big}</text>
    </g>
  </g>
);
