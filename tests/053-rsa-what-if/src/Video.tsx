import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {
  Abs, C, Chip, DISPLAY, E, GradText, MONO, S, T, TEXT, W, appear, backOut, clamp, easeOut, glow, lin, logi, rng, win,
} from './lib';
import {Background, Captions, DigitStrip, HookText, Horizon, KEY_DIGITS, Padlock, TopBar} from './parts';

const b = (id: string) => S(id) - 0.08;

const Scene: React.FC<{t: number; s: number; e: number; children: React.ReactNode; fi?: number; fo?: number}> = ({
  t, s, e, children, fi = 0.22, fo = 0.22,
}) => {
  if (t < s - 0.01 || t > e + 0.01) return null;
  const first = s <= 0;
  const o = first ? 1 - lin(t, e - fo, e) : win(t, s, e, fi, fo);
  const y = first ? 0 : (1 - easeOut(lin(t, s, s + 0.35))) * 26;
  return <AbsoluteFill style={{opacity: o, transform: `translateY(${y}px)`}}>{children}</AbsoluteFill>;
};

/* ---------- 1. hook (frame 0) ---------- */
const HOOK_LOCK = {x: 540, y: 790, scale: 0.86};
const Hook: React.FC<{t: number}> = ({t}) => {
  const flash = Math.max(0, 1 - t / 0.35);
  // motion from frame 0 (all zero at t = 0, so the loop seam stays clean)
  const push = 1 + 0.07 * logi(lin(t, 0, 3.6));
  const shake = 20 * Math.sin(2 * Math.PI * 6 * t) * Math.exp(-t / 0.9);
  const alarm = 0.6 * (0.5 - 0.5 * Math.cos(2 * Math.PI * 1.4 * t)) * (1 - lin(t, 2.2, 3.0));
  return (
    <AbsoluteFill style={{transform: `scale(${push})`, transformOrigin: '540px 900px'}}>
      <div
        style={{
          position: 'absolute', left: 540 - 420, top: 1000 - 420, width: 840, height: 840, borderRadius: 420, opacity: alarm,
          background: 'radial-gradient(circle, rgba(255,47,208,0.55) 0%, rgba(255,47,208,0.18) 45%, rgba(255,47,208,0) 70%)',
        }}
      />
      <HookText reveal={1} />
      <Padlock t={t} {...HOOK_LOCK} x={HOOK_LOCK.x + shake} crack={1} crackFlash={flash + alarm} />
      <DigitStrip t={t} y={1214} />
    </AbsoluteFill>
  );
};

/* ---------- 2. the rumor spreads ---------- */
const NODES = (() => {
  const r = rng(11);
  const pts: {x: number; y: number}[] = [];
  while (pts.length < 44) {
    const p = {x: 140 + r() * 800, y: 560 + r() * 560};
    if (pts.every((q) => Math.hypot(q.x - p.x, q.y - p.y) > 92)) pts.push(p);
  }
  const edges: [number, number][] = [];
  pts.forEach((p, i) => {
    const near = pts
      .map((q, j) => ({j, d: Math.hypot(q.x - p.x, q.y - p.y)}))
      .filter((o) => o.j !== i)
      .sort((a, c) => a.d - c.d)
      .slice(0, 3);
    near.forEach((n) => {
      if (!edges.some(([a, c]) => (a === n.j && c === i) || (a === i && c === n.j))) edges.push([i, n.j]);
    });
  });
  let o = 0;
  pts.forEach((p, i) => {
    if (Math.hypot(p.x - 540, p.y - 840) < Math.hypot(pts[o].x - 540, pts[o].y - 840)) o = i;
  });
  const dist = pts.map((p) => Math.hypot(p.x - pts[o].x, p.y - pts[o].y));
  return {pts, edges, dist};
})();

