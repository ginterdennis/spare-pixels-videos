import React from 'react';
import {backOut, C, FONT, lerp, tw} from '../theme';

export type CostRow = {label: string; value: number; color?: string; bump?: number; op?: number; inAt?: number};

/** "Worth paying for?" running number(s): HIS COST / THE SHOP'S COST (YOUR COST / THEIR COST), stacked paper cards,
 *  top right, inside the safe zone (right edge x 930, top y 296). `t` for the pop-in of rows with `inAt`. */
export const CostCounter: React.FC<{t: number; rows: CostRow[]; op?: number; right?: number; top?: number}> = ({t, rows, op = 1, right = 150, top = 296}) => (
  <div style={{position: 'absolute', right, top, display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 14, opacity: op}}>
    {rows.map((r, i) => {
      const k = r.inAt === undefined ? 1 : tw(t, r.inAt, 0.3, backOut);
      if (k <= 0) return null;
      const txt = `$${Math.max(0, Math.round(r.value)).toLocaleString('en-US')}`;
      return (
        <div key={i} style={{opacity: Math.min(1, k * 2) * (r.op ?? 1), transform: `scale(${lerp(0.6, 1, k)})`, transformOrigin: '100% 0%', background: C.white, border: `5px solid ${C.ink}`, borderRadius: 16, boxShadow: `6px 6px 0 ${C.ink}`, padding: '8px 20px 6px', textAlign: 'right'}}>
          <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 24, color: C.ink, letterSpacing: 2, whiteSpace: 'nowrap'}}>{r.label}</div>
          <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 64, lineHeight: '74px', color: r.color ?? C.coral, letterSpacing: '-0.03em', fontVariantNumeric: 'tabular-nums', transform: `scale(${1 + 0.14 * (r.bump ?? 0)})`, transformOrigin: '100% 50%'}}>{txt}</div>
        </div>
      );
    })}
  </div>
);
