import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c11p1.json';
import {backOut, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, BRAND, LOOK} from './theme';
import {JONAS, Look, Person} from './Person';
import {Captions, Cap, Em, EndCard, LabelFont, SeriesPill, Tag} from './UI';
import {Clock, Note} from './Props';
import {rnd} from './Case4P1';
import {NEIGHBOURS} from './Part1';

// Case 11 "Gift wrapping" (US-first, 3 Dec 2026; a problem people anywhere know, <= 22 s, payoff in the last 3 s):
// Jonas wraps his 12 presents: the paper is 2 inches too short, the tape runs out at 9:30 PM, at 11 PM every corner is
// a mess (3 hours = the US average: Consumer Reports poll, about 3 hours of wrapping a season), and all 10 apartments
// have the same pile. Idea: a Sunday wrapping table in the lobby, $4 a present (fiction, his pitch); US stores charge
// about $4-$10 a gift (GOBankingRates 2023). 10 apartments x 12 presents = 120 gifts = $480.
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const CARD = nc('#D3A774', '#4A3C70');      // bare cardboard
const CARD_D = nc('#B88A57', '#3A2E5C');
const TAPE = nc('#F4EFE2', '#CFC6FF');
const LAMP = nc('#FFE7A0', '#2B2152');      // a lit window at night
const PAPERS = ['url(#gpA)', 'url(#gpB)', 'url(#gpC)', 'url(#gpD)'];

/** Gift-paper patterns (put once in every <svg> that draws presents). */
const GiftDefs: React.FC = () => (
  <defs>
    <pattern id="gpA" width={40} height={40} patternUnits="userSpaceOnUse">
      <rect width={40} height={40} fill={C.coral} />
      <circle cx={10} cy={10} r={5} fill={C.white} />
      <circle cx={30} cy={30} r={5} fill={C.white} />
    </pattern>
    <pattern id="gpB" width={36} height={36} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width={36} height={36} fill={C.teal} />
      <rect width={12} height={36} fill={C.tealLight} />
    </pattern>
    <pattern id="gpC" width={44} height={44} patternUnits="userSpaceOnUse">
      <rect width={44} height={44} fill={C.navy} />
      <path d="M 22 9 L 25 19 L 35 22 L 25 25 L 22 35 L 19 25 L 9 22 L 19 19 Z" fill={C.gold} />
    </pattern>
    <pattern id="gpD" width={30} height={30} patternUnits="userSpaceOnUse" patternTransform="rotate(-30)">
      <rect width={30} height={30} fill={C.lilac} />
      <rect width={30} height={9} fill={C.white} opacity={0.75} />
    </pattern>
  </defs>
);

/** A present in 3/4 view. Origin = bottom centre of the front face. paper = null: bare cardboard.
 *  cover = [left, right] px of paper pulled over the front + top from each side (the wrap in progress). */
const Box: React.FC<{x: number; y: number; w: number; h: number; d?: number; paper?: string | null; cover?: [number, number]; ribbon?: number; bow?: number; sw?: number; rot?: number}> = ({x, y, w, h, d, paper = null, cover, ribbon = 0, bow = 0, sw = OW, rot = 0}) => {
  const dd = d ?? w * 0.24;
  const dy = dd * 0.6;
  const x0 = x - w / 2, x1 = x + w / 2, yt = y - h;
  const front = `M ${x0} ${yt} H ${x1} V ${y} H ${x0} Z`;
  const top = `M ${x0} ${yt} L ${x0 + dd} ${yt - dy} L ${x1 + dd} ${yt - dy} L ${x1} ${yt} Z`;
  const side = `M ${x1} ${yt} L ${x1 + dd} ${yt - dy} L ${x1 + dd} ${y - dy} L ${x1} ${y} Z`;
  const full = paper && !cover;
  const base = full ? paper : CARD;
  const [l, r] = cover ?? [0, 0];
  const topPart = (a: number, b: number) => `M ${x0 + a} ${yt} L ${x0 + a + dd} ${yt - dy} L ${x0 + b + dd} ${yt - dy} L ${x0 + b} ${yt} Z`;
  const cx = x + dd / 2, cy = yt - dy / 2;   // centre of the top face
  const rw = w * 0.1;
  return (
    <g transform={rot ? `rotate(${rot},${x},${y})` : undefined}>
      <path d={side} fill={base} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <path d={side} fill={C.shade} opacity={0.2} />
      <path d={front} fill={base} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <path d={top} fill={base} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <path d={top} fill={C.white} opacity={0.12} />
      {!full && !cover && <line x1={x0 + dd / 2} y1={yt - dy / 2} x2={x1 + dd / 2} y2={yt - dy / 2} stroke={CARD_D} strokeWidth={sw * 0.7} />}
      {cover && paper && (
        <g>
          {l > 0 && <path d={`M ${x0} ${yt} H ${x0 + l} V ${y} H ${x0} Z`} fill={paper} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />}
          {l > 0 && <path d={topPart(0, l)} fill={paper} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />}
          {r > 0 && <path d={side} fill={paper} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />}
          {r > 0 && <path d={side} fill={C.shade} opacity={0.2} />}
          {r > 0 && <path d={`M ${x1 - r} ${yt} H ${x1} V ${y} H ${x1 - r} Z`} fill={paper} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />}
          {r > 0 && <path d={topPart(w - r, w)} fill={paper} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />}
        </g>
      )}
      {ribbon > 0 && (
        <g opacity={ribbon}>
          <rect x={cx - dd / 2 - rw / 2} y={yt} width={rw} height={h} fill={C.gold} stroke={C.ink} strokeWidth={sw * 0.6} />
          <path d={`M ${x - rw / 2} ${yt} L ${x - rw / 2 + dd} ${yt - dy} L ${x + rw / 2 + dd} ${yt - dy} L ${x + rw / 2} ${yt} Z`} fill={C.gold} stroke={C.ink} strokeWidth={sw * 0.6} strokeLinejoin="round" />
        </g>
      )}
      {bow > 0 && (
        <g transform={`translate(${cx},${cy}) scale(${bow * w / 200})`}>
          <ellipse cx={-30} cy={-14} rx={32} ry={18} transform="rotate(-24,-30,-14)" fill={C.gold} stroke={C.ink} strokeWidth={sw * 200 / w * 0.8} />
          <ellipse cx={30} cy={-14} rx={32} ry={18} transform="rotate(24,30,-14)" fill={C.gold} stroke={C.ink} strokeWidth={sw * 200 / w * 0.8} />
          <circle cx={0} cy={-6} r={12} fill={C.goldDark} stroke={C.ink} strokeWidth={sw * 200 / w * 0.8} />
        </g>
      )}
    </g>
  );
};

