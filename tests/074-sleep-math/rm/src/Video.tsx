import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, END, FPS, T, TM, clamp, clockLabel, eio, eout, fmtH, keys, lerp, lineEnd, mixc, mod, pop, prog, wt} from './lib';
import {MoonFace, SunFace, World} from './World';
import {Mochi, Mood} from './Mochi';

// ------------------------------------------------------------------ scene windows
const S = {
  clock: T.nine - 0.2,
  guide: T.should - 0.3,
  fix: T.fix - 0.3,
  week: T.bad - 0.25,
  end: T.end - 0.25,
};

// ------------------------------------------------------------------ the sky clock (absolute hours)
const DAY = 6.0; // seconds per 24 h while the clock ring spins
const hClock = (t: number) => 7.3 + ((t - S.clock) * 24) / DAY;
const upTo = (h0: number, target: number, minGap: number) => {
  let v = target;
  while (v < h0 + minGap) v += 24;
  return v;
};
const HG0 = hClock(S.guide);
const HG1 = upTo(HG0, 22.5, 3);
const HG2 = HG1 + 1.8;
const H7 = upTo(HG2, 7, 2); // 7 AM when the alarm rings
const M = H7 - 7; // midnight of that day
const tRing = wt('fix', 'same');
const HW0 = H7 + 0.7;

// nights of the week chart: [bedtime, wake] in absolute hours, wake always 7 AM
const tSettle0 = T.settle + 0.1;
const cyc = (lineEnd('settle') + 0.5 - tSettle0) / 4;
const NIGHTS: {bed: number; wake: number; t0: number; t1: number}[] = [];
const WEEK_KF: [number, number][] = [
  [S.week, HW0],
  [S.week + 0.6, M + 26],
];
{
  const tN1a = S.week + 0.6;
  const tN1b = Math.max(wt('bad', 'get') - 0.05, tN1a + 1.0);
  NIGHTS.push({bed: M + 26, wake: M + 31, t0: tN1a, t1: tN1b});
  WEEK_KF.push([tN1b, M + 31], [T.crash + 0.05, M + 31]);
  const tC = wt('crash', 'evening');
  const tC1 = lineEnd('crash') + 0.1;
  WEEK_KF.push([tC, M + 46.5], [tC1, M + 55]);
  NIGHTS.push({bed: M + 46.5, wake: M + 55, t0: tC, t1: tC1});
  const tL = wt('next', 'later');
  const tL1 = lineEnd('next') + 0.1;
  WEEK_KF.push([T.next + 0.05, M + 55], [tL, M + 72], [tL1, M + 79]);
  NIGHTS.push({bed: M + 72, wake: M + 79, t0: tL, t1: tL1});
  const beds = [23.25, 23.75, 23.5, 23.5];
  let w = M + 79;
  WEEK_KF.push([tSettle0, w]);
  beds.forEach((b, i) => {
    const bed = w - 7 + b; // same day, evening
    const wake = w + 24;
    const ta = tSettle0 + i * cyc + 0.45 * cyc;
    const tb = tSettle0 + (i + 1) * cyc;
    WEEK_KF.push([ta, bed], [tb, wake]);
    NIGHTS.push({bed, wake, t0: ta, t1: tb});
    w = wake;
  });
  WEEK_KF.push([S.end, w], [END, w + 0.7]);
}

function skyHour(t: number): number {
  if (t < S.clock) return lerp(5.0, 7.3, eio(t / S.clock));
  if (t < S.guide) return hClock(t);
  if (t < S.fix) return keys(t, [[S.guide, HG0], [S.guide + 1.3, HG1], [S.fix, HG2]]);
  if (t < S.week) return keys(t, [[S.fix, HG2], [tRing, H7], [S.week, HW0]]);
  return keys(t, WEEK_KF);
}

// ------------------------------------------------------------------ ui helpers
const OUT = (w = 12) => ({stroke: C.ink, strokeWidth: w, paintOrder: 'stroke' as const, strokeLinejoin: 'round' as const});

const Pop: React.FC<{t: number; t0: number; t1?: number; cx: number; cy: number; k?: number; children: React.ReactNode}> = ({t, t0, t1 = 1e9, cx, cy, k = 1.6, children}) => {
  if (t < t0 || t > t1 + 0.3) return null;
  const sIn = pop(t, t0, k);
  const out = clamp((t1 + 0.3 - t) / 0.3);
  const s = sIn * (0.55 + 0.45 * eout(out));
  return (
    <g transform={`translate(${cx} ${cy}) scale(${s}) translate(${-cx} ${-cy})`} opacity={clamp((t - t0) / 0.1) * out}>
      {children}
    </g>
  );
};

const Card: React.FC<{cx: number; cy: number; w: number; h: number; r?: number; fill?: string; op?: number; children?: React.ReactNode}> = ({cx, cy, w, h, r = 44, fill = '#fff', op = 1, children}) => (
  <g>
    <rect x={cx - w / 2} y={cy - h / 2 + 12} width={w} height={h} rx={r} fill="#1A1440" opacity={0.16} />
    <rect x={cx - w / 2} y={cy - h / 2} width={w} height={h} rx={r} fill={fill} opacity={op} />
    {children}
  </g>
);

const Tx: React.FC<{x: number; y: number; s: number; f?: string; w?: number; c?: string; a?: 'start' | 'middle' | 'end'; o?: number; ls?: number; op?: number; children: React.ReactNode}> = ({
  x, y, s, f = 'Fredoka', w = 700, c = C.ink, a = 'middle', o = 0, ls = 0, op = 1, children,
}) => (
  <text x={x} y={y} fontFamily={f} fontWeight={w} fontSize={s} fill={c} textAnchor={a} letterSpacing={ls} opacity={op} {...(o ? OUT(o) : {})}>
    {children}
  </text>
);

