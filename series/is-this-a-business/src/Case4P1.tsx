import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c4p1.json';
import {backOut, BRAND, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, LOOK} from './theme';
import {JONAS, Look, Person} from './Person';
import {FLOOR_Y} from './Props';
import {Landing} from './Case2P1';
import {Building, along, LV, SA, SB, DOOR_L} from './Building';
import {NEIGHBOURS} from './Part1';
import {Cap, Captions, Counter, Em, EndCard, LabelFont, SeriesPill, Tag} from './UI';

// Case 4 "The Christmas tree": Jonas hauls a 2 m tree up to floor 4, it jams at the top of the stairs, blocks 4B's
// door, he twists it free and the needles fly. Three weeks later the dry tree goes back down all four floors, and the
// city's pickup day was yesterday: it lies in the yard until February. Idea: a tree taxi carries it up in a bag and
// back down in January, €15. Prices: Nordmann fir 25-33 euros per metre in 2026 (growers' association), so a 2 m tree
// is ~€60. Cities collect trees on fixed January days (Berlin: BSR, 10-24 Jan 2026, two dates per district).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
export const rnd = (i: number) => {
  const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

const TREE = nc('#2F7D4F', '#0C3A2C');
const TREE_DRY = nc('#9C8452', '#2A2440');
const TRUNK = nc('#7A4E2D', '#4A3566');
const NEEDLE = C.green;
const COURIER: Look = {hoodie: C.teal, pants: C.navy, hair: C.hair, skin: C.skin2, shoes: C.ink, hairStyle: 'cap', cap: C.gold};
const NB4B = NEIGHBOURS[0].look;

const needlesAt = (t: number) => {
  if (t < 0) return 0;
  if (t < T.reveal) return Math.round(lerp(0, 1800, tw(t, 0, T.reveal)));
  if (t < T.twist) return Math.round(lerp(1800, 2400, tw(t, T.reveal, 0.3, easeOut)));
  if (t < T.sC[0]) return Math.round(lerp(2400, 6000, tw(t, T.twist, 0.5, easeOut)));
  if (t < T.sE[0]) return Math.round(lerp(6000, 20000, tw(t, T.sC[0] + 0.3, T.sC[1] - T.sC[0] - 0.5, easeInOut)));
  return 0;
};

/** A fir tree lying along +x (local origin = the cut end of the trunk). dry 0..1, bag 0..1. */
const Tree: React.FC<{x: number; y: number; rot?: number; s?: number; dry?: number; bag?: number; wob?: number}> = ({x, y, rot = 0, s = 1, dry = 0, bag = 0, wob = 0}) => {
  const tiers: [number, number, number][] = [[40, 150, 230], [120, 124, 310], [200, 98, 380], [275, 70, 445]];
  const fill = dry > 0.5 ? TREE_DRY : TREE;
  const sq = 1 - 0.35 * dry; // a dry tree has lost its bulk
  return (
    <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
      <rect x={-46} y={-15} width={96} height={30} rx={6} fill={TRUNK} stroke={C.ink} strokeWidth={5} />
      {tiers.map(([b, h, tip], i) => {
        const hh = h * sq;
        const bend = wob * (i + 1) * 4;
        return <path key={i} d={`M ${b} ${-hh} L ${tip} ${bend} L ${b} ${hh} L ${b + 26} 0 Z`} fill={fill} stroke={dry > 0.5 ? C.metal : NEEDLE} strokeWidth={6} strokeLinejoin="round" />;
      })}
      {bag > 0 && (
        <g opacity={bag}>
          <path d="M -10 -150 Q 240 -175 470 -8 L 470 8 Q 240 175 -10 150 Z" fill={BRAND.cyan} fillOpacity={0.12} stroke={BRAND.cyan} strokeWidth={5} />
          {Array.from({length: 9}, (_, i) => <line key={i} x1={20 + i * 50} y1={-150 + i * 15} x2={20 + i * 50} y2={150 - i * 15} stroke={BRAND.cyan} strokeWidth={3} opacity={0.55} />)}
          <rect x={-60} y={-22} width={30} height={44} rx={8} fill={C.gold} stroke={C.ink} strokeWidth={4} />
        </g>
      )}
    </g>
  );
};

/** A needle: a short mint stroke. */
export const Needle: React.FC<{x: number; y: number; a: number; o?: number}> = ({x, y, a, o = 1}) => (
  <line x1={x - 8 * Math.cos(a)} y1={y - 8 * Math.sin(a)} x2={x + 8 * Math.cos(a)} y2={y + 8 * Math.sin(a)} stroke={NEEDLE} strokeWidth={3.5} strokeLinecap="round" opacity={o} />
);

// ---------------------------------------------------------------- scene A: the stairwell
const ST0 = {x: -60, y: 1330};
const ST1 = {x: 760, y: 760};
const SLOPE = (ST1.y - ST0.y) / (ST1.x - ST0.x);
export const stairY = (x: number) => (x >= ST1.x ? ST1.y : ST0.y + (x - ST0.x) * SLOPE);
const PSA = 0.78;
const TREE_ROT = -42;
const STUCK_X = 470;
const jonasX = (t: number) => lerp(150, STUCK_X, clamp01((t + 1.0) / (T.reveal - 0.1 + 1.0)));
const handsA = (t: number) => {
  const x = jonasX(t);
  return {x: x + PSA * 140, y: stairY(x) - PSA * 350};
};
const crownPt = (t: number, f: number, off: number) => {
  const h = handsA(t);
  const a = (TREE_ROT * Math.PI) / 180;
  const d = 40 + f * 400;
  return {x: h.x + d * Math.cos(a) - off * Math.sin(a), y: h.y + d * Math.sin(a) + off * Math.cos(a)};
};

export const Stairwell: React.FC<{t: number; children?: React.ReactNode}> = ({children}) => {
  const n = 13;
  const run = (ST1.x - ST0.x) / n, rise = (ST1.y - ST0.y) / n;
  let d = `M ${ST0.x} ${ST0.y}`;
  for (let i = 0; i < n; i++) d += ` L ${ST0.x + run * i} ${ST0.y + rise * (i + 1)} L ${ST0.x + run * (i + 1)} ${ST0.y + rise * (i + 1)}`;
  const under = `${d} L 1080 ${ST1.y} L 1080 1920 L ${ST0.x} 1920 Z`;
  const rail = 150;
  return (
    <g>
      <rect x={0} y={0} width={1080} height={1920} fill={C.wall} />
      {/* the floor above: ceiling slab and the side wall at the turn */}
      <rect x={600} y={330} width={480} height={62} fill={C.navy} stroke={C.ink} strokeWidth={OW} />
      <rect x={1000} y={392} width={80} height={ST1.y - 392} fill={C.wallDark} stroke={C.ink} strokeWidth={OW * 0.8} />
      <text x={760} y={520} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={64} fill={C.ink} opacity={0.5}>4</text>
      {/* stairs */}
      <path d={under} fill={C.stair} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      {Array.from({length: n}, (_, i) => {
        const x = ST0.x + run * (i + 0.5);
        const y = ST0.y + rise * (i + 1);
        return i % 2 === 0 ? <line key={i} x1={x} y1={y} x2={x} y2={y - rail} stroke={C.ink} strokeWidth={4} opacity={0.7} /> : null;
      })}
      <line x1={ST0.x} y1={ST0.y - rail} x2={ST1.x} y2={ST1.y - rail} stroke={C.ink} strokeWidth={OW * 1.2} strokeLinecap="round" />
      <line x1={ST1.x} y1={ST1.y - rail} x2={990} y2={ST1.y - rail} stroke={C.ink} strokeWidth={OW * 1.2} strokeLinecap="round" />
      {children}
    </g>
  );
};

const NA = 70;
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.08, tw(t, -0.6, 4.6, easeInOut));
  const stuck = t >= T.reveal - 0.1;
  const shake = t > T.reveal - 0.1 && t < T.reveal + 0.35 ? 10 * Math.sin((t - T.reveal) * 70) * (1 - (t - T.reveal + 0.1) / 0.45) : 0;
  const x = jonasX(t);
  const h = handsA(t);
  const wob = stuck ? Math.sin((t - T.reveal) * 18) * Math.max(0, 1 - (t - T.reveal) / 0.8) : 0;
  const needles: React.ReactNode[] = [];
  for (let k = 0; k < NA; k++) {
    const s = -1.0 + (k + rnd(k)) * ((T.reveal - 0.1 + 1.0) / NA);
    if (t < s || s < -0.6) continue;
    const p0 = crownPt(s, 0.25 + 0.7 * rnd(k + 100), (rnd(k + 200) - 0.5) * 220);
    const dt = t - s;
    const vx = (rnd(k + 300) - 0.5) * 60;
    const xx = p0.x + vx * dt;
    const ground = stairY(xx) - 4;
    const yy = Math.min(ground, p0.y + 0.5 * 2200 * dt * dt);
    needles.push(<Needle key={k} x={xx} y={yy} a={rnd(k + 400) * Math.PI + (yy < ground ? dt * 8 : 0)} />);
  }
  // the jam: a burst from the crown tip
  if (t >= T.reveal - 0.1) {
    for (let k = 0; k < 26; k++) {
      const dt = t - (T.reveal - 0.1);
      const p0 = crownPt(T.reveal - 0.1, 0.9 + 0.1 * rnd(k + 500), (rnd(k + 600) - 0.5) * 120);
      const ang = rnd(k + 700) * Math.PI * 2;
      const sp = 160 + 260 * rnd(k + 800);
      const xx = p0.x + Math.cos(ang) * sp * Math.min(dt, 0.5);
      const ground = stairY(xx) - 4;
      const yy = Math.min(ground, p0.y + Math.sin(ang) * sp * Math.min(dt, 0.5) + 0.5 * 2200 * Math.max(0, dt - 0.1) ** 2);
      needles.push(<Needle key={`b${k}`} x={xx} y={yy} a={ang + dt * 6} />);
    }
  }
  const stamp = tw(t, T.reveal, 0.22, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(${shake},0) translate(540,800) scale(${push}) translate(-540,-800)`}>
        <Stairwell t={t}>
          <Person x={x} y={stairY(x)} s={PSA} face={1} look={JONAS} walk={stuck ? null : t * 8 + 20} pose="carry" hideBasket expr={stuck ? 'shock' : 'tired'} sweat={0.6} />
          <Tree x={h.x} y={h.y} rot={TREE_ROT + 2 * Math.sin(t * 8) * (stuck ? 0 : 1)} wob={wob} />
          {needles}
          {stamp > 0 && (
            <g transform={`translate(330,560) rotate(-9) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2)}>
              <rect x={-170} y={-52} width={340} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
              <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={68} fill={C.coral}>STUCK!</text>
            </g>
          )}
        </Stairwell>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: the landing, 4B can't get out
