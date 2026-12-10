import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c14p1.json';
import CAPS from './c14caps.json';
import {backOut, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, BRAND, LOOK} from './theme';
import {JONAS, Look, Person, Pose} from './Person';
import {LabelFont, SeriesPill, Tag} from './UI';
import {Note} from './Props';
import {rnd} from './Case4P1';
import {NEIGHBOURS} from './Part1';
import {CapChunk, FLOOR, LAMP, Tube, V, WordCaps} from './Case13P1';

// Case 14 "Holiday pet visits" (US-first, 10 Dec 2026; a December problem people anywhere know: everyone leaves town
// for the holidays and somebody has to feed the pets; built like 022/059/065 with a PETS TO FEED counter from frame 0).
// Dec 22: 5B asks Jonas to feed her cat (the favor). ME TOO! + a new shot at 1.4 s (A9): 4A with his dog; then the
// whole building lines up on the stairs (7 pets). Twice a day = 14 visits a day (chart, then the house from outside,
// day to night). Day 3: the owners want photos every hour (selfie chaos, messages). Idea: Jonas sells feeding visits,
// $15 each (fiction, his pitch); US sitters about $22-$30 a visit (Rover national average drop-in $22; HomeGuide $25 a
// 30-minute visit + about $5 on holidays). 10 days = 140 visits = $2,100. Word-by-word captions (A8, c14caps.json).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

// ---------------------------------------------------------------- colours (only C.*, BRAND.* or nc())
const TABBY = nc('#EE9A45', '#8A5CC0');
const TABBY_D = nc('#C46E28', '#5E3E90');
const GREY_D = nc('#A3A9B5', '#4A4470');
const DOG = C.skin2;
const DOG_D = C.skin3;
const SNOUT = nc('#F1D3B0', '#6A5A90');
const SKY_DAY = C.sky;
const SKY_NIGHT = C.navy;

// ---------------------------------------------------------------- the pets (origin = ground centre, facing +x)
export type PetKind = 'cat' | 'grey' | 'dog' | 'parrot' | 'fish' | 'bunny' | 'turtle';

const CatBody: React.FC<{t: number; col: string; dark: string; ph: number; sw: number}> = ({t, col, dark, ph, sw}) => {
  const a = t * 2.6 + ph;
  const tip: V = [-122 + 18 * Math.sin(a), -168 + 10 * Math.cos(a)];
  const blink = (t + ph * 0.7) % 3.1 > 2.96;
  return (
    <g>
      <Tube d={`M -40 -30 C -112 -18, -134 -96, ${tip[0]} ${tip[1]}`} w={24} col={col} sw={sw} />
      <path d="M -66 0 C -84 -70, -56 -150, 4 -152 C 60 -150, 78 -70, 62 0 Z" fill={col} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <path d="M 10 -126 C 36 -122, 46 -70, 40 -12 L 4 -12 C -4 -60, -6 -108, 10 -126 Z" fill={C.white} opacity={0.92} />
      {[[-52, -96], [-58, -64], [-56, -32]].map(([x, y], i) => <path key={i} d={`M ${x} ${y} q 14 -6 26 2`} stroke={dark} strokeWidth={9} fill="none" strokeLinecap="round" />)}
      <rect x={-2} y={-76} width={26} height={76} rx={13} fill={col} stroke={C.ink} strokeWidth={sw} />
      <rect x={28} y={-76} width={26} height={76} rx={13} fill={col} stroke={C.ink} strokeWidth={sw} />
      {/* head */}
      <path d="M -36 -226 L -42 -288 L 4 -254 Z" fill={col} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <path d="M 30 -254 L 72 -288 L 70 -226 Z" fill={col} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <path d="M -30 -238 L -34 -272 L -8 -252 Z" fill={C.pink} />
      <path d="M 40 -252 L 64 -272 L 62 -238 Z" fill={C.pink} />
      <circle cx={16} cy={-196} r={58} fill={col} stroke={C.ink} strokeWidth={sw} />
      <path d="M 4 -252 L 8 -232 M 16 -254 L 16 -233 M 28 -252 L 24 -232" stroke={dark} strokeWidth={7} strokeLinecap="round" />
      {blink
        ? [-6, 38].map((ex) => <path key={ex} d={`M ${ex - 9} -200 L ${ex + 9} -200`} stroke={C.ink} strokeWidth={5} strokeLinecap="round" />)
        : [-6, 38].map((ex) => <g key={ex}><circle cx={ex} cy={-200} r={10} fill={C.ink} /><circle cx={ex + 3} cy={-204} r={3.5} fill={C.white} /></g>)}
      <path d="M 9 -184 L 23 -184 L 16 -176 Z" fill={C.pink} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
      <path d="M 6 -168 Q 11 -162 16 -170 Q 21 -162 26 -168" stroke={C.ink} strokeWidth={3.5} fill="none" strokeLinecap="round" />
      <path d="M -16 -178 L -62 -186 M -16 -170 L -60 -166 M 48 -178 L 94 -186 M 48 -170 L 92 -166" stroke={C.ink} strokeWidth={3} strokeLinecap="round" />
    </g>
  );
};

const DogBody: React.FC<{t: number; ph: number; sw: number; happy?: boolean}> = ({t, ph, sw}) => {
  const wag = Math.sin(t * 17 + ph) * 26;
  const pant = Math.abs(Math.sin(t * 9 + ph));
  const flop = 8 * Math.sin(t * 9 + ph);
  return (
    <g>
      <g transform={`rotate(${wag},-84,-120)`}><Tube d="M -84 -120 Q -116 -140 -122 -186" w={20} col={DOG} sw={sw} /></g>
      <rect x={-74} y={-90} width={28} height={90} rx={13} fill={DOG_D} stroke={C.ink} strokeWidth={sw} />
      <rect x={42} y={-90} width={28} height={90} rx={13} fill={DOG_D} stroke={C.ink} strokeWidth={sw} />
      <rect x={-98} y={-156} width={196} height={88} rx={44} fill={DOG} stroke={C.ink} strokeWidth={sw} />
      <ellipse cx={-34} cy={-124} rx={28} ry={18} fill={DOG_D} />
      <rect x={-46} y={-90} width={28} height={90} rx={13} fill={DOG} stroke={C.ink} strokeWidth={sw} />
      <rect x={70} y={-90} width={28} height={90} rx={13} fill={DOG} stroke={C.ink} strokeWidth={sw} />
      <path d="M 66 -150 Q 80 -118 100 -124" stroke={C.coral} strokeWidth={14} fill="none" strokeLinecap="round" />
      <circle cx={112} cy={-178} r={52} fill={DOG} stroke={C.ink} strokeWidth={sw} />
      <ellipse cx={158} cy={-160} rx={36} ry={26} fill={SNOUT} stroke={C.ink} strokeWidth={sw} />
      <path d={`M 150 -140 Q ${154 + 2 * pant} ${-112 + 8 * pant} 170 -138 Z`} fill={C.coral} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
      <ellipse cx={188} cy={-170} rx={11} ry={9} fill={C.ink} />
      <circle cx={122} cy={-194} r={9} fill={C.ink} />
      <circle cx={125} cy={-197} r={3} fill={C.white} />
      <g transform={`rotate(${18 + flop},84,-206)`}><ellipse cx={84} cy={-172} rx={22} ry={44} fill={DOG_D} stroke={C.ink} strokeWidth={sw} /></g>
    </g>
  );
};