/** Counter in "3h 05m" form (same style as the series' Counter). */
const fmtTime = (m: number) => {
  const mm = Math.max(0, Math.round(m));
  return `${Math.floor(mm / 60)}h ${String(mm % 60).padStart(2, '0')}m`;
};
/** Counter top right on a small card (it stays readable over night skies and dark windows). */
const PlateCounter: React.FC<{label: string; text: string; bump: number; op: number; color: string; sub?: string}> = ({label, text, bump, op, color, sub}) => (
  <div style={{position: 'absolute', right: 52, top: 186, textAlign: 'right', opacity: op, background: C.white, border: `5px solid ${C.ink}`, borderRadius: 16, boxShadow: `6px 6px 0 ${C.ink}`, padding: '8px 18px 4px'}}>
    <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 26, color: C.ink, letterSpacing: 2}}>{label}</div>
    <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 72, lineHeight: '84px', color, letterSpacing: '-0.03em', transform: `scale(${1 + 0.12 * bump})`, transformOrigin: '100% 50%', fontVariantNumeric: 'tabular-nums'}}>{text}</div>
    {sub && <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 24, color: C.coral, marginBottom: 6, letterSpacing: 1}}>{sub}</div>}
  </div>
);

/** Minutes of wrapping at time t (the running number; 8 PM + this = the wall clock). */
const KF: [number, number][] = [[-0.33, 0], [T.reveal, 40], [T.sA[1], 55], [T.tapeOut, 90], [T.sB[1], 100], [T.corner, 170], [T.c180, 180]];
const litAt = (t: number) => (t < T.wins0 ? 0 : Math.min(9, 1 + Math.floor(((t - T.wins0) / (T.wins1 - T.wins0)) * 9)));
const minutesAt = (t: number) => {
  if (t >= T.sD[0]) return 180 + 180 * litAt(t);
  if (t <= KF[0][0]) return 0;
  for (let i = 1; i < KF.length; i++) {
    if (t <= KF[i][0]) return lerp(KF[i - 1][1], KF[i][1], (t - KF[i - 1][0]) / (KF[i][0] - KF[i - 1][0]));
  }
  return 180;
};

/** A small "to/from" gift tag on a string. */
const GiftTag: React.FC<{x: number; y: number; rot?: number}> = ({x, y, rot = 0}) => (
  <g transform={`translate(${x},${y}) rotate(${rot})`}>
    <path d="M 0 0 Q 10 -16 24 -22" stroke={C.coral} strokeWidth={3} fill="none" />
    <path d="M -22 0 L 14 0 L 24 12 L 14 24 L -22 24 Z" fill={C.white} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
    <circle cx={12} cy={12} r={3} fill={C.ink} />
  </g>
);

// ---------------------------------------------------------------- scene A: the living room, the first present
const BOX = {x: 590, y: 905, w: 250, h: 160, d: 60};
const GAP = 40;  // the 2 inches
const flapAt = (t: number) => lerp(0.12, 1, tw(t, -0.8, T.reveal + 0.8, (x) => 1 - (1 - x) * (1 - x))) * (BOX.w / 2 - GAP / 2);
const PILE11: {x: number; y: number; w: number; h: number}[] = [
  {x: 690, y: 1205, w: 120, h: 88}, {x: 822, y: 1205, w: 128, h: 100}, {x: 950, y: 1205, w: 112, h: 78}, {x: 1066, y: 1205, w: 100, h: 96},
  {x: 724, y: 1112, w: 104, h: 64}, {x: 846, y: 1100, w: 112, h: 74}, {x: 960, y: 1122, w: 96, h: 58}, {x: 1060, y: 1104, w: 80, h: 56},
  {x: 784, y: 1040, w: 88, h: 60}, {x: 892, y: 1020, w: 84, h: 56}, {x: 990, y: 1058, w: 70, h: 48},
];