const MiniSun: React.FC<{x: number; y: number; r: number; t: number; part?: number; id?: string}> = ({x, y, r, t, part = 1, id}) => (
  <g transform={`translate(${x} ${y})`}>
    {part < 1 && (
      <defs>
        <clipPath id={id}>
          <rect x={-r * 1.7} y={-r * 1.7} width={r * 3.4 * part} height={r * 3.4} />
        </clipPath>
      </defs>
    )}
    {part < 1 && (
      <g opacity={0.22}>
        <SunFace r={r} t={t * 2} face={false} />
      </g>
    )}
    <g clipPath={part < 1 ? `url(#${id})` : undefined}>
      <SunFace r={r} t={t * 2} face={r > 26} />
    </g>
  </g>
);

const Check: React.FC<{x: number; y: number; r?: number}> = ({x, y, r = 22}) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill={C.mint} stroke="#fff" strokeWidth={4} />
    <path d={`M${-r * 0.45} 0 L${-r * 0.1} ${r * 0.35} L${r * 0.5} ${-r * 0.35}`} stroke="#fff" strokeWidth={r * 0.26} fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </g>
);

const AlarmIcon: React.FC<{x: number; y: number; s?: number; shake?: number}> = ({x, y, s = 1, shake = 0}) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${shake})`}>
    <circle cx={-17} cy={-19} r={11} fill={C.awake} stroke={C.ink} strokeWidth={4} />
    <circle cx={17} cy={-19} r={11} fill={C.awake} stroke={C.ink} strokeWidth={4} />
    <circle r={22} fill={C.coral} stroke={C.ink} strokeWidth={4} />
    <circle r={15} fill={C.cream} />
    <path d="M0 -9 L0 0 L-6 6" stroke={C.ink} strokeWidth={3.5} fill="none" strokeLinecap="round" />
  </g>
);

// ------------------------------------------------------------------ the counter card (hook + clock)
const bedAt = (t: number) => keys(t, [[wt('six', '6'), 22], [wt('six', 'which') + 0.15, 25]]);
const sleepAt = (t: number) => 31 - bedAt(t);

const Counter: React.FC<{t: number}> = ({t}) => {
  if (t > S.guide + 0.35) return null;
  const m = eio(prog(t, S.clock - 0.15, 0.6));
  const cy = lerp(800, 300, m);
  const h = lerp(420, 200, m);
  const out = clamp((S.guide + 0.3 - t) / 0.3);
  const s = sleepAt(t);
  const v = (24 - s) / s;
  const numS = lerp(230, 116, m);
  const bump = t > wt('six', '6') && t < wt('six', 'which') + 0.4 ? 1 + 0.05 * Math.sin(t * 30) : 1;
  return (
    <g opacity={out} transform={`translate(540 ${cy}) scale(${0.6 + 0.4 * out}) translate(-540 ${-cy})`}>
      <Card cx={540} cy={cy} w={880} h={h} r={lerp(56, 44, m)} />
      <Tx x={540} y={cy - h / 2 + lerp(78, 50, m)} s={lerp(36, 30, m)} f="Nunito" w={900} c={C.sleepD} ls={1.5}>
        WAKING HOURS PER HOUR OF SLEEP
      </Tx>
      <g transform={`translate(540 ${cy + lerp(130, 68, m)}) scale(${bump})`}>
        <Tx x={0} y={0} s={numS} c={C.ink}>
          {v.toFixed(1)}
        </Tx>
      </g>
      <g transform={`translate(${540 - lerp(320, 360, m)} ${cy + lerp(60, 30, m)}) scale(${lerp(0.62, 0.42, m)})`}>
        <MoonFace r={60} id="cMoon" />
      </g>
      <g transform={`translate(${540 + lerp(320, 360, m)} ${cy + lerp(60, 30, m)}) scale(${lerp(0.62, 0.42, m)})`}>
        <SunFace r={50} t={t} />
      </g>
      {/* hook sticker */}
      <Pop t={t} t0={wt('hook', 'doubles')} t1={S.clock - 0.1} cx={905} cy={548} k={1.4}>
        <g transform="translate(905 548) rotate(-12)">
          <circle r={88} fill={C.coral} stroke="#fff" strokeWidth={8} />
          <Tx x={0} y={-12} s={34} f="Nunito" w={900} c="#fff">
            nearly
          </Tx>
          <Tx x={0} y={48} s={68} c="#fff">
            ×2?
          </Tx>
        </g>
      </Pop>
      {/* the payoff stamp */}
      <Pop t={t} t0={wt('doubled', 'almost')} cx={890} cy={408} k={1.4}>
        <g transform="translate(890 408) rotate(6)">
          <rect x={-150} y={-46} width={300} height={92} rx={46} fill={C.coral} stroke="#fff" strokeWidth={7} />
          <Tx x={0} y={17} s={48} c="#fff">
            nearly ×2!
          </Tx>
        </g>
      </Pop>
    </g>
  );
};

// ------------------------------------------------------------------ scene 1: hook
const Hook: React.FC<{t: number}> = ({t}) => {
  if (t > S.clock + 0.5) return null;
  const out = 1 - eio(prog(t, S.clock - 0.1, 0.4));
  const tw = 0.95;
  const mood: Mood = t < tw ? 'asleep' : t < wt('hook', 'doubles') ? 'happy' : 'wow';
  const jump = 34 * Math.sin(Math.PI * prog(t, tw, 0.42));
  const arms = Math.sin(Math.PI * prog(t, tw, 1.1));
  return (
    <g>
      <g opacity={out} transform={`translate(0 ${-80 * (1 - out)})`}>
        <Tx x={540} y={335} s={118} c="#fff" o={16}>
          Cut 3 hours
        </Tx>
        <Tx x={540} y={470} s={118} c="#fff" o={16}>
          of sleep...
        </Tx>
      </g>
      <g opacity={out}>
        <Mochi x={540} y={1262 - jump} s={1.08 * (0.5 + 0.5 * out)} mood={mood} cap={1} t={t} zzz={t < tw} arms={arms} />
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ scene 2: the 24-hour ring
const CX = 540;
const CY = 830;
const R = 240;
const RW = 118;
const P = (hh: number, r: number): [number, number] => {
  const a = (hh / 24) * 2 * Math.PI;
  return [CX + r * Math.sin(a), CY - r * Math.cos(a)];
};
const arc = (h0: number, h1: number, r: number) => {
  if (h1 - h0 < 0.02) return '';
  const [x0, y0] = P(h0, r);
  const [x1, y1] = P(h1, r);
  return `M${x0.toFixed(1)} ${y0.toFixed(1)} A${r} ${r} 0 ${h1 - h0 > 12 ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`;
};
const RING_STARS = Array.from({length: 30}, (_, i) => ({u: (i + 0.5) / 30 + 0.012 * Math.sin(i * 7.1), dr: 40 * Math.sin(i * 2.3), r: 2.5 + 2.5 * Math.abs(Math.sin(i * 1.7)), ph: i}));

const Clock: React.FC<{t: number; h: number}> = ({t, h}) => {
  if (t < S.clock || t > S.guide + 0.4) return null;
  const sIn = pop(t, S.clock + 0.05, 1.2);
  const out = 1 - eio(prog(t, S.guide - 0.1, 0.4));
  const sc = sIn * (0.5 + 0.5 * out);
  const b = bedAt(t);
  const s = 31 - b;
  const pS = eout(prog(t, wt('nine', '9'), 0.75));
  const pA = eout(prog(t, wt('nine', '15'), 0.85));
  const hm = mod(h, 24);
  const inSleep = mod(hm - b, 24) < 31 - b;
  const [hx, hy] = P(hm, R);
  const tR9 = wt('ratio9', 'that');
  const tR6 = wt('ratio6', 'that');
  const t6 = wt('six', '6');
  const centre = t < tR9 ? 0 : t < t6 ? 1 : 2;
  const ct0 = centre === 0 ? S.clock + 0.3 : centre === 1 ? tR9 : t6;
  const cs = 0.7 + 0.3 * pop(t, ct0, 1.8);
  const bedLabel = `bed ${clockLabel(b)}`;
  const [bx, by] = P(b, R + 118);
  const [wx, wy] = P(7, R + 112);
  return (
    <g opacity={clamp(out * 1.5)} transform={`translate(${CX} ${CY}) scale(${sc}) translate(${-CX} ${-CY})`}>
      {/* track */}
      <circle cx={CX} cy={CY} r={R} fill="none" stroke="#fff" strokeOpacity={0.3} strokeWidth={RW} />
      <circle cx={CX} cy={CY} r={R + RW / 2} fill="none" stroke="#fff" strokeOpacity={0.85} strokeWidth={6} />
      <circle cx={CX} cy={CY} r={R - RW / 2} fill="none" stroke="#fff" strokeOpacity={0.85} strokeWidth={6} />
      {/* awake (7 AM -> bedtime) */}
      <path d={arc(7, 7 + (b - 7) * pA, R)} stroke={C.awake} strokeWidth={RW - 6} fill="none" />
      <path d={arc(7.25, 7 + (b - 7) * pA - 0.25, R + 34)} stroke={C.awakeL} strokeWidth={14} fill="none" strokeLinecap="round" opacity={0.9} />
      {/* asleep (bedtime -> 7 AM) */}
      <path d={arc(b, b + (31 - b) * pS, R)} stroke={C.sleep} strokeWidth={RW - 6} fill="none" />
      <path d={arc(b + 0.25, b + (31 - b) * pS - 0.25, R + 34)} stroke={C.sleepL} strokeWidth={14} fill="none" strokeLinecap="round" opacity={0.8} />
      {RING_STARS.map((st, i) => {
        if (st.u > pS) return null;
        const [x, y] = P(b + st.u * (31 - b), R + st.dr - 6);
        return <circle key={i} cx={x} cy={y} r={st.r} fill="#fff" opacity={0.55 + 0.45 * Math.sin(t * 3 + st.ph)} />;
      })}
      {/* boundaries */}
      {pS > 0.98 &&
        [b, 7].map((hh, i) => {
          const [x0, y0] = P(hh, R - RW / 2);
          const [x1, y1] = P(hh, R + RW / 2);
          return <line key={i} x1={x0} y1={y0} x2={x1} y2={y1} stroke="#fff" strokeWidth={7} strokeLinecap="round" />;
        })}
      {/* arc labels */}
      {pS > 0.5 && (() => {
        const [x, y] = P(b + (31 - b) / 2, R);
        return (
          <Tx x={x} y={y + 17} s={50} c="#fff" op={clamp((pS - 0.5) * 3)}>
            {`${Math.round(s)}h`}
          </Tx>
        );
      })()}
      {pA > 0.5 && (() => {
        const [x, y] = P(7 + (b - 7) / 2, R);
        return (
          <Tx x={x} y={y + 17} s={50} c={C.ink} op={clamp((pA - 0.5) * 3)}>
            {`${Math.round(24 - s)}h`}
          </Tx>
        );
      })()}
      {/* tags */}
      <Pop t={t} t0={wt('nine', '9') + 0.3} cx={bx} cy={by}>
        <rect x={bx - 112} y={by - 30} width={224} height={60} rx={30} fill={C.sleepD} stroke="#fff" strokeWidth={5} />
        <Tx x={bx} y={by + 11} s={31} c="#fff">
          {bedLabel}
        </Tx>
      </Pop>
      <Pop t={t} t0={wt('nine', '15') + 0.3} cx={wx} cy={wy}>
        <rect x={wx - 92} y={wy - 30} width={184} height={60} rx={30} fill={C.awakeD} stroke="#fff" strokeWidth={5} />
        <Tx x={wx} y={wy + 11} s={31} c="#fff">
          up 7 AM
        </Tx>
      </Pop>
      {/* the hour hand token (the sky follows it) */}
      <circle cx={hx} cy={hy} r={56} fill="#fff" opacity={0.25} />
      <circle cx={hx} cy={hy} r={42} fill="#fff" stroke={C.ink} strokeWidth={5} />
      <g transform={`translate(${hx} ${hy})`}>
        {inSleep ? (
          <g transform="rotate(-15)">
            <MoonFace r={27} face={false} id="tokMoon" />
          </g>
        ) : (
          <g transform="scale(0.24)">
            <SunFace r={100} t={t} face={false} />
          </g>
        )}
      </g>
      {/* centre */}
      <circle cx={CX} cy={CY} r={168} fill={C.cream} stroke="#fff" strokeWidth={8} />
      <g transform={`translate(${CX} ${CY}) scale(${cs}) translate(${-CX} ${-CY})`}>
        {centre === 0 && (
          <g>
            <Tx x={CX} y={CY - 52} s={34} f="Nunito" w={900} c={C.sleepD} ls={1}>
              ONE DAY
            </Tx>
            <Tx x={CX} y={CY + 50} s={112}>
              24h
            </Tx>
          </g>
        )}
        {centre > 0 && (
          <g>
            <Tx x={CX} y={CY - 8} s={74}>
              {`${Math.round(24 - s)} ÷ ${Math.round(s)}`}
            </Tx>
            <Tx x={CX} y={CY + 84} s={84} c={C.coral}>
              {`= ${((24 - s) / s).toFixed(1)}`}
            </Tx>
          </g>
        )}
      </g>
      {/* the ratio card: suns per moon */}
      <Pop t={t} t0={tR9} t1={S.guide - 0.1} cx={540} cy={1290}>
        <Card cx={540} cy={1290} w={920} h={236} r={40} />
        {[
          {y: 1236, label: '9h sleep', n: 15 / 9, val: '1.7h', t0: tR9},
          {y: 1346, label: '6h sleep', n: 3, val: '3h', t0: tR6},
        ].map((row, i) => {
          if (t < row.t0) return null;
          const a = clamp((t - row.t0) / 0.15);
          return (
            <g key={i} opacity={a}>
              <Tx x={112} y={row.y + 15} s={42} c={C.sleepD} a="start">
                {row.label}
              </Tx>
              <g transform={`translate(360 ${row.y}) rotate(-15)`}>
                <MoonFace r={32} id={`rowMoon${i}`} />
              </g>
              <Tx x={428} y={row.y + 17} s={54}>
                =
              </Tx>
              {[0, 1, 2].map((j) => {
                const part = clamp(row.n - j);
                if (part <= 0.01) return null;
                const tj = row.t0 + 0.3 + j * 0.14;
                if (t < tj) return null;
                const sc2 = pop(t, tj, 1.8);
                return (
                  <g key={j} transform={`translate(${505 + j * 106} ${row.y}) scale(${sc2})`}>
                    <MiniSun x={0} y={0} r={29} t={t} part={part} id={`clip${i}${j}`} />
                  </g>
                );
              })}
              <Tx x={968} y={row.y + 19} s={56} c={C.coral} a="end">
                {row.val}
              </Tx>
            </g>
          );
        })}
      </Pop>
    </g>
  );
};

// ------------------------------------------------------------------ scene 3: the guidelines
const RX0 = 110;
const RX1 = 970;
const RY = 700;
const xh = (hr: number) => RX0 + ((hr - 4) / 7) * (RX1 - RX0);

const Guide: React.FC<{t: number}> = ({t}) => {
  if (t < S.guide || t > S.fix + 0.4) return null;
  const tOut = S.fix - 0.1;
  const tLeast = wt('should', 'least');
  const tSweet = wt('sweet', 'recommends');
  const tAdults = wt('sweet', '7');
  const tTeens = wt('sweet', '8');
  const tUnder = T.under;
  const hr = keys(t, [[S.guide, 6], [tLeast, 6], [tLeast + 0.5, 7], [tSweet, 7], [tSweet + 0.5, 8], [tUnder, 8], [tUnder + 0.5, 6]]);
  const mood: Mood = t > tUnder + 0.3 ? 'sad' : hr < 6.6 ? 'tired' : 'happy';
  const glow = t > tSweet ? 0.5 + 0.5 * Math.sin((t - tSweet) * 6) : 0;
  return (
    <g>
      <Pop t={t} t0={S.guide + 0.1} t1={tOut} cx={540} cy={300}>
        <Card cx={540} cy={300} w={940} h={150} />
        <Tx x={540} y={322} s={62}>
          How much sleep do you need?
        </Tx>
      </Pop>
      <Pop t={t} t0={S.guide + 0.35} t1={tOut} cx={540} cy={RY}>
        <defs>
          <clipPath id="rulerClip">
            <rect x={RX0} y={RY - 44} width={RX1 - RX0} height={88} rx={44} />
          </clipPath>
        </defs>
        <rect x={RX0 - 8} y={RY - 52 + 10} width={RX1 - RX0 + 16} height={104} rx={52} fill="#1A1440" opacity={0.18} />
        <rect x={RX0 - 8} y={RY - 52} width={RX1 - RX0 + 16} height={104} rx={52} fill="#fff" />
        <g clipPath="url(#rulerClip)">
          <rect x={RX0} y={RY - 44} width={xh(7) - RX0} height={88} fill={C.coral} opacity={t > tUnder ? 0.85 + 0.15 * Math.sin(t * 9) : 1} />
          <rect x={xh(7)} y={RY - 44} width={xh(9) - xh(7)} height={88} fill={C.mint} />
          <rect x={xh(7)} y={RY - 44} width={xh(9) - xh(7)} height={88} fill="#fff" opacity={0.25 * glow} />
          <rect x={xh(9)} y={RY - 44} width={RX1 - xh(9)} height={88} fill={C.sleepL} />
        </g>
        <Tx x={xh(5.5)} y={RY + 12} s={34} c="#fff">
          too little
        </Tx>
        <Tx x={xh(8)} y={RY + 12} s={34} c="#fff">
          sweet spot
        </Tx>
        <Tx x={xh(10)} y={RY + 12} s={30} c={C.ink}>
          fine for some
        </Tx>
        {[4, 5, 6, 7, 8, 9, 10, 11].map((k) => (
          <Tx key={k} x={xh(k)} y={RY + 104} s={36} c="#fff" o={9}>
            {`${k}h`}
          </Tx>
        ))}
        {/* sparkles over the sweet spot */}
        {t > tSweet &&
          [0, 1, 2, 3].map((i) => {
            const ph = mod((t - tSweet) * 0.9 + i / 4, 1);
            return (
              <path
                key={i}
                d="M0 -16 Q3 -3 16 0 Q3 3 0 16 Q-3 3 -16 0 Q-3 -3 0 -16 Z"
                transform={`translate(${xh(7.2 + i * 0.5)} ${RY - 60 - 50 * ph}) scale(${Math.sin(Math.PI * ph)})`}
                fill="#FFF3B0"
              />
            );
          })}
        {/* the Mochi pin */}
        <g transform={`translate(${xh(hr)} ${RY - 118})`}>
          <path d="M-16 50 L0 72 L16 50 Z" fill="#fff" stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
          <Mochi x={0} y={0} s={0.48} mood={mood} t={t} headOnly />
        </g>
      </Pop>
      {/* AASM / SRS: adults 7+ */}
      <Pop t={t} t0={tLeast} t1={tAdults - 0.1} cx={540} cy={930}>
        <Card cx={540} cy={930} w={960} h={150} r={40} />
        <Tx x={540} y={932} s={56}>
          Adults: 7 hours or more
        </Tx>
        <Tx x={540} y={976} s={25} f="Nunito" w={800} c={C.sleepD}>
          American Academy of Sleep Medicine and Sleep Research Society
        </Tx>
      </Pop>
      {/* NSF age ranges, on the same scale */}
      {t > tAdults && t < tUnder + 0.3 && (
        <g>
          {[
            {y: 950, label: 'Teens 14–17', lo: 8, hi: 10, c: C.sky, t0: tTeens},
            {y: 1070, label: 'Adults 18–64', lo: 7, hi: 9, c: C.mint, t0: tAdults},
            {y: 1190, label: '65 and older', lo: 7, hi: 8, c: C.sleepL, t0: tAdults + 0.18},
          ].map((r) => (
            <Pop key={r.label} t={t} t0={r.t0} t1={tUnder - 0.05} cx={540} cy={r.y}>
              <line x1={xh(r.lo)} y1={RY + 120} x2={xh(r.lo)} y2={r.y} stroke="#fff" strokeWidth={3} strokeDasharray="6 10" opacity={0.5} />
              <line x1={xh(r.hi)} y1={RY + 120} x2={xh(r.hi)} y2={r.y} stroke="#fff" strokeWidth={3} strokeDasharray="6 10" opacity={0.5} />
              <Tx x={RX0} y={r.y + 14} s={42} c="#fff" a="start" o={10}>
                {r.label}
              </Tx>
              <rect x={xh(r.lo)} y={r.y - 38} width={xh(r.hi) - xh(r.lo)} height={76} rx={38} fill={r.c} stroke="#fff" strokeWidth={6} />
              <Tx x={(xh(r.lo) + xh(r.hi)) / 2} y={r.y + 14} s={40} c={C.ink}>
                {`${r.lo}–${r.hi}h`}
              </Tx>
            </Pop>
          ))}
          <Pop t={t} t0={tAdults + 0.3} t1={tUnder - 0.05} cx={540} cy={1292}>
            <Tx x={540} y={1300} s={30} f="Nunito" w={900} c="#fff" o={8}>
              National Sleep Foundation, reaffirmed June 2026
            </Tx>
          </Pop>
        </g>
      )}
      {/* under 7 h, regularly */}
      {t > tUnder && (
        <g>
          <Pop t={t} t0={tUnder + 0.1} t1={tOut} cx={540} cy={905}>
            <Tx x={540} y={917} s={40} f="Nunito" w={900} c="#fff" o={10}>
              Under 7h, night after night, is linked to:
            </Tx>
          </Pop>
          {[
            {x: 230, label: 'heart disease', w: 'heart', icon: 'heart'},
            {x: 540, label: 'diabetes', w: 'diabetes', icon: 'drop'},
            {x: 850, label: 'depression', w: 'depression', icon: 'rain'},
          ].map((r) => {
            const t0 = wt('under', r.w) - 0.05;
            return (
              <Pop key={r.label} t={t} t0={t0} t1={tOut} cx={r.x} cy={1010}>
                <circle cx={r.x} cy={1010 + 10} r={98} fill="#1A1440" opacity={0.16} />
                <circle cx={r.x} cy={1010} r={98} fill="#fff" />
                <g transform={`translate(${r.x} ${1010}) scale(${1 + 0.06 * Math.sin((t - t0) * 7)})`}>
                  {r.icon === 'heart' && <path d="M0 40 C-70 -6 -44 -62 0 -28 C44 -62 70 -6 0 40 Z" fill={C.coral} stroke={C.ink} strokeWidth={6} strokeLinejoin="round" />}
                  {r.icon === 'drop' && <path d="M0 -50 C22 -18 40 2 40 22 A40 40 0 0 1 -40 22 C-40 2 -22 -18 0 -50 Z" fill={C.sky} stroke={C.ink} strokeWidth={6} />}
                  {r.icon === 'rain' && (
                    <g>
                      <g stroke={C.sky} strokeWidth={7} strokeLinecap="round">
                        {[-22, 0, 22].map((dx, i) => {
                          const ph = mod(t * 1.6 + i * 0.33, 1);
                          return <line key={i} x1={dx} y1={18 + 30 * ph} x2={dx - 5} y2={32 + 30 * ph} opacity={1 - ph} />;
                        })}
                      </g>
                      <g fill={C.sleepL} stroke={C.ink} strokeWidth={6}>
                        <path d="M-44 14 A22 22 0 0 1 -30 -24 A30 30 0 0 1 24 -30 A24 24 0 0 1 44 14 Z" strokeLinejoin="round" />
                      </g>
                    </g>
                  )}
                </g>
                <Tx x={r.x} y={1160} s={38} c="#fff" o={10}>
                  {r.label}
                </Tx>
              </Pop>
            );
          })}
          <Pop t={t} t0={tUnder + 0.6} t1={tOut} cx={540} cy={1300}>
            <Tx x={540} y={1307} s={28} f="Nunito" w={900} c="#fff" o={8}>
              AASM and SRS consensus statement, 2015
            </Tx>
          </Pop>
        </g>
      )}
    </g>
  );
};

// ------------------------------------------------------------------ scene 4: same wake-up time
const Fix: React.FC<{t: number}> = ({t}) => {
  if (t < S.fix || t > S.week + 0.4) return null;
  const tOut = S.week - 0.05;
  const tEvery = wt('fix', 'every');
  const tAnchor = T.anchor;
  const ring = t > tRing && t < tRing + 1.3 ? 9 * Math.sin((t - tRing) * 44) * (1 - (t - tRing) / 1.3) : 0;
  const ring2 = t > tEvery && t < tEvery + 0.7 ? 5 * Math.sin((t - tEvery) * 44) * (1 - (t - tEvery) / 0.7) : 0;
  const shake = ring + ring2;
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const anchorOn = t > tAnchor;
  return (
    <g>
      <Pop t={t} t0={S.fix + 0.1} t1={tOut} cx={540} cy={300}>
        <Card cx={540} cy={300} w={900} h={170} />
        {!anchorOn ? (
          <g>
            <Tx x={540} y={270} s={34} f="Nunito" w={900} c={C.coral} ls={1}>
              THE EASIEST FIX
            </Tx>
            <Tx x={540} y={344} s={66}>
              Same wake-up time
            </Tx>
          </g>
        ) : (
          <g transform={`translate(540 300) scale(${0.8 + 0.2 * pop(t, tAnchor, 1.8)}) translate(-540 -300)`}>
            <g transform="translate(170 300)" stroke={C.ink} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round">
              <circle cx={0} cy={-38} r={12} />
              <path d="M0 -26 L0 40" />
              <path d="M-22 -10 L22 -10" />
              <path d="M-40 12 Q-36 42 0 42 Q36 42 40 12" />
              <path d="M-48 20 L-40 8 L-30 20" />
              <path d="M48 20 L40 8 L30 20" />
            </g>
            <Tx x={575} y={322} s={58}>
              Anchors your body clock
            </Tx>
          </g>
        )}
      </Pop>
      {/* the alarm clock */}
      <Pop t={t} t0={S.fix + 0.25} t1={tOut} cx={540} cy={760} k={1.3}>
        <g transform={`translate(540 760) rotate(${shake})`}>
          {Math.abs(shake) > 0.5 &&
            [-1, 1].map((sd) => (
              <g key={sd} stroke="#fff" strokeWidth={9} strokeLinecap="round" fill="none" opacity={0.9}>
                <path d={`M${sd * 270} -170 Q${sd * 300} -120 ${sd * 285} -60`} />
                <path d={`M${sd * 310} -210 Q${sd * 350} -130 ${sd * 330} -40`} />
              </g>
            ))}
          <g fill={C.cream} stroke={C.ink} strokeWidth={8} strokeLinejoin="round">
            <path d="M-150 175 L-190 250" strokeWidth={22} strokeLinecap="round" stroke={C.ink} />
            <path d="M150 175 L190 250" strokeWidth={22} strokeLinecap="round" stroke={C.ink} />
          </g>
          <rect x={-14} y={-262} width={28} height={50} rx={10} fill={C.ink} />
          <path d="M-60 -262 L60 -262" stroke={C.ink} strokeWidth={16} strokeLinecap="round" />
          <g fill={C.awake} stroke={C.ink} strokeWidth={8}>
            <path d="M-210 -150 A78 78 0 0 1 -88 -232 Z" strokeLinejoin="round" />
            <path d="M210 -150 A78 78 0 0 0 88 -232 Z" strokeLinejoin="round" />
          </g>
          <circle r={232} fill={C.coral} stroke={C.ink} strokeWidth={9} />
          <circle cx={-70} cy={-150} r={34} fill="#fff" opacity={0.35} />
          <circle r={188} fill={C.cream} stroke={C.ink} strokeWidth={6} />
          {Array.from({length: 12}, (_, i) => {
            const a = (i / 12) * 2 * Math.PI;
            const big = i % 3 === 0;
            return big ? null : <circle key={i} cx={160 * Math.sin(a)} cy={-160 * Math.cos(a)} r={6} fill={C.sleepL} />;
          })}
          <Tx x={0} y={-126} s={48} c={C.ink}>
            12
          </Tx>
          <Tx x={142} y={17} s={48} c={C.ink}>
            3
          </Tx>
          <Tx x={0} y={168} s={48} c={C.ink}>
            6
          </Tx>
          <Tx x={-142} y={17} s={48} c={C.ink}>
            9
          </Tx>
          {/* face */}
          <ellipse cx={-62} cy={-58} rx={11} ry={15} fill={C.ink} />
          <ellipse cx={62} cy={-58} rx={11} ry={15} fill={C.ink} />
          <circle cx={-58} cy={-63} r={4.5} fill="#fff" />
          <circle cx={66} cy={-63} r={4.5} fill="#fff" />
          <ellipse cx={-96} cy={-18} rx={20} ry={12} fill={C.pink} />
          <ellipse cx={96} cy={-18} rx={20} ry={12} fill={C.pink} />
          {/* 7:00 */}
          <line x1={0} y1={0} x2={0} y2={-132} stroke={C.ink} strokeWidth={13} strokeLinecap="round" />
          <line x1={0} y1={0} x2={-46} y2={80} stroke={C.ink} strokeWidth={19} strokeLinecap="round" />
          <circle r={16} fill={C.coral} stroke={C.ink} strokeWidth={6} />
        </g>
      </Pop>
      <Pop t={t} t0={tRing - 0.1} t1={tOut} cx={540} cy={1080}>
        <rect x={540 - 150} y={1080 - 46 + 8} width={300} height={92} rx={46} fill="#1A1440" opacity={0.16} />
        <rect x={540 - 150} y={1080 - 46} width={300} height={92} rx={46} fill="#fff" />
        <Tx x={540} y={1100} s={56} c={C.coral}>
          7:00 AM
        </Tx>
      </Pop>
      {/* a week of the same alarm */}
      {days.map((d, i) => {
        const x = 128 + i * 118 + 48;
        const t0 = T.fix + 0.4 + i * 0.07;
        const tWk = wt('fix', 'weekends');
        const tc = i < 5 ? tEvery + i * ((wt('fix', 'even') - tEvery) / 5) : tWk + (i - 5) * 0.18;
        return (
          <Pop key={d} t={t} t0={t0} t1={tOut} cx={x} cy={1250}>
            <rect x={x - 52} y={1250 - 72 + 8} width={104} height={144} rx={26} fill="#1A1440" opacity={0.16} />
            <rect x={x - 52} y={1250 - 72} width={104} height={144} rx={26} fill="#fff" />
            <Tx x={x} y={1218} s={30} f="Nunito" w={900} c={C.sleepD}>
              {d}
            </Tx>
            <Tx x={x} y={1268} s={34} c={C.ink}>
              7:00
            </Tx>
            {t > tc && (
              <g transform={`translate(${x + 30} ${1312}) scale(${pop(t, tc, 2)})`}>
                <Check x={0} y={0} r={24} />
              </g>
            )}
          </Pop>
        );
      })}
    </g>
  );
};

// ------------------------------------------------------------------ scene 5: the week settles
const Y_TOP = 470; // 9 PM
const Y_WAKE = 1150; // 7 AM
const PXH = (Y_WAKE - Y_TOP) / 10;
const BX = (i: number) => 240 + i * 97;
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

const Week: React.FC<{t: number; h: number}> = ({t, h}) => {
  if (t < S.week || t > S.end + 0.4) return null;
  const tOut = S.end - 0.05;
  const inS = pop(t, S.week + 0.05, 1.3);
  const out = clamp((tOut + 0.35 - t) / 0.35);
  const sc = inS * (0.55 + 0.45 * eout(out));
  const tP = T.crash - 0.15;
  const pressure = keys(t, [
    [tP, 0.4],
    [wt('crash', 'evening'), 1.0],
    [NIGHTS[1].t1, 0.06],
    [T.next + 0.05, 0.06],
    [NIGHTS[2].t0, 0.72],
    [NIGHTS[2].t1, 0.1],
    ...NIGHTS.slice(3).flatMap((n) => [[n.t0, 0.8], [n.t1, 0.1]] as [number, number][]),
  ]);
  const pMood: Mood = pressure > 0.8 ? 'sleepy' : pressure > 0.5 ? 'tired' : 'happy';
  const heads: [string, number][] = [
    ['Bad night: only 5 hours', T.bad],
    ['High pressure: early night', T.crash],
    ['Rested: a bit later', T.next],
    ['Smaller swings each night', T.settle],
  ];
  let hi = 0;
  heads.forEach(([, ht], i) => {
    if (t >= ht - 0.05) hi = i;
  });
  const done = NIGHTS.map((n) => clamp((h - n.bed) / (n.wake - n.bed)));
  const tops = NIGHTS.map((n, i) => [BX(i), Y_WAKE - (n.wake - n.bed) * PXH] as [number, number]);
  const tTarget = wt('settle', 'settle') - 0.1;
  const curveP = clamp((t - NIGHTS[2].t1) / (NIGHTS[6].t1 - NIGHTS[2].t1 + 0.3));
  // damped curve through the tops
  let curve = '';
  tops.forEach(([x, y], i) => {
    if (i === 0) curve += `M${x} ${y}`;
    else {
      const [px, py] = tops[i - 1];
      curve += ` C${px + 50} ${py}, ${x - 50} ${y}, ${x} ${y}`;
    }
  });
  return (
    <g>
      <Pop t={t} t0={S.week + 0.05} t1={tOut} cx={540} cy={290}>
        <Card cx={540} cy={290} w={920} h={140} />
        <g transform={`translate(540 312) scale(${0.85 + 0.15 * pop(t, heads[hi][1], 2)})`}>
          <Tx x={0} y={0} s={58}>
            {heads[hi][0]}
          </Tx>
        </g>
      </Pop>
      <g opacity={clamp(out * 1.4)} transform={`translate(540 820) scale(${sc}) translate(-540 -820)`}>
        <rect x={70} y={400} width={940} height={840} rx={44} fill="#fff" opacity={0.2} />
        <rect x={70} y={400} width={940} height={840} rx={44} fill="none" stroke="#fff" strokeOpacity={0.55} strokeWidth={4} />
        {/* clock-time axis: 9 PM at the top, 7 AM at the bottom */}
        {['9 PM', '11 PM', '1 AM', '3 AM', '5 AM'].map((lab, i) => (
          <g key={lab}>
            <line x1={180} y1={Y_TOP + i * 2 * PXH} x2={960} y2={Y_TOP + i * 2 * PXH} stroke="#fff" strokeOpacity={0.3} strokeWidth={3} strokeDasharray="4 12" />
            <Tx x={168} y={Y_TOP + i * 2 * PXH + 11} s={30} c="#fff" a="end" o={8}>
              {lab}
            </Tx>
          </g>
        ))}
        <Tx x={950} y={436} s={26} f="Nunito" w={900} c="#fff" a="end" op={0.9}>
          simplified model
        </Tx>
        {/* nights */}
        {NIGHTS.map((n, i) => {
          if (h < n.bed - 0.01) return null;
          const hrs = n.wake - n.bed;
          const yTop = Y_WAKE - hrs * PXH;
          const f = done[i];
          const d = hrs - 7.5;
          const col = d < 0 ? mixc(C.mint, C.coral, clamp(-d / 1.6)) : mixc(C.mint, C.sleep, clamp(d / 0.9));
          const x = BX(i);
          const ts = n.t0;
          const s0 = pop(t, ts, 2);
          return (
            <g key={i}>
              <rect x={x - 37} y={yTop} width={74} height={hrs * PXH} rx={22} fill="#fff" opacity={0.25 * s0} />
              <rect x={x - 37} y={yTop} width={74} height={Math.max(0.01, hrs * PXH * f)} rx={22} fill={col} stroke="#fff" strokeWidth={4} />
              <g transform={`translate(${x} ${yTop}) scale(${s0})`}>
                <circle r={24} fill="#fff" stroke={C.ink} strokeWidth={4} />
                <g transform="rotate(-15)">
                  <MoonFace r={15} face={false} id={`wkMoon${i}`} />
                </g>
              </g>
              {f >= 1 && (i < 3 || i === 6) && (
                <g transform={`translate(${x} ${yTop - 46}) scale(${pop(t, n.t1, 2)})`}>
                  <Tx x={0} y={0} s={32} c="#fff" o={9}>
                    {fmtH(hrs)}
                  </Tx>
                </g>
              )}
              <Tx x={x} y={Y_WAKE + 52} s={28} f="Nunito" w={900} c="#fff" o={8}>
                {DAYS[i]}
              </Tx>
            </g>
          );
        })}
        {/* the fixed wake-up line */}
        <line x1={180} y1={Y_WAKE} x2={930} y2={Y_WAKE} stroke={C.coral} strokeWidth={10} strokeLinecap="round" />
        <rect x={84} y={Y_WAKE - 26} width={112} height={52} rx={26} fill={C.coral} />
        <Tx x={140} y={Y_WAKE + 11} s={30} c="#fff">
          7 AM
        </Tx>
        {(() => {
          const last = NIGHTS.reduce((acc, n) => (t > n.t1 && t < n.t1 + 0.6 ? n.t1 : acc), -1);
          const sh = last > 0 ? 14 * Math.sin((t - last) * 46) * (1 - (t - last) / 0.6) : 0;
          return <AlarmIcon x={958} y={Y_WAKE} s={1.25} shake={sh} />;
        })()}
        {/* your number */}
        {t > tTarget && (
          <g opacity={clamp((t - tTarget) / 0.3)}>
            <line x1={180} y1={Y_WAKE - 7.5 * PXH} x2={870} y2={Y_WAKE - 7.5 * PXH} stroke={C.mintL} strokeWidth={6} strokeDasharray="14 12" strokeLinecap="round" />
            <g transform={`translate(932 ${Y_WAKE - 7.5 * PXH}) scale(${pop(t, tTarget, 1.8)})`}>
              <rect x={-62} y={-48} width={124} height={96} rx={30} fill={C.mint} stroke="#fff" strokeWidth={5} />
              <Tx x={0} y={-6} s={28} c="#fff">
                your
              </Tx>
              <Tx x={0} y={28} s={28} c="#fff">
                number
              </Tx>
            </g>
          </g>
        )}
        {curveP > 0 && (
          <path d={curve} fill="none" stroke="#fff" strokeWidth={6} strokeLinecap="round" strokeDasharray={`${2000 * curveP} 4000`} opacity={0.9} />
        )}
      </g>
      {/* sleep pressure meter */}
      <Pop t={t} t0={tP} t1={tOut} cx={540} cy={1322}>
        <rect x={70} y={1262 + 8} width={940} height={120} rx={60} fill="#1A1440" opacity={0.16} />
        <rect x={70} y={1262} width={940} height={120} rx={60} fill="#fff" opacity={0.96} />
        <Mochi x={150} y={1324} s={0.38} mood={pMood} t={t} headOnly cap={pressure > 0.8 ? 1 : 0} />
        <Tx x={240} y={1308} s={28} f="Nunito" w={900} c={C.sleepD} a="start" ls={1}>
          SLEEP PRESSURE
        </Tx>
        <rect x={240} y={1322} width={730} height={36} rx={18} fill={C.sleepL} opacity={0.35} />
        <rect x={240} y={1322} width={Math.max(36, 730 * pressure)} height={36} rx={18} fill={mixc(C.mint, C.coral, pressure)} />
      </Pop>
    </g>
  );
};

// ------------------------------------------------------------------ scene 6: the end
const End: React.FC<{t: number}> = ({t}) => {
  if (t < S.end) return null;
  const arms = Math.sin(Math.PI * prog(t, S.end + 0.3, 1.2));
  const jump = 26 * Math.sin(Math.PI * prog(t, S.end + 0.3, 0.45));
  return (
    <g>
      <Pop t={t} t0={S.end + 0.1} cx={540} cy={330}>
        <Card cx={540} cy={330} w={920} h={220} />
        <Tx x={540} y={318} s={70}>
          Same wake-up time.
        </Tx>
        <Tx x={540} y={392} s={48} w={600} c={C.sleepD}>
          Bedtime sorts itself out.
        </Tx>
      </Pop>
      <Pop t={t} t0={S.end + 0.2} cx={540} cy={1000} k={1.3}>
        <Mochi x={540} y={1000 - jump} s={1.3} mood="happy" t={t} arms={arms} />
        {[0, 1, 2, 3, 4].map((i) => {
          const ph = mod(t * 0.8 + i / 5, 1);
          const a = (i / 5) * 2 * Math.PI;
          return (
            <path
              key={i}
              d="M0 -18 Q3 -3 18 0 Q3 3 0 18 Q-3 3 -18 0 Q-3 -3 0 -18 Z"
              transform={`translate(${540 + 230 * Math.cos(a)} ${940 + 170 * Math.sin(a) - 60 * ph}) scale(${Math.sin(Math.PI * ph) * 1.2})`}
              fill="#FFF3B0"
            />
          );
        })}
      </Pop>
      <Pop t={t} t0={S.end + 0.6} cx={540} cy={1300}>
        <Tx x={540} y={1290} s={26} f="Nunito" w={900} c="#fff" o={7}>
          Sources: AASM and SRS (2015), National Sleep Foundation
        </Tx>
        <Tx x={540} y={1326} s={26} f="Nunito" w={900} c="#fff" o={7}>
          (2015, reaffirmed 2026). Simplified model. Not medical advice.
        </Tx>
      </Pop>
    </g>
  );
};

// ------------------------------------------------------------------ captions
const Captions: React.FC<{t: number}> = ({t}) => {
  const c = (TM.cap as {text: string; t0: number; t1: number}[]).find((x) => t >= x.t0 - 0.02 && t < x.t1);
  if (!c) return null;
  const s = 0.88 + 0.12 * pop(t, c.t0, 2.4);
  return (
    <g transform={`translate(540 1478) scale(${s})`}>
      <Tx x={0} y={0} s={Math.min(60, 950 / (0.56 * c.text.length))} f="Nunito" w={900} c="#fff" o={14}>
        {c.text}
      </Tx>
    </g>
  );
};

export const SleepMath: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const h = skyHour(t);
  return (
    <AbsoluteFill style={{backgroundColor: '#151A47'}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <World h={h} t={t} />
        <Hook t={t} />
        <Clock t={t} h={h} />
        <Counter t={t} />
        <Guide t={t} />
        <Fix t={t} />
        <Week t={t} h={h} />
        <End t={t} />
        <Captions t={t} />
      </svg>
    </AbsoluteFill>
  );
};