export const ParrotBody: React.FC<{t: number; ph: number; sw: number}> = ({t, ph, sw}) => {
  const bob = 6 * Math.sin(t * 5 + ph);
  return (
    <g>
      <path d="M -6 -20 L -34 46 L -12 50 L 10 -8 Z" fill={C.coral} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <ellipse cx={0} cy={-62} rx={36} ry={58} fill={C.green} stroke={C.ink} strokeWidth={sw} />
      <g transform="rotate(-12,-10,-52)"><ellipse cx={-12} cy={-52} rx={22} ry={44} fill={C.teal} stroke={C.ink} strokeWidth={sw * 0.8} /></g>
      <g transform={`rotate(${bob},6,-104)`}>
        <circle cx={10} cy={-126} r={32} fill={C.green} stroke={C.ink} strokeWidth={sw} />
        <circle cx={20} cy={-132} r={12} fill={C.white} stroke={C.ink} strokeWidth={3} />
        <circle cx={23} cy={-132} r={5.5} fill={C.ink} />
        <path d="M 36 -138 Q 70 -134 56 -102 Q 48 -114 38 -112 Z" fill={C.gold} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
      </g>
      <path d="M -10 0 l -8 8 M 10 0 l 8 8" stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
};

const Cage: React.FC<{t: number; ph: number; sw: number}> = ({t, ph, sw}) => (
  <g>
    <clipPath id={`cage${Math.round(ph * 10)}`}><path d="M -82 0 L -82 -170 Q -82 -252 0 -252 Q 82 -252 82 -170 L 82 0 Z" /></clipPath>
    <path d="M -82 0 L -82 -170 Q -82 -252 0 -252 Q 82 -252 82 -170 L 82 0 Z" fill={C.white} opacity={0.35} />
    <g transform="translate(0,-70) scale(0.82)"><ParrotBody t={t} ph={ph} sw={sw / 0.82} /></g>
    <line x1={-64} y1={-70} x2={64} y2={-70} stroke={C.goldDark} strokeWidth={8} strokeLinecap="round" />
    <g clipPath={`url(#cage${Math.round(ph * 10)})`}>
      {Array.from({length: 9}, (_, i) => <line key={i} x1={-80 + i * 20} y1={-260} x2={-80 + i * 20} y2={0} stroke={C.ink} strokeWidth={3.5} />)}
    </g>
    <path d="M -82 0 L -82 -170 Q -82 -252 0 -252 Q 82 -252 82 -170 L 82 0" fill="none" stroke={C.ink} strokeWidth={sw} />
    <circle cx={0} cy={-264} r={12} fill="none" stroke={C.ink} strokeWidth={5} />
    <rect x={-92} y={-18} width={184} height={24} rx={8} fill={C.metal} stroke={C.ink} strokeWidth={sw} />
  </g>
);

const Bowl: React.FC<{t: number; ph: number; sw: number}> = ({t, ph, sw}) => {
  const fx = 28 * Math.sin(t * 1.9 + ph);
  const dir = Math.cos(t * 1.9 + ph) >= 0 ? 1 : -1;
  return (
    <g>
      <circle cx={0} cy={-92} r={92} fill={C.glass} opacity={0.55} />
      <ellipse cx={0} cy={-22} rx={62} ry={14} fill={C.goldDark} opacity={0.7} />
      <g transform={`translate(${fx},-86) scale(${dir},1)`}>
        <path d="M -30 0 L -54 -18 L -50 0 L -54 18 Z" fill={C.coral} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
        <ellipse cx={0} cy={0} rx={32} ry={21} fill={C.coral} stroke={C.ink} strokeWidth={4} />
        <circle cx={16} cy={-5} r={4.5} fill={C.ink} />
      </g>
      {[0, 1, 2].map((i) => {
        const k = ((t * 0.6 + i / 3 + ph) % 1 + 1) % 1;
        return <circle key={i} cx={-30 + i * 22} cy={-60 - k * 80} r={6 + 3 * k} fill="none" stroke={C.white} strokeWidth={3} opacity={1 - k} />;
      })}
      <circle cx={0} cy={-92} r={92} fill="none" stroke={C.ink} strokeWidth={sw} />
      <path d="M -54 -140 A 70 70 0 0 0 -70 -80" stroke={C.white} strokeWidth={8} fill="none" strokeLinecap="round" opacity={0.8} />
      <ellipse cx={0} cy={-170} rx={56} ry={13} fill={C.tealLight} stroke={C.ink} strokeWidth={sw * 0.8} />
    </g>
  );
};

const BunnyBody: React.FC<{t: number; ph: number; sw: number}> = ({t, ph, sw}) => {
  const twitch = Math.sin(t * 22 + ph) > 0.4 ? 2 : 0;
  const ear = 5 * Math.sin(t * 2.2 + ph);
  return (
    <g>
      <circle cx={-64} cy={-40} r={20} fill={C.white} stroke={C.ink} strokeWidth={sw} />
      <ellipse cx={0} cy={-62} rx={68} ry={60} fill={C.white} stroke={C.ink} strokeWidth={sw} />
      <ellipse cx={-14} cy={-10} rx={46} ry={14} fill={C.white} stroke={C.ink} strokeWidth={sw} />
      <ellipse cx={54} cy={-12} rx={18} ry={12} fill={C.white} stroke={C.ink} strokeWidth={sw} />
      <g transform={`rotate(${-14 + ear},34,-160)`}>
        <ellipse cx={34} cy={-206} rx={15} ry={48} fill={C.white} stroke={C.ink} strokeWidth={sw} />
        <ellipse cx={34} cy={-204} rx={7} ry={34} fill={C.pink} />
      </g>
      <g transform={`rotate(${12 - ear},60,-160)`}>
        <ellipse cx={60} cy={-208} rx={15} ry={48} fill={C.white} stroke={C.ink} strokeWidth={sw} />
        <ellipse cx={60} cy={-206} rx={7} ry={34} fill={C.pink} />
      </g>
      <circle cx={54} cy={-128} r={44} fill={C.white} stroke={C.ink} strokeWidth={sw} />
      <circle cx={70} cy={-136} r={8} fill={C.ink} />
      <circle cx={72} cy={-139} r={2.5} fill={C.white} />
      <circle cx={95} cy={-120 + twitch} r={7} fill={C.pink} stroke={C.ink} strokeWidth={3} />
      <circle cx={74} cy={-108} r={10} fill={C.pink} opacity={0.4} />
    </g>
  );
};

const TurtleBody: React.FC<{t: number; ph: number; sw: number}> = ({t, ph, sw}) => {
  const out = 8 * Math.sin(t * 1.3 + ph);
  return (
    <g>
      {[-54, 46].map((x) => <ellipse key={x} cx={x} cy={-8} rx={22} ry={14} fill={C.tealLight} stroke={C.ink} strokeWidth={sw} />)}
      <rect x={60} y={-58} width={40 + out} height={28} rx={14} fill={C.tealLight} stroke={C.ink} strokeWidth={sw} />
      <circle cx={104 + out} cy={-52} r={28} fill={C.tealLight} stroke={C.ink} strokeWidth={sw} />
      <circle cx={114 + out} cy={-60} r={6} fill={C.ink} />
      <path d={`M ${106 + out} -40 Q ${116 + out} -34 ${124 + out} -42`} stroke={C.ink} strokeWidth={3.5} fill="none" strokeLinecap="round" />
      <path d="M -92 -18 Q -86 -116 0 -118 Q 86 -116 92 -18 Z" fill={C.green} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <path d="M -36 -24 L -26 -74 L 26 -74 L 36 -24 M -26 -74 L -48 -96 M 26 -74 L 48 -96 M -62 -56 L -32 -50 M 62 -56 L 32 -50" stroke={C.teal} strokeWidth={6} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <rect x={-98} y={-26} width={196} height={20} rx={10} fill={C.teal} stroke={C.ink} strokeWidth={sw} />
    </g>
  );
};

/** One pet. Origin = ground centre; s = scale; face = 1 looks right. */
export const Pet: React.FC<{kind: PetKind; x: number; y: number; s?: number; face?: 1 | -1; t: number; ph?: number; caged?: boolean}> = ({kind, x, y, s = 1, face = 1, t, ph = 0, caged = true}) => {
  const sw = OW / s;
  let body: React.ReactNode = null;
  if (kind === 'cat') body = <CatBody t={t} col={TABBY} dark={TABBY_D} ph={ph} sw={sw} />;
  if (kind === 'grey') body = <CatBody t={t} col={C.metal} dark={GREY_D} ph={ph} sw={sw} />;
  if (kind === 'dog') body = <DogBody t={t} ph={ph} sw={sw} />;
  if (kind === 'parrot') body = caged ? <Cage t={t} ph={ph} sw={sw} /> : <ParrotBody t={t} ph={ph} sw={sw} />;
  if (kind === 'fish') body = <Bowl t={t} ph={ph} sw={sw} />;
  if (kind === 'bunny') body = <BunnyBody t={t} ph={ph} sw={sw} />;
  if (kind === 'turtle') body = <TurtleBody t={t} ph={ph} sw={sw} />;
  return <g transform={`translate(${x},${y}) scale(${face * s},${s})`}>{body}</g>;
};

// ---------------------------------------------------------------- props
export const Suitcase: React.FC<{x: number; y: number; s?: number; col: string}> = ({x, y, s = 1, col}) => {
  const sw = OW / s;
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      <path d="M -22 -196 L -22 -258 M 22 -196 L 22 -258" stroke={C.ink} strokeWidth={9} />
      <rect x={-34} y={-272} width={68} height={18} rx={9} fill={C.ink} />
      <rect x={-64} y={-200} width={128} height={180} rx={20} fill={col} stroke={C.ink} strokeWidth={sw} />
      {[-26, 26].map((rx) => <line key={rx} x1={rx} y1={-184} x2={rx} y2={-38} stroke={C.ink} strokeWidth={6} opacity={0.3} strokeLinecap="round" />)}
      <circle cx={-38} cy={-10} r={13} fill={C.ink} />
      <circle cx={38} cy={-10} r={13} fill={C.ink} />
    </g>
  );
};