const Room: React.FC<{t: number; clockMin: number; night?: number; children?: React.ReactNode}> = ({clockMin, night = 0, children}) => (
  <g>
    <rect x={-300} y={-200} width={1680} height={1350} fill={C.wall} />
    <rect x={560} y={380} width={250} height={220} rx={8} fill={C.navy} stroke={C.ink} strokeWidth={OW} />
    {[[600, 420], [690, 470], [760, 410], [630, 540], [740, 560]].map(([sx, sy], i) => <circle key={i} cx={sx} cy={sy} r={4} fill={C.white} opacity={0.85} />)}
    <circle cx={720} cy={440} r={26} fill={nc('#FFF6C8', BRAND.starlight)} />
    <circle cx={732} cy={432} r={22} fill={C.navy} />
    <line x1={685} y1={380} x2={685} y2={600} stroke={C.ink} strokeWidth={5} />
    <rect x={548} y={600} width={274} height={14} fill={C.metal} stroke={C.ink} strokeWidth={4} />
    <Clock x={905} y={470} r={64} minutes={clockMin} />
    {night > 0 && <rect x={-300} y={-200} width={1680} height={1350} fill={C.shade} opacity={0.24 * night} />}
    <rect x={-300} y={1150} width={1680} height={900} fill={C.floor} />
    <line x1={-300} y1={1150} x2={1380} y2={1150} stroke={C.ink} strokeWidth={OW} />
    {[1215, 1300, 1420, 1580].map((ly) => <line key={ly} x1={-300} y1={ly} x2={1380} y2={ly} stroke={C.floorLine} strokeWidth={3} />)}
    {children}
  </g>
);