const Rumor: React.FC<{t: number}> = ({t}) => {
  const t0 = S('L02') + 0.05;
  const lit = (i: number) => clamp((t - (t0 + NODES.dist[i] / 420)) / 0.18);
  const stamp = W('L02', 'checking') - 0.1;
  const st = backOut(lin(t, stamp, stamp + 0.3));
  return (
    <>
      <Abs style={{left: 90, top: 384, width: 840, textAlign: 'center'}}>
        <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 24, letterSpacing: '0.2em', color: C.haze}}>THE RUMOR, NOV 28–30</div>
        <div style={{fontFamily: TEXT, fontWeight: 700, fontSize: 56, color: C.star, marginTop: 14}}>“An AI lab cracked RSA-2048”</div>
      </Abs>
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        {NODES.edges.map(([a, c], k) => {
          const l = Math.min(lit(a), lit(c));
          const A = NODES.pts[a];
          const B = NODES.pts[c];
          return <line key={k} x1={A.x} y1={A.y} x2={B.x} y2={B.y} stroke={l > 0 ? C.mag : C.dusk} strokeWidth={l > 0 ? 3 : 2} opacity={0.35 + 0.55 * l} />;
        })}
        <g style={{filter: glow(C.mag, 0.8, 0.8)}}>
          {NODES.pts.map((p, i) => {
            const l = lit(i);
            return <circle key={i} cx={p.x} cy={p.y} r={7 + 5 * l} fill={l > 0 ? C.mag : C.dusk} opacity={0.5 + 0.5 * l} />;
          })}
        </g>
      </svg>
      <Abs style={{left: 0, width: 1080, top: 1172, textAlign: 'center', opacity: appear(t, W('L02', 'germany') - 0.1, 0.3)}}>
        <Chip color={C.star} size={24}>GERMANY&apos;S BSI: REVIEWING CLAIMS · 11/30</Chip>
      </Abs>
      {t > stamp && (
        <Abs style={{left: 0, width: 1080, top: 770, display: 'flex', justifyContent: 'center', opacity: clamp(st * 1.5)}}>
          <div
            style={{
              fontFamily: DISPLAY, fontWeight: 900, fontSize: 70, color: C.star, letterSpacing: '0.04em',
              border: `6px solid ${C.star}`, borderRadius: 18, padding: '14px 30px 10px', background: 'rgba(5,3,11,0.82)',
              transform: `rotate(-7deg) scale(${1.5 - 0.5 * st})`,
            }}
          >
            UNCONFIRMED
          </div>
        </Abs>
      )}
    </>
  );
};

/* ---------- 3. what RSA guards ---------- */
const Icon: React.FC<{kind: 'bank' | 'mail' | 'cart'}> = ({kind}) => (
  <svg width={96} height={96} viewBox="0 0 48 48" fill="none" stroke={C.star} strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round">
    {kind === 'bank' && (
      <>
        <path d="M6 18 L24 8 L42 18 Z" />
        <path d="M10 22 V36 M18 22 V36 M30 22 V36 M38 22 V36" />
        <path d="M6 40 H42" />
      </>
    )}
    {kind === 'mail' && (
      <>
        <rect x={6} y={12} width={36} height={26} rx={3} />
        <path d="M7 14 L24 27 L41 14" />
      </>
    )}
    {kind === 'cart' && (
      <>
        <path d="M5 9 H10 L15 31 H37 L41 15 H12" />
        <circle cx={18} cy={38} r={2.6} />
        <circle cx={34} cy={38} r={2.6} />
      </>
    )}
  </svg>
);

const Rsa: React.FC<{t: number}> = ({t}) => {
  const items: {kind: 'bank' | 'mail' | 'cart'; label: string; at: number}[] = [
    {kind: 'bank', label: 'BANKING', at: W('L03', 'bank')},
    {kind: 'mail', label: 'EMAIL', at: W('L03', 'email')},
    {kind: 'cart', label: 'SHOPPING', at: W('L03', 'shopping')},
  ];
  const lockS = 0.74;
  const lockY = 400;
  const pop = backOut(lin(t, S('L03'), S('L03') + 0.4));
  return (
    <>
      <Padlock t={t} x={540} y={lockY + (1 - pop) * 30} scale={lockS * (0.9 + 0.1 * pop)} label="RSA" />
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        {items.map((it, i) => {
          const a = appear(t, it.at - 0.1, 0.3);
          const cx = 90 + 140 + i * 300;
          const y0 = lockY + 470 * lockS + 8;
          return (
            <line key={i} x1={540} y1={y0} x2={540 + (cx - 540) * a} y2={y0 + (1000 - y0) * a} stroke={C.cyan} strokeWidth={3} opacity={0.7 * a} style={{filter: glow(C.cyan, 0.5, 0.5)}} />
          );
        })}
      </svg>
      {items.map((it, i) => {
        const a = backOut(lin(t, it.at - 0.1, it.at + 0.25));
        return (
          <Abs
            key={i}
            style={{
              left: 90 + i * 300, top: 1000, width: 240, height: 200, borderRadius: 14, background: C.night,
              border: `2px solid ${C.dusk}`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
              opacity: clamp(a * 1.4), transform: `scale(${0.7 + 0.3 * a})`,
            }}
          >
            <Icon kind={it.kind} />
            <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 24, letterSpacing: '0.2em', color: C.star, marginTop: 14}}>{it.label}</div>
          </Abs>
        );
      })}
    </>
  );
};

/* ---------- 4/5. multiply is easy, going back is not ---------- */
const PRIME_A = KEY_DIGITS.slice(3, 141);
const PRIME_B = KEY_DIGITS.slice(200, 338);
const rows = (s: string, n: number, w = 46) => Array.from({length: n}, (_, i) => s.slice(i * w, i * w + w));