/** A key hanging from its ring (origin = the ring), with a coloured tag. */
export const Key: React.FC<{x: number; y: number; rot?: number; s?: number; tag?: string; label?: string}> = ({x, y, rot = 0, s = 1, tag = C.coral, label}) => (
  <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
    <g transform="rotate(-24)">
      <rect x={-18} y={10} width={36} height={50} rx={7} fill={tag} stroke={C.ink} strokeWidth={4} />
      {label && <text x={0} y={46} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={20} fill={C.ink}>{label}</text>}
    </g>
    <circle cx={0} cy={0} r={11} fill="none" stroke={C.ink} strokeWidth={8} />
    <circle cx={0} cy={0} r={11} fill="none" stroke={C.metal} strokeWidth={4} />
    <circle cx={6} cy={30} r={17} fill={C.gold} stroke={C.ink} strokeWidth={4} />
    <circle cx={6} cy={26} r={5} fill={C.ink} />
    <path d="M 1 45 L 11 45 L 11 104 L 1 104 Z M 11 78 L 22 78 L 22 86 L 11 86 M 11 92 L 19 92 L 19 100 L 11 100" fill={C.gold} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
  </g>
);

const Heart: React.FC<{x: number; y: number; s?: number; o?: number}> = ({x, y, s = 1, o = 1}) => (
  <path transform={`translate(${x},${y}) scale(${s})`} d="M 0 18 C -30 -4, -26 -30, -10 -30 C -2 -30, 0 -22, 0 -18 C 0 -22, 2 -30, 10 -30 C 26 -30, 30 -4, 0 18 Z" fill={C.coral} stroke={C.ink} strokeWidth={4} opacity={o} />
);

/** World position of a Person's front hand (same geometry and arm-length clamp as Person). */
const handOf = (x: number, y: number, s: number, face: 1 | -1, pose: Pose, k = 1, sit = false): V => {
  const bob = sit ? 64 : 0;
  let h: V;
  if (pose === 'reach') h = [195 + 45 * k, -185 - 140 * k + bob];
  else if (pose === 'carry') h = [128, -318 + bob];
  else if (pose === 'wave') h = [120 + 18 * Math.sin(k * 20), -650];
  else h = [10, -228 + bob];
  const sh: V = [0, -440 + bob];
  const dx = h[0] - sh[0], dy = h[1] - sh[1], d = Math.hypot(dx, dy), max = 219.5;
  if (pose !== 'carry' && d > max) h = [sh[0] + (dx * max) / d, sh[1] + (dy * max) / d];
  return [x + face * s * h[0], y + s * h[1]];
};

// ---------------------------------------------------------------- the cast
const NB = NEIGHBOURS;
type Owner = {apt: string; kind: PetKind; look: Look; bag: string};
const OWNERS: Owner[] = [
  {apt: '5B', kind: 'cat', look: NB[0].look, bag: C.coral},      // the favor: the pink neighbor's cat
  {apt: '4A', kind: 'dog', look: NB[1].look, bag: C.navy},
  {apt: '4B', kind: 'parrot', look: NB[2].look, bag: C.lilac},
  {apt: '3A', kind: 'grey', look: NB[3].look, bag: C.teal},
  {apt: '3B', kind: 'fish', look: NB[4].look, bag: C.gold},
  {apt: '2A', kind: 'bunny', look: NB[5].look, bag: C.sky},
  {apt: '1B', kind: 'turtle', look: NB[8].look, bag: C.pink},
];

// ---------------------------------------------------------------- the running number
const POPQ = [0, 1, 2, 3, 4].map((i) => T.wknock + (i / 4) * (T.wtown - T.wknock));   // pets 3..7 join the queue
const petsAt = (t: number) => {
  if (t < T.reveal) return 1;
  let n = 2;
  for (const p of POPQ) if (t >= p) n++;
  return n;
};

