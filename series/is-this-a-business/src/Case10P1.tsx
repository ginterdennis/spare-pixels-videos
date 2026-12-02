import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c10p1.json';
import {backOut, BRAND, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, LOOK} from './theme';
import {JONAS, Person} from './Person';
import {Captions, Cap, Counter, Em, EndCard, LabelFont, SeriesPill, Tag} from './UI';
import {Note} from './Props';
import {rnd} from './Case4P1';

// Case 10 "Trash day" (US-first, 2 Dec 2026; a problem people anywhere know, <= 22 s per the 2 Dec report actions):
// Jonas has bin duty for the building this month and misses the truck. 10 apartments x 3 bags = 30 bags wait a week
// for the next pickup (story); by Thursday the raccoons find them; angry notes. Idea: Jonas takes out everyone's trash
// for $10 a month (fiction, his pitch); 10 apartments = $100 a month. Real comparison on the receipt: valet trash at US
// apartment complexes costs residents $25-$35 a month (Apartments.com blog; Property Manager Insider).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const SW = 900;          // sidewalk line (building base)
const CURB = 1010;       // curb
const ROAD = 1180;       // where the truck's wheels touch the road
const BAG = nc('#343A4E', '#2A2450');
const BAG_HI = nc('#5D6580', '#4A4080');
const BIN = nc('#3C7F6A', '#1E5C4E');

/** A tied trash bag. Origin = bottom centre. */
const Bag: React.FC<{x: number; y: number; s?: number; rot?: number; light?: boolean; rip?: number}> = ({x, y, s = 1, rot = 0, light = false, rip = 0}) => (
  <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
    <path d="M -54 0 Q -70 -58 -34 -94 L -16 -104 L -24 -128 L 0 -112 L 24 -128 L 16 -104 L 34 -94 Q 70 -58 54 0 Z" fill={light ? C.metal : BAG} stroke={C.ink} strokeWidth={OW / s} strokeLinejoin="round" />
    <path d="M -30 -70 Q -38 -40 -26 -16" stroke={light ? C.white : BAG_HI} strokeWidth={7 / s} fill="none" strokeLinecap="round" opacity={0.8} />
    {rip > 0 && <path d={`M 10 -60 L 26 -44 L 12 -30 L 30 -14`} stroke={C.ink} strokeWidth={6 / s} fill="none" opacity={rip} />}
  </g>
);

/** A wheelie bin, side view. Origin = bottom centre. lid = 0 closed .. 1 wide open (stuffed). */
const Bin: React.FC<{x: number; y: number; s?: number; lid?: number; stuffed?: number; check?: number}> = ({x, y, s = 1, lid = 0, stuffed = 0, check = 0}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    {stuffed > 0 && <g opacity={stuffed}><Bag x={-18} y={-176} s={0.62} rot={-12} /><Bag x={26} y={-170} s={0.58} rot={14} light /></g>}
    <path d="M -62 -180 L 62 -180 L 54 -12 L -54 -12 Z" fill={BIN} stroke={C.ink} strokeWidth={OW / s} strokeLinejoin="round" />
    <line x1={-44} y1={-140} x2={44} y2={-140} stroke={C.ink} strokeWidth={4 / s} opacity={0.5} />
    <g transform={`translate(66,-186) rotate(${lerp(0, 58, lid)})`}>
      <rect x={-136} y={-14} width={140} height={20} rx={6} fill={BIN} stroke={C.ink} strokeWidth={OW / s} />
    </g>
    <circle cx={44} cy={-10} r={16} fill={C.ink} />
    <circle cx={44} cy={-10} r={6} fill={C.metal} />
    {check > 0 && (
      <g transform={`translate(0,-280) scale(${check})`}>
        <circle r={36} fill={C.teal} stroke={C.ink} strokeWidth={5 / s} />
        <path d="M -16 2 L -4 14 L 18 -12" stroke={C.white} strokeWidth={9 / s} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </g>
    )}
  </g>
);

