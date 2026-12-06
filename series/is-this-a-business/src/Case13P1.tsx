import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c13p1.json';
import CAPS from './c13caps.json';
import {backOut, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, BRAND, LOOK} from './theme';
import {JONAS, Look, Person} from './Person';
import {LabelFont, SeriesPill, Tag} from './UI';
import {Clock, Note} from './Props';
import {rnd} from './Case4P1';
import {NEIGHBOURS} from './Part1';

// Case 13 "Gift assembly" (US-first, 5 Dec 2026; a December chore people anywhere know, <= 22 s, payoff in the last 3 s;
// built like 059: a TIME counter that keeps climbing). 9 PM: Jonas opens the box with his gift, a kid's bike. The box
// said 30 minutes, but 84 parts fall out (stamp + new shot at 1.4 s, A9). The instructions have no words, only pictures;
// at midnight one screw is missing; by 1 AM the handlebars are on backwards (4 hours). Every apartment has a box like
// this (40 hours). Idea: Jonas builds everyone's gifts, $40 each (fiction, his pitch); US pros charge about $50-$150 to
// assemble one item (Taskrabbit cost guide Dec 2026: 1 item $50-$80; Angi: $50-$150; bike shops $75-$120 for a boxed
// bike). 10 gifts = $400. Word-by-word captions (A8) from Whisper word times (c13caps.json, caps_c13.py).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const CARD = nc('#D3A774', '#4A3C70');      // cardboard
export const CARD_D = nc('#B88A57', '#3A2E5C');
export const LAMP = nc('#FFE7A0', '#2B2152');      // lamp light, a lit window, the phone torch
export const BIKE = C.coral;                        // the bike's frame
export const FLOOR = 1150;
export type V = [number, number];
export const P = (pts: V[]) => pts.map((p, i) => `${i ? 'L' : 'M'} ${p[0]} ${p[1]}`).join(' ');

// ---------------------------------------------------------------- the bike and its parts
export const BK = {R: 120, rw: [-190, -120] as V, fw: [190, -120] as V, bb: [-20, -105] as V, st: [-75, -320] as V, ht: [130, -318] as V, hb: [148, -262] as V, post: [-86, -372] as V, stem: [122, -384] as V};

/** A thick tube with an ink outline (like the series' limbs). */
export const Tube: React.FC<{d: string; w: number; col: string; sw: number}> = ({d, w, col, sw}) => (
  <g>
    <path d={d} stroke={C.ink} strokeWidth={w + 2 * sw} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <path d={d} stroke={col} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </g>
);

export const Wheel: React.FC<{x?: number; y?: number; r?: number; spin?: number}> = ({x = 0, y = 0, r = 120, spin = 0}) => (
  <g transform={`translate(${x},${y})`}>
    <circle r={r * 0.9} fill="none" stroke={C.metal} strokeWidth={r * 0.06} />
    {Array.from({length: 8}, (_, i) => {
      const a = spin + (i * Math.PI) / 4;
      return <line key={i} x1={0} y1={0} x2={Math.cos(a) * r * 0.88} y2={Math.sin(a) * r * 0.88} stroke={C.ink} strokeWidth={Math.max(2, r * 0.025)} />;
    })}
    <circle r={r} fill="none" stroke={C.ink} strokeWidth={r * 0.15} />
    <circle r={r * 0.11} fill={C.metal} stroke={C.ink} strokeWidth={Math.max(3, r * 0.035)} />
  </g>
);

export const barPath = (backwards: boolean) => {
  const [x, y] = BK.stem;
  return backwards ? `M ${x} ${y} Q ${x + 40} ${y - 58} ${x + 104} ${y - 40}` : `M ${x} ${y} Q ${x - 26} ${y - 50} ${x - 76} ${y - 34}`;
};
export const barGrip = (backwards: boolean): V => (backwards ? [BK.stem[0] + 104, BK.stem[1] - 40] : [BK.stem[0] - 76, BK.stem[1] - 34]);
export const Saddle: React.FC<{x: number; y: number; sw: number}> = ({x, y, sw}) => (
  <path d={`M ${x - 60} ${y - 6} Q ${x - 4} ${y - 34} ${x + 52} ${y - 12} Q ${x + 10} ${y + 10} ${x - 60} ${y - 6} Z`} fill={C.navy} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
);

/** Side-view kid's bike. Origin = ground point between the wheels, front wheel at +x. */
export const Bike: React.FC<{x: number; y: number; s?: number; col?: string; backwards?: boolean; spin?: number; crank?: number}> = ({x, y, s = 1, col = BIKE, backwards = false, spin = 0, crank = 0.7}) => {
  const sw = OW / s;
  const {rw, fw, bb, st, ht, hb, post} = BK;
  const pc: V = [bb[0] + 46 * Math.cos(crank), bb[1] + 46 * Math.sin(crank)];
  const g = barGrip(backwards);
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      <Wheel x={rw[0]} y={rw[1]} r={BK.R} spin={spin} />
      <Wheel x={fw[0]} y={fw[1]} r={BK.R} spin={spin} />
      <path d={`M ${bb[0]} ${bb[1] - 28} L ${rw[0]} ${rw[1] - 16} M ${bb[0]} ${bb[1] + 28} L ${rw[0]} ${rw[1] + 16}`} stroke={C.ink} strokeWidth={6} />
      <circle cx={rw[0]} cy={rw[1]} r={17} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      <Tube d={P([st, post])} w={13} col={C.metal} sw={sw * 0.7} />
      <Tube d={P([ht, BK.stem])} w={13} col={C.metal} sw={sw * 0.7} />
      <Tube d={barPath(backwards)} w={13} col={C.metal} sw={sw * 0.7} />
      <circle cx={g[0]} cy={g[1]} r={13} fill={C.ink} />
      <Tube d={P([rw, bb, st, rw])} w={22} col={col} sw={sw} />
      <Tube d={P([st, ht])} w={22} col={col} sw={sw} />
      <Tube d={P([bb, hb])} w={24} col={col} sw={sw} />
      <Tube d={P([ht, hb, fw])} w={18} col={col} sw={sw} />
      <Saddle x={post[0]} y={post[1]} sw={sw} />
      <circle cx={bb[0]} cy={bb[1]} r={30} fill={C.metal} stroke={C.ink} strokeWidth={sw * 0.8} />
      <Tube d={P([bb, pc])} w={10} col={C.ink} sw={2} />
      <rect x={pc[0] - 22} y={pc[1] - 8} width={44} height={16} rx={4} fill={C.navy} stroke={C.ink} strokeWidth={sw * 0.7} />
    </g>
  );
};