const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.07, 1.15, tw(t, -0.7, T.reveal + 0.7, easeInOut));
  const zk = tw(t, T.reveal, 0.4, easeOut);
  const z = lerp(1, 1.75, zk);
  const fx = lerp(540, 600, zk), fy = lerp(860, 810, zk);
  const shake = t > T.reveal && t < T.reveal + 0.45 ? Math.sin(t * 80) * 5 : 0;
  const stopped = t >= T.reveal;
  const fl = flapAt(t);
  const tug = stopped ? 6 * Math.max(0, Math.sin((t - T.reveal) * 9)) * (1 - tw(t, T.reveal, 1.2)) : 0;
  const stamp = tw(t, T.reveal, 0.22, backOut);
  const dim = tw(t, T.reveal + 0.25, 0.3, easeOut);
  const gx0 = BOX.x - GAP / 2 - tug, gx1 = BOX.x + GAP / 2 + tug;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <GiftDefs />
      <g transform={`translate(${540 + shake},860) scale(${push * z}) translate(${-fx},${-fy})`}>
        <Room t={t} clockMin={-60 + minutesAt(t)}>
          {/* table */}
          <rect x={390} y={930} width={26} height={220} fill={CARD_D} stroke={C.ink} strokeWidth={OW} />
          <rect x={960} y={930} width={26} height={220} fill={CARD_D} stroke={C.ink} strokeWidth={OW} />
          <rect x={360} y={905} width={660} height={30} rx={6} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
          {/* the sheet under the box and the roll */}
          <rect x={440} y={897} width={350} height={10} fill="url(#gpA)" stroke={C.ink} strokeWidth={3} />
          <g>
            <rect x={790} y={852} width={190} height={52} fill="url(#gpA)" stroke={C.ink} strokeWidth={OW} />
            <ellipse cx={980} cy={878} rx={12} ry={26} fill={C.coral} stroke={C.ink} strokeWidth={OW} />
            <ellipse cx={980} cy={878} rx={5} ry={10} fill={CARD} />
          </g>
          {/* scissors */}
          <g transform="translate(870,903) rotate(-6)">
            <circle cx={-34} cy={-8} r={11} fill="none" stroke={C.coral} strokeWidth={6} />
            <circle cx={-34} cy={8} r={11} fill="none" stroke={C.coral} strokeWidth={6} />
            <path d="M -24 -4 L 40 6 M -24 4 L 40 -6" stroke={C.metal} strokeWidth={6} strokeLinecap="round" />
          </g>
          <Box x={BOX.x} y={BOX.y} w={BOX.w} h={BOX.h} d={BOX.d} paper="url(#gpA)" cover={[fl - tug, fl - tug]} />
          {/* the 2 inches */}
          {dim > 0 && (
            <g opacity={dim}>
              <line x1={gx0} y1={BOX.y - BOX.h / 2} x2={gx1} y2={BOX.y - BOX.h / 2} stroke={C.coral} strokeWidth={4} />
              <line x1={gx0} y1={BOX.y - BOX.h / 2 - 12} x2={gx0} y2={BOX.y - BOX.h / 2 + 12} stroke={C.coral} strokeWidth={4} />
              <line x1={gx1} y1={BOX.y - BOX.h / 2 - 12} x2={gx1} y2={BOX.y - BOX.h / 2 + 12} stroke={C.coral} strokeWidth={4} />
              <g transform={`translate(${BOX.x},${BOX.y + 34})`}>
                <rect x={-46} y={-18} width={92} height={34} rx={10} fill={C.white} stroke={C.coral} strokeWidth={4} />
                <text x={0} y={9} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={22} fill={C.coral}>2 IN.</text>
              </g>
            </g>
          )}
          <Person x={250} y={1150} s={0.95} face={1} look={JONAS} pose={stopped ? 'shrug' : 'reach'} poseK={0.5 + 0.12 * Math.sin(t * 10)} expr={stopped ? 'annoyed' : 'neutral'} />
          {PILE11.map((b, i) => <Box key={i} x={b.x} y={b.y} w={b.w} h={b.h} sw={5} />)}
          {PILE11.filter((_, i) => i % 3 === 1).map((b, i) => <GiftTag key={`g${i}`} x={b.x - b.w * 0.2} y={b.y - b.h * 0.55} rot={-12 + i * 9} />)}
        </Room>
      </g>
      {stamp > 0 && (
        <g transform={`translate(540,500) rotate(-7) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2) * (1 - tw(t, T.reveal + 1.7, 0.3))}>
          <rect x={-300} y={-52} width={600} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
          <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={60} fill={C.coral}>2 INCHES SHORT!</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: the tape runs out (close-up)
const PULL = 0.62;
const SceneB: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sB[0];
  const z = lerp(1.1, 1.0, tw(lt, 0, 0.6, easeOut));
  const left = clamp01((t - T.sB[0]) / (T.tapeOut - T.sB[0]));
  const R = lerp(150, 52, left);
  const out = t >= T.tapeOut;
  const p = out ? 0.2 + 0.1 * Math.sin((t - T.tapeOut) * 6) : (Math.max(0, lt - 0.05) / PULL) % 1;
  const pullK = out ? 0.15 : p < 0.6 ? easeOut(p / 0.6) : 1 - easeInOut((p - 0.6) / 0.4);
  const cut = [830, 892];
  const hx = lerp(cut[0] + 30, 990, pullK), hy = lerp(cut[1] - 10, 640, pullK);
  const strip = !out && p < 0.6;
  const RC = [480, 860];
  const stamp = tw(t, T.tapeOut, 0.22, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <GiftDefs />
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <rect x={-100} y={-100} width={1280} height={800} fill={C.wall} />
        {/* the presents still to go (bare) and the done ones */}
        {[[150, 700, 130, 90], [280, 700, 110, 110], [400, 700, 120, 80], [200, 610, 120, 70], [330, 590, 104, 80], [440, 620, 90, 60], [250, 540, 90, 60], [370, 510, 80, 64], [310, 450, 70, 50]].map(([x, y, w, h], i) => (
          <Box key={i} x={x} y={y} w={w} h={h} sw={5} />
        ))}
        {[[720, 700, 140, 90, 'url(#gpA)'], [880, 700, 120, 110, 'url(#gpB)'], [800, 590, 110, 70, 'url(#gpC)']].map(([x, y, w, h, pp], i) => (
          <Box key={`d${i}`} x={x as number} y={y as number} w={w as number} h={h as number} paper={pp as string} ribbon={1} bow={1} sw={5} />
        ))}
        {/* table top */}
        <rect x={-100} y={700} width={1280} height={1300} fill={C.wallDark} />
        <line x1={-100} y1={700} x2={1180} y2={700} stroke={C.ink} strokeWidth={OW} />
        {[800, 940, 1120].map((ly) => <line key={ly} x1={-100} y1={ly} x2={1180} y2={ly} stroke={C.floorLine} strokeWidth={3} opacity={0.6} />)}
        {/* paper scraps */}
        {[[160, 1110, 20, 'url(#gpA)'], [860, 1150, -14, 'url(#gpB)'], [300, 1190, 8, 'url(#gpC)']].map(([x, y, r, pp], i) => (
          <path key={i} d="M -60 -20 L 50 -34 L 64 22 L -40 30 Z" transform={`translate(${x},${y}) rotate(${r})`} fill={pp as string} stroke={C.ink} strokeWidth={4} />
        ))}
        {/* dispenser */}
        <path d="M 290 1060 L 290 860 A 190 190 0 0 1 670 860 L 820 884 Q 850 890 852 920 L 860 1060 Z" fill={C.coral} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
        <rect x={270} y={1050} width={610} height={34} rx={14} fill={nc('#C9503F', '#B03A9A')} stroke={C.ink} strokeWidth={OW} />
        {/* roll */}
        <circle cx={RC[0]} cy={RC[1]} r={R} fill={TAPE} stroke={C.ink} strokeWidth={OW} />
        {R > 70 && <circle cx={RC[0]} cy={RC[1]} r={R - 16} fill="none" stroke={C.ink} strokeWidth={2} opacity={0.25} />}
        <circle cx={RC[0]} cy={RC[1]} r={50} fill={CARD} stroke={C.ink} strokeWidth={OW} />
        <circle cx={RC[0]} cy={RC[1]} r={22} fill={C.metal} stroke={C.ink} strokeWidth={5} />
        {/* tape from the roll to the cutter */}
        {!out && <line x1={RC[0] + R * 0.35} y1={RC[1] - R * 0.94} x2={cut[0]} y2={cut[1]} stroke={TAPE} strokeWidth={12} />}
        {!out && <line x1={RC[0] + R * 0.35} y1={RC[1] - R * 0.94} x2={cut[0]} y2={cut[1]} stroke={C.ink} strokeWidth={2} opacity={0.5} />}
        {out && <path d={`M ${RC[0] + 30} ${RC[1] - 42} q 40 -10 54 ${20 + 8 * Math.sin(t * 9)}`} stroke={TAPE} strokeWidth={12} fill="none" />}
        {/* cutter */}
        <path d={`M ${cut[0] - 14} ${cut[1] + 6} l 6 -12 l 6 10 l 6 -12 l 6 10 l 6 -12 l 6 10 l 8 4 L ${cut[0] + 30} ${cut[1] + 16} L ${cut[0] - 14} ${cut[1] + 16} Z`} fill={C.metal} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
        {/* the strip being pulled */}
        {strip && (
          <g>
            <line x1={cut[0]} y1={cut[1]} x2={hx} y2={hy} stroke={TAPE} strokeWidth={30} opacity={0.9} />
            <line x1={cut[0]} y1={cut[1]} x2={hx} y2={hy} stroke={C.ink} strokeWidth={3} opacity={0.35} />
          </g>
        )}
        {/* Jonas's hand */}
        <line x1={1180} y1={lerp(820, 700, pullK)} x2={hx + 20} y2={hy + 6} stroke={C.ink} strokeWidth={58} strokeLinecap="round" />
        <line x1={1180} y1={lerp(820, 700, pullK)} x2={hx + 20} y2={hy + 6} stroke={C.gold} strokeWidth={46} strokeLinecap="round" />
        <circle cx={hx} cy={hy} r={30} fill={C.skin} stroke={C.ink} strokeWidth={OW} />
      </g>
      {stamp > 0 && (
        <g transform={`translate(560,640) rotate(-6) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2)}>
          <rect x={-250} y={-52} width={500} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
          <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={60} fill={C.coral}>OUT OF TAPE!</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: 11 PM, every corner looks like this
const UGLY = {x: 650, y: 1165, w: 380, h: 250, d: 92};
const UglyPresent: React.FC<{t: number}> = ({t}) => {
  const {x, y, w, h, d} = UGLY;
  const dy = d * 0.6, x0 = x - w / 2, x1 = x + w / 2, yt = y - h;
  const wob = 2 * Math.sin(t * 7);
  return (
    <g>
      <Box x={x} y={y} w={w} h={h} d={d} paper="url(#gpA)" />
      {/* the patch where the paper ran short */}
      <path d={`M ${x + 30} ${yt + 70} L ${x1 - 8} ${yt + 52} L ${x1 - 4} ${y - 20} L ${x + 50} ${y - 34} Z`} fill="url(#gpB)" stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      {/* still a bare strip at the bottom */}
      <path d={`M ${x0} ${y - 30} L ${x - 40} ${y - 22} L ${x - 30} ${y} L ${x0} ${y} Z`} fill={CARD} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
      {/* crumple lines */}
      {[[x0 + 30, yt + 40], [x - 90, yt + 120], [x + 70, yt + 150]].map(([cx, cy], i) => (
        <path key={i} d={`M ${cx} ${cy} l 22 14 l -10 18 l 26 10 l -8 20`} stroke={C.ink} strokeWidth={4} fill="none" opacity={0.55} strokeLinejoin="round" />
      ))}
      {/* bunched "ears" at the corners */}
      <path d={`M ${x0 + 4} ${yt + 6} L ${x0 - 46} ${yt - 40 + wob} L ${x0 - 8} ${yt - 30} L ${x0 - 30} ${yt - 78 + wob} L ${x0 + 30} ${yt - 20} Z`} fill="url(#gpA)" stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <path d={`M ${x1 + d - 6} ${yt - dy + 4} L ${x1 + d + 44} ${yt - dy - 50 - wob} L ${x1 + d + 10} ${yt - dy - 36} L ${x1 + d + 24} ${yt - dy - 88 - wob} L ${x1 + d - 34} ${yt - dy - 20} Z`} fill="url(#gpA)" stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <path d={`M ${x1 + d - 4} ${y - dy - 4} L ${x1 + d + 40} ${y - dy + 22} L ${x1 + d + 6} ${y - dy + 20} Z`} fill="url(#gpB)" stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
      {/* tape from before it ran out, every which way */}
      {[[x0 + 60, yt + 20, -30], [x - 10, yt + 60, 50], [x + 120, yt + 40, -12], [x0 + 40, y - 70, 70], [x + 30, y - 40, -40], [x1 - 30, yt + 150, 25]].map(([tx, ty, r], i) => (
        <rect key={i} x={-40} y={-11} width={80} height={22} transform={`translate(${tx},${ty}) rotate(${r})`} fill={TAPE} stroke={C.ink} strokeWidth={3} opacity={0.88} />
      ))}
    </g>
  );
};

const SceneC: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC[0];
  const zk = tw(t, T.corner - 0.15, 0.55, easeInOut);
  const z = lerp(1.0, 1.4, zk) * lerp(1.08, 1, tw(lt, 0, 0.6, easeOut));
  const fx = lerp(540, 610, zk), fy = lerp(860, 950, zk);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <GiftDefs />
      <g transform={`translate(540,860) scale(${z}) translate(${-fx},${-fy})`}>
        <Room t={t} clockMin={-60 + minutesAt(t)} night={1}>
          {/* scraps and the empty tape core */}
          {[[120, 1250, 30, 'url(#gpA)'], [420, 1230, -20, 'url(#gpB)'], [980, 1240, 12, 'url(#gpC)'], [880, 1300, -34, 'url(#gpD)'], [260, 1320, 8, 'url(#gpA)']].map(([x, y, r, pp], i) => (
            <path key={i} d="M -50 -16 L 40 -30 L 54 18 L -34 26 Z" transform={`translate(${x},${y}) rotate(${r})`} fill={pp as string} stroke={C.ink} strokeWidth={4} />
          ))}
          <g transform="translate(372,1200)">
            <circle r={34} fill={CARD} stroke={C.ink} strokeWidth={5} />
            <circle r={20} fill={C.floor} stroke={C.ink} strokeWidth={4} />
          </g>
          <Box x={196} y={1172} w={150} h={150} d={34} sw={5} />
          <Person x={200} y={1165} s={0.86} face={1} look={JONAS} sit expr="tired" pose="idle" blink={lt % 2.2 > 2.05} />
          <UglyPresent t={t} />
        </Room>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: every apartment, same pile
const WIN_ORDER = [8, 3, 5, 1, 9, 6, 2, 7, 4];   // apartment indexes 1..9 light up in this order (0 = Jonas, 4A)
const MiniFolk: React.FC<{x: number; y: number; look: Look; t: number; ph: number}> = ({x, y, look, t, ph}) => {
  const arm = Math.sin(t * 9 + ph) * 14;
  return (
    <g transform={`translate(${x},${y})`}>
      <rect x={-26} y={-56} width={52} height={60} rx={18} fill={look.hoodie} stroke={C.ink} strokeWidth={4} />
      <line x1={14} y1={-36} x2={54} y2={-30 + arm} stroke={C.ink} strokeWidth={16} strokeLinecap="round" />
      <line x1={14} y1={-36} x2={54} y2={-30 + arm} stroke={look.hoodie} strokeWidth={10} strokeLinecap="round" />
      <circle cx={0} cy={-80} r={24} fill={look.skin} stroke={C.ink} strokeWidth={4} />
      <path d="M -24 -84 Q -20 -112 4 -106 Q 24 -104 24 -86 Q 6 -96 -24 -84 Z" fill={look.hair} stroke={C.ink} strokeWidth={3} />
    </g>
  );
};
const SceneD: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD[0];
  const z = lerp(1.12, 1.0, tw(lt, 0, 0.7, easeOut));
  const lit = litAt(t);
  const cols = [180, 640];
  const looks: Look[] = [JONAS, ...NEIGHBOURS.map((n) => n.look)];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <GiftDefs />
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <rect x={-100} y={-100} width={1280} height={1400} fill={C.navy} />
        {Array.from({length: 18}, (_, i) => <circle key={i} cx={40 + rnd(i + 3) * 1000} cy={120 + rnd(i + 40) * 240} r={3 + 2 * rnd(i + 9)} fill={C.white} opacity={0.5 + 0.4 * Math.sin(t * 3 + i)} />)}
        <circle cx={950} cy={330} r={46} fill={nc('#FFF6C8', BRAND.starlight)} />
        <circle cx={968} cy={318} r={40} fill={C.navy} />
        {/* the building */}
        <rect x={110} y={360} width={860} height={840} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
        <rect x={90} y={340} width={900} height={30} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 5}, (_, r) => cols.map((cx, c) => {
          const apt = r * 2 + c;                       // 0 = 4A (Jonas), top left
          const y = 400 + r * 160;
          const order = apt === 0 ? -1 : WIN_ORDER.indexOf(apt);
          const on = apt === 0 || order < lit;
          const pk = apt === 0 ? 1 : tw(t, T.wins0 + (order / 9) * (T.wins1 - T.wins0), 0.2, backOut);
          return (
            <g key={apt}>
              <rect x={cx} y={y} width={260} height={124} rx={6} fill={on ? LAMP : C.ink} stroke={C.ink} strokeWidth={5} />
              {on && (
                <g transform={`translate(${cx + 130},${y + 124}) scale(${clamp01(pk) * 0.2 + 0.8}) translate(${-cx - 130},${-y - 124})`} opacity={clamp01(pk * 2)}>
                  <clipPath id={`w${apt}`}><rect x={cx + 3} y={y + 3} width={254} height={118} /></clipPath>
                  <g clipPath={`url(#w${apt})`}>
                    <MiniFolk x={cx + 70} y={y + 124} look={looks[apt]} t={t} ph={apt} />
                    <Box x={cx + 160} y={y + 124} w={60} h={42} sw={3} paper={apt % 2 ? 'url(#gpB)' : 'url(#gpA)'} cover={[18, 18]} />
                    <Box x={cx + 214} y={y + 124} w={52} h={58} sw={3} />
                    <Box x={cx + 196} y={y + 70} w={44} h={30} sw={3} />
                  </g>
                </g>
              )}
              <rect x={cx - 10} y={y + 124} width={280} height={12} fill={C.metal} stroke={C.ink} strokeWidth={4} />
              {apt === 0 && <rect x={cx - 6} y={y - 6} width={272} height={136} rx={10} fill="none" stroke={C.gold} strokeWidth={8} />}
            </g>
          );
        }))}
        <rect x={488} y={1060} width={104} height={140} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        <rect x={-100} y={1200} width={1280} height={90} fill={C.floor} />
        <line x1={-100} y1={1200} x2={1180} y2={1200} stroke={C.ink} strokeWidth={OW} />
        <rect x={-100} y={1290} width={1280} height={700} fill={C.earth} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: Sunday, the lobby wrapping table