/** The garbage truck, side view, facing left. Origin = road under the front. */
const Truck: React.FC<{x: number; y: number; s?: number; t: number}> = ({x, y, s = 1, t}) => {
  const flash = Math.sin(t * 12) > 0 ? 1 : 0.25;
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      <rect x={150} y={-330} width={420} height={260} rx={20} fill={C.white} stroke={C.ink} strokeWidth={OW} />
      <rect x={150} y={-210} width={420} height={26} fill={C.teal} opacity={0.9} />
      <text x={360} y={-245} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={44} fill={C.ink} opacity={0.85}>TRASH</text>
      <path d="M 570 -320 L 640 -300 L 640 -90 L 570 -70 Z" fill={C.wallDark} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <path d="M 0 -70 L 0 -220 Q 0 -262 40 -262 L 150 -262 L 150 -70 Z" fill={C.white} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <rect x={18} y={-244} width={86} height={74} rx={8} fill={C.glass} stroke={C.ink} strokeWidth={4} />
      <rect x={60} y={-292} width={50} height={30} rx={8} fill={C.gold} opacity={flash} stroke={C.ink} strokeWidth={4} />
      <rect x={-10} y={-96} width={590} height={30} rx={8} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      {[80, 330, 480].map((cx) => (
        <g key={cx} transform={`translate(${cx},-40) rotate(${-t * 300})`}>
          <circle r={44} fill={C.ink} />
          <circle r={18} fill={C.metal} stroke={C.ink} strokeWidth={4} />
          <line x1={-18} y1={0} x2={18} y2={0} stroke={C.ink} strokeWidth={4} />
        </g>
      ))}
    </g>
  );
};

/** A raccoon, side view, facing right (face=1). Origin = ground under the middle. */
const Raccoon: React.FC<{x: number; y: number; s?: number; face?: 1 | -1; t: number; ph?: number}> = ({x, y, s = 1, face = 1, t, ph = 0}) => {
  const fur = nc('#8E909C', '#5A5478');
  const dig = Math.sin(t * 14 + ph);
  return (
    <g transform={`translate(${x},${y}) scale(${s * face},${s})`}>
      {/* tail with rings */}
      <g transform={`translate(-78,-50) rotate(${-30 + 10 * Math.sin(t * 6 + ph)})`}>
        {[0, 1, 2, 3, 4].map((i) => <ellipse key={i} cx={-18 - i * 22} cy={-6 - i * 8} rx={18} ry={16} fill={i % 2 ? C.ink : fur} stroke={C.ink} strokeWidth={4} />)}
      </g>
      <ellipse cx={0} cy={-56} rx={92} ry={54} fill={fur} stroke={C.ink} strokeWidth={OW / s} />
      {[-50, 40].map((lx, i) => <rect key={lx} x={lx} y={-26 - (i === 1 ? 8 * Math.max(0, dig) : 0)} width={22} height={28} rx={8} fill={C.ink} />)}
      <g transform={`translate(${84},${-78 + 8 * dig})`}>
        <path d="M -16 -40 L -4 -66 L 10 -40 Z" fill={fur} stroke={C.ink} strokeWidth={4} />
        <path d="M 14 -40 L 30 -64 L 38 -36 Z" fill={fur} stroke={C.ink} strokeWidth={4} />
        <ellipse cx={14} cy={0} rx={50} ry={40} fill={fur} stroke={C.ink} strokeWidth={OW / s} />
        <path d="M -24 -10 Q 14 -26 52 -10 L 52 8 Q 14 -4 -24 8 Z" fill={C.ink} />
        <circle cx={6} cy={-2} r={7} fill={C.white} />
        <circle cx={34} cy={-2} r={7} fill={C.white} />
        <ellipse cx={62} cy={14} rx={9} ry={7} fill={C.ink} />
      </g>
    </g>
  );
};

