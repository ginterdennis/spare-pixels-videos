import React from 'react';
import {Img, staticFile} from 'remotion';
import {Abs, C, DISPLAY, GradText, MONO, T, TEXT, clamp, glow, lin, rng} from './lib';

const TAU = Math.PI * 2;

/* ---------- background: void + sparse periodic starfield ---------- */
const STARS = (() => {
  const r = rng(7);
  return Array.from({length: 90}, () => ({
    x: r() * 1080,
    y: r() * 1920,
    rad: 0.8 + r() * 1.5,
    o: 0.2 + r() * 0.65,
    n: 1 + Math.floor(r() * 3),
    ph: r() * TAU,
  }));
})();

export const Background: React.FC<{t: number; warp?: number}> = ({t, warp = 0}) => {
  const p = t / T.total;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
      <rect width={1080} height={1920} fill={C.void} />
      {STARS.map((s, i) => {
        const tw = 0.75 + 0.25 * Math.sin(TAU * s.n * 4 * p + s.ph);
        // warp: stars stream outward from the center (only during the galactic beat)
        const dx = s.x - 540;
        const dy = s.y - 820;
        const k = 1 + warp * (0.25 + ((i * 37) % 10) / 20);
        const x = 540 + dx * k;
        const y = 820 + dy * k;
        const len = warp * 26 * (0.5 + ((i * 13) % 7) / 7);
        const d = Math.hypot(dx, dy) || 1;
        return warp > 0.01 ? (
          <line
            key={i}
            x1={x}
            y1={y}
            x2={x + (dx / d) * len}
            y2={y + (dy / d) * len}
            stroke="#fff"
            strokeWidth={s.rad}
            strokeLinecap="round"
            opacity={s.o * tw}
          />
        ) : (
          <circle key={i} cx={x} cy={y} r={s.rad} fill="#fff" opacity={s.o * tw} />
        );
      })}
    </svg>
  );
};

/* ---------- horizon arc at the bottom ---------- */
export const Horizon: React.FC<{t: number}> = ({t}) => {
  const breathe = 0.9 + 0.1 * Math.sin((TAU * 3 * t) / T.total);
  return (
    <Img
      src={staticFile('horizon.svg')}
      style={{position: 'absolute', left: -460, top: 1540, width: 2000, height: 500, opacity: breathe}}
    />
  );
};

/* ---------- top row: topic tag, series badge, icon ---------- */
const Pill: React.FC<{label: string; color: string; rgb: string}> = ({label, color, rgb}) => (
  <div
    style={{
      fontFamily: MONO,
      fontWeight: 600,
      fontSize: 26,
      letterSpacing: '0.2em',
      color,
      border: `2px solid ${color}`,
      background: `rgba(${rgb},0.12)`,
      borderRadius: 999,
      padding: '9px 20px 9px 24px',
      marginRight: 16,
    }}
  >
    {label}
  </div>
);

export const TopBar: React.FC = () => (
  <>
    <Abs style={{left: 90, top: 250, display: 'flex'}}>
      <Pill label="TECH" color={C.cyan} rgb="34,230,255" />
      <Pill label="RIGHT NOW" color={C.mag} rgb="255,47,208" />
    </Abs>
    <Img src={staticFile('icon.svg')} style={{position: 'absolute', left: 862, top: 236, width: 128, height: 128}} />
  </>
);