/** The bike as a line print (box art and the instruction sheet). */
export const BikeLines: React.FC<{x: number; y: number; s?: number; col?: string; w?: number}> = ({x, y, s = 1, col = C.ink, w = 6}) => {
  const {rw, fw, bb, st, ht, hb, post} = BK;
  return (
    <g transform={`translate(${x},${y}) scale(${s})`} stroke={col} strokeWidth={w / s} fill="none" strokeLinecap="round" strokeLinejoin="round">
      <circle cx={rw[0]} cy={rw[1]} r={BK.R} />
      <circle cx={fw[0]} cy={fw[1]} r={BK.R} />
      <path d={`${P([rw, bb, st, rw])} ${P([st, ht])} ${P([bb, hb])} ${P([ht, hb, fw])} ${P([st, post])} ${P([ht, BK.stem])}`} />
      <path d={barPath(false)} />
      <path d={`M ${post[0] - 56} ${post[1] - 6} L ${post[0] + 48} ${post[1] - 10}`} />
    </g>
  );
};

/** Loose parts (scene B): frame, fork, handlebar, saddle, pedal. Local origin = the part's middle. */
export const Part: React.FC<{kind: string; x: number; y: number; rot?: number; s?: number}> = ({kind, x, y, rot = 0, s = 1}) => {
  const sw = OW / s;
  let body: React.ReactNode = null;
  const {rw, bb, st, ht, hb} = BK;
  if (kind === 'wheel') body = <Wheel r={BK.R} />;
  if (kind === 'frame') body = (
    <g transform="translate(30,-215)">
      <Tube d={P([rw, bb, st, rw])} w={22} col={BIKE} sw={sw} />
      <Tube d={P([st, ht])} w={22} col={BIKE} sw={sw} />
      <Tube d={P([bb, hb])} w={24} col={BIKE} sw={sw} />
      <Tube d={P([ht, hb])} w={18} col={BIKE} sw={sw} />
      <circle cx={bb[0]} cy={bb[1]} r={30} fill={C.metal} stroke={C.ink} strokeWidth={sw * 0.8} />
    </g>
  );
  if (kind === 'fork') body = <Tube d={P([[0, -110], [6, -40], [40, 110]])} w={18} col={BIKE} sw={sw} />;
  if (kind === 'bar') body = (
    <g>
      <Tube d="M -90 10 Q -40 -40 0 -10 Q 40 -40 90 10" w={13} col={C.metal} sw={sw * 0.7} />
      <circle cx={-90} cy={10} r={14} fill={C.ink} />
      <circle cx={90} cy={10} r={14} fill={C.ink} />
      <Tube d="M 0 -10 L 0 50" w={13} col={C.metal} sw={sw * 0.7} />
    </g>
  );
  if (kind === 'seat') body = (
    <g>
      <Tube d="M 0 0 L 4 56" w={14} col={C.metal} sw={sw * 0.7} />
      <path d="M -74 -2 Q -20 -52 64 -22 Q 40 16 -74 -2 Z" fill={C.navy} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
    </g>
  );
  if (kind === 'pedal') body = (
    <g>
      <Tube d="M 0 0 L 44 0" w={10} col={C.ink} sw={2} />
      <rect x={30} y={-12} width={52} height={24} rx={5} fill={C.navy} stroke={C.ink} strokeWidth={sw * 0.7} />
    </g>
  );
  if (kind === 'chain') body = <ellipse rx={120} ry={34} fill="none" stroke={C.ink} strokeWidth={9} strokeDasharray="10 6" />;
  return <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>{body}</g>;
};

/** Hardware: screw, nut or washer. */
export const Bit: React.FC<{x: number; y: number; kind: number; rot?: number; s?: number}> = ({x, y, kind, rot = 0, s = 1}) => (
  <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
    {kind === 0 && (
      <g>
        <rect x={-5} y={-4} width={10} height={36} rx={2} fill={C.metal} stroke={C.ink} strokeWidth={3} />
        {[6, 14, 22].map((yy) => <line key={yy} x1={-5} y1={yy} x2={5} y2={yy + 3} stroke={C.ink} strokeWidth={2} />)}
        <rect x={-12} y={-12} width={24} height={10} rx={3} fill={C.metal} stroke={C.ink} strokeWidth={3} />
      </g>
    )}
    {kind === 1 && (
      <g>
        <path d="M 12 0 L 6 10.4 L -6 10.4 L -12 0 L -6 -10.4 L 6 -10.4 Z" fill={C.metal} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
        <circle r={4.5} fill={C.ink} />
      </g>
    )}
    {kind === 2 && <circle r={10} fill="none" stroke={C.ink} strokeWidth={8} />}
    {kind === 2 && <circle r={10} fill="none" stroke={C.metal} strokeWidth={4} />}
  </g>
);

/** "30 MIN" sticker on the box. */
export const Badge30: React.FC<{x: number; y: number; r?: number}> = ({x, y, r = 58}) => (
  <g transform={`translate(${x},${y})`}>
    <circle r={r} fill={C.gold} stroke={C.ink} strokeWidth={OW} />
    <text y={r * 0.12} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={r * 0.9} fill={C.ink}>30</text>
    <text y={r * 0.6} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={r * 0.36} fill={C.ink} letterSpacing={1}>MIN</text>
  </g>
);

/** A small cardboard box with tape (3/4 view). Origin = bottom centre of the front. */
export const SmallBox: React.FC<{x: number; y: number; w?: number; h?: number; sw?: number; print?: boolean}> = ({x, y, w = 170, h = 130, sw = 5, print = true}) => {
  const d = w * 0.22, dy = d * 0.6, x0 = x - w / 2, x1 = x + w / 2, yt = y - h;
  return (
    <g>
      <path d={`M ${x1} ${yt} L ${x1 + d} ${yt - dy} L ${x1 + d} ${y - dy} L ${x1} ${y} Z`} fill={CARD_D} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <rect x={x0} y={yt} width={w} height={h} fill={CARD} stroke={C.ink} strokeWidth={sw} />
      <path d={`M ${x0} ${yt} L ${x0 + d} ${yt - dy} L ${x1 + d} ${yt - dy} L ${x1} ${yt} Z`} fill={CARD} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <line x1={x0 + d / 2} y1={yt - dy / 2} x2={x1 + d / 2} y2={yt - dy / 2} stroke={CARD_D} strokeWidth={sw * 1.6} />
      {print && <BikeLines x={x} y={y - h * 0.18} s={w / 1000} w={3} />}
    </g>
  );
};