/** Trash bits that fly out of a torn bag. */
const BITS = ['can', 'peel', 'paper', 'box', 'can', 'paper', 'peel', 'box', 'paper', 'can', 'peel', 'paper'];
const Bit: React.FC<{kind: string; x: number; y: number; r: number}> = ({kind, x, y, r}) => {
  let el: React.ReactNode;
  if (kind === 'can') el = <rect x={-14} y={-22} width={28} height={44} rx={5} fill={C.coral} stroke={C.ink} strokeWidth={4} />;
  else if (kind === 'peel') el = <path d="M -24 6 Q 0 -30 24 6 Q 0 -10 -24 6 Z" fill={C.gold} stroke={C.ink} strokeWidth={4} />;
  else if (kind === 'box') el = <rect x={-26} y={-20} width={52} height={40} fill={C.wallDark} stroke={C.ink} strokeWidth={4} />;
  else el = <path d="M -24 -16 L 20 -22 L 26 16 L -18 22 Z" fill={C.white} stroke={C.ink} strokeWidth={4} />;
  return <g transform={`translate(${x},${y}) rotate(${r})`}>{el}</g>;
};

/** The building front, sidewalk, curb and road. */
const Street: React.FC<{t: number; night?: number; children?: React.ReactNode}> = ({t, night = 0, children}) => {
  const win = (x: number, y: number, lit: boolean, k: number) => (
    <g key={`${x}-${y}`}>
      <rect x={x} y={y} width={150} height={170} rx={6} fill={lit || night > 0.5 ? nc('#FFE7A0', '#2B2152') : C.glass} stroke={C.ink} strokeWidth={5} opacity={night > 0.5 && !lit && k % 2 ? 0.5 : 1} />
      <line x1={x + 75} y1={y} x2={x + 75} y2={y + 170} stroke={C.ink} strokeWidth={4} />
      <rect x={x - 12} y={y + 170} width={174} height={12} fill={C.metal} stroke={C.ink} strokeWidth={4} />
    </g>
  );
  return (
    <g>
      <rect x={-200} y={250} width={1480} height={SW - 250} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
      {Array.from({length: 11}, (_, r) => <line key={r} x1={-200} y1={300 + r * 60} x2={1280} y2={300 + r * 60} stroke={C.floorLine} strokeWidth={2} opacity={0.55} />)}
      {win(80, 300, true, 1)}{win(340, 300, false, 2)}{win(80, 560, false, 3)}{win(340, 560, true, 4)}
      {/* door + stoop on the right */}
      <rect x={760} y={520} width={210} height={SW - 520} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
      <rect x={784} y={548} width={162} height={110} rx={6} fill={C.glass} stroke={C.ink} strokeWidth={4} />
      <circle cx={940} cy={740} r={12} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      <rect x={-200} y={SW} width={1480} height={CURB - SW} fill={C.floor} />
      <line x1={-200} y1={SW} x2={1280} y2={SW} stroke={C.ink} strokeWidth={OW} />
      <rect x={-200} y={CURB} width={1480} height={16} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      <rect x={-200} y={CURB + 16} width={1480} height={1920 - CURB} fill={C.earth} />
      {[60, 300, 540, 780, 1020].map((x) => <rect key={x} x={x - 50} y={ROAD + 110} width={100} height={12} rx={6} fill={C.floorLine} />)}
      {children}
    </g>
  );
};

// ---------------------------------------------------------------- scene A: bin duty, the truck pulls away
const truckX = (t: number) => 600 - 330 * (t + 0.75);
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.07, tw(t, -0.7, T.reveal + 1.4, easeInOut));
  const zoom = lerp(1, 1.1, tw(t, T.reveal, 0.35, easeOut));
  const run = Math.min(t, T.reveal);
  const jx = 900 - 125 * (run + 0.75);
  const stopped = t >= T.reveal;
  const stamp = tw(t, T.reveal, 0.22, backOut);
  const shake = t > T.reveal && t < T.reveal + 0.45 ? Math.sin(t * 80) * 5 : 0;
  const s = 0.5;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(${540 + shake},860) scale(${push * zoom}) translate(-540,-860)`}>
        <Street t={t}>
          <Bin x={360} y={SW + 70} s={0.95} lid={0.85} stuffed={1} />
          <Bin x={225} y={SW + 70} s={0.95} lid={0.6} stuffed={1} />
          <Truck x={truckX(t)} y={ROAD + 36} s={0.74} t={t} />
          <Person x={jx} y={SW + 60} s={s} face={-1} walk={stopped ? null : t * 10} look={JONAS} expr={stopped ? 'annoyed' : 'shock'} pose={stopped ? 'shrug' : 'reach'} poseK={0.8} />
        </Street>
      </g>
      {stamp > 0 && (
        <g transform={`translate(520,470) rotate(-7) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2) * (1 - tw(t, T.reveal + 1.6, 0.3))}>
          <rect x={-210} y={-52} width={420} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
          <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={62} fill={C.coral}>MISSED IT!</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- the pile: 30 bags around the two bins