// ---------------------------------------------------------------- the 5th-floor hallway (scenes A, B)
const Hallway: React.FC<{t: number; children?: React.ReactNode}> = ({t, children}) => (
  <g>
    <rect x={-500} y={-300} width={2200} height={1450} fill={C.wall} />
    {/* window with snow */}
    <rect x={430} y={330} width={270} height={240} rx={8} fill={SKY_NIGHT} stroke={C.ink} strokeWidth={OW} />
    <clipPath id="hallwin"><rect x={433} y={333} width={264} height={234} /></clipPath>
    <g clipPath="url(#hallwin)">
      <path d="M 430 560 L 480 520 L 540 548 L 600 512 L 700 550 L 700 570 L 430 570 Z" fill={C.white} opacity={0.9} />
      {Array.from({length: 16}, (_, i) => {
        const fx = 440 + rnd(i + 11) * 250 + 8 * Math.sin(t * 2 + i);
        const fy = 320 + (((rnd(i + 31) * 260 + t * 55) % 260) + 260) % 260;
        return <circle key={i} cx={fx} cy={fy} r={4 + 3 * rnd(i + 5)} fill={C.white} opacity={0.9} />;
      })}
    </g>
    <line x1={565} y1={330} x2={565} y2={570} stroke={C.ink} strokeWidth={5} />
    <rect x={418} y={570} width={294} height={16} fill={C.metal} stroke={C.ink} strokeWidth={4} />
    {/* Jonas's door (5A), open: warm light inside */}
    <rect x={70} y={560} width={260} height={FLOOR - 560} fill={LAMP} stroke={C.ink} strokeWidth={OW} />
    <path d={`M 70 560 L 20 530 L 20 ${FLOOR + 10} L 70 ${FLOOR}`} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
    <rect x={150} y={500} width={100} height={42} rx={6} fill={C.white} stroke={C.ink} strokeWidth={4} />
    <text x={200} y={532} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink}>5A</text>
    {/* 5B's door (right), closed */}
    <rect x={1060} y={560} width={240} height={FLOOR - 560} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
    <circle cx={1084} cy={880} r={12} fill={C.gold} stroke={C.ink} strokeWidth={4} />
    <rect x={-500} y={FLOOR - 70} width={2200} height={70} fill={C.wallDark} />
    <rect x={-500} y={FLOOR} width={2200} height={900} fill={C.floor} />
    <line x1={-500} y1={FLOOR} x2={1700} y2={FLOOR} stroke={C.ink} strokeWidth={OW} />
    {[1215, 1300, 1420].map((ly) => <line key={ly} x1={-500} y1={ly} x2={1700} y2={ly} stroke={C.floorLine} strokeWidth={3} />)}
    {/* doormat */}
    <path d={`M 330 ${FLOOR + 6} L 720 ${FLOOR + 6} L 760 ${FLOOR + 54} L 300 ${FLOOR + 54} Z`} fill={C.coral} stroke={C.ink} strokeWidth={OW * 0.8} strokeLinejoin="round" />
    {children}
  </g>
);