/* ---------- captions (Inter, phrase by phrase, active word lit) ---------- */
export const Captions: React.FC<{t: number}> = ({t}) => {
  const all = Object.values(T.lines).flatMap((l) => l.caps);
  let cur = null as null | (typeof all)[number];
  for (let i = 0; i < all.length; i++) {
    const c = all[i];
    const next = all[i + 1];
    const until = next ? Math.min(next.s - 0.04, c.e + 0.5) : c.e + 0.4;
    if (t >= c.s - 0.06 && t < until) cur = c;
  }
  if (!cur) return null;
  const pop = clamp((t - (cur.s - 0.06)) / 0.12);
  return (
    <Abs
      style={{
        left: 90,
        width: 840,
        top: 1318,
        height: 190,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div
        style={{
          textAlign: 'center',
          fontFamily: TEXT,
          fontWeight: 700,
          fontSize: 54,
          lineHeight: 1.22,
          transform: `translateY(${(1 - pop) * 10}px)`,
          opacity: 0.4 + 0.6 * pop,
          textShadow: '0 3px 14px rgba(5,3,11,0.95), 0 0 2px rgba(5,3,11,1)',
        }}
      >
        {cur.toks.map((k, i) => {
          const lit = t >= k.s - 0.03;
          return (
            <span key={i} style={{color: lit ? C.star : 'rgba(164,157,196,0.55)'}}>
              {k.w}
              {i < cur!.toks.length - 1 ? ' ' : ''}
            </span>
          );
        })}
      </div>
    </Abs>
  );
};

/* ---------- the padlock ---------- */
const CRACK = 'M172 212 L196 262 L176 300 L222 348 L198 392 L232 458';
const CRACK_LEN = 340;

export const Padlock: React.FC<{
  t: number;
  x: number;
  y: number;
  scale?: number;
  crack?: number; // 0..1 drawn length
  crackFlash?: number;
  label?: string;
  lattice?: number; // 0..1
  color?: string;
  open?: number;
}> = ({t, x, y, scale = 1, crack = 0, crackFlash = 0, label, lattice = 0, color = C.cyan, open = 0}) => {
  const W = 400;
  const H = 470;
  const flick = 0.85 + 0.15 * Math.sin((TAU * 40 * t) / T.total);
  const latt = [] as React.ReactNode[];
  if (lattice > 0) {
    let k = 0;
    for (let r = 0; r < 4; r++)
      for (let c = 0; c < 6; c++) {
        const px = 92 + c * 43 + (r % 2) * 21;
        const py = 248 + r * 52;
        if (Math.hypot(px - 200, py - 318) < 44) continue;
        const a = clamp(lattice * 30 - k * 1.1);
        k++;
        latt.push(<circle key={`${r}-${c}`} cx={px} cy={py} r={6} fill={C.uv} opacity={a} />);
      }
  }
  return (
    <svg
      width={W * scale}
      height={H * scale}
      viewBox={`0 0 ${W} ${H}`}
      style={{position: 'absolute', left: x - (W * scale) / 2, top: y, overflow: 'visible'}}
    >
      <g style={{filter: glow(color, 1.2, 1.3)}}>
        <path
          d="M115 214 V140 A85 85 0 0 1 285 140 V214"
          transform={`translate(0 ${-48 * open})`}
          fill="none"
          stroke={color}
          strokeWidth={24}
          strokeLinecap="round"
        />
        <rect x={48} y={206} width={304} height={254} rx={42} fill={C.night} stroke={color} strokeWidth={10} />
      </g>
      <path d="M115 214 V140 A85 85 0 0 1 285 140 V214" transform={`translate(0 ${-48 * open})`} fill="none" stroke="#E8FDFF" strokeWidth={5} strokeLinecap="round" opacity={0.85} />
      <rect x={48} y={206} width={304} height={254} rx={42} fill="none" stroke="#E8FDFF" strokeWidth={2.5} opacity={0.8} />
      {latt}
      {label ? (
        <text x={200} y={286} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={52} letterSpacing="0.12em" fill={C.star}>
          {label}
        </text>
      ) : (
        <g style={{filter: glow(color, 0.6, 0.6)}}>
          <circle cx={200} cy={318} r={26} fill={C.void} stroke={color} strokeWidth={6} />
          <path d="M190 340 L184 392 H216 L210 340" fill={C.void} stroke={color} strokeWidth={6} strokeLinejoin="round" />
        </g>
      )}
      {crack > 0 && (
        <g style={{filter: glow(C.mag, 1 + crackFlash, 1 + 2 * crackFlash)}} opacity={flick}>
          <path d={CRACK} fill="none" stroke={C.mag} strokeWidth={11} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={CRACK_LEN} strokeDashoffset={CRACK_LEN * (1 - crack)} />
          <path d={CRACK} fill="none" stroke="#FFE3F8" strokeWidth={3.5} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={CRACK_LEN} strokeDashoffset={CRACK_LEN * (1 - crack)} />
        </g>
      )}
    </svg>
  );
};

/* ---------- running digits of a 617-digit key, periodic over the video ---------- */
export const KEY_DIGITS = (() => {
  const r = rng(2048);
  let s = '';
  for (let i = 0; i < 617; i++) s += Math.floor(r() * 10);
  return '2' + s.slice(1);
})();

export const DigitStrip: React.FC<{t: number; y: number; opacity?: number}> = ({t, y, opacity = 1}) => {
  const cw = 30 * 0.6; // JetBrains Mono advance at 30px
  const width = (KEY_DIGITS.length + 3) * cw;
  const off = ((t / T.total) * 2 * width) % width;
  const txt = KEY_DIGITS + ' · ' + KEY_DIGITS + ' · ';
  return (
    <Abs style={{left: 90, top: y, width: 840, height: 80, overflow: 'hidden', opacity}}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: 840,
          height: 80,
          WebkitMaskImage: 'linear-gradient(90deg, transparent 0, #000 90px, #000 750px, transparent 840px)',
          maskImage: 'linear-gradient(90deg, transparent 0, #000 90px, #000 750px, transparent 840px)',
        }}
      >
        <div style={{position: 'absolute', left: -off, top: 34, whiteSpace: 'nowrap', fontFamily: MONO, fontWeight: 400, fontSize: 30, color: C.haze, opacity: 0.75}}>
          {txt}
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, top: 0, width: 840, textAlign: 'center', fontFamily: MONO, fontWeight: 600, fontSize: 22, letterSpacing: '0.2em', color: C.haze, opacity: 0.8}}>
        RSA-2048 KEY · 617 DIGITS
      </div>
    </Abs>
  );
};

/* ---------- the hook headline ---------- */
export const HookText: React.FC<{reveal?: number; y?: number}> = ({reveal = 1, y = 372}) => {
  const ln = (i: number) => {
    const a = clamp(reveal * 3 - i);
    return {opacity: a, transform: `translateY(${(1 - a) * 24}px)`};
  };
  return (
    <Abs style={{left: 90, top: y, width: 840, textAlign: 'center'}}>
      <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 92, lineHeight: 1.08, color: C.star, ...ln(0)}}>IS YOUR</div>
      <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 92, lineHeight: 1.08, color: C.star, ...ln(1)}}>BANK&apos;S LOCK</div>
      <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 132, lineHeight: 1.12, ...ln(2)}}>
        <GradText>BROKEN?</GradText>
      </div>
    </Abs>
  );
};

export {TAU, lin};