const WRAP_P = 0.62;
const doneAt = (t: number) => Math.max(0, Math.floor((t - T.sE[0] - 0.25) / WRAP_P));
const QUEUE: Look[] = [NEIGHBOURS[0].look, NEIGHBOURS[3].look, NEIGHBOURS[5].look];
const SceneE: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sE[0];
  const settle = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const n = doneAt(t);
  const p = lt < 0.25 ? 0 : ((lt - 0.25) / WRAP_P) % 1;
  const cov = tw(p, 0.05, 0.45, easeOut);
  const bow = tw(p, 0.55, 0.15, backOut);
  const slide = tw(p, 0.78, 0.22, easeInOut);
  const bw = 190, bx = 540 + slide * 160;
  const pile = Math.min(n, 10);
  const PSLOT = [[600, 1235], [720, 1235], [840, 1235], [960, 1235], [660, 1160], [780, 1160], [900, 1160], [720, 1088], [840, 1088], [780, 1018]];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <GiftDefs />
      <g transform={`translate(540,860) scale(${settle}) translate(-540,-860)`}>
        <rect x={-100} y={-100} width={1280} height={1250} fill={C.wall} />
        {/* mailboxes */}
        <rect x={70} y={420} width={210} height={300} rx={8} fill={C.metal} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 10}, (_, i) => <rect key={i} x={84 + (i % 2) * 98} y={432 + Math.floor(i / 2) * 56} width={86} height={46} rx={5} fill={C.white} stroke={C.ink} strokeWidth={4} />)}
        {/* entrance door */}
        <rect x={830} y={560} width={190} height={590} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        <rect x={858} y={596} width={134} height={300} rx={8} fill={C.glass} stroke={C.ink} strokeWidth={5} />
        {/* sign */}
        <Note x={540} y={560} text="Gift wrap: $4" rot={-4} k={1.35} size={34} />
        {/* floor */}
        <rect x={-100} y={1150} width={1280} height={900} fill={C.floor} />
        <line x1={-100} y1={1150} x2={1180} y2={1150} stroke={C.ink} strokeWidth={OW} />
        {[1215, 1300, 1420].map((ly) => <line key={ly} x1={-100} y1={ly} x2={1180} y2={ly} stroke={C.floorLine} strokeWidth={3} />)}
        <Person x={240} y={1150} s={0.95} face={1} look={JONAS} pose="reach" poseK={0.5 + 0.14 * Math.sin(t * 16)} expr="happy" />
        {/* table with a cloth */}
        <rect x={330} y={905} width={480} height={30} rx={6} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        <rect x={340} y={935} width={460} height={215} fill={C.teal} stroke={C.ink} strokeWidth={OW} />
        <path d="M 340 990 H 800" stroke={C.tealLight} strokeWidth={8} />
        {/* the present on the table, wrapped in one go */}
        {lt >= 0.25 && slide < 1 && (
          <Box x={bx} y={905} w={bw} h={120} d={46} paper={PAPERS[n % 4]} cover={cov < 1 ? [cov * bw / 2, cov * bw / 2] : undefined} ribbon={cov >= 1 ? 1 : 0} bow={bow} />
        )}
        {/* the queue with bare presents */}
        {QUEUE.map((lk, i) => {
          const qx = 930 + i * 100;
          return (
            <g key={i}>
              <Person x={qx} y={1150} s={0.78} face={-1} look={lk} pose="carry" hideBasket tap={t * 8 + i} expr="neutral" />
              <Box x={qx - 100 * 0.78} y={1150 - 262 * 0.78} w={110} h={76} sw={5} />
            </g>
          );
        })}
        {/* the done pile in front */}
        {Array.from({length: pile}, (_, i) => (
          <Box key={i} x={PSLOT[i][0]} y={PSLOT[i][1]} w={104} h={70} d={26} paper={PAPERS[i % 4]} ribbon={1} bow={tw(t, T.sE[0] + 0.25 + (i + 1) * WRAP_P, 0.2, backOut)} sw={5} />
        ))}
      </g>
      <rect x={0} y={0} width={1080} height={1920} fill={C.shade} opacity={(LOOK === 'neon' ? 2.4 : 1) * 0.16 * tw(t, T.rcpt, 0.3)} />
    </svg>
  );
};