// ---------------------------------------------------------------- scene A: Dec 22, 5B asks Jonas to feed her cat
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.14, 1.24, tw(t, -0.6, T.reveal + 0.6, easeInOut));
  const shake = t > T.reveal - 0.2 ? Math.sin(t * 90) * 3 : 0;
  const k = 0.42 + 0.06 * Math.sin(t * 3);
  const nx = 850, ns = 0.9, jx = 230, js = 0.9;
  const hand = handOf(nx, FLOOR, ns, -1, 'reach', k);
  const swing = 16 * Math.sin(t * 4.2);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(${540 + shake},880) scale(${push}) translate(-560,-945)`}>
        <Hallway t={t}>
          <Suitcase x={1000} y={FLOOR} s={1.05} col={OWNERS[0].bag} />
          <Person x={jx} y={FLOOR} s={js} face={1} look={JONAS} pose="reach" poseK={0.25 + 0.05 * Math.sin(t * 3)} expr="neutral" blink={t % 2.4 > 2.28} />
          <Person x={nx} y={FLOOR} s={ns} face={-1} look={OWNERS[0].look} pose="reach" poseK={k} expr="happy" walk={null} />
          <Key x={hand[0] - 6} y={hand[1] - 4} rot={swing} s={1.25} tag={C.pink} label="5B" />
          <Pet kind="cat" x={560} y={FLOOR + 30} s={1.05} face={-1} t={t} ph={0.3} />
        </Hallway>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: ME TOO! 4A with his dog
const SceneB: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sB[0];
  const hit = lerp(1.32, 1.18, tw(lt, 0, 0.45, easeOut));
  const nx = 760, ns = 0.95;
  const k = 0.55 + 0.08 * Math.sin(t * 5);
  const hand = handOf(nx, FLOOR, ns, -1, 'reach', k);
  const jump = Math.abs(Math.sin(t * 7.5)) * 70;
  const stamp = tw(t, T.reveal, 0.2, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${hit}) translate(-620,-945)`}>
        <Hallway t={t}>
          <Suitcase x={960} y={FLOOR} s={1.05} col={OWNERS[1].bag} />
          <Person x={nx} y={FLOOR} s={ns} face={-1} look={OWNERS[1].look} pose="reach" poseK={k} expr="happy" sweat={0.8} />
          <Key x={hand[0] - 6} y={hand[1] - 4} rot={18 * Math.sin(t * 5)} s={1.25} tag={C.teal} label="4A" />
          <Pet kind="dog" x={420} y={FLOOR + 30 - jump} s={1.25} face={-1} t={t} ph={1} />
        </Hallway>
      </g>
      {stamp > 0 && (
        <g transform={`translate(330,560) rotate(-7) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2) * (1 - tw(t, T.sB[1] - 0.25, 0.2))}>
          <rect x={-230} y={-60} width={460} height={110} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
          <text x={0} y={28} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={82} fill={C.coral}>ME TOO!</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- scene Q: the whole building lines up on the stairs
const LANDY = 800, LANDX = 860, SL = 0.56;
const stairYQ = (x: number) => (x >= LANDX ? LANDY : LANDY + (LANDX - x) * SL);
const QX = [700, 500, 300, 100, -100, -300];               // 4A (dog) at the top, then 4B, 3A, 3B, 2A, 1B
const QS = 0.7;
const SceneQ: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sQ[0];
  const pan = tw(t, T.sQ[0] + 0.1, T.wtown + 0.3 - T.sQ[0], easeInOut);
  const cx = lerp(600, 0, pan), cy = lerp(760, 1090, pan);
  const z = lerp(1.16, 1.04, tw(lt, 0, 0.6, easeOut));
  const n = 13, run = 180 / 2;
  let d = `M 1400 ${LANDY}`;
  d += ` L ${LANDX} ${LANDY}`;
  for (let i = 0; i < n * 2; i++) {
    const x0 = LANDX - run * i;
    d += ` L ${x0} ${LANDY + run * SL * (i + 1)} L ${x0 - run} ${LANDY + run * SL * (i + 1)}`;
  }
  d += ` L -1400 2600 L 1400 2600 Z`;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${z}) translate(${-cx},${-cy})`}>
        <rect x={-1400} y={-400} width={3000} height={3400} fill={C.wall} />
        <rect x={-1400} y={1700} width={3000} height={60} fill={C.wallDark} />
        {/* Jonas's door on the landing */}
        <rect x={920} y={LANDY - 600} width={240} height={600} fill={LAMP} stroke={C.ink} strokeWidth={OW} />
        <Person x={1010} y={LANDY} s={QS} face={-1} look={JONAS} pose="idle" expr="shock" />
        <path d={d} fill={C.stair} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
        <line x1={LANDX + 80} y1={LANDY - 170} x2={-1400} y2={stairYQ(-1400) - 170} stroke={C.ink} strokeWidth={OW * 1.3} strokeLinecap="round" />
        {Array.from({length: 16}, (_, i) => {
          const x = LANDX - 40 - i * 150;
          return <line key={i} x1={x} y1={stairYQ(x) - 10} x2={x} y2={stairYQ(x) - 170} stroke={C.ink} strokeWidth={4} opacity={0.6} />;
        })}
        {QX.map((x, i) => {
          const o = OWNERS[i + 1];
          const at = i === 0 ? -9 : POPQ[i - 1] - 0.18;
          const k = i === 0 ? 1 : tw(t, at, 0.35, backOut);
          if (k <= 0) return null;
          const y = stairYQ(x);
          const lift = (1 - clamp01(k)) * 60;
          const carry = o.kind !== 'dog' && o.kind !== 'turtle';
          const held = handOf(x, y, QS, 1, 'carry');
          const pk = i === 0 ? 0 : Math.max(0, 1 - Math.abs(t - POPQ[i - 1] - 0.1) / 0.25);
          return (
            <g key={i} transform={`translate(0,${lift})`} opacity={clamp01(k * 2)}>
              <Suitcase x={x - 120} y={stairYQ(x - 120)} s={0.62} col={o.bag} />
              <Person x={x} y={y} s={QS} face={1} look={o.look} pose={carry ? 'carry' : 'reach'} hideBasket poseK={0.5} expr={i % 2 ? 'tired' : 'happy'} blink={(t + i) % 2.2 > 2.08} />
              {o.kind === 'dog' && <Pet kind="dog" x={x + 150} y={stairYQ(x + 150) + 4 - Math.abs(Math.sin(t * 7.5)) * 26} s={0.62} face={1} t={t} ph={1} />}
              {o.kind === 'turtle' && <Pet kind="turtle" x={x + 140} y={stairYQ(x + 140) + 2} s={0.7} face={1} t={t} ph={6} />}
              {carry && <Pet kind={o.kind} x={held[0]} y={held[1] + (o.kind === 'fish' ? 80 : o.kind === 'parrot' ? 110 : 70) * QS} s={(o.kind === 'parrot' ? 0.6 : 0.62) * (1 + 0.25 * pk)} face={1} t={t} ph={i * 1.7} />}
              {pk > 0 && <circle cx={x + 60} cy={y - 260} r={150 * (0.6 + 0.4 * pk)} fill="none" stroke={C.coral} strokeWidth={8} opacity={pk} />}
            </g>
          );
        })}
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: the feeding chart (AM / PM)
const ROWY = (i: number) => 520 + i * 96;
const SceneC: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC[0];
  const inK = tw(lt, 0, 0.35, backOut);
  const z = lerp(1.08, 1.0, tw(lt, 0, 0.6, easeOut)) * lerp(0.9, 1, inK);
  const amAt = (i: number) => T.sC[0] + 0.2 + i * 0.1;
  const pmAt = (i: number) => T.wtwice - 0.05 + i * 0.1;
  const ring: V = [700, 1470];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <rect x={0} y={0} width={1080} height={1920} fill={C.wallDark} />
      <g transform={`translate(540,860) scale(${z}) rotate(-2) translate(-540,-860)`}>
        {/* the fridge door */}
        <rect x={80} y={200} width={920} height={1500} rx={40} fill={C.white} stroke={C.ink} strokeWidth={OW} />
        <rect x={930} y={420} width={30} height={360} rx={14} fill={C.metal} stroke={C.ink} strokeWidth={5} />
        {/* the chart */}
        <rect x={150} y={330} width={740} height={850} fill={C.paper} stroke={C.ink} strokeWidth={OW} />
        <circle cx={520} cy={330} r={22} fill={C.coral} stroke={C.ink} strokeWidth={5} />
        <text x={190} y={430} fontFamily={FONT.script} fontSize={64} fill={C.ink}>Feeding</text>
        {['AM', 'PM'].map((h, j) => <text key={h} x={640 + j * 150} y={460} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={40} fill={C.ink}>{h}</text>)}
        {OWNERS.map((o, i) => {
          const y = ROWY(i);
          return (
            <g key={i}>
              <line x1={170} y1={y + 44} x2={870} y2={y + 44} stroke={C.floorLine} strokeWidth={3} />
              <Pet kind={o.kind} x={250} y={y + 38} s={o.kind === 'parrot' ? 0.26 : 0.3} face={1} t={t} ph={i * 1.3} />
              <text x={340} y={y + 18} fontFamily={FONT.sans} fontWeight={900} fontSize={40} fill={C.ink}>{o.apt}</text>
              {[0, 1].map((j) => {
                const at = j === 0 ? amAt(i) : pmAt(i);
                const k = tw(t, at, 0.18, backOut);
                return (
                  <g key={j}>
                    <rect x={605 + j * 150} y={y - 30} width={70} height={62} rx={8} fill={C.white} stroke={C.ink} strokeWidth={4} />
                    {k > 0 && <path d={`M ${618 + j * 150} ${y} L ${634 + j * 150} ${y + 18} L ${664 + j * 150} ${y - 22}`} stroke={j ? C.coral : C.green} strokeWidth={10} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={clamp01(k * 2)} transform={`translate(${640 + j * 150},${y}) scale(${k}) translate(${-640 - j * 150},${-y})`} />}
                  </g>
                );
              })}
            </g>
          );
        })}
      </g>
      {/* Jonas's hand with the 7 keys */}
      <g transform={`translate(${ring[0]},${ring[1]}) rotate(${6 * Math.sin(t * 6)})`}>
        <path d="M 420 140 L 60 -10" stroke={C.ink} strokeWidth={112} strokeLinecap="round" />
        <path d="M 420 140 L 60 -10" stroke={C.gold} strokeWidth={100} strokeLinecap="round" />
        <circle cx={10} cy={-30} r={54} fill={C.skin} stroke={C.ink} strokeWidth={OW} />
        <circle cx={-34} cy={-46} r={34} fill="none" stroke={C.ink} strokeWidth={10} />
        <circle cx={-34} cy={-46} r={34} fill="none" stroke={C.metal} strokeWidth={5} />
        {OWNERS.map((o, i) => {
          const a = -150 + i * 24 + 10 * Math.sin(t * 7 + i);
          const r = (a * Math.PI) / 180;
          return <Key key={i} x={-34 + 34 * Math.cos(r + Math.PI)} y={-46 - 34 * Math.sin(r + Math.PI)} rot={a + 120} s={0.9} tag={[C.pink, C.teal, C.coral, C.lilac, C.sky, C.green, C.gold][i]} />;
        })}
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene C2: the house from outside, 14 visits, day to night
const WIN = {w: 260, h: 150, cols: [180, 640], row0: 440, rowH: 172};
const winOf = (apt: string): V => {
  const r = 5 - parseInt(apt[0], 10), c = apt[1] === 'A' ? 0 : 1;
  return [WIN.cols[c], WIN.row0 + r * WIN.rowH];
};
const ROUTE: V[] = OWNERS.map((o) => {
  const [x, y] = winOf(o.apt);
  return [x + WIN.w / 2, y + WIN.h / 2];
});
const SceneC2: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC2[0];
  const D = T.sC2[1] - T.sC2[0];
  const z = lerp(1.1, 1.0, tw(lt, 0, 0.7, easeOut));
  const night = tw(t, T.sC2[0] + D * 0.45, D * 0.3, easeInOut);
  // two rounds: AM (first half), PM (second half); u in 0..1 along the route within each round
  const round = (a: number, b: number) => clamp01((t - a) / (b - a));
  const r1 = round(T.sC2[0] + 0.05, T.sC2[0] + D * 0.46);
  const r2 = round(T.sC2[0] + D * 0.5, T.sC2[1] - 0.12);
  const seg = ROUTE.length - 1;
  const ptAt = (u: number): V => {
    const f = u * seg, i = Math.min(seg - 1, Math.floor(f)), k = f - i;
    return [lerp(ROUTE[i][0], ROUTE[i + 1][0], k), lerp(ROUTE[i][1], ROUTE[i + 1][1], k)];
  };
  const trail = (u: number) => {
    if (u <= 0) return '';
    const f = u * seg;
    const pts = ROUTE.slice(0, Math.floor(f) + 1).concat([ptAt(u)]);
    return pts.map((p, i) => `${i ? 'L' : 'M'} ${p[0]} ${p[1]}`).join(' ');
  };
  const cur = r2 > 0 ? r2 : r1;
  const jp = ptAt(cur);
  const sunA = lerp(-0.3, Math.PI + 0.3, clamp01(lt / D));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <rect x={-100} y={-100} width={1280} height={1400} fill={SKY_DAY} />
        <rect x={-100} y={-100} width={1280} height={1400} fill={SKY_NIGHT} opacity={night} />
        {night > 0.3 && Array.from({length: 14}, (_, i) => <circle key={i} cx={40 + rnd(i + 3) * 1000} cy={120 + rnd(i + 40) * 200} r={3 + 2 * rnd(i + 9)} fill={C.white} opacity={(night - 0.3) * 1.4} />)}
        {/* the sun goes down, the moon comes up */}
        <g opacity={1 - night}><circle cx={540 + 440 * Math.cos(sunA)} cy={330 - 120 * Math.sin(sunA)} r={52} fill={C.gold} stroke={C.ink} strokeWidth={5} /></g>
        <g opacity={night}>
          <circle cx={930} cy={300} r={44} fill={nc('#FFF6C8', BRAND.starlight)} />
          <circle cx={948} cy={288} r={38} fill={SKY_NIGHT} />
        </g>
        <rect x={110} y={400} width={860} height={900} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
        <rect x={90} y={380} width={900} height={30} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 5}, (_, r) => [0, 1].map((c) => {
          const apt = `${5 - r}${c ? 'B' : 'A'}`;
          const x = WIN.cols[c], y = WIN.row0 + r * WIN.rowH;
          const oi = OWNERS.findIndex((o) => o.apt === apt);
          const lit = oi >= 0 || apt === '5A';
          const ticks = oi < 0 ? 0 : (r1 * seg >= oi - 0.02 ? 1 : 0) + (r2 * seg >= oi - 0.02 && r2 > 0 ? 1 : 0);
          return (
            <g key={apt}>
              <rect x={x} y={y} width={WIN.w} height={WIN.h} rx={6} fill={lit ? (night > 0.5 ? LAMP : C.glass) : (night > 0.5 ? C.ink : C.glass)} stroke={C.ink} strokeWidth={5} />
              <clipPath id={`c14w${apt}`}><rect x={x + 3} y={y + 3} width={WIN.w - 6} height={WIN.h - 6} /></clipPath>
              <g clipPath={`url(#c14w${apt})`}>
                {oi >= 0 && <Pet kind={OWNERS[oi].kind} x={x + 90} y={y + WIN.h - 4} s={OWNERS[oi].kind === 'parrot' ? 0.44 : 0.46} face={1} t={t} ph={oi} />}
              </g>
              <rect x={x - 10} y={y + WIN.h} width={WIN.w + 20} height={12} fill={C.metal} stroke={C.ink} strokeWidth={4} />
              <text x={x + WIN.w - 14} y={y + 34} textAnchor="end" fontFamily={FONT.sans} fontWeight={900} fontSize={26} fill={night > 0.5 && !lit ? C.white : C.ink} opacity={0.75}>{apt}</text>
              {apt === '5A' && <rect x={x - 6} y={y - 6} width={WIN.w + 12} height={WIN.h + 12} rx={10} fill="none" stroke={C.gold} strokeWidth={8} />}
              {Array.from({length: ticks}, (_, j) => (
                <g key={j} transform={`translate(${x + WIN.w - 40 - j * 46},${y + WIN.h - 36})`}>
                  <circle r={19} fill={j ? C.coral : C.green} stroke={C.ink} strokeWidth={4} />
                  <path d="M -8 1 L -2 7 L 9 -6" stroke={C.white} strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" />
                </g>
              ))}
            </g>
          );
        }))}
        <rect x={488} y={1160} width={104} height={140} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        <path d={trail(r1)} stroke={C.green} strokeWidth={9} strokeDasharray="4 18" strokeLinecap="round" fill="none" />
        {r2 > 0 && <path d={trail(r2)} stroke={C.coral} strokeWidth={9} strokeDasharray="4 18" strokeLinecap="round" fill="none" />}
        {cur > 0 && cur < 1 && (
          <g transform={`translate(${jp[0]},${jp[1] + 60})`}>
            <Person x={0} y={0} s={0.2} face={1} look={JONAS} walk={t * 18} expr="tired" ow={3.5} />
          </g>
        )}
        <rect x={-100} y={1300} width={1280} height={1200} fill={C.floor} />
        <line x1={-100} y1={1300} x2={1180} y2={1300} stroke={C.ink} strokeWidth={OW} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: day 3, photos every hour