const DigitBlock: React.FC<{label: string; digits: string; nrows: number; y: number; color?: string; opacity?: number; flash?: number}> = ({
  label, digits, nrows, y, color = C.cyan, opacity = 1, flash = 0,
}) => (
  <Abs style={{left: 90, top: y, width: 840, textAlign: 'center', opacity}}>
    <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 22, letterSpacing: '0.2em', color, marginBottom: 8}}>{label}</div>
    {rows(digits, nrows).map((r, i) => (
      <div
        key={i}
        style={{fontFamily: MONO, fontWeight: 400, fontSize: 28, lineHeight: 1.25, color: C.star, opacity: 0.85, textShadow: flash > 0 ? `0 0 ${20 * flash}px ${C.cyan}` : undefined}}
      >
        {r}
        {i === nrows - 1 ? '…' : ''}
      </div>
    ))}
  </Abs>
);

const Multiply: React.FC<{t: number}> = ({t}) => {
  const easy = W('L04', 'easy') - 0.12;
  const pa = appear(t, S('L04'), 0.3);
  const pb = appear(t, S('L04') + 0.25, 0.3);
  const pc = appear(t, easy, 0.12);
  const flash = Math.max(0, 1 - (t - easy) / 0.5) * (t > easy ? 1 : 0);
  return (
    <>
      <Abs style={{left: 90, top: 380, width: 840, textAlign: 'center', fontFamily: MONO, fontWeight: 600, fontSize: 26, letterSpacing: '0.2em', color: C.haze}}>
        THE MATH INSIDE THE LOCK
      </Abs>
      <DigitBlock label="PRIME #1 · 309 DIGITS" digits={PRIME_A} nrows={2} y={450} opacity={pa} />
      <Abs style={{left: 90, width: 840, top: 590, textAlign: 'center', fontFamily: DISPLAY, fontWeight: 800, fontSize: 60, color: C.star, opacity: pb}}>×</Abs>
      <DigitBlock label="PRIME #2 · 309 DIGITS" digits={PRIME_B} nrows={2} y={680} opacity={pb} />
      <Abs style={{left: 90, width: 840, top: 820, textAlign: 'center', fontFamily: DISPLAY, fontWeight: 800, fontSize: 60, color: C.star, opacity: pc}}>=</Abs>
      <DigitBlock label="THE ANSWER · 617 DIGITS" digits={KEY_DIGITS} nrows={3} y={905} opacity={pc} flash={flash} />
      <Abs style={{left: 0, width: 1080, top: 1150, textAlign: 'center', opacity: pc, transform: `scale(${1 + 0.25 * flash})`}}>
        <Chip color={C.cyan} size={26}>A COMPUTER DOES THIS INSTANTLY</Chip>
      </Abs>
    </>
  );
};

const fmt = (n: number) => Math.floor(n).toLocaleString('en-US');

const Backwards: React.FC<{t: number}> = ({t}) => {
  const c0 = W('L05', 'one') - 0.1;
  const c1 = W('L05', 'universe', true);
  const p = logi(lin(t, c0, c1), 8);
  const val = p >= 1 ? 13.8e9 : Math.pow(10, p * Math.log10(13.8e9));
  const done = t >= c1;
  const q = appear(t, S('L05') + 0.05, 0.3);
  return (
    <>
      <DigitBlock label="THE ANSWER · 617 DIGITS" digits={KEY_DIGITS} nrows={3} y={390} opacity={0.55} />
      <Abs style={{left: 90, width: 840, top: 560, textAlign: 'center', fontFamily: DISPLAY, fontWeight: 800, fontSize: 84, color: C.star, opacity: q, transform: `scale(${0.85 + 0.15 * q})`}}>
        = ? × ?
      </Abs>
      <Abs style={{left: 90, width: 840, top: 750, textAlign: 'center', opacity: appear(t, c0, 0.25)}}>
        <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 24, letterSpacing: '0.2em', color: C.haze}}>YEARS FOR ONE NORMAL COMPUTER</div>
        <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 88, lineHeight: 1.25, marginTop: 6}}>
          <GradText>{fmt(val)}{done ? '+' : ''}</GradText>
        </div>
        <div style={{fontFamily: TEXT, fontWeight: 600, fontSize: 40, color: C.star, marginTop: 6, opacity: appear(t, W('L05', 'age') - 0.1, 0.3)}}>
          longer than the age of the universe
        </div>
      </Abs>
      <Abs style={{left: 0, width: 1080, top: 1112, textAlign: 'center', opacity: appear(t, c1 - 0.2, 0.3)}}>
        <Chip size={22}>ROUGH ESTIMATE · 2048-BIT KEY</Chip>
      </Abs>
    </>
  );
};