const PILE: {x: number; y: number; rot: number; light: boolean}[] = (() => {
  const out: {x: number; y: number; rot: number; light: boolean}[] = [];
  const rows = [8, 7, 6, 5, 3, 1];
  let i = 0;
  rows.forEach((n, r) => {
    for (let k = 0; k < n; k++) {
      const x = 570 + (k - (n - 1) / 2) * 92 + (rnd(i + 7) - 0.5) * 24;
      const y = SW + 96 - r * 64 + (rnd(i + 19) - 0.5) * 10;
      out.push({x, y, rot: (rnd(i + 31) - 0.5) * 34, light: rnd(i + 3) > 0.72});
      i++;
    }
  });
  return out;
})();
const bagsAt = (t: number) => (t < T.pile0 ? 2 : 2 + Math.round(28 * clamp01((t - T.pile0) / (T.pile1 - T.pile0))));

const zPile = (t: number) => lerp(1.55, 1.62, tw(t, T.sB[0], T.sC[1] - T.sB[0], easeInOut));
const PileScene: React.FC<{t: number; night?: number}> = ({t, night = 0}) => {
  const n = Math.min(30, bagsAt(t)) - 2;
  const z = zPile(t);
  const rip = night > 0 ? tw(t, T.sC[0] + 0.3, 0.8) : 0;
  return (
    <g transform={`translate(540,860) scale(${z}) translate(-570,-${SW - 40})`}>
      <Street t={t} night={night}>
        <Bin x={500} y={SW + 70} s={0.95} lid={1} stuffed={1} />
        <Bin x={640} y={SW + 70} s={0.95} lid={1} stuffed={1} />
        {PILE.slice(0, n).map((b, i) => {
          const drop = tw(t, T.pile0 + (i / 28) * (T.pile1 - T.pile0) - 0.12, 0.14, easeOut);
          return <Bag key={i} x={b.x} y={lerp(b.y - 90, b.y, drop)} s={0.62} rot={b.rot} light={b.light} rip={i % 3 === 0 ? rip : 0} />;
        })}
      </Street>
    </g>
  );
};

const SceneB: React.FC<{t: number}> = ({t}) => (
  <svg width={1080} height={1920} style={{position: 'absolute'}}>
    <PileScene t={t} />
  </svg>
);