const MSGS: {text: string; x: number; y: number; col: string; at: number}[] = [
  {text: 'Photo??', x: 0, y: 364, col: OWNERS[0].look.hoodie, at: T.wowners - 0.15},
  {text: 'Is she eating?', x: 0, y: 460, col: OWNERS[3].look.hoodie, at: T.wowners + 0.2},
  {text: 'Pics pls!', x: 0, y: 556, col: OWNERS[1].look.hoodie, at: T.wphotos - 0.05},
  {text: 'Did he miss me?', x: 0, y: 652, col: OWNERS[2].look.hoodie, at: T.wphotos + 0.3},
  {text: 'Video too?', x: 0, y: 748, col: OWNERS[5].look.hoodie, at: T.wevery2},
  {text: 'PHOTO!!', x: 0, y: 844, col: OWNERS[6].look.hoodie, at: T.whour},
];
const Msg: React.FC<{t: number; m: (typeof MSGS)[number]}> = ({t, m}) => {
  const k = tw(t, m.at, 0.25, backOut);
  if (k <= 0) return null;
  const w = 96 + m.text.length * 22;
  return (
    <g transform={`translate(${940 - w},${m.y}) translate(${w},42) scale(${k}) translate(${-w},-42)`} opacity={clamp01(k * 2)}>
      <rect x={6} y={6} width={w} height={84} rx={26} fill={C.ink} opacity={0.3} />
      <rect x={0} y={0} width={w} height={84} rx={26} fill={C.white} stroke={C.ink} strokeWidth={5} />
      <circle cx={42} cy={42} r={24} fill={m.col} stroke={C.ink} strokeWidth={4} />
      <text x={78} y={56} fontFamily={FONT.sans} fontWeight={800} fontSize={38} fill={C.ink}>{m.text}</text>
    </g>
  );
};
const SceneD: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD[0];
  const z = lerp(1.26, 1.16, tw(lt, 0, 0.6, easeOut));
  const jx = 330, js = 0.82;
  const ph = handOf(jx, FLOOR, js, 1, 'wave', 0.08);
  const flash = Math.max(0, 1 - Math.abs(t - T.wphotos - 0.05) / 0.12, 1 - Math.abs(t - T.whour - 0.05) / 0.12);
  const jump = Math.abs(Math.sin(t * 7.5)) * 50;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-560,-930)`}>
        <g>
          <rect x={-400} y={-300} width={1900} height={1450} fill={C.wall} />
          <rect x={90} y={380} width={250} height={220} rx={8} fill={C.navy} stroke={C.ink} strokeWidth={OW} />
          {[[130, 420], [220, 470], [290, 410], [160, 540], [270, 560]].map(([sx, sy], i) => <circle key={i} cx={sx} cy={sy} r={4} fill={C.white} opacity={0.85} />)}
          <circle cx={250} cy={440} r={26} fill={nc('#FFF6C8', BRAND.starlight)} />
          <circle cx={262} cy={432} r={22} fill={C.navy} />
          <line x1={215} y1={380} x2={215} y2={600} stroke={C.ink} strokeWidth={5} />
          <rect x={78} y={600} width={274} height={14} fill={C.metal} stroke={C.ink} strokeWidth={4} />
          <rect x={-400} y={FLOOR} width={1900} height={900} fill={C.floor} />
          <line x1={-400} y1={FLOOR} x2={1500} y2={FLOOR} stroke={C.ink} strokeWidth={OW} />
          {[1215, 1300, 1420, 1580].map((ly) => <line key={ly} x1={-400} y1={ly} x2={1500} y2={ly} stroke={C.floorLine} strokeWidth={3} />)}
          <Pet kind="grey" x={230} y={604} s={0.62} face={1} t={t} ph={2} />
          <rect x={860} y={960} width={190} height={22} rx={6} fill={C.goldDark} stroke={C.ink} strokeWidth={5} />
          <rect x={940} y={982} width={30} height={168} fill={C.goldDark} stroke={C.ink} strokeWidth={5} />
          <Pet kind="fish" x={955} y={962} s={0.72} t={t} ph={3} />
          <Person x={jx} y={FLOOR} s={js} face={1} look={JONAS} pose="wave" poseK={0.08} expr="tired" blink={lt % 1.7 > 1.56} />
          <Pet kind="parrot" caged={false} x={jx - 4} y={FLOOR - js * 648} s={0.72} face={1} t={t} ph={4} />
          <Pet kind="cat" x={190} y={FLOOR + 20} s={0.92} face={1} t={t} ph={0.3} />
          <Pet kind="dog" x={650} y={FLOOR + 20 - jump} s={0.95} face={-1} t={t} ph={1} />
          <Pet kind="bunny" x={880} y={FLOOR + 24} s={0.85} face={-1} t={t} ph={5} />
          <Pet kind="turtle" x={440} y={FLOOR + 44} s={0.62} face={1} t={t} ph={6} />
          {/* the phone, held up for a selfie */}
          <g transform={`translate(${ph[0]},${ph[1]}) rotate(-12)`}>
            <rect x={-30} y={-70} width={60} height={104} rx={12} fill={C.ink} />
            <rect x={-23} y={-60} width={46} height={80} rx={6} fill={C.sky} />
            {flash > 0 && <circle cx={0} cy={-20} r={40 + 160 * flash} fill={LAMP} opacity={flash * 0.8} />}
          </g>
        </g>
      </g>
      {MSGS.map((m, i) => <Msg key={i} t={t} m={m} />)}
      <rect x={0} y={0} width={1080} height={1920} fill={C.white} opacity={flash * 0.35} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: Jonas sells feeding visits, door to door
const N_E = OWNERS.length;
const DOOR_X = (k: number) => 380 + k * 430;
const visitAt = (k: number) => T.visitsE[k];
const visitedBy = (t: number) => {
  let n = 0;
  for (let k = 0; k < N_E; k++) if (t >= visitAt(k)) n = k + 1;
  return n;
};
const ES = 0.62;
const jonasE = (t: number) => {
  const at = (k: number) => DOOR_X(k) - 170;
  if (t <= visitAt(0) - 0.3) return at(0) - 180 + 180 * tw(t, T.sE[0], visitAt(0) - 0.3 - T.sE[0], easeOut);
  if (t <= visitAt(0)) return at(0);
  for (let k = 0; k < N_E - 1; k++) {
    if (t < visitAt(k + 1)) return lerp(at(k), at(k + 1), easeInOut(clamp01((t - visitAt(k) - 0.08) / Math.max(0.05, visitAt(k + 1) - visitAt(k) - 0.12))));
  }
  return at(N_E - 1);
};
const SceneE: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sE[0];
  const settle = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const jx = jonasE(t);
  const cam = Math.max(520, jx + 260);
  const walking = t > visitAt(0) + 0.08 && t < visitAt(N_E - 1) && t - visitAt(Math.max(0, visitedBy(t) - 1)) > 0.08;
  const bag = handOf(jx, FLOOR, ES, 1, 'carry');
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${settle * 1.2}) translate(${-cam},-880)`}>
        <rect x={-600} y={-300} width={DOOR_X(N_E) + 1400} height={FLOOR + 300} fill={C.wall} />
        <rect x={-600} y={FLOOR - 70} width={DOOR_X(N_E) + 1400} height={70} fill={C.wallDark} />
        <line x1={-600} y1={FLOOR - 70} x2={DOOR_X(N_E) + 800} y2={FLOOR - 70} stroke={C.ink} strokeWidth={4} />
        {OWNERS.map((o, i) => {
          const open = tw(t, visitAt(i) - 0.12, 0.2, easeOut);
          return (
            <g key={i}>
              <rect x={DOOR_X(i) - 95} y={600} width={190} height={FLOOR - 600} fill={open > 0 ? LAMP : C.wallDark} stroke={C.ink} strokeWidth={OW} />
              {open > 0 && <path d={`M ${DOOR_X(i) + 95} 600 L ${DOOR_X(i) + 95 + 60 * open} 570 L ${DOOR_X(i) + 95 + 60 * open} ${FLOOR + 20} L ${DOOR_X(i) + 95} ${FLOOR}`} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />}
              {open <= 0 && <circle cx={DOOR_X(i) + 62} cy={900} r={11} fill={C.gold} stroke={C.ink} strokeWidth={4} />}
              <rect x={DOOR_X(i) - 44} y={548} width={88} height={40} rx={6} fill={C.white} stroke={C.ink} strokeWidth={4} />
              <text x={DOOR_X(i)} y={580} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={28} fill={C.ink}>{o.apt}</text>
            </g>
          );
        })}
        <rect x={-600} y={FLOOR} width={DOOR_X(N_E) + 1400} height={900} fill={C.floor} />
        <line x1={-600} y1={FLOOR} x2={DOOR_X(N_E) + 800} y2={FLOOR} stroke={C.ink} strokeWidth={OW} />
        <Note x={DOOR_X(0) + 215} y={720} text="Pet visits: $15" rot={-4} k={0.74} size={32} />
        <Person x={jx} y={FLOOR} s={ES} face={1} look={JONAS} walk={walking ? t * 16 : null} pose="carry" hideBasket expr="happy" />
        {/* the food bag */}
        <g transform={`translate(${bag[0]},${bag[1] + 70})`}>
          <path d="M -50 -110 L 50 -110 L 58 0 L -58 0 Z" fill={nc('#D3A774', '#4A3C70')} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
          <circle cx={0} cy={-56} r={22} fill={C.white} stroke={C.ink} strokeWidth={4} />
          <path d="M -10 -56 L 10 -56 M -14 -62 Q -20 -66 -14 -70 M 14 -62 Q 20 -66 14 -70 M -14 -50 Q -20 -46 -14 -42 M 14 -50 Q 20 -46 14 -42" stroke={C.ink} strokeWidth={4} fill="none" strokeLinecap="round" />
        </g>
        {OWNERS.map((o, i) => {
          const v = visitAt(i);
          const pk = tw(t, v, 0.3, backOut);
          if (pk <= 0) return null;
          const hk = clamp01((t - v) / 0.8);
          const px = DOOR_X(i) + 30;
          return (
            <g key={i}>
              <Pet kind={o.kind} x={px} y={FLOOR + 34} s={(o.kind === 'parrot' ? 0.72 : 0.8) * lerp(0.4, 1, pk)} face={-1} t={t} ph={i * 1.3} />
              {hk < 1 && <Heart x={px + 70} y={FLOOR - 200 - 70 * hk} s={1.3} o={1 - hk} />}
              {hk < 1 && <text x={px - 40} y={FLOOR - 250 - 60 * hk} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={48} fill={C.teal} stroke={C.ink} strokeWidth={3} paintOrder="stroke" opacity={1 - hk * hk}>+$15</text>}
              <g transform={`translate(${DOOR_X(i) - 20},640) scale(${tw(t, v + 0.08, 0.25, backOut)})`}>
                <circle r={30} fill={C.green} stroke={C.ink} strokeWidth={5} />
                <path d="M -13 1 L -3 11 L 15 -10" stroke={C.white} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
              </g>
            </g>
          );
        })}
      </g>
      <rect x={0} y={0} width={1080} height={1920} fill={C.shade} opacity={(LOOK === 'neon' ? 2.4 : 1) * 0.14 * tw(t, T.rcpt, 0.3)} />
    </svg>
  );
};