const trajPath = (x0: number, y0: number, x1: number, y1: number, upto = 1) => {
  const pts: string[] = [];
  const n = 120;
  for (let i = 0; i <= n * upto; i++) {
    const u = i / n;
    pts.push(`${(x0 + (x1 - x0) * u).toFixed(1)} ${(y0 + (y1 - y0) * logi(u, 10.4)).toFixed(1)}`);
  }
  return 'M' + pts.join(' L');
};

/* ---------- 3. no proof yet... but what if it's true? ---------- */
const WhatIf: React.FC<{t: number}> = ({t}) => {
  const swap = W('N03', 'but') - 0.08;
  const a = 1 - lin(t, swap - 0.1, swap + 0.05);
  const bq = backOut(lin(t, swap, swap + 0.35));
  const draw = logi(lin(t, swap, E('N03') + 0.3));
  const tr = W('N03', 'true') - 0.05;
  const ring = backOut(lin(t, tr, tr + 0.3));
  const x1 = 900;
  const y1 = 1060;
  return (
    <>
      <Abs style={{left: 90, width: 840, top: 440, textAlign: 'center', fontFamily: MONO, fontWeight: 600, fontSize: 26, letterSpacing: '0.2em', color: C.haze}}>
        {t < swap ? 'STATUS: UNCONFIRMED' : 'THE SCENARIO'}
      </Abs>
      <AbsoluteFill style={{opacity: a}}>
        <Padlock t={t} x={540} y={800} scale={0.66} />
      </AbsoluteFill>
      <Abs style={{left: 90, width: 840, top: 520, textAlign: 'center', opacity: a}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 104, lineHeight: 1.08, color: C.star}}>NO PROOF</div>
        <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 104, lineHeight: 1.08, color: C.star}}>YET.</div>
      </Abs>
      <Abs style={{left: 90, width: 840, top: 520, textAlign: 'center', opacity: clamp(bq * 2), transform: `scale(${0.85 + 0.15 * bq})`}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 96, lineHeight: 1.08, color: C.star}}>WHAT IF</div>
        <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 96, lineHeight: 1.08, color: C.star}}>IT&apos;S</div>
        <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 140, lineHeight: 1.1}}>
          <GradText>TRUE?</GradText>
        </div>
      </Abs>
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        <defs>
          <linearGradient id="trg" x1="160" y1="0" x2={x1} y2="0" gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor={C.cyan} stopOpacity={0} />
            <stop offset="0.35" stopColor={C.cyan} />
            <stop offset="1" stopColor="#E8FDFF" />
          </linearGradient>
        </defs>
        <g style={{filter: glow(C.cyan, 1, 1)}}>
          <path d={trajPath(160, 1240, x1, y1, draw)} fill="none" stroke="url(#trg)" strokeWidth={7} strokeLinecap="round" />
        </g>
        {draw > 0.98 && <circle cx={x1} cy={y1} r={10} fill="#fff" style={{filter: glow(C.cyan, 1, 1)}} />}
        {ring > 0 && (
          <g style={{filter: glow(C.pink, 1, 1)}} opacity={clamp(ring * 2)}>
            <circle cx={x1} cy={y1} r={34 + 30 * (1 - ring)} fill="none" stroke={C.pink} strokeWidth={6} />
            <circle cx={x1} cy={y1} r={34 + 30 * (1 - ring)} fill="none" stroke="#FFE3F8" strokeWidth={2} />
          </g>
        )}
      </svg>
    </>
  );
};

/* ---------- 6. imagine: minutes ---------- */
const Minutes: React.FC<{t: number}> = ({t}) => {
  const sc = W('N06', 'shortcut') - 0.1;
  const mn = W('N06', 'minutes') - 0.08;
  const strike = easeOut(lin(t, sc, sc + 0.3));
  const m = backOut(lin(t, mn, mn + 0.35));
  const open = logi(lin(t, mn, mn + 0.45));
  return (
    <>
      <Abs style={{left: 90, width: 840, top: 384, textAlign: 'center', fontFamily: MONO, fontWeight: 600, fontSize: 26, letterSpacing: '0.2em', color: C.haze}}>
        IMAGINE A SHORTCUT
      </Abs>
      <Abs style={{left: 90, width: 840, top: 450, textAlign: 'center'}}>
        <div style={{position: 'relative', display: 'inline-block'}}>
          <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 60, color: C.star, opacity: 1 - 0.5 * strike}}>13,800,000,000+ yrs</div>
          <div style={{position: 'absolute', left: -14, top: '48%', height: 10, width: `${108 * strike}%`, background: C.mag, borderRadius: 6, boxShadow: `0 0 10px ${C.mag}, 0 0 26px ${C.mag}88`}} />
        </div>
      </Abs>
      <Padlock t={t} x={540} y={590} scale={0.64} open={open} crack={0} color={open > 0.5 ? C.mag : C.cyan} />
      {t > mn && (
        <Abs style={{left: 60, width: 960, top: 930, textAlign: 'center', opacity: clamp(m * 2), transform: `scale(${1.35 - 0.35 * m})`}}>
          <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 132, lineHeight: 1.1}}>
            <GradText>MINUTES</GradText>
          </div>
        </Abs>
      )}
      <Abs style={{left: 0, width: 1080, top: 1118, textAlign: 'center', opacity: appear(t, mn + 0.3, 0.3)}}>
        <Chip size={22}>HYPOTHETICAL</Chip>
      </Abs>
    </>
  );
};