const SceneB: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sB[0], 0.5, easeOut));
  const bonk = Math.max(0, 1 - Math.abs(t - T.bonk - 0.08) / 0.12);
  const openB = t < T.twist ? 0.1 * tw(t, T.bonk - 0.15, 0.15) * (1 - 0.6 * bonk) : lerp(0.1, 0.8, tw(t, T.twist + 0.35, 0.4, easeOut));
  const tk = tw(t, T.twist, 0.45, easeInOut);
  const rot = lerp(-4, -84, tk) + (t < T.twist ? 3 * bonk : 0);
  const hx = 430 + 0.92 * 140, hy = FLOOR_Y - 0.92 * 350;
  const burst: React.ReactNode[] = [];
  if (t >= T.twist) {
    const dt = t - T.twist;
    for (let k = 0; k < 64; k++) {
      const a0 = (lerp(-4, -84, rnd(k + 50)) * Math.PI) / 180;
      const d = 60 + 380 * rnd(k + 51);
      const px = hx + d * Math.cos(a0), py = hy + d * Math.sin(a0);
      const ang = rnd(k + 52) * Math.PI * 2;
      const sp = 200 + 420 * rnd(k + 53);
      const tt = Math.min(dt, 0.45);
      const xx = px + Math.cos(ang) * sp * tt;
      const yy = Math.min(FLOOR_Y + 30 + 40 * rnd(k + 54), py + Math.sin(ang) * sp * tt + 0.5 * 2400 * Math.max(0, dt - 0.15) ** 2);
      burst.push(<Needle key={k} x={xx} y={yy} a={ang + Math.min(dt, 1) * 9} />);
    }
  }
  const bubble = tw(t, T.bonk + 0.05, 0.3, backOut) * (1 - tw(t, T.twist - 0.2, 0.2));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${settle}) translate(-540,-880)`}>
        <Landing t={t} openA={0.85} openB={openB}>
          {t > T.twist + 0.5 && <Person x={830} y={FLOOR_Y} s={0.9} face={-1} look={NB4B} pose="hips" expr="annoyed" opacity={tw(t, T.twist + 0.5, 0.3)} />}
          <Person x={430} y={FLOOR_Y} s={0.92} face={1} look={JONAS} pose="carry" hideBasket expr={t >= T.twist ? 'shock' : 'tired'} sweat={0.7} />
          <Tree x={hx} y={hy} rot={rot} s={0.95} />
          {burst}
          {bubble > 0 && (
            <g transform={`translate(820,470) scale(${bubble})`}>
              <path d="M -190 -70 L 190 -70 Q 210 -70 210 -50 L 210 40 Q 210 60 190 60 L 40 60 L 10 110 L 0 60 L -190 60 Q -210 60 -210 40 L -210 -50 Q -210 -70 -190 -70 Z" fill={C.white} stroke={C.ink} strokeWidth={OW} />
              <text x={0} y={12} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={46} fill={C.coral}>I can't get out!</text>
            </g>
          )}
        </Landing>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: three weeks later, all the way down
const DOWN = (() => {
  const pts = [{x: DOOR_L, y: LV[0]}];
  for (let k = 0; k < 4; k++) {
    const xs = k % 2 === 0 ? SA : SB;
    const xe = k % 2 === 0 ? SB : SA;
    pts.push({x: xs, y: LV[k]});
    pts.push({x: xe, y: LV[k + 1]});
  }
  pts.push({x: 1000, y: LV[4]});
  return pts;
})();
const uC = (t: number) => tw(t, T.sC[0] + 0.2, T.sC[1] - T.sC[0] - 0.3, (x) => x);

const SceneC: React.FC<{t: number}> = ({t}) => {
  const u = uC(t);
  const a = along(DOWN, u);
  const z = 1.55;
  const cx = Math.max(330, Math.min(760, a.x)), cy = Math.max(520, Math.min(980, a.y - 40));
  const trail: React.ReactNode[] = [];
  const N = 170;
  for (let k = 0; k < N; k++) {
    const uk = (k + 0.5) / N;
    if (uk > u) break;
    const p = along(DOWN, uk);
    trail.push(<line key={k} x1={p.x - 4 + (rnd(k) - 0.5) * 30} y1={p.y - 2 - 6 * rnd(k + 9)} x2={p.x + 4 + (rnd(k) - 0.5) * 30} y2={p.y - 2 - 6 * rnd(k + 9) + 3} stroke={NEEDLE} strokeWidth={2.4} strokeLinecap="round" />);
  }
  const s = 0.16;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(${-cx},${-cy})`}>
        <Building t={t} walkers={[]} hiDoor>
          {trail}
          <Person x={a.x} y={a.y} s={s} face={a.face} walk={u > 0 && u < 1 ? a.dist / 26 : null} pose="carry" hideBasket look={JONAS} expr="tired" ow={3.4} />
          <Tree x={a.x + a.face * s * 140} y={a.y - s * 350} rot={a.face > 0 ? 8 : 172} s={0.2} dry={1} />
        </Building>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: the yard, pickup was yesterday