// ---------------------------------------------------------------- scene C: night, the raccoons, the notes
const SceneC: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC[0];
  const notes = [
    {at: T.notes, x: 290, y: 470, rot: -8, text: 'WHOSE WEEK?!'},
    {at: T.notes + 0.22, x: 790, y: 560, rot: 7, text: 'IT SMELLS!!'},
  ];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <PileScene t={t} night={1} />
      <rect x={0} y={0} width={1080} height={1920} fill={C.shade} opacity={LOOK === 'neon' ? 0.55 : 0.5} />
      <circle cx={180} cy={420} r={70} fill={nc('#FFF6C8', BRAND.starlight)} opacity={0.95} />
      <g transform={`translate(540,860) scale(${zPile(t)}) translate(-570,-${SW - 40})`}>
        <Raccoon x={lerp(260, 400, tw(lt, 0, 0.6, easeOut))} y={SW + 118} s={0.72} t={t} />
        <Raccoon x={lerp(940, 780, tw(lt, 0.1, 0.6, easeOut))} y={SW + 122} s={0.66} face={-1} t={t} ph={1.3} />
        <Raccoon x={590} y={lerp(SW - 280, SW - 200, tw(lt, 0.2, 0.4, easeOut))} s={0.6} t={t} ph={2.1} />
        {BITS.map((k, i) => {
          const at = 0.25 + i * 0.12;
          const u = clamp01((lt - at) / 0.7);
          if (u <= 0) return null;
          const dir = rnd(i + 50) > 0.5 ? 1 : -1;
          const x = 570 + dir * (60 + 330 * rnd(i + 60)) * u;
          const y = SW - 60 - 260 * u * (1 - u) * 2 + 130 * u;
          return <Bit key={i} kind={k} x={x} y={Math.min(y, SW + 70 + 20 * rnd(i))} r={u * 400 * dir} />;
        })}
      </g>
      {notes.map((n, i) => {
        const k = tw(t, n.at - 0.12, 0.16, backOut);
        if (k <= 0) return null;
        return <Note key={i} x={n.x} y={n.y} text={n.text} rot={n.rot} k={lerp(1.8, 1.25, k)} size={34} />;
      })}
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: Jonas's fix, trash day done right
const SceneD: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sD[0], 0.5, easeOut));
  const u = tw(t, T.sD[0] + 0.2, T.rcpt - T.sD[0] - 0.1, (x) => x);
  const N = 5;
  const jx = lerp(980, 60, u);
  const tx = lerp(1300, 260, tw(t, T.rcpt - 0.4, 1.4, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${settle}) translate(-540,-860)`}>
        <Street t={t}>
          {Array.from({length: N}, (_, i) => {
            const bx = 860 - i * 175;
            const k = tw(u * N, i, 0.7, easeInOut);   // bin i rolls to the curb as Jonas passes
            return <Bin key={i} x={bx} y={lerp(SW + 40, CURB + 4, k)} s={0.78} lid={0} check={tw(u * N, i + 0.6, 0.3, backOut)} />;
          })}
          <Person x={jx} y={SW + 70} s={0.45} face={-1} walk={u < 1 ? t * 8 : null} look={JONAS} expr="happy" pose={u < 1 ? 'idle' : 'wave'} poseK={0.6} />
          <Truck x={tx} y={ROAD + 60} s={0.8} t={t} />
        </Street>
      </g>
      <rect x={0} y={0} width={1080} height={1920} fill={C.shade} opacity={(LOOK === 'neon' ? 2.4 : 1) * 0.16 * tw(t, T.rcpt, 0.3) * (1 - tw(t, T.ask, 0.3))} />
    </svg>
  );
};

/** Cost receipt (scene D). */
const Receipt: React.FC<{t: number}> = ({t}) => {
  if (!inS(t, [T.rcpt, T.ask + 0.25])) return null;
  const k = tw(t, T.rcpt, 0.4, backOut);
  const o = 1 - tw(t, T.ask - 0.1, 0.25);
  const row = (at: number, l: string, r: string, opts: {big?: boolean; color?: string} = {}) => {
    const rk = tw(t, at, 0.25, easeOut);
    return (
      <div style={{display: 'flex', justifyContent: 'space-between', opacity: rk, transform: `translateX(${lerp(-30, 0, rk)}px)`, fontFamily: FONT.mono, fontWeight: 700, fontSize: opts.big ? 46 : 36, lineHeight: opts.big ? '66px' : '56px', color: opts.color ?? C.ink}}>
        <span>{l}</span>
        <span>{r}</span>
      </div>
    );
  };
  return (
    <div style={{position: 'absolute', left: 100, top: 360, width: 850, opacity: o, transform: `translateY(${lerp(120, 0, k)}px) rotate(-1.5deg)`}}>
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 10, padding: '32px 44px 38px', boxShadow: nc(`10px 10px 0 ${C.ink}`, HARD_SHADOW)}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>TRASH, PER APARTMENT / MONTH</div>
        {row(T.pros, 'Valet trash (US)', '$25-35')}
        {row(T.charge, 'Jonas', '$10', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.pay - 0.1, 0.2)}} />
        {row(T.pay, '10 apartments', '$100', {big: true, color: C.coral})}
      </div>
    </div>
  );
};

/** The opening hook, big. */
const BigHook: React.FC<{t: number}> = ({t}) => {
  if (t >= T.reveal + 0.15) return null;
  const o = (1 - tw(t, T.reveal - 0.05, 0.18)) * (t < 0 ? clamp01((t + (T.end - T.cardOut)) / 0.3) : 1);
  const breathe = 1 + 0.015 * Math.sin(t * 5);
  return (
    <div style={{position: 'absolute', left: 40, width: 1000, top: 1236, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: nc(C.white, 'rgba(14,10,28,0.94)'), border: nc(`6px solid ${C.ink}`, '3px solid #3A2C6E'), borderRadius: 26, boxShadow: nc(`9px 9px 0 ${C.ink}`, '0 0 40px rgba(176,92,255,0.38)'), padding: '24px 30px 28px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: nc(FONT.sans, FONT.display), fontWeight: nc('900', '800') as any, fontSize: 54, lineHeight: '64px', color: nc(C.ink, BRAND.starlight), textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How trash day</div>
        <div style={{fontWeight: 900, fontSize: 72, lineHeight: '88px', whiteSpace: 'nowrap', textTransform: 'uppercase', ...(LOOK === 'neon' ? {fontFamily: FONT.display, backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'} : {fontFamily: FONT.sans, color: C.coral})}}>became 30 bags.</div>
      </div>
    </div>
  );
};

const CAPS: Cap[] = [
  {at: T.reveal, until: T.sA[1] - 0.05, lines: ['Trash duty this month.', <Em>He missed the truck.</Em>]},
  {at: T.sB[0] + 0.1, until: T.sB[1] - 0.05, lines: ['10 apartments, 30 bags.', <Em>Next pickup: 1 week.</Em>]},
  {at: T.sC[0] + 0.1, until: T.sC[1] - 0.05, lines: ['By Thursday:', <Em>raccoons.</Em>]},
  {at: T.sD[0] + 0.1, until: T.rcpt - 0.05, lines: ['Idea: Jonas takes out', <Em>everyone's trash.</Em>]},
  {at: T.rcpt, until: T.ask - 0.05, lines: ['$10 a month each.', <Em>10 apartments = $100.</Em>]},
];

export const Case10P1: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sC[0]) scene = <SceneB t={t} />;
  else if (t < T.sD[0]) scene = <SceneC t={t} />;
  else if (t < T.cardOut) scene = <SceneD t={t} />;
  else scene = <SceneA t={t - T.end} />;
  const cuts = [T.sB[0], T.sC[0], T.sD[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  const loopT = t >= T.cardOut ? t - T.end : t;
  let hud: React.ReactNode = null;
  if (t < T.sD[0] || t >= T.cardOut) {
    const v = bagsAt(Math.max(0, loopT));
    const bump = inS(t, [T.pile0, T.pile1 + 0.2]) ? 0.5 + 0.5 * Math.sin(t * 30) : 0;
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <Counter value={v} bump={bump} label="BAGS ON THE CURB" color={v >= 30 ? C.coral : C.ink} op={op} sub={t >= T.sC[0] && t < T.sD[0] ? '+ 3 RACCOONS' : undefined} />;
  } else if (t < T.card) {
    const v = Math.round(lerp(0, 100, tw(t, T.pay, 0.5, easeOut)));
    hud = <Counter value={v} prefix="$" bump={Math.max(0, 1 - Math.abs(t - T.pay - 0.5) / 0.2)} label="HIS PAY / MONTH" color={C.teal} op={tw(t, T.sD[0] + 0.2, 0.3) * (1 - tw(t, T.card - 0.2, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 10" />
        {hud}
        <Tag t={t} at={T.sB[0] + 0.15} until={T.sB[1] - 0.1} text="NEXT PICKUP: 7 DAYS" y={300} />
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="THURSDAY, 2 AM" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.rcpt - 0.1} text="TRASH DAY, 6 AM" y={300} />
        <BigHook t={loopT} />
        <Captions t={t} caps={CAPS} />
        <EndCard t={t} at={T.card} out={T.cardOut} next={11} kicker="CASE 10 · YOUR CALL" lines={['Is this a business?', <span style={{color: C.gold}}>YES or NO?</span>]} />
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
