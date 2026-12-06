import React from 'react';
import {backOut, C, easeOut, FONT, lerp, OW, tw} from '../theme';
import {Stamp} from './Ledger';

/** "Worth paying for?" payoff: the break-even card. A sum line (the price / the hours you'd save) prints first, then
 *  "= $X" lands big, then the verdict stamp slams on. (x, y) = card centre. SVG. */
export const BreakEven: React.FC<{
  t: number; at: number; x?: number; y?: number; title: string; sum: string; sumAt: number; value: string; valueAt: number;
  color?: string; stamp?: {at: number; lines: string[]; color?: string; dy?: number; size?: number}; w?: number;
}> = ({t, at, x = 540, y = 760, title, sum, sumAt, value, valueAt, color = C.coral, stamp, w = 820}) => {
  if (t < at) return null;
  const k = tw(t, at, 0.35, backOut);
  const sk = tw(t, sumAt, 0.3, easeOut);
  const vk = tw(t, valueAt, 0.3, backOut);
  const h = 470;
  return (
    <g>
      <g transform={`translate(${x},${y}) scale(${lerp(0.85, 1, k)}) rotate(${lerp(-4, -1.5, k)})`} opacity={Math.min(1, k * 2)}>
        <rect x={-w / 2 + 12} y={-h / 2 + 12} width={w} height={h} rx={18} fill={C.ink} opacity={0.3} />
        <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={18} fill={C.white} stroke={C.ink} strokeWidth={OW} />
        <rect x={-w / 2} y={-h / 2} width={w} height={84} rx={18} fill={C.navy} stroke={C.ink} strokeWidth={OW} />
        <rect x={-w / 2 + 3} y={-h / 2 + 60} width={w - 6} height={24} fill={C.navy} />
        <text x={0} y={-h / 2 + 57} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={40} fill={C.paper} letterSpacing={2}>{title}</text>
        <g opacity={sk} transform={`translate(0,${lerp(20, 0, sk)})`}>
          <text x={0} y={-30} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={66} fill={C.ink}>{sum}</text>
        </g>
        {vk > 0 && (
          <g transform={`translate(0,${128}) scale(${lerp(1.4, 1, vk)})`} opacity={Math.min(1, vk * 2)}>
            <text x={0} y={0} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={150} fill={color} letterSpacing={-3}>{value}</text>
          </g>
        )}
      </g>
      {stamp && <Stamp t={t} at={stamp.at} x={x} y={y + (stamp.dy ?? 300)} lines={stamp.lines} color={stamp.color ?? C.coral} size={stamp.size ?? 62} />}
    </g>
  );
};
