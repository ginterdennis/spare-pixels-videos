import React from 'react';
import {backOut, C, easeInOut, easeOut, FONT, lerp, nc, OW, tw} from '../theme';

export type RulerMark = {v: number; label: string; at: number; color: string; drop?: boolean; pulse?: number[]};
export type RulerGap = {lo: number; hi: number; at: number; fillAt: number; label: string; color?: string};
export type RulerSplit = {at: number; v: number; loLabel: string; loValue: string; hiLabel: string; hiValue: string; loColor: string; hiColor: string};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

/** "Worth paying for?" signature: the paper value ruler (vertical, made for 9:16). The ruler runs from $0 (y0) up;
 *  marks (the shop's cost, the price, his cost) get paper tags on the right; the gap between the two costs fills in
 *  as VALUE CREATED, then the price splits it into the two gains. SVG, world = screen pixels. */
export const ValueRuler: React.FC<{t: number; x?: number; y0?: number; k?: number; top?: number; marks: RulerMark[]; gap?: RulerGap; split?: RulerSplit; tagX?: number; barW?: number}> = ({
  t, x = 170, y0 = 1180, k = 6.25, top = 135, marks, gap, split, tagX = 500, barW = 230,
}) => {
  const Y = (v: number) => y0 - v * k;
  const bx = x + 96;                                   // bar column (left edge)
  const ticks = [];
  for (let v = 0; v <= top; v += 5) {
    const major = v % 20 === 0, mid = v % 10 === 0;
    ticks.push(<line key={v} x1={x + 70} y1={Y(v)} x2={x + 70 - (major ? 40 : mid ? 26 : 14)} y2={Y(v)} stroke={C.ink} strokeWidth={major ? 5 : 3} />);
    if (major) ticks.push(<text key={`l${v}`} x={x - 10} y={Y(v) + 9} textAnchor="end" fontFamily={FONT.mono} fontWeight={700} fontSize={26} fill={C.ink}>${v}</text>);
  }
  const gk = gap ? tw(t, gap.at, 0.3, backOut) : 0;
  const fk = gap ? tw(t, gap.fillAt, 0.7, easeInOut) : 0;
  const sk = split ? tw(t, split.at, 0.45, easeOut) : 0;
  return (
    <g>
      {/* the ruler strip */}
      <rect x={x} y={Y(top) - 30} width={70} height={Y(0) - Y(top) + 60} rx={8} fill={nc('#EFD9A7', '#2B2152')} stroke={C.ink} strokeWidth={OW} />
      {ticks}
      {/* the bar column */}
      <rect x={bx} y={Y(top) - 30} width={barW} height={Y(0) - Y(top) + 60} fill={C.paper} opacity={0.6} stroke={C.ink} strokeWidth={3} strokeDasharray="10 10" />
      {gap && gk > 0 && (
        <g>
          <rect x={bx} y={Y(gap.hi)} width={barW} height={Y(gap.lo) - Y(gap.hi)} fill="none" stroke={C.ink} strokeWidth={OW} strokeDasharray="18 12" opacity={clamp01(gk * 2)} />
          {fk > 0 && sk <= 0 && <rect x={bx} y={lerp(Y(gap.lo), Y(gap.hi), fk)} width={barW} height={(Y(gap.lo) - Y(gap.hi)) * fk} fill={gap.color ?? C.green} stroke={C.ink} strokeWidth={OW} />}
          {split && sk > 0 && (
            <g>
              <rect x={bx} y={Y(split.v)} width={barW} height={Y(gap.lo) - Y(split.v)} fill={split.loColor} stroke={C.ink} strokeWidth={OW} />
              <rect x={bx} y={Y(gap.hi)} width={barW} height={Y(split.v) - Y(gap.hi)} fill={split.hiColor} stroke={C.ink} strokeWidth={OW} />
              {/* the old fill wipes away towards the price line */}
              <rect x={bx} y={Y(gap.hi)} width={barW * (1 - sk)} height={Y(gap.lo) - Y(gap.hi)} fill={gap.color ?? C.green} stroke={C.ink} strokeWidth={OW} />
              {[
                {y: (Y(gap.lo) + Y(split.v)) / 2, l: split.loLabel, v: split.loValue, c: C.white, at: split.at + 0.15},
                {y: (Y(split.v) + Y(gap.hi)) / 2, l: split.hiLabel, v: split.hiValue, c: C.ink, at: split.at + 0.35},
              ].map((s, i) => {
                const lk = tw(t, s.at, 0.3, backOut);
                if (lk <= 0) return null;
                return (
                  <g key={i} transform={`translate(${bx + barW / 2},${s.y}) scale(${lk})`}>
                    <text y={-6} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={s.c} letterSpacing={1}>{s.l}</text>
                    <text y={44} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={52} fill={s.c}>{s.v}</text>
                  </g>
                );
              })}
            </g>
          )}
          {/* VALUE CREATED label on the right, with a bracket */}
          {fk > 0 && (() => {
            const lk = tw(t, gap.fillAt + 0.25, 0.35, backOut);
            const yc = (Y(gap.lo) + Y(gap.hi)) / 2 + 60;
            const bx2 = bx + barW + 18;
            return (
              <g opacity={clamp01(lk * 2)}>
                <path d={`M ${bx2} ${Y(gap.hi) + 4} Q ${bx2 + 34} ${Y(gap.hi) + 4} ${bx2 + 34} ${Y(gap.hi) + 60} L ${bx2 + 34} ${yc - 30} Q ${bx2 + 34} ${yc} ${bx2 + 62} ${yc} Q ${bx2 + 34} ${yc} ${bx2 + 34} ${yc + 30} L ${bx2 + 34} ${Y(gap.lo) - 60} Q ${bx2 + 34} ${Y(gap.lo) - 4} ${bx2} ${Y(gap.lo) - 4}`} stroke={gap.color ?? C.green} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
                <g transform={`translate(${bx2 + 70},${yc}) scale(${lerp(0.7, 1, lk)})`}>
                  <text x={0} y={-12} fontFamily={FONT.sans} fontWeight={900} fontSize={36} fill={nc('#2C7A4B', C.green)} letterSpacing={1}>{gap.label}</text>
                  <text x={0} y={70} fontFamily={FONT.sans} fontWeight={900} fontSize={92} fill={nc('#2C7A4B', C.green)}>${gap.hi - gap.lo}</text>
                </g>
              </g>
            );
          })()}
        </g>
      )}
      {/* marks: a line across the bar and a paper tag on the right */}
      {marks.map((m, i) => {
        const mk = tw(t, m.at, m.drop ? 0.4 : 0.3, backOut);
        if (mk <= 0) return null;
        const yy = m.drop ? lerp(Y(m.v) - 260, Y(m.v), mk) : Y(m.v);
        const pulse = 1 + 0.1 * Math.max(0, ...(m.pulse ?? []).map((p) => 1 - Math.abs(t - p - 0.1) / 0.22));
        const [lab, val] = m.label.split('|');
        return (
          <g key={i} opacity={clamp01(mk * 2)}>
            <line x1={x + 70} y1={yy} x2={tagX} y2={yy} stroke={m.color} strokeWidth={8} strokeLinecap="round" />
            <circle cx={x + 70} cy={yy} r={10} fill={m.color} stroke={C.ink} strokeWidth={4} />
            <g transform={`translate(${tagX},${yy}) scale(${pulse * lerp(0.6, 1, mk)})`}>
              <path d="M -32 0 L 0 -54 L 390 -54 L 390 54 L 0 54 Z" fill={C.white} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
              <circle cx={-6} cy={0} r={8} fill={C.paper} stroke={C.ink} strokeWidth={4} />
              <text x={18} y={-12} fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink} letterSpacing={1}>{lab}</text>
              <text x={18} y={40} fontFamily={FONT.sans} fontWeight={900} fontSize={52} fill={m.color}>{val}</text>
            </g>
          </g>
        );
      })}
    </g>
  );
};
