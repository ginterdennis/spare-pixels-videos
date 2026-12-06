import React from 'react';
import {backOut, C, easeOut, FONT, lerp, nc, OW, tw} from '../theme';

/** One receipt row. `at` = when it prints (s). `rule` draws a dashed line instead of text. */
export type RRow = {at: number; label?: string; value?: string; color?: string; big?: boolean; rule?: boolean; note?: string};

const ROW_H = 66, BIG_H = 96, RULE_H = 34;
const rowH = (r: RRow) => (r.rule ? RULE_H : r.big ? BIG_H : ROW_H) + (r.note ? 34 : 0);

/** "Worth paying for?" signature: a till receipt that prints line by line (the DIY bill, the shop's cost, ...).
 *  The paper grows as rows print; the bottom edge is torn. (x, y) = top centre, w = width. SVG. */
export const DiyReceipt: React.FC<{t: number; at: number; x: number; y: number; w?: number; title: string; sub?: string; rows: RRow[]; accent?: string}> = ({t, at, x, y, w = 660, title, sub, rows, accent = C.coral}) => {
  if (t < at) return null;
  const k = tw(t, at, 0.35, backOut);
  const head = sub ? 128 : 96;
  let yy = head;
  const placed = rows.map((r) => {
    const p = tw(t, r.at - 0.12, 0.2, easeOut);                 // the paper feeds out a little before the row prints
    const y0 = yy;
    yy += rowH(r) * p;
    return {r, y0, p};
  });
  const h = yy + 34;
  const x0 = -w / 2;
  const teeth = Math.round(w / 30);
  const zig = Array.from({length: teeth + 1}, (_, j) => {
    const i = teeth - j;                                         // right to left along the torn bottom edge
    return `L ${(x0 + (i * w) / teeth).toFixed(1)} ${(h + (i % 2 ? 14 : 0)).toFixed(1)}`;
  }).join(' ');
  const paper = `M ${x0} 0 L ${x0 + w} 0 ${zig} Z`;
  return (
    <g transform={`translate(${x},${y + lerp(60, 0, k)})`} opacity={Math.min(1, k * 2)}>
      <path d={paper} transform="translate(12,12)" fill={nc(C.ink, '#000000')} opacity={0.3} />
      <path d={paper} fill={C.white} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <text x={0} y={60} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={40} fill={C.ink} letterSpacing={2}>{title}</text>
      {sub && <text x={0} y={104} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={28} fill={nc(C.navy, C.ink)}>{sub}</text>}
      <line x1={x0 + 30} y1={head - 12} x2={x0 + w - 30} y2={head - 12} stroke={C.ink} strokeWidth={4} strokeDasharray="14 10" />
      {placed.map(({r, y0, p}, i) => {
        if (p <= 0) return null;
        const tk = tw(t, r.at, 0.25, backOut);
        if (r.rule) return <line key={i} x1={x0 + 30} y1={y0 + RULE_H / 2} x2={x0 + w - 30} y2={y0 + RULE_H / 2} stroke={C.ink} strokeWidth={4} strokeDasharray="14 10" opacity={p} />;
        const fs = r.big ? 56 : 38;
        const base = y0 + (r.big ? 70 : 48);
        const col = r.color ?? C.ink;
        return (
          <g key={i} opacity={Math.min(1, p * 1.5)}>
            <text x={x0 + 34} y={base} fontFamily={r.big ? FONT.sans : FONT.mono} fontWeight={r.big ? 900 : 700} fontSize={r.big ? 44 : fs} fill={col} letterSpacing={r.big ? 1 : 0}>{r.label}</text>
            <g transform={`translate(${x0 + w - 34},${base - fs * 0.35}) scale(${lerp(1.7, 1, tk)})`} opacity={Math.min(1, tk * 2)}>
              <text x={0} y={fs * 0.35} textAnchor="end" fontFamily={r.big ? FONT.sans : FONT.mono} fontWeight={r.big ? 900 : 700} fontSize={fs} fill={r.big ? accent : col}>{r.value}</text>
            </g>
            {r.note && <text x={x0 + 34} y={base + 36} fontFamily={FONT.mono} fontWeight={600} fontSize={28} fill={nc(C.navy, C.ink)} opacity={0.8}>{r.note}</text>}
          </g>
        );
      })}
    </g>
  );
};