/* ---------- 7-10. what would break ---------- */
const Header: React.FC<{t: number; at: number; n: string; title: string}> = ({t, at, n, title}) => {
  const a = backOut(lin(t, at, at + 0.35));
  return (
    <Abs style={{left: 90, width: 840, top: 368, textAlign: 'center'}}>
      <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 24, letterSpacing: '0.2em', color: C.haze, opacity: appear(t, at - 0.2, 0.3)}}>IF RSA FELL · {n}</div>
      <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 74, lineHeight: 1.15, color: C.star, marginTop: 6, opacity: clamp(a * 2), transform: `scale(${0.8 + 0.2 * a})`}}>{title}</div>
    </Abs>
  );
};

const MiniLock: React.FC<{size?: number; color?: string; open?: number}> = ({size = 30, color = C.cyan, open = 0}) => (
  <svg width={size} height={size * 1.15} viewBox="0 0 24 28" style={{overflow: 'visible', filter: glow(color, 0.4, 0.4)}}>
    <path d="M7 12 V8 A5 5 0 0 1 17 8 V12" transform={`translate(0 ${-4 * open})`} stroke={color} strokeWidth={2.8} fill="none" strokeLinecap="round" />
    <rect x={3.5} y={12} width={17} height={13.5} rx={3} fill={color} />
  </svg>
);

const Check: React.FC<{color?: string; size?: number}> = ({color = C.cyan, size = 26}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round">
    <path d="M4 12.5 L10 18 L20 6" />
  </svg>
);

const Card: React.FC<{y: number; h: number; children: React.ReactNode; opacity?: number; border?: string}> = ({y, h, children, opacity = 1, border = C.dusk}) => (
  <Abs style={{left: 110, top: y, width: 860, height: h, borderRadius: 26, background: C.night, border: `3px solid ${border}`, opacity, overflow: 'hidden'}}>{children}</Abs>
);

const Stamp: React.FC<{t: number; at: number; text: string; top: number; size?: number; rot?: number}> = ({t, at, text, top, size = 84, rot = -8}) => {
  if (t < at) return null;
  const st = backOut(lin(t, at, at + 0.3));
  return (
    <Abs style={{left: 0, width: 1080, top, display: 'flex', justifyContent: 'center', opacity: clamp(st * 1.6)}}>
      <div
        style={{
          fontFamily: DISPLAY, fontWeight: 900, fontSize: size, color: C.star, border: `7px solid ${C.mag}`, borderRadius: 20,
          padding: '12px 34px 6px', background: 'rgba(5,3,11,0.88)', transform: `rotate(${rot}deg) scale(${1.5 - 0.5 * st})`,
          boxShadow: `0 0 16px ${C.mag}aa, 0 0 40px ${C.mag}55`,
        }}
      >
        {text}
      </div>
    </Abs>
  );
};