/** Price receipt (scene E, from "for 15 dollars each"). */
const Receipt: React.FC<{t: number}> = ({t}) => {
  if (!inS(t, [T.rcpt, T.cardOut])) return null;
  const k = tw(t, T.rcpt, 0.4, backOut);
  const o = 1 - tw(t, T.cardOut - 0.2, 0.2);
  const row = (at: number, l: string, r: string, opts: {big?: boolean; color?: string; rAt?: number} = {}) => {
    const rk = tw(t, at, 0.25, easeOut);
    const rr = tw(t, opts.rAt ?? at, 0.25, backOut);
    return (
      <div style={{display: 'flex', justifyContent: 'space-between', opacity: rk, transform: `translateX(${lerp(-30, 0, rk)}px)`, fontFamily: FONT.mono, fontWeight: 700, fontSize: opts.big ? 54 : 40, lineHeight: opts.big ? '72px' : '60px', color: opts.color ?? C.ink}}>
        <span>{l}</span>
        <span style={{display: 'inline-block', opacity: Math.min(1, rr * 2), transform: `scale(${lerp(1.6, 1, rr)})`, transformOrigin: '100% 50%'}}>{r}</span>
      </div>
    );
  };
  return (
    <div style={{position: 'absolute', left: 100, top: 360, width: 850, opacity: o, transform: `translateY(${lerp(120, 0, k)}px) rotate(-1.5deg)`}}>
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 10, padding: '30px 44px 30px', boxShadow: nc(`10px 10px 0 ${C.ink}`, HARD_SHADOW)}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>FEEDING VISIT, EACH</div>
        {row(T.pros, 'Sitters (US)', '$22-$30')}
        {row(T.charge, 'Jonas', '$15', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.n140 - 0.1, 0.2)}} />
        {row(T.n140, '10 days', '$2,100', {big: true, color: C.coral, rAt: T.pay})}
        <div style={{fontFamily: FONT.mono, fontWeight: 600, fontSize: 30, color: nc(C.navy, BRAND.haze), opacity: tw(t, T.n140 + 0.15, 0.25)}}>14 visits a day, 140 visits</div>
      </div>
    </div>
  );
};