/** A built gift: 0 bike, 1 dollhouse, 2 desk. Origin = ground centre. */
export const Gift: React.FC<{kind: number; x: number; y: number; s?: number}> = ({kind, x, y, s = 1}) => {
  const sw = OW / s;
  if (kind === 0) return <Bike x={x} y={y} s={0.44 * s} col={[BIKE, C.teal, C.lilac][Math.floor(x / 7) % 3]} />;
  if (kind === 1) return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      <path d="M -100 0 L -100 -150 L 0 -240 L 100 -150 L 100 0 Z" fill={C.pink} stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" />
      <path d="M -122 -140 L 0 -258 L 122 -140" stroke={C.coral} strokeWidth={26} fill="none" strokeLinejoin="round" />
      <path d="M -122 -140 L 0 -258 L 122 -140" stroke={C.ink} strokeWidth={4} fill="none" strokeLinejoin="round" />
      {[[-62, -118], [22, -118], [-20, -186]].map(([wx, wy], i) => <rect key={i} x={wx} y={wy} width={40} height={40} fill={C.glass} stroke={C.ink} strokeWidth={sw * 0.7} />)}
      <rect x={-22} y={-70} width={44} height={70} fill={C.navy} stroke={C.ink} strokeWidth={sw * 0.7} />
      <line x1={-100} y1={-150} x2={100} y2={-150} stroke={C.ink} strokeWidth={sw * 0.6} />
    </g>
  );
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      <rect x={-110} y={-150} width={220} height={22} rx={4} fill={C.teal} stroke={C.ink} strokeWidth={sw} />
      <rect x={-100} y={-128} width={14} height={128} fill={C.tealLight} stroke={C.ink} strokeWidth={sw * 0.8} />
      <rect x={86} y={-128} width={14} height={128} fill={C.tealLight} stroke={C.ink} strokeWidth={sw * 0.8} />
      <rect x={20} y={-128} width={66} height={56} fill={C.tealLight} stroke={C.ink} strokeWidth={sw * 0.8} />
      <circle cx={53} cy={-100} r={6} fill={C.ink} />
      <rect x={-60} y={-200} width={70} height={50} rx={4} fill={C.gold} stroke={C.ink} strokeWidth={sw * 0.8} />
    </g>
  );
};

// ---------------------------------------------------------------- the running number
/** Minutes of building at time t (9 PM + this = the wall clock). */
const KF: V[] = [[-0.33, 0], [T.reveal, 20], [T.w30, 32], [T.sB[1], 60], [T.sC[1], 130], [T.wmid, 180], [T.sD[1], 200], [T.w1am, 240]];
const litAt = (t: number) => (t < T.wins0 ? 0 : Math.min(9, 1 + Math.floor(((t - T.wins0) / (T.wins1 - T.wins0)) * 9)));
const minutesAt = (t: number) => {
  if (t >= T.sF[0]) return 240 + 240 * litAt(t);
  if (t <= KF[0][0]) return 0;
  for (let i = 1; i < KF.length; i++) {
    if (t <= KF[i][0]) return lerp(KF[i - 1][1], KF[i][1], (t - KF[i - 1][0]) / (KF[i][0] - KF[i - 1][0]));
  }
  return 240;
};
const fmtTime = (m: number) => {
  const mm = Math.max(0, Math.round(m));
  return `${Math.floor(mm / 60)}h ${String(mm % 60).padStart(2, '0')}m`;
};

// ---------------------------------------------------------------- the living room
export const Room: React.FC<{clockMin: number; night?: number; children?: React.ReactNode}> = ({clockMin, night = 0, children}) => (
  <g>
    <rect x={-400} y={-300} width={1900} height={1450} fill={C.wall} />
    <rect x={90} y={380} width={250} height={220} rx={8} fill={C.navy} stroke={C.ink} strokeWidth={OW} />
    {[[130, 420], [220, 470], [290, 410], [160, 540], [270, 560]].map(([sx, sy], i) => <circle key={i} cx={sx} cy={sy} r={4} fill={C.white} opacity={0.85} />)}
    <circle cx={250} cy={440} r={26} fill={nc('#FFF6C8', BRAND.starlight)} />
    <circle cx={262} cy={432} r={22} fill={C.navy} />
    <line x1={215} y1={380} x2={215} y2={600} stroke={C.ink} strokeWidth={5} />
    <rect x={78} y={600} width={274} height={14} fill={C.metal} stroke={C.ink} strokeWidth={4} />
    <Clock x={880} y={470} r={64} minutes={clockMin} />
    {night > 0 && <rect x={-400} y={-300} width={1900} height={1450} fill={C.shade} opacity={0.24 * night} />}
    <rect x={-400} y={FLOOR} width={1900} height={900} fill={C.floor} />
    <line x1={-400} y1={FLOOR} x2={1500} y2={FLOOR} stroke={C.ink} strokeWidth={OW} />
    {[1215, 1300, 1420, 1580].map((ly) => <line key={ly} x1={-400} y1={ly} x2={1500} y2={ly} stroke={C.floorLine} strokeWidth={3} />)}
    {children}
  </g>
);