const Websites: React.FC<{t: number}> = ({t}) => {
  const sc = W('N07', 'scammers') - 0.1;
  const lk = W('N07', 'lock') - 0.1;
  const ring = backOut(lin(t, lk, lk + 0.3));
  const cardIn = appear(t, S('N07') + 0.1, 0.35);
  return (
    <>
      <Header t={t} at={W('N07', 'fake') - 0.1} n="1/4" title="FAKE WEBSITES" />
      <Card y={560} h={500} opacity={cardIn}>
        <div style={{position: 'absolute', left: 30, top: 34, display: 'flex', gap: 12}}>
          {[0, 1, 2].map((i) => <div key={i} style={{width: 16, height: 16, borderRadius: 8, background: C.dusk}} />)}
        </div>
        <div style={{position: 'absolute', left: 120, top: 20, width: 700, height: 64, borderRadius: 999, background: C.void, border: `2px solid ${C.dusk}`, display: 'flex', alignItems: 'center', paddingLeft: 26, gap: 18}}>
          <MiniLock size={30} />
          <span style={{fontFamily: TEXT, fontWeight: 600, fontSize: 34, color: C.star}}>yourbank.com</span>
        </div>
        <div style={{position: 'absolute', left: 70, top: 130, fontFamily: TEXT, fontWeight: 700, fontSize: 42, color: C.star}}>Sign in to your account</div>
        <div style={{position: 'absolute', left: 70, top: 210, width: 720, height: 70, borderRadius: 12, background: C.dusk}} />
        <div style={{position: 'absolute', left: 70, top: 300, width: 720, height: 70, borderRadius: 12, background: C.dusk}} />
        <div style={{position: 'absolute', left: 70, top: 395, width: 720, height: 72, borderRadius: 12, border: `3px solid ${C.cyan}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, fontWeight: 600, fontSize: 28, letterSpacing: '0.2em', color: C.cyan}}>
          SIGN IN
        </div>
      </Card>
      {ring > 0 && (
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          <g style={{filter: glow(C.pink, 1, 1)}} opacity={clamp(ring * 2)}>
            <circle cx={271} cy={612} r={36 + 30 * (1 - ring)} fill="none" stroke={C.pink} strokeWidth={6} />
            <circle cx={271} cy={612} r={36 + 30 * (1 - ring)} fill="none" stroke="#FFE3F8" strokeWidth={2} />
          </g>
        </svg>
      )}
      <Stamp t={t} at={sc} text="FAKE" top={800} size={100} />
      <Abs style={{left: 0, width: 1080, top: 1098, textAlign: 'center', opacity: appear(t, W('N07', 'browser') - 0.1, 0.3)}}>
        <Chip size={21} color={C.star}>63 OF 95 CHROME ROOT CERTIFICATES: RSA</Chip>
      </Abs>
    </>
  );
};

const Updates: React.FC<{t: number}> = ({t}) => {
  const mw = W('N08', 'malware') - 0.1;
  const bad = t > mw;
  const prog = 0.12 + 0.8 * logi(lin(t, S('N08') + 0.2, E('N08')), 6);
  const sig = W('N08', 'signed') - 0.15;
  const shake = bad ? Math.sin((t - mw) * 60) * 8 * Math.max(0, 1 - (t - mw) / 0.4) : 0;
  return (
    <>
      <Header t={t} at={S('N08') - 0.05} n="2/4" title="FAKE UPDATES" />
      <Card y={560} h={500} opacity={appear(t, S('N08'), 0.35)} border={bad ? C.mag : C.dusk}>
        <div style={{position: 'absolute', left: 60, top: 50, display: 'flex', alignItems: 'center', gap: 22, transform: `translateX(${shake}px)`}}>
          <svg width={64} height={64} viewBox="0 0 48 48" fill="none" stroke={C.star} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round">
            <path d="M24 6 V30 M14 21 L24 31 L34 21" />
            <path d="M8 34 V40 H40 V34" />
          </svg>
          <div>
            <div style={{fontFamily: TEXT, fontWeight: 700, fontSize: 44, color: C.star}}>Software Update</div>
            <div style={{fontFamily: TEXT, fontWeight: 500, fontSize: 30, color: C.haze}}>Important security fixes</div>
          </div>
        </div>
        <div style={{position: 'absolute', left: 60, top: 210, width: 740, height: 26, borderRadius: 13, background: C.dusk}}>
          <div style={{width: `${prog * 100}%`, height: '100%', borderRadius: 13, background: bad ? C.mag : C.cyan, boxShadow: `0 0 12px ${bad ? C.mag : C.cyan}`}} />
        </div>
        <div style={{position: 'absolute', left: 60, top: 252, fontFamily: MONO, fontWeight: 600, fontSize: 28, color: C.star}}>INSTALLING… {Math.round(prog * 100)}%</div>
        <div
          style={{
            position: 'absolute', left: 60, top: 340, display: 'flex', alignItems: 'center', gap: 14, padding: '14px 26px', borderRadius: 999,
            border: `3px solid ${C.cyan}`, background: 'rgba(34,230,255,0.10)', opacity: appear(t, Math.min(sig, S('N08') + 0.6), 0.3),
          }}
        >
          <Check />
          <span style={{fontFamily: MONO, fontWeight: 600, fontSize: 26, letterSpacing: '0.15em', color: C.cyan}}>SIGNED BY THE MAKER</span>
        </div>
      </Card>
      <Stamp t={t} at={mw} text="MALWARE" top={1040} size={76} rot={-6} />
    </>
  );
};

const Emails: React.FC<{t: number}> = ({t}) => {
  const pass = W('N09', 'pass') - 0.1;
  const fake = W('N09', 'company') - 0.1;
  return (
    <>
      <Header t={t} at={S('N09') - 0.05} n="3/4" title="FAKE EMAILS" />
      <Card y={560} h={500} opacity={appear(t, S('N09'), 0.35)}>
        <div style={{position: 'absolute', left: 60, top: 44, fontFamily: TEXT, fontSize: 32, color: C.haze, fontWeight: 500}}>
          From: <span style={{color: C.star, fontWeight: 600}}>Security Team &lt;support@yourbank.com&gt;</span>
        </div>
        <div
          style={{
            position: 'absolute', left: 60, top: 104, display: 'flex', alignItems: 'center', gap: 12, padding: '10px 22px', borderRadius: 999,
            border: `3px solid ${C.cyan}`, background: 'rgba(34,230,255,0.10)', opacity: appear(t, pass, 0.3), transform: `scale(${1 + 0.2 * (1 - appear(t, pass, 0.3))})`,
          }}
        >
          <Check size={24} />
          <span style={{fontFamily: MONO, fontWeight: 600, fontSize: 24, letterSpacing: '0.15em', color: C.cyan}}>SECURITY CHECKS PASSED</span>
        </div>
        <div style={{position: 'absolute', left: 60, top: 190, fontFamily: TEXT, fontSize: 32, color: C.haze, fontWeight: 500}}>
          Subject: <span style={{color: C.star, fontWeight: 600}}>Confirm your account today</span>
        </div>
        {[0, 1, 2].map((i) => (
          <div key={i} style={{position: 'absolute', left: 60, top: 270 + i * 44, width: [740, 680, 520][i], height: 20, borderRadius: 10, background: C.dusk}} />
        ))}
        <div style={{position: 'absolute', left: 60, top: 408, width: 300, height: 62, borderRadius: 12, border: `3px solid ${C.star}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, fontWeight: 600, fontSize: 24, letterSpacing: '0.15em', color: C.star}}>
          CONFIRM NOW
        </div>
      </Card>
      <Stamp t={t} at={fake} text="FAKE" top={830} size={100} rot={7} />
    </>
  );
};