/** Counter top right on a small card (same as cases 11-13). */
const PlateCounter: React.FC<{label: string; text: string; bump: number; op: number; color: string; sub?: string}> = ({label, text, bump, op, color, sub}) => (
  <div style={{position: 'absolute', right: 52, top: 186, textAlign: 'right', opacity: op, background: C.white, border: `5px solid ${C.ink}`, borderRadius: 16, boxShadow: `6px 6px 0 ${C.ink}`, padding: '8px 18px 4px'}}>
    <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 26, color: C.ink, letterSpacing: 2}}>{label}</div>
    <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: text.length > 6 ? 62 : 72, lineHeight: '84px', color, letterSpacing: '-0.03em', transform: `scale(${1 + 0.12 * bump})`, transformOrigin: '100% 50%', fontVariantNumeric: 'tabular-nums'}}>{text}</div>
    {sub && <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 24, color: C.coral, marginBottom: 6, letterSpacing: 1}}>{sub}</div>}
  </div>
);

/** The opening hook, big (also the last frames, for the loop). */
const BigHook: React.FC<{t: number}> = ({t}) => {
  if (t >= T.h1 + 0.15) return null;
  const o = (1 - tw(t, T.h1 - 0.05, 0.18)) * (t < 0 ? clamp01((t + (T.end - T.cardOut)) / 0.3) : 1);
  const breathe = 1 + 0.015 * Math.sin(t * 5);
  return (
    <div style={{position: 'absolute', left: 40, width: 1000, top: 1220, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: nc(C.white, 'rgba(14,10,28,0.94)'), border: nc(`6px solid ${C.ink}`, '3px solid #3A2C6E'), borderRadius: 26, boxShadow: nc(`9px 9px 0 ${C.ink}`, '0 0 40px rgba(176,92,255,0.38)'), padding: '22px 34px 28px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 60, lineHeight: '70px', color: nc(C.ink, BRAND.starlight), textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How one favor</div>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 80, lineHeight: '94px', whiteSpace: 'nowrap', textTransform: 'uppercase', color: C.coral}}>became 7 pets.</div>
      </div>
    </div>
  );
};

export const Case14P1: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sQ[0]) scene = <SceneB t={t} />;
  else if (t < T.sC[0]) scene = <SceneQ t={t} />;
  else if (t < T.sC2[0]) scene = <SceneC t={t} />;
  else if (t < T.sD[0]) scene = <SceneC2 t={t} />;
  else if (t < T.sE[0]) scene = <SceneD t={t} />;
  else if (t < T.cardOut) scene = <SceneE t={t} />;
  else scene = <SceneA t={t - T.end} />;
  const cuts = [T.sB[0], T.sQ[0], T.sC[0], T.sC2[0], T.sD[0], T.sE[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  const loopT = t >= T.cardOut ? t - T.end : t;
  let hud: React.ReactNode;
  if (t < T.sE[0] || t >= T.cardOut) {
    const n = petsAt(loopT);
    const jumps = [T.reveal, ...POPQ, T.w14];
    const bump = t < T.cardOut ? Math.max(0, ...jumps.map((j) => 1 - Math.abs(t - j - 0.05) / 0.15)) : 0;
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <PlateCounter label="PETS TO FEED" text={String(n)} bump={bump} op={op} color={n >= 7 ? C.coral : C.ink} sub={t >= T.w14 && t < T.sE[0] ? '14 VISITS A DAY' : undefined} />;
  } else {
    const f = clamp01((t - T.go) / (T.pay - T.go));
    const pay = t >= T.pay ? 2100 : 15 * Math.round(140 * Math.pow(f, 1.6));
    const n = visitedBy(t);
    const bump = Math.max(0, 1 - Math.abs(t - T.pay - 0.05) / 0.2) + (n > 0 ? 0.5 * Math.max(0, 1 - (t - visitAt(n - 1)) / 0.15) : 0);
    hud = <PlateCounter text={`$${pay.toLocaleString('en-US')}`} bump={bump} label="HIS PAY" color={C.teal} op={tw(t, T.sE[0] + 0.1, 0.3) * (1 - tw(t, T.cardOut - 0.25, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 14" />
        {hud}
        <Tag t={t} at={T.sQ[0] + 0.15} until={T.sQ[1] - 0.1} text="DEC 22" y={300} />
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC2[1] - 0.1} text="TWICE A DAY" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.sD[1] - 0.1} text="DAY 3" y={300} />
        <BigHook t={loopT} />
        {t < T.cardOut && <WordCaps t={t} chunks={CAPS as CapChunk[]} />}
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