const SceneD: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sD[0], 0.5, easeOut));
  const feb = tw(t, T.feb, 0.5, easeInOut);
  const stamp = tw(t, T.yest, 0.22, backOut);
  const cal = t < T.feb ? 'JAN 10' : 'FEB 14';
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${settle}) translate(-540,-900)`}>
        <rect x={0} y={0} width={1080} height={FLOOR_Y} fill={nc('#2B3360', '#120D26')} />
        {[[90, 420], [990, 380], [70, 980]].map(([x, y], i) => <rect key={i} x={x - 30} y={y - 16} width={60} height={32} rx={4} fill={nc('#343D72', '#1E1636')} />)}
        {/* back door */}
        <rect x={110} y={560} width={230} height={FLOOR_Y - 560} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        <circle cx={310} cy={880} r={12} fill={C.metal} stroke={C.ink} strokeWidth={4} />
        {/* the pickup poster */}
        <g transform="translate(560,420) rotate(-3)">
          <rect x={-150} y={-90} width={300} height={260} rx={10} fill={C.white} stroke={C.ink} strokeWidth={OW} />
          <text x={0} y={-36} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={C.ink}>TREE PICKUP</text>
          <text x={0} y={36} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={52} fill={C.teal}>JAN 9</text>
          <text x={0} y={104} textAnchor="middle" fontFamily={FONT.sans} fontWeight={800} fontSize={28} fill={nc(C.navy, BRAND.haze)}>one day only</text>
          {stamp > 0 && (
            <g transform={`translate(0,20) rotate(-12) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2)}>
              <rect x={-170} y={-44} width={340} height={84} rx={12} fill={C.white} stroke={C.coral} strokeWidth={8} />
              <text x={0} y={18} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={52} fill={C.coral}>YESTERDAY</text>
            </g>
          )}
        </g>
        {/* calendar */}
        <g transform="translate(880,420)">
          <rect x={-90} y={-80} width={180} height={170} rx={14} fill={C.white} stroke={C.ink} strokeWidth={OW} />
          <rect x={-90} y={-80} width={180} height={46} rx={14} fill={C.coral} stroke={C.ink} strokeWidth={OW} />
          <text x={0} y={52} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={50} fill={C.ink} opacity={1 - 0.8 * Math.max(0, 1 - Math.abs(t - T.feb - 0.25) / 0.25)}>{cal}</text>
        </g>
        {/* bins */}
        {[700, 880].map((x, i) => (
          <g key={x}>
            <rect x={x - 80} y={FLOOR_Y - 230} width={160} height={230} rx={14} fill={i ? C.navy : C.metal} stroke={C.ink} strokeWidth={OW} />
            <rect x={x - 92} y={FLOOR_Y - 250} width={184} height={34} rx={10} fill={i ? C.navy : C.metal} stroke={C.ink} strokeWidth={OW} />
          </g>
        ))}
        {/* ground */}
        <rect x={0} y={FLOOR_Y} width={1080} height={1920 - FLOOR_Y} fill={nc('#9C9384', '#17112F')} />
        <line x1={0} y1={FLOOR_Y} x2={1080} y2={FLOOR_Y} stroke={C.ink} strokeWidth={OW} />
        {[1240, 1360, 1540, 1780].map((y) => <line key={y} x1={0} y1={y} x2={1080} y2={y} stroke={nc('#857C6E', '#2B2152')} strokeWidth={3} />)}
        <Tree x={170} y={FLOOR_Y + 40} rot={-6 + 4 * feb} s={1.05} dry={feb > 0.5 ? 1 : 0.3} />
        {Array.from({length: 40}, (_, k) => <Needle key={k} x={300 + 520 * rnd(k + 900)} y={FLOOR_Y + 70 + 120 * rnd(k + 901)} a={rnd(k + 902) * Math.PI} o={0.85} />)}
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: the tree taxi
const SceneE: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sE[0], 0.5, easeOut));
  const arrive = tw(t, T.sE[0] + 0.1, 1.2, easeOut);
  const cx = lerp(1250, 700, arrive);
  const into = tw(t, T.sE[0] + 1.6, 0.9, easeInOut);
  const tx = lerp(cx - 0.92 * 140 - 400, 120, into);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${settle}) translate(-540,-880)`}>
        <Landing t={t} openA={0.85} openB={0}>
          <Person x={420} y={FLOOR_Y} s={0.92} face={1} look={JONAS} pose={into > 0.3 ? 'wave' : 'idle'} poseK={t * 2} expr="happy" />
          <Person x={cx} y={FLOOR_Y} s={0.92} face={-1} look={COURIER} walk={arrive < 1 ? t * 9 : null} pose="carry" hideBasket expr="happy" />
          <Tree x={tx + 400} y={FLOOR_Y - 0.92 * 350} rot={180} s={0.9} bag={1} />
        </Landing>
      </g>
      <rect x={0} y={0} width={1080} height={1920} fill={C.shade} opacity={(LOOK === 'neon' ? 2.4 : 1) * 0.16 * tw(t, T.rcpt, 0.3) * (1 - tw(t, T.ask, 0.3))} />
    </svg>
  );
};

/** Cost receipt (scene E). */
const Receipt: React.FC<{t: number}> = ({t}) => {
  if (!inS(t, [T.rcpt, T.ask + 0.25])) return null;
  const k = tw(t, T.rcpt, 0.4, backOut);
  const o = 1 - tw(t, T.ask - 0.1, 0.25);
  const row = (at: number, l: string, r: string, opts: {big?: boolean; color?: string} = {}) => {
    const rk = tw(t, at, 0.25, easeOut);
    return (
      <div style={{display: 'flex', justifyContent: 'space-between', opacity: rk, transform: `translateX(${lerp(-30, 0, rk)}px)`, fontFamily: FONT.mono, fontWeight: 700, fontSize: opts.big ? 46 : 38, lineHeight: opts.big ? '66px' : '58px', color: opts.color ?? C.ink}}>
        <span>{l}</span>
        <span>{r}</span>
      </div>
    );
  };
  return (
    <div style={{position: 'absolute', left: 110, top: 360, width: 830, opacity: o, transform: `translateY(${lerp(120, 0, k)}px) rotate(-1.5deg)`}}>
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 10, padding: '32px 44px 38px', boxShadow: nc(`10px 10px 0 ${C.ink}`, HARD_SHADOW)}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>WHAT IT COSTS</div>
        {row(T.rcpt + 0.05, 'Tree, 2 m', '€60')}
        {row(T.rcpt + 0.25, 'Taxi, up + down', '€15', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.rcpt + 0.9, 0.2)}} />
        {row(T.rcpt + 1.0, '10 flats =', '€150', {big: true, color: C.coral})}
      </div>
    </div>
  );
};

/** The opening hook, big, in the brand's display face (frame 0 must work on its own). */
const BigHook: React.FC<{t: number}> = ({t}) => {
  if (t >= T.reveal + 0.15) return null;
  const o = (1 - tw(t, T.reveal - 0.05, 0.18)) * (t < 0 ? clamp01((t + (T.end - T.cardOut)) / 0.3) : 1);
  const breathe = 1 + 0.015 * Math.sin(t * 5);
  return (
    <div style={{position: 'absolute', left: 60, width: 960, top: 1236, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: 'rgba(14,10,28,0.94)', border: '3px solid #3A2C6E', borderRadius: 26, boxShadow: '0 0 40px rgba(176,92,255,0.38)', padding: '24px 36px 28px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 54, lineHeight: '66px', color: BRAND.starlight, textTransform: 'uppercase'}}>How one tree became</div>
        <div style={{fontFamily: FONT.display, fontWeight: 900, fontSize: 76, lineHeight: '92px', textTransform: 'uppercase', backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: 'drop-shadow(0 0 14px rgba(176,92,255,0.6))'}}>20,000 needles.</div>
      </div>
    </div>
  );
};

const CAPS: Cap[] = [
  {at: T.reveal, until: T.sA[1] - 0.05, lines: ['On the top floor,', <Em>it got stuck.</Em>]},
  {at: T.sB[0] + 0.1, until: T.twist - 0.05, lines: ['His neighbor', <Em>couldn't open her door.</Em>]},
  {at: T.twist, until: T.sB[1] - 0.05, lines: ['He twisted the tree.', <Em>The needles flew.</Em>]},
  {at: T.sC[0] + 0.1, until: T.sC[1] - 0.05, lines: ['3 weeks later:', <Em>back down 4 floors.</Em>]},
  {at: T.sD[0] + 0.1, until: T.feb - 0.05, lines: ['Pickup day?', <Em>That was yesterday.</Em>]},
  {at: T.feb, until: T.sD[1] - 0.05, lines: ['It lay in the yard', <Em>until February.</Em>]},
  {at: T.sE[0] + 0.1, until: T.rcpt - 0.05, lines: ['Idea: a tree taxi.', <Em>Up in a bag, down in January.</Em>]},
  {at: T.rcpt, until: T.ask - 0.05, lines: ['€15 a tree.', <Em>10 flats = €150 a weekend.</Em>]},
];

export const Case4P1: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sC[0]) scene = <SceneB t={t} />;
  else if (t < T.sD[0]) scene = <SceneC t={t} />;
  else if (t < T.sE[0]) scene = <SceneD t={t} />;
  else if (t < T.cardOut) scene = <SceneE t={t} />;
  else scene = <SceneA t={t - T.end} />;
  const cuts = [T.sB[0], T.sC[0], T.sD[0], T.sE[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  let hud: React.ReactNode = null;
  if (t < T.sE[0] || t >= T.cardOut) {
    const tt = t >= T.cardOut ? t - T.end : t;
    const v = needlesAt(tt);
    const bumps = [T.reveal, T.twist, T.sC[1] - 0.25];
    const bump = Math.max(0, ...bumps.map((q) => 1 - Math.abs(tt - q - 0.12) / 0.2));
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <Counter value={v} bump={bump} label="NEEDLES" color={v >= 20000 ? C.coral : C.ink} op={op} />;
  } else if (t < T.card) {
    hud = <Counter value={0} bump={Math.max(0, 1 - Math.abs(t - T.sE[0] - 1.9) / 0.2)} label="NEEDLES" color={C.teal} sub="TREE TAXI" op={tw(t, T.sE[0] + 1.6, 0.3) * (1 - tw(t, T.card - 0.2, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 4" />
        {hud}
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="3 WEEKS LATER" y={300} />
        <Tag t={t} at={T.feb + 0.1} until={T.sD[1] - 0.1} text="FEBRUARY" y={300} />
        <BigHook t={t >= T.cardOut ? t - T.end : t} />
        <Captions t={t} caps={CAPS} />
        <EndCard t={t} at={T.card} out={T.cardOut} next={5} kicker="CASE 4 · YOUR CALL" lines={['Is this a business?', <span style={{color: C.gold}}>YES or NO?</span>]} />
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