const OldSecrets: React.FC<{t: number}> = ({t}) => {
  const op = W('N10', 'suddenly') - 0.1;
  const rec = W('N10', 'recorded') - 0.1;
  const years = ['2016', '2019', '2021', '2024'];
  return (
    <>
      <Header t={t} at={S('N10') - 0.05} n="4/4" title="OLD SECRETS" />
      {years.map((y, i) => {
        const x = 110 + (i % 2) * 450;
        const top = 560 + Math.floor(i / 2) * 270;
        const o = logi(lin(t, op + i * 0.13, op + i * 0.13 + 0.3));
        const a = backOut(lin(t, S('N10') + 0.1 + i * 0.1, S('N10') + 0.45 + i * 0.1));
        return (
          <Abs key={i} style={{left: x, top, width: 410, height: 240, borderRadius: 22, background: C.night, border: `3px solid ${o > 0.5 ? C.mag : C.dusk}`, opacity: clamp(a * 1.5), transform: `scale(${0.8 + 0.2 * a})`, boxShadow: o > 0.5 ? `0 0 24px ${C.mag}55` : undefined}}>
            <svg width={150} height={110} viewBox="0 0 60 44" style={{position: 'absolute', left: 30, top: 40}} fill="none" stroke={C.star} strokeWidth={2} strokeLinejoin="round">
              <rect x={2} y={8} width={56} height={34} rx={3} />
              <path d={o > 0.5 ? 'M2 8 L30 -8 L58 8' : 'M2 8 L30 28 L58 8'} />
              {o > 0.5 && <path d="M12 22 H48 M12 29 H42 M12 36 H34" stroke={C.mag} />}
            </svg>
            <div style={{position: 'absolute', right: 34, top: 44}}>
              <MiniLock size={48} color={o > 0.5 ? C.mag : C.cyan} open={o} />
            </div>
            <div style={{position: 'absolute', left: 30, bottom: 26, fontFamily: MONO, fontWeight: 600, fontSize: 24, letterSpacing: '0.2em', color: C.haze}}>RECORDED {y}</div>
          </Abs>
        );
      })}
      <Abs style={{left: 0, width: 1080, top: 1112, textAlign: 'center', opacity: appear(t, rec, 0.3)}}>
        <Chip size={22} color={C.star}>STOLEN NOW, READ LATER</Chip>
      </Abs>
    </>
  );
};