/** Cost receipt (scene E). */
const Receipt: React.FC<{t: number}> = ({t}) => {
  if (!inS(t, [T.rcpt, T.cardOut])) return null;
  const k = tw(t, T.rcpt, 0.4, backOut);
  const o = 1 - tw(t, T.cardOut - 0.2, 0.2);
  const row = (at: number, l: string, r: string, opts: {big?: boolean; color?: string; rAt?: number} = {}) => {
    const rk = tw(t, at, 0.25, easeOut);
    const rr = tw(t, opts.rAt ?? at, 0.25, backOut);
    return (
      <div style={{display: 'flex', justifyContent: 'space-between', opacity: rk, transform: `translateX(${lerp(-30, 0, rk)}px)`, fontFamily: FONT.mono, fontWeight: 700, fontSize: opts.big ? 48 : 36, lineHeight: opts.big ? '68px' : '56px', color: opts.color ?? C.ink}}>
        <span>{l}</span>
        <span style={{display: 'inline-block', opacity: Math.min(1, rr * 2), transform: `scale(${lerp(1.6, 1, rr)})`, transformOrigin: '100% 50%'}}>{r}</span>
      </div>
    );
  };
  return (
    <div style={{position: 'absolute', left: 100, top: 360, width: 850, opacity: o, transform: `translateY(${lerp(120, 0, k)}px) rotate(-1.5deg)`}}>
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 10, padding: '32px 44px 38px', boxShadow: nc(`10px 10px 0 ${C.ink}`, HARD_SHADOW)}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>GIFT WRAP, PER PRESENT</div>
        {row(T.pros, 'Stores (US)', '$4-$10')}
        {row(T.charge, 'Jonas', '$4', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.n120 - 0.1, 0.2)}} />
        {row(T.n120, '120 gifts', '$480', {big: true, color: C.coral, rAt: T.pay})}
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
        <div style={{fontFamily: nc(FONT.sans, FONT.display), fontWeight: nc('900', '800') as any, fontSize: 54, lineHeight: '64px', color: nc(C.ink, BRAND.starlight), textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How 12 presents</div>
        <div style={{fontWeight: 900, fontSize: 72, lineHeight: '88px', whiteSpace: 'nowrap', textTransform: 'uppercase', ...(LOOK === 'neon' ? {fontFamily: FONT.display, backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'} : {fontFamily: FONT.sans, color: C.coral})}}>became 3 hours.</div>
      </div>
    </div>
  );
};

const CAPS: Cap[] = [
  {at: T.reveal, until: T.sA[1] - 0.05, lines: ['The paper was', <Em>2 inches too short.</Em>]},
  {at: T.sB[0] + 0.1, until: T.sB[1] - 0.05, lines: ['Then the tape ran out.', <Em>9 presents to go.</Em>]},
  {at: T.sC[0] + 0.1, until: T.sC[1] - 0.05, lines: ['11 PM. Every corner', <Em>looks like this.</Em>]},
  {at: T.sD[0] + 0.1, until: T.sD[1] - 0.05, lines: ['All 10 apartments:', <Em>the same pile.</Em>]},
  {at: T.sE[0] + 0.1, until: T.rcpt - 0.05, lines: ['Idea: Jonas wraps', <Em>everyone's gifts.</Em>]},
  {at: T.rcpt, until: T.ask - 0.05, lines: ['$4 a gift.', <Em>120 gifts = $480.</Em>]},
];

export const Case11P1: React.FC = () => {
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
  const loopT = t >= T.cardOut ? t - T.end : t;
  let hud: React.ReactNode = null;
  if (t < T.sE[0] || t >= T.cardOut) {
    const m = minutesAt(loopT);
    const jumps = [T.reveal, T.tapeOut, T.c180, ...Array.from({length: 9}, (_, k) => T.wins0 + (k / 9) * (T.wins1 - T.wins0))];
    const bump = t < T.cardOut ? Math.max(0, ...jumps.map((j) => 1 - Math.abs(t - j - 0.05) / 0.15)) : 0;
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <PlateCounter label="TIME WRAPPING" text={fmtTime(m)} bump={bump} op={op} color={m >= 180 ? C.coral : C.ink} sub={t >= T.sD[0] && t < T.sE[0] ? 'ALL 10 APARTMENTS' : undefined} />;
  } else {
    const base = 4 * doneAt(Math.min(t, T.n120));
    const v = t < T.n120 ? base : Math.round(lerp(base, 480, tw(t, T.n120, T.pay - T.n120, (x) => x * x)));
    const bump = Math.max(0, 1 - Math.abs(t - T.pay - 0.05) / 0.2) + (t < T.n120 ? Math.max(0, 1 - ((t - T.sE[0] - 0.25) % WRAP_P) / 0.15) * 0.4 * (doneAt(t) > 0 ? 1 : 0) : 0);
    hud = <PlateCounter text={`$${v}`} bump={bump} label="HIS PAY" color={C.teal} op={tw(t, T.sE[0] + 0.15, 0.3) * (1 - tw(t, T.cardOut - 0.25, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 11" />
        {hud}
        <Tag t={t} at={T.sB[0] + 0.15} until={T.sB[1] - 0.1} text="9:30 PM" y={300} />
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="11 PM" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.sD[1] - 0.1} text="EVERY APARTMENT" y={300} />
        <Tag t={t} at={T.sE[0] + 0.15} until={T.rcpt - 0.1} text="SUNDAY, THE LOBBY" y={300} />
        <BigHook t={loopT} />
        <Captions t={t} caps={CAPS} />
        <EndCard t={t} at={T.card} out={T.cardOut} next={12} kicker="CASE 11 · YOUR CALL" lines={['Is this a business?', <span style={{color: C.gold}}>YES or NO?</span>]} />
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