// ---------------------------------------------------------------- scene A: 9 PM, Jonas cuts the box open
const BOXA = {x0: 440, w: 560, h: 330, d: 80};
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.04, 1.12, tw(t, -0.7, T.reveal + 0.7, easeInOut));
  const shake = t > T.reveal - 0.25 ? Math.sin(t * 90) * 4 : 0;
  const {x0, w, h, d} = BOXA;
  const x1 = x0 + w, yt = FLOOR - h, dy = d * 0.6;
  const flap = lerp(0.08, 1, tw(t, -0.8, T.reveal + 0.8, easeOut)) + 0.05 * Math.sin(t * 13);
  const fh = 150 * flap;
  const k = 0.88 + 0.12 * Math.sin(t * 15);                   // sawing with the box cutter
  const js = 0.95, jx = 250;
  const hand: V = [jx + js * (195 + 45 * k), FLOOR + js * (-185 - 140 * k)];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(${540 + shake},860) scale(${push}) translate(-600,-880)`}>
        <Room clockMin={minutesAt(t)}>
          {/* back flap */}
          <path d={`M ${x0 + d} ${yt - dy} L ${x1 + d} ${yt - dy} L ${x1 + d - 20} ${yt - dy - fh * 0.8} L ${x0 + d + 20} ${yt - dy - fh * 0.8} Z`} fill={CARD_D} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
          {/* side + front + the open top */}
          <path d={`M ${x1} ${yt} L ${x1 + d} ${yt - dy} L ${x1 + d} ${FLOOR - dy} L ${x1} ${FLOOR} Z`} fill={CARD_D} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
          <path d={`M ${x0} ${yt} L ${x0 + d} ${yt - dy} L ${x1 + d} ${yt - dy} L ${x1} ${yt} Z`} fill={C.ink} opacity={0.8} />
          {/* parts peeking out */}
          <g opacity={clamp01(flap * 1.5)}>
            <circle cx={x0 + 190} cy={yt - 10} r={70} fill="none" stroke={C.ink} strokeWidth={14} />
            <path d={`M ${x0 + 320} ${yt + 4} L ${x0 + 380} ${yt - 70 * flap} L ${x0 + 450} ${yt}`} stroke={BIKE} strokeWidth={20} fill="none" strokeLinecap="round" />
          </g>
          <rect x={x0} y={yt} width={w} height={h} fill={CARD} stroke={C.ink} strokeWidth={OW} />
          <BikeLines x={x0 + w * 0.47} y={FLOOR - 30} s={0.56} col={C.ink} w={5} />
          <text x={x0 + 150} y={yt + 66} fontFamily={FONT.sans} fontWeight={900} fontSize={50} fill={C.coral}>EASY!</text>
          <Badge30 x={x1 - 80} y={yt + 86} />
          {/* front flap */}
          <path d={`M ${x0} ${yt} L ${x1} ${yt} L ${x1 - 16} ${yt - fh} L ${x0 + 16} ${yt - fh} Z`} fill={CARD} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
          <line x1={x0 + 40} y1={yt - fh * 0.5} x2={x1 - 40} y2={yt - fh * 0.5} stroke={CARD_D} strokeWidth={6} opacity={0.6} />
          <Person x={jx} y={FLOOR} s={js} face={1} look={JONAS} pose="reach" poseK={k} expr="neutral" />
          {/* box cutter */}
          <g transform={`translate(${hand[0]},${hand[1]}) rotate(-30)`}>
            <rect x={-6} y={-12} width={60} height={24} rx={6} fill={C.coral} stroke={C.ink} strokeWidth={4} />
            <path d="M 54 -8 L 84 -2 L 54 8 Z" fill={C.metal} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
          </g>
        </Room>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: 84 parts on the floor
const BOXB = {x: 230, y: 470, rot: -8};                    // the box, lying on its side (top left)
const BADGE_B: V = [330, 540];                             // where the 30 MIN sticker sits on screen (world coords)
const MOUTH: V = [440, 520];
const PARTS: {kind: string; x: number; y: number; rot: number; s: number}[] = [
  {kind: 'wheel', x: 270, y: 900, rot: 0, s: 1.05},
  {kind: 'wheel', x: 780, y: 830, rot: 0, s: 1.05},
  {kind: 'frame', x: 560, y: 1080, rot: 12, s: 0.95},
  {kind: 'bar', x: 880, y: 1100, rot: -18, s: 1.1},
  {kind: 'seat', x: 170, y: 1140, rot: -8, s: 1.3},
  {kind: 'fork', x: 960, y: 610, rot: 30, s: 1},
  {kind: 'pedal', x: 420, y: 1210, rot: -10, s: 1},
  {kind: 'pedal', x: 700, y: 1220, rot: 160, s: 1},
  {kind: 'chain', x: 560, y: 700, rot: -6, s: 0.9},
];
const BITS = Array.from({length: 46}, (_, i) => ({x: 110 + rnd(i + 200) * 860, y: 660 + rnd(i + 300) * 560, kind: i % 3, rot: rnd(i + 400) * 360}));
const fly = (t: number, i: number) => tw(t, T.reveal - 0.14 + 0.022 * i, 0.42, backOut);

const SceneB: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sB[0];
  const hit = lerp(1.14, 1.0, tw(lt, 0, 0.45, easeOut));
  const zk = tw(t, T.w30 - 0.12, 0.35, easeInOut) * (1 - tw(t, T.w84 - 0.18, 0.38, easeInOut));
  const z = hit * lerp(1, 1.75, zk);
  const fx = lerp(540, BADGE_B[0], zk), fy = lerp(860, BADGE_B[1], zk);
  const pulse = 1 + 0.06 * Math.max(0, 1 - Math.abs(t - T.w84 - 0.15) / 0.2);
  const xk = tw(t, T.wbut, 0.3, easeOut);
  const stamp = tw(t, T.reveal, 0.2, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(${-fx},${-fy})`}>
        <rect x={-300} y={-300} width={1700} height={2400} fill={C.floor} />
        {[380, 560, 760, 980, 1200, 1440].map((ly, i) => <line key={ly} x1={-300} y1={ly} x2={1400} y2={ly - 40 + i * 6} stroke={C.floorLine} strokeWidth={4} />)}
        {/* the box on its side, open towards the parts */}
        <g transform={`translate(${BOXB.x},${BOXB.y}) rotate(${BOXB.rot})`}>
          <rect x={-330} y={-110} width={540} height={230} fill={CARD} stroke={C.ink} strokeWidth={OW} />
          <path d="M 210 -110 L 250 -140 L 250 90 L 210 120 Z" fill={C.ink} opacity={0.85} />
          <path d="M 210 -110 L 300 -190 L 330 -150 L 250 -140 Z" fill={CARD_D} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
          <path d="M 210 120 L 310 170 L 320 120 L 250 90 Z" fill={CARD_D} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
          <BikeLines x={-110} y={100} s={0.42} w={4} />
          <text x={-300} y={-58} fontFamily={FONT.sans} fontWeight={900} fontSize={40} fill={C.coral}>EASY!</text>
        </g>
        <Badge30 x={BADGE_B[0]} y={BADGE_B[1]} r={44} />
        {xk > 0 && (
          <g stroke={C.coral} strokeWidth={11} strokeLinecap="round" fill="none">
            <path d={`M ${BADGE_B[0] - 56} ${BADGE_B[1] - 50} L ${BADGE_B[0] + 56} ${BADGE_B[1] + 50}`} strokeDasharray="160" strokeDashoffset={160 * (1 - clamp01(xk * 2))} />
            <path d={`M ${BADGE_B[0] + 56} ${BADGE_B[1] - 50} L ${BADGE_B[0] - 56} ${BADGE_B[1] + 50}`} strokeDasharray="160" strokeDashoffset={160 * (1 - clamp01(xk * 2 - 1))} />
          </g>
        )}
        {/* torn hardware bag */}
        <path d="M 470 640 L 560 610 L 600 690 L 520 730 L 488 700 Z" fill={C.glass} opacity={0.75 * clamp01(fly(t, 0) * 2)} stroke={C.ink} strokeWidth={4} />
        {BITS.map((b, i) => {
          const k = fly(t, 4 + (i % 20));
          if (k <= 0) return null;
          const bx = lerp(MOUTH[0], b.x, k), by = lerp(MOUTH[1], b.y, k) - Math.sin(clamp01(k) * Math.PI) * 120;
          return <Bit key={i} x={bx} y={by} kind={b.kind} rot={b.rot + (1 - clamp01(k)) * 400} s={1.4 * pulse} />;
        })}
        {PARTS.map((p, i) => {
          const k = fly(t, i);
          if (k <= 0) return null;
          const px = lerp(MOUTH[0], p.x, k), py = lerp(MOUTH[1], p.y, k) - Math.sin(clamp01(k) * Math.PI) * 220;
          return <Part key={i} kind={p.kind} x={px} y={py} rot={p.rot + (1 - clamp01(k)) * 200} s={p.s * lerp(0.5, 1, clamp01(k)) * pulse} />;
        })}
      </g>
      {stamp > 0 && (
        <g transform={`translate(520,500) rotate(-6) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2) * (1 - tw(t, T.w30 - 0.2, 0.25))}>
          <rect x={-250} y={-56} width={500} height={104} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
          <text x={0} y={26} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={72} fill={C.coral}>84 PARTS!</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: the instructions (no words)
const Panel: React.FC<{x: number; y: number; n: number; children: React.ReactNode}> = ({x, y, n, children}) => (
  <g transform={`translate(${x},${y})`}>
    <rect x={0} y={0} width={330} height={390} fill="none" stroke={C.ink} strokeWidth={4} />
    <circle cx={42} cy={42} r={28} fill={C.navy} />
    <text x={42} y={55} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={36} fill={C.paper}>{n}</text>
    {children}
  </g>
);
const Dash: React.FC<{d: string}> = ({d}) => <path d={d} stroke={C.ink} strokeWidth={4} strokeDasharray="12 10" fill="none" />;
const Sheet: React.FC = () => (
  <g>
    <rect x={-380} y={-470} width={760} height={940} fill={C.white} stroke={C.ink} strokeWidth={OW} />
    <text x={350} y={-430} textAnchor="end" fontFamily={FONT.mono} fontWeight={700} fontSize={30} fill={C.ink}>1/40</text>
    <Panel x={-360} y={-410} n={1}>
      <Wheel x={120} y={250} r={78} />
      <Tube d="M 250 90 L 256 150 L 280 260" w={12} col={BIKE} sw={5} />
      <Dash d="M 205 250 L 270 250" />
    </Panel>
    <Panel x={30} y={-410} n={2}>
      <Bit x={110} y={170} kind={0} s={3} />
      <Bit x={230} y={190} kind={1} s={3} />
      <Dash d="M 110 270 L 230 230" />
      <text x={170} y={350} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={48} fill={C.ink}>x8</text>
    </Panel>
    <Panel x={-360} y={0} n={3}>
      <Tube d="M 70 150 Q 120 100 165 130 Q 210 100 260 150" w={12} col={C.metal} sw={5} />
      <Tube d="M 165 130 L 165 200" w={12} col={C.metal} sw={5} />
      <Dash d="M 165 220 L 165 290" />
      <Tube d="M 140 300 L 200 360" w={18} col={BIKE} sw={5} />
    </Panel>
    <Panel x={30} y={0} n={4}>
      <BikeLines x={165} y={300} s={0.5} w={5} />
      <path d="M 220 110 L 250 140 L 300 80" stroke={C.green} strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </Panel>
  </g>
);
const SceneC: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC[0];
  const inK = tw(lt, 0, 0.35, backOut);
  const flip = tw(t, T.wpics - 0.05, 0.4, easeInOut);
  const rot = -5 + 180 * flip + 1.5 * Math.sin(t * 3);
  const z = lerp(1.06, 1.0, tw(lt, 0, 0.6, easeOut)) * lerp(0.85, 1, inK);
  const q = (at: number) => tw(t, at, 0.25, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <rect x={0} y={0} width={1080} height={1920} fill={C.floor} />
      {[300, 560, 860, 1180, 1500].map((ly) => <line key={ly} x1={0} y1={ly} x2={1080} y2={ly + 30} stroke={C.floorLine} strokeWidth={4} />)}
      <Part kind="wheel" x={-20} y={1180} s={1.2} />
      {BITS.slice(0, 12).map((b, i) => <Bit key={i} x={60 + (i * 83) % 960} y={1150 + (i % 3) * 40} kind={b.kind} rot={b.rot} s={1.3} />)}
      <g transform={`translate(540,760) rotate(${rot}) scale(${z})`}>
        <Sheet />
      </g>
      {[[150, 500, T.wwords - 0.05, -12], [940, 440, T.wwords + 0.1, 10], [930, 1080, T.wwords + 0.25, -6]].map(([x, y, at, r], i) => {
        const k = q(at);
        if (k <= 0) return null;
        return (
          <text key={i} x={x} y={y} transform={`rotate(${r},${x},${y}) scale(1)`} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={130 * k} fill={C.coral} stroke={C.ink} strokeWidth={6} paintOrder="stroke">?</text>
        );
      })}
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: midnight, one screw missing
export const Couch: React.FC = () => (
  <g>
    <rect x={600} y={760} width={560} height={170} rx={40} fill={C.teal} stroke={C.ink} strokeWidth={OW} />
    <rect x={600} y={900} width={560} height={150} rx={26} fill={C.teal} stroke={C.ink} strokeWidth={OW} />
    <rect x={640} y={880} width={250} height={60} rx={22} fill={C.tealLight} stroke={C.ink} strokeWidth={OW} />
    <rect x={900} y={880} width={250} height={60} rx={22} fill={C.tealLight} stroke={C.ink} strokeWidth={OW} />
    <rect x={560} y={850} width={90} height={200} rx={34} fill={C.teal} stroke={C.ink} strokeWidth={OW} />
    {[620, 1120].map((lx) => <rect key={lx} x={lx} y={1050} width={22} height={100} fill={C.ink} />)}
    <rect x={600} y={1050} width={560} height={100} fill={C.ink} opacity={0.55} />
  </g>
);
const SceneD: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD[0];
  const z = lerp(1.28, 1.16, tw(lt, 0, 0.5, easeOut));
  const js = 0.78, jx = 40, py = FLOOR - 40, ang = 82;
  const ca = Math.cos((ang * Math.PI) / 180), sa = Math.sin((ang * Math.PI) / 180);
  const hl: V = [138 * js, -650 * js];                     // the raised hand of the 'wave' pose (local)
  const ph: V = [jx + hl[0] * ca - hl[1] * sa, py + hl[0] * sa + hl[1] * ca];
  const sweep = 14 * Math.sin(t * 4);
  const card = tw(t, T.sD[0] + 0.1, 0.35, backOut);
  const miss = tw(t, T.wmiss, 0.3, backOut);
  const ring = 1 + 0.1 * Math.sin(t * 12);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-600,-870)`}>
        <Room clockMin={minutesAt(t)} night={1.4}>
          <Couch />
          {/* the torch beam under the couch */}
          <path d={`M ${ph[0] + 12} ${ph[1] - 10} L 1170 ${1040 + sweep} L 1170 ${1150} L ${ph[0] + 12} ${ph[1] + 4} Z`} fill={LAMP} opacity={0.75} />
          <ellipse cx={760} cy={1132} rx={42} ry={14} fill={C.metal} stroke={C.ink} strokeWidth={3} opacity={0.9} />
          <path d="M 860 1140 Q 870 1100 900 1104 L 940 1112 Q 960 1130 930 1142 Z" fill={C.pink} stroke={C.ink} strokeWidth={4} />
          <ellipse cx={1010} cy={1138} rx={18} ry={8} fill={C.goldDark} stroke={C.ink} strokeWidth={3} />
          {/* Jonas on the floor, face down, phone torch in hand */}
          <g transform={`translate(${jx},${py}) rotate(${ang})`}>
            <Person x={0} y={0} s={js} face={1} look={JONAS} pose="wave" poseK={0.08} expr="annoyed" />
          </g>
          <rect x={ph[0] - 8} y={ph[1] - 26} width={22} height={44} rx={6} fill={C.ink} />
          <circle cx={ph[0] + 12} cy={ph[1] - 4} r={7} fill={LAMP} />
        </Room>
      </g>
      {/* the parts list: 8 screws, 7 here */}
      {card > 0 && (
        <g transform={`translate(540,520) rotate(-3) scale(${card})`}>
          <rect x={-380} y={-110} width={760} height={220} rx={16} fill={C.white} stroke={C.ink} strokeWidth={OW} />
          <text x={-340} y={22} fontFamily={FONT.sans} fontWeight={900} fontSize={64} fill={C.ink}>8x</text>
          {Array.from({length: 7}, (_, i) => <Bit key={i} x={-190 + i * 62} y={-26} kind={0} s={2.1} />)}
          <g transform={`translate(${-190 + 7 * 62},10)`}>
            <rect x={-20} y={-60} width={40} height={110} rx={6} fill="none" stroke={C.ink} strokeWidth={4} strokeDasharray="10 8" />
            {miss > 0 && <circle r={70 * ring * miss} fill="none" stroke={C.coral} strokeWidth={10} />}
          </g>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: 1 AM, the handlebars on backwards
const BIKE_E = {x: 600, s: 1.15};
const SceneE: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sE[0];
  const settle = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const zk = tw(t, T.wback - 0.1, 0.4, easeInOut);
  const bar: V = [BIKE_E.x + (BK.stem[0] + 54) * BIKE_E.s, FLOOR + (BK.stem[1] - 30) * BIKE_E.s];
  const z = settle * lerp(1, 1.55, zk);
  const fx = lerp(560, bar[0], zk), fy = lerp(900, bar[1] + 120, zk);
  const ring = tw(t, T.wback, 0.3, backOut);
  const wob = zk > 0.5 ? 2 * Math.sin(t * 30) * (1 - tw(t, T.wback + 0.3, 0.4)) : 0;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(${540 + wob},860) scale(${z}) translate(${-fx},${-fy})`}>
        <Room clockMin={minutesAt(t)} night={1.2}>
          <Person x={110} y={FLOOR} s={0.78} face={1} look={JONAS} sit expr="tired" pose="idle" blink={lt % 1.6 > 1.45} />
          <Bike x={BIKE_E.x} y={FLOOR} s={BIKE_E.s} backwards />
          {[[300, 1190, 0], [950, 1200, 1], [1010, 1176, 2]].map(([x, y, k], i) => <Bit key={i} x={x} y={y} kind={k} rot={i * 50} s={1.4} />)}
          {ring > 0 && <circle cx={bar[0]} cy={bar[1]} r={110 * ring} fill="none" stroke={C.coral} strokeWidth={10} strokeDasharray="22 12" />}
        </Room>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene F: every apartment has a box like this
const WIN_ORDER = [8, 3, 5, 1, 9, 6, 2, 7, 4];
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
const SceneF: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sF[0];
  const z = lerp(1.12, 1.0, tw(lt, 0, 0.7, easeOut));
  const lit = litAt(t);
  const cols = [180, 640];
  const looks: Look[] = [JONAS, ...NEIGHBOURS.map((n) => n.look)];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <rect x={-100} y={-100} width={1280} height={1400} fill={C.navy} />
        {Array.from({length: 18}, (_, i) => <circle key={i} cx={40 + rnd(i + 3) * 1000} cy={120 + rnd(i + 40) * 240} r={3 + 2 * rnd(i + 9)} fill={C.white} opacity={0.5 + 0.4 * Math.sin(t * 3 + i)} />)}
        <circle cx={950} cy={330} r={46} fill={nc('#FFF6C8', BRAND.starlight)} />
        <circle cx={968} cy={318} r={40} fill={C.navy} />
        <rect x={110} y={360} width={860} height={840} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
        <rect x={90} y={340} width={900} height={30} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 5}, (_, r) => cols.map((cx, c) => {
          const apt = r * 2 + c;
          const y = 400 + r * 160;
          const order = apt === 0 ? -1 : WIN_ORDER.indexOf(apt);
          const on = apt === 0 || order < lit;
          const pk = apt === 0 ? 1 : tw(t, T.wins0 + (order / 9) * (T.wins1 - T.wins0), 0.2, backOut);
          return (
            <g key={apt}>
              <rect x={cx} y={y} width={260} height={124} rx={6} fill={on ? LAMP : C.ink} stroke={C.ink} strokeWidth={5} />
              {on && (
                <g transform={`translate(${cx + 130},${y + 124}) scale(${clamp01(pk) * 0.2 + 0.8}) translate(${-cx - 130},${-y - 124})`} opacity={clamp01(pk * 2)}>
                  <clipPath id={`w13${apt}`}><rect x={cx + 3} y={y + 3} width={254} height={118} /></clipPath>
                  <g clipPath={`url(#w13${apt})`}>
                    <MiniFolk x={cx + 60} y={y + 124} look={looks[apt]} t={t} ph={apt} />
                    {apt === 0 ? <Bike x={cx + 180} y={y + 122} s={0.2} backwards /> : <SmallBox x={cx + 175} y={y + 124} w={110} h={70} sw={3} />}
                    {apt !== 0 && <Wheel x={cx + 236} y={y + 98} r={24} />}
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

// ---------------------------------------------------------------- scene G: Dec 23, Jonas builds everyone's gifts
const N_G = 10;
const DOOR_X = (k: number) => 360 + k * 440;
const SPOT = (k: number) => DOOR_X(k) + 190;
const APTS = ['1A', '1B', '2A', '2B', '3A', '3B', '4A', '4B', '5A', '5B'];
const buildAt = (k: number) => T.builds[k];
const builtBy = (t: number) => {
  let n = 0;
  for (let k = 0; k < N_G; k++) if (t >= buildAt(k)) n = k + 1;
  return n;
};
const GS = 0.62;                                   // Jonas's scale in scene G
const jonasG = (t: number) => {
  const at = (k: number) => SPOT(k) - 175;
  if (t <= buildAt(0) - 0.3) return at(0) - 160 + 160 * tw(t, T.sG[0], buildAt(0) - 0.3 - T.sG[0], easeOut);
  if (t <= buildAt(0)) return at(0);
  for (let k = 0; k < N_G - 1; k++) {
    if (t < buildAt(k + 1)) return lerp(at(k), at(k + 1), easeInOut(clamp01((t - buildAt(k) - 0.06) / Math.max(0.05, buildAt(k + 1) - buildAt(k) - 0.1))));
  }
  return at(N_G - 1);
};
export const Drill: React.FC<{x: number; y: number; t: number; on: boolean}> = ({x, y, t, on}) => (
  <g transform={`translate(${x},${y})`}>
    <rect x={-14} y={-8} width={30} height={64} rx={8} fill={C.ink} />
    <rect x={-30} y={-40} width={84} height={40} rx={14} fill={C.teal} stroke={C.ink} strokeWidth={4} />
    <rect x={54} y={-28} width={18} height={16} fill={C.metal} stroke={C.ink} strokeWidth={3} />
    <line x1={72} y1={-20} x2={104} y2={-20} stroke={C.metal} strokeWidth={6} strokeLinecap="round" />
    {on && <path d={`M 108 -34 l 10 ${8 + 4 * Math.sin(t * 60)} M 108 -6 l 10 ${-8 - 4 * Math.sin(t * 60)}`} stroke={C.gold} strokeWidth={5} strokeLinecap="round" />}
  </g>
);
const SceneG: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sG[0];
  const settle = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const jx = jonasG(t);
  const cam = Math.max(500, jx + 250);
  const n = builtBy(t);
  const working = n > 0 && n <= N_G && t - buildAt(n - 1) < 0.25;
  const walking = t > buildAt(0) && t < buildAt(N_G - 1) && !working;
  const k = 0.55 + (working ? 0.1 * Math.sin(t * 40) : 0);
  const hand: V = [jx + GS * (195 + 45 * k), FLOOR + GS * (-185 - 140 * k)];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${settle * 1.1}) translate(${-cam},-850)`}>
        <rect x={-400} y={-300} width={DOOR_X(N_G) + 1200} height={FLOOR + 300} fill={C.wall} />
        <rect x={-400} y={FLOOR - 70} width={DOOR_X(N_G) + 1200} height={70} fill={C.wallDark} />
        <line x1={-400} y1={FLOOR - 70} x2={DOOR_X(N_G) + 800} y2={FLOOR - 70} stroke={C.ink} strokeWidth={4} />
        {Array.from({length: N_G}, (_, i) => (
          <g key={i}>
            <rect x={DOOR_X(i) - 95} y={600} width={190} height={FLOOR - 600} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
            <rect x={DOOR_X(i) - 70} y={630} width={140} height={200} rx={6} fill="none" stroke={C.ink} strokeWidth={4} opacity={0.5} />
            <circle cx={DOOR_X(i) + 62} cy={900} r={11} fill={C.gold} stroke={C.ink} strokeWidth={4} />
            <rect x={DOOR_X(i) - 44} y={548} width={88} height={40} rx={6} fill={C.white} stroke={C.ink} strokeWidth={4} />
            <text x={DOOR_X(i)} y={580} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={28} fill={C.ink}>{APTS[i]}</text>
          </g>
        ))}
        <rect x={-400} y={FLOOR} width={DOOR_X(N_G) + 1200} height={900} fill={C.floor} />
        <line x1={-400} y1={FLOOR} x2={DOOR_X(N_G) + 800} y2={FLOOR} stroke={C.ink} strokeWidth={OW} />
        <Note x={DOOR_X(0) + 222} y={720} text="I build gifts: $40" rot={-4} k={0.72} size={32} />
        {Array.from({length: N_G}, (_, i) => {
          const b = buildAt(i);
          const pk = tw(t, b, 0.28, backOut);
          if (pk <= 0) return <SmallBox key={i} x={SPOT(i)} y={FLOOR} w={190} h={140} />;
          const sp = 1 - Math.abs(t - b - 0.05) / 0.16;
          return (
            <g key={i}>
              <g transform={`translate(${SPOT(i)},${FLOOR}) scale(${lerp(0.4, 1, pk)}) translate(${-SPOT(i)},${-FLOOR})`}>
                <Gift kind={i % 3} x={SPOT(i)} y={FLOOR} />
              </g>
              {sp > 0 && (
                <g transform={`translate(${SPOT(i) + 60},${FLOOR - 230}) scale(${0.6 + sp})`} opacity={sp}>
                  <path d="M 0 -60 L 14 -14 L 60 0 L 14 14 L 0 60 L -14 14 L -60 0 L -14 -14 Z" fill={C.gold} stroke={C.ink} strokeWidth={4} />
                </g>
              )}
              <g transform={`translate(${SPOT(i)},${FLOOR - 300}) scale(${tw(t, b + 0.08, 0.25, backOut)})`}>
                <circle r={30} fill={C.green} stroke={C.ink} strokeWidth={5} />
                <path d="M -13 1 L -3 11 L 15 -10" stroke={C.white} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
              </g>
            </g>
          );
        })}
        <Person x={jx} y={FLOOR} s={GS} face={1} look={JONAS} walk={walking ? t * 16 : null} pose={walking ? 'idle' : 'reach'} poseK={k} expr="happy" />
        {!walking && <Drill x={hand[0]} y={hand[1]} t={t} on={working} />}
      </g>
      <rect x={0} y={0} width={1080} height={1920} fill={C.shade} opacity={(LOOK === 'neon' ? 2.4 : 1) * 0.14 * tw(t, T.rcpt, 0.3)} />
    </svg>
  );
};

/** Price receipt (scene G, during the pay line). */
const Receipt: React.FC<{t: number}> = ({t}) => {
  if (!inS(t, [T.rcpt, T.cardOut])) return null;
  const k = tw(t, T.rcpt, 0.4, backOut);
  const o = 1 - tw(t, T.cardOut - 0.2, 0.2);
  const row = (at: number, l: string, r: string, opts: {big?: boolean; color?: string; rAt?: number} = {}) => {
    const rk = tw(t, at, 0.25, easeOut);
    const rr = tw(t, opts.rAt ?? at, 0.25, backOut);
    return (
      <div style={{display: 'flex', justifyContent: 'space-between', opacity: rk, transform: `translateX(${lerp(-30, 0, rk)}px)`, fontFamily: FONT.mono, fontWeight: 700, fontSize: opts.big ? 50 : 38, lineHeight: opts.big ? '70px' : '58px', color: opts.color ?? C.ink}}>
        <span>{l}</span>
        <span style={{display: 'inline-block', opacity: Math.min(1, rr * 2), transform: `scale(${lerp(1.6, 1, rr)})`, transformOrigin: '100% 50%'}}>{r}</span>
      </div>
    );
  };
  return (
    <div style={{position: 'absolute', left: 100, top: 360, width: 850, opacity: o, transform: `translateY(${lerp(120, 0, k)}px) rotate(-1.5deg)`}}>
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 10, padding: '30px 44px 34px', boxShadow: nc(`10px 10px 0 ${C.ink}`, HARD_SHADOW)}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>ASSEMBLY, PER GIFT</div>
        {row(T.pros, 'Pros (US)', '$50-$150')}
        {row(T.charge, 'Jonas', '$40', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.n10 - 0.1, 0.2)}} />
        {row(T.n10, '10 gifts', '$400', {big: true, color: C.coral, rAt: T.pay})}
      </div>
    </div>
  );
};

/** Counter top right on a small card (same as cases 11-12). */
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
        <div style={{fontFamily: nc(FONT.sans, FONT.display), fontWeight: nc('900', '800') as any, fontSize: 60, lineHeight: '70px', color: nc(C.ink, BRAND.starlight), textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How one bike</div>
        <div style={{fontWeight: 900, fontSize: 80, lineHeight: '94px', whiteSpace: 'nowrap', textTransform: 'uppercase', ...(LOOK === 'neon' ? {fontFamily: FONT.display, backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'} : {fontFamily: FONT.sans, color: C.coral})}}>became 4 hours.</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- A8: word-by-word captions (as case 12)
export type CapWord = {w: string; t: number};
export type CapChunk = {at: number; until: number; words: CapWord[]};
export const WordCaps: React.FC<{t: number; chunks: CapChunk[]; y?: number}> = ({t, chunks, y = 1290}) => {
  const c = chunks.find((ch) => t >= ch.at && t < ch.until);
  if (!c) return null;
  const k = tw(t, c.at, 0.12, backOut);
  let act = 0;
  c.words.forEach((w, i) => { if (t >= w.t - 0.04) act = i; });
  const text = c.words.map((w) => w.w).join(' ');
  const fs = Math.min(96, 820 / Math.max(1, text.length * 0.66));
  const words = (fill: (i: number) => string) => c.words.map((w, i) => (
    <tspan key={i} fill={fill(i)} dx={i ? fs * 0.12 : 0}>{(i ? ' ' : '') + w.w}</tspan>
  ));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
      <g transform={`translate(540,${y}) scale(${lerp(0.82, 1, k)})`} opacity={clamp01(k * 2)}>
        <text x={7} y={7} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={fs} stroke={C.ink} strokeWidth={18} strokeLinejoin="round" fill={C.ink} style={{whiteSpace: 'pre'}}>{words(() => C.ink)}</text>
        <text x={0} y={0} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={fs} stroke={C.ink} strokeWidth={18} strokeLinejoin="round" paintOrder="stroke" style={{whiteSpace: 'pre'}}>{words((i) => (i === act ? C.gold : nc('#FFFFFF', BRAND.starlight)))}</text>
      </g>
    </svg>
  );
};

export const Case13P1: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sC[0]) scene = <SceneB t={t} />;
  else if (t < T.sD[0]) scene = <SceneC t={t} />;
  else if (t < T.sE[0]) scene = <SceneD t={t} />;
  else if (t < T.sF[0]) scene = <SceneE t={t} />;
  else if (t < T.sG[0]) scene = <SceneF t={t} />;
  else if (t < T.cardOut) scene = <SceneG t={t} />;
  else scene = <SceneA t={t - T.end} />;
  const cuts = [T.sB[0], T.sC[0], T.sD[0], T.sE[0], T.sF[0], T.sG[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  const loopT = t >= T.cardOut ? t - T.end : t;
  let hud: React.ReactNode;
  if (t < T.sG[0] || t >= T.cardOut) {
    const m = minutesAt(loopT);
    const jumps = [T.reveal, T.w30, T.wmid, T.w1am, ...Array.from({length: 9}, (_, k) => T.wins0 + (k / 9) * (T.wins1 - T.wins0))];
    const bump = t < T.cardOut ? Math.max(0, ...jumps.map((j) => 1 - Math.abs(t - j - 0.05) / 0.15)) : 0;
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <PlateCounter label="TIME BUILDING" text={fmtTime(m)} bump={bump} op={op} color={m >= 240 ? C.coral : C.ink} sub={t >= T.sF[0] && t < T.sG[0] ? 'ALL 10 APARTMENTS' : undefined} />;
  } else {
    const n = builtBy(t);
    const bump = Math.max(0, 1 - Math.abs(t - T.pay - 0.05) / 0.2) + (n > 0 ? 0.5 * Math.max(0, 1 - (t - buildAt(n - 1)) / 0.15) : 0);
    hud = <PlateCounter text={`$${40 * n}`} bump={bump} label="HIS PAY" color={C.teal} op={tw(t, T.sG[0] + 0.1, 0.3) * (1 - tw(t, T.cardOut - 0.25, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 13" />
        {hud}
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="10 PM" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.sD[1] - 0.1} text="MIDNIGHT" y={300} />
        <Tag t={t} at={T.sE[0] + 0.15} until={T.sE[1] - 0.1} text="1 AM" y={300} />
        <Tag t={t} at={T.sF[0] + 0.15} until={T.sF[1] - 0.1} text="EVERY APARTMENT" y={300} />
        <Tag t={t} at={T.sG[0] + 0.15} until={T.rcpt - 0.1} text="DEC 23" y={300} />
        <BigHook t={loopT} />
        {t < T.cardOut && <WordCaps t={t} chunks={CAPS as CapChunk[]} />}
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