const Fix: React.FC<{t: number}> = ({t}) => {
  const nw = W('N11', 'new') - 0.1;
  const yrs = W('N11', 'years') - 0.1;
  const swapP = lin(t, nw, E('N11') + 0.3) * 0.38;
  const order = (() => {
    const r = rng(5);
    return Array.from({length: 24}, (_, i) => ({i, k: r()})).sort((a, c) => a.k - c.k).map((o) => o.i);
  })();
  const nSwapped = Math.floor(swapP * 24);
  const g = backOut(lin(t, yrs, yrs + 0.35));
  return (
    <>
      <Abs style={{left: 90, width: 840, top: 368, textAlign: 'center'}}>
        <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 24, letterSpacing: '0.2em', color: C.haze}}>THE FIX · ML-KEM · ML-DSA</div>
        <div style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 70, lineHeight: 1.15, color: C.star, marginTop: 6, opacity: appear(t, nw - 0.1, 0.3)}}>QUANTUM-SAFE</div>
      </Abs>
      {Array.from({length: 24}, (_, i) => {
        const c = i % 6;
        const r = Math.floor(i / 6);
        const swapped = order.indexOf(i) < nSwapped;
        return (
          <Abs key={i} style={{left: 150 + c * 140 - 28, top: 540 + r * 100, opacity: appear(t, S('N11') + i * 0.015, 0.3)}}>
            <MiniLock size={52} color={swapped ? C.uv : C.cyan} />
          </Abs>
        );
      })}
      <Abs style={{left: 90, width: 840, top: 950, textAlign: 'center', opacity: appear(t, yrs - 0.4, 0.3)}}>
        <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 22, letterSpacing: '0.2em', color: C.haze}}>NIST DEADLINE TO RETIRE RSA</div>
        {t > yrs && (
          <div style={{fontFamily: MONO, fontWeight: 600, fontSize: 120, lineHeight: 1.1, transform: `scale(${1.3 - 0.3 * g})`, opacity: clamp(g * 2)}}>
            <GradText>2035</GradText>
          </div>
        )}
      </Abs>
    </>
  );
};


/* ---------- 12. verdict, then back to frame 0 ---------- */
const Verdict: React.FC<{t: number}> = ({t}) => {
  const s = S('L12');
  const nob = W('L12', 'nobody') - 0.06;
  const but = W('L12', 'but') - 0.05;
  const end = T.total;
  const st = backOut(lin(t, nob, nob + 0.3));
  const stOut = 1 - lin(t, but + 0.1, but + 0.4);
  const crack = logi(lin(t, but + 0.2, end - 0.35));
  const flash = lin(t, end - 0.25, end);
  return (
    <>
      <HookText reveal={lin(t, s, s + 0.9)} />
      <Padlock t={t} {...HOOK_LOCK} crack={crack} crackFlash={flash} />
      <DigitStrip t={t} y={1214} opacity={appear(t, s + 0.3, 0.5)} />
      {t > nob && stOut > 0 && (
        <Abs style={{left: 0, width: 1080, top: 900, display: 'flex', justifyContent: 'center', opacity: clamp(st * 1.5) * stOut}}>
          <div
            style={{
              fontFamily: DISPLAY, fontWeight: 900, fontSize: 96, color: C.star, border: `7px solid ${C.star}`, borderRadius: 20,
              padding: '14px 34px 8px', background: 'rgba(5,3,11,0.86)', transform: `rotate(-8deg) scale(${1.5 - 0.5 * st})`,
              boxShadow: `0 0 30px rgba(34,230,255,0.35)`,
            }}
          >
            NO PROOF
          </div>
        </Abs>
      )}
    </>
  );
};

export const Video: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / T.fps;
  const mn = W('N06', 'minutes') - 0.08;
  const warp = logi(lin(t, mn - 0.1, mn + 0.5)) * (1 - logi(lin(t, b('N07') - 0.5, b('N07') + 0.1)));
  const sc: [string, number, number, React.FC<{t: number}>, number?, number?][] = [
    ['hook', 0, b('L02'), Hook],
    ['rumor', b('L02'), b('N03'), Rumor],
    ['whatif', b('N03'), b('L03'), WhatIf],
    ['rsa', b('L03'), b('L04'), Rsa],
    ['multiply', b('L04'), b('L05'), Multiply, 0.22, 0.12],
    ['backwards', b('L05'), b('N06'), Backwards, 0.12, 0.22],
    ['minutes', b('N06'), b('N07'), Minutes],
    ['websites', b('N07'), b('N08'), Websites],
    ['updates', b('N08'), b('N09'), Updates],
    ['emails', b('N09'), b('N10'), Emails],
    ['old', b('N10'), b('N11'), OldSecrets],
    ['fix', b('N11'), b('L12'), Fix],
    ['verdict', b('L12'), T.total + 1, Verdict, 0.22, 0.001],
  ];
  return (
    <AbsoluteFill style={{background: C.void}}>
      <Background t={t} warp={warp} />
      <Horizon t={t} />
      {sc.map(([k, s0, e0, Comp, fi, fo]) => (
        <Scene key={k} t={t} s={s0} e={e0} fi={fi} fo={fo}>
          <Comp t={t} />
        </Scene>
      ))}
      <TopBar />
      <Captions t={t} />
      {AUDIO ? <Audio src={staticFile('mix.wav')} /> : null}
    </AbsoluteFill>
  );
};

const AUDIO = false;
