import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c15p1.json';
import CAPS from './c15caps.json';
import {backOut, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, BRAND, LOOK} from './theme';
import {JONAS, Look, Person, Pose} from './Person';
import {LabelFont, SeriesPill, Tag} from './UI';
import {Clock, Note} from './Props';
import {rnd} from './Case4P1';
import {NEIGHBOURS} from './Part1';
import {CapChunk, CARD, CARD_D, FLOOR, LAMP, SmallBox, WordCaps} from './Case13P1';

// Case 15 "Holiday shipping" (US-first, 11 Dec 2026; a December problem every American knows: the post office line
// out the door in the busiest shipping week of the year; built like 022/059/065/076 with a TIME IN LINE counter from
// frame 0). Dec 14: Jonas waits in the snow with one box. OUT THE DOOR! + a new shot at 1.4 s (A9): the line runs out
// of the post office and down the block. Inside, after an hour (1h 00m), the box doesn't fit the size frame: WRONG
// SIZE!; he repacks it and walks back to the end of the line, which is longer now (2h 00m). The whole building has
// gifts to ship (10 windows, 20h 00m). Idea: Jonas packs and labels everyone's boxes in the lobby on Sunday, $4 a box
// (fiction, his pitch); pack-and-ship stores about $5-$25 to pack a box (FedEx Office Miami $5.49 for a small cube;
// ThePricer basic packing $10-$25). 50 boxes = $200. Word-by-word captions (A8, c15caps.json).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const mod = (a: number, m: number) => ((a % m) + m) % m;

// ---------------------------------------------------------------- colours (only C.*, BRAND.* or nc())
const BRICK = nc('#B9644E', '#3A2050');
const BRICK_D = nc('#9C513E', '#2A1840');
const SKY_W = nc('#C9D9E6', '#140E2A');           // overcast winter sky
const STREET = nc('#9AA1AE', '#1D1540');
const SKY_NIGHT = C.navy;

// ---------------------------------------------------------------- cast
const NB = NEIGHBOURS;
const CLERK: Look = {hoodie: C.navy, pants: C.ink, hair: C.hair, skin: C.skin2, shoes: C.ink, hairStyle: 'short'};
const SP = 0.62;                                   // street scale of the people
const LINE_X = (i: number) => 470 - i * 125;       // the line outside, first at the door
const N_LINE = 11;
const JX0 = LINE_X(N_LINE);                         // Jonas's spot in frame 0
const JX1 = LINE_X(N_LINE + 2);                     // ... and after "started the line again" (2 more people)
const DOOR_X = 640;
const POSES: Pose[] = ['carry', 'phone', 'carry', 'idle', 'carry', 'carry', 'phone', 'carry', 'idle', 'carry', 'carry', 'phone', 'carry'];
const GIFT_COLS = [C.coral, C.teal, C.lilac, C.green, C.pink, C.sky, C.gold];

/** A shipping box held in the 'carry' pose (drawn after the Person, so it sits in front of the chest). */
const HeldBox: React.FC<{x: number; y: number; s: number; face?: 1 | -1; w?: number; h?: number; label?: boolean; tapeX?: number; gift?: string}> = ({x, y, s, face = 1, w = 180, h = 150, label = true, tapeX = 0, gift}) => {
  const cx = x + face * s * 143, by = y - s * 275;
  const bw = w * s, bh = h * s;
  return (
    <g>
      {gift
        ? <g>
            <rect x={cx - bw / 2} y={by - bh} width={bw} height={bh} rx={4} fill={gift} stroke={C.ink} strokeWidth={OW * 0.8} />
            <rect x={cx - bw * 0.07} y={by - bh} width={bw * 0.14} height={bh} fill={C.gold} stroke={C.ink} strokeWidth={3} />
            <path d={`M ${cx} ${by - bh} q -${bw * 0.25} -${bh * 0.35} -${bw * 0.05} -${bh * 0.02} M ${cx} ${by - bh} q ${bw * 0.25} -${bh * 0.35} ${bw * 0.05} -${bh * 0.02}`} stroke={C.ink} strokeWidth={4} fill={C.gold} />
          </g>
        : <SmallBox x={cx} y={by} w={bw} h={bh} sw={OW * 0.8} print={false} />}
      {!gift && label && <rect x={cx - bw * 0.3} y={by - bh * 0.62} width={bw * 0.42} height={bh * 0.3} fill={C.white} stroke={C.ink} strokeWidth={3} />}
      {!gift && label && [0, 1, 2].map((r) => <line key={r} x1={cx - bw * 0.25} y1={by - bh * (0.55 - r * 0.07)} x2={cx + bw * 0.05} y2={by - bh * (0.55 - r * 0.07)} stroke={C.ink} strokeWidth={2.5} opacity={0.6} />)}
      {tapeX > 0 && <path d={`M ${cx - bw / 2} ${by - bh * 0.5} L ${cx - bw / 2 + bw * tapeX} ${by - bh * 0.5}`} stroke={nc('#D8B57A', '#6A5A90')} strokeWidth={bh * 0.16} opacity={0.9} />}
    </g>
  );
};

/** Screen-space snow; the loop pre-roll shows scene A at t - end, so the seam is continuous. */
const Flakes: React.FC<{t: number; n?: number; o?: number}> = ({t, n = 46, o = 0.95}) => (
  <g>
    {Array.from({length: n}, (_, i) => {
      const sp = 70 + 70 * rnd(i + 7);
      const fx = rnd(i + 3) * 1120 - 20 + 22 * Math.sin(t * 1.3 + i);
      const fy = mod(rnd(i + 50) * 2000 + t * sp, 2000) - 40;
      return <circle key={i} cx={fx} cy={fy} r={4 + 5 * rnd(i + 21)} fill={C.white} opacity={o * (0.6 + 0.4 * rnd(i + 9))} />;
    })}
  </g>
);

const Breath: React.FC<{x: number; y: number; t: number; s: number; face?: 1 | -1; ph?: number}> = ({x, y, t, s, face = 1, ph = 0}) => {
  const k = mod(t * 0.8 + ph, 1);
  if (k > 0.55) return null;
  const u = k / 0.55;
  return <circle cx={x + face * s * (96 + 30 * u)} cy={y - s * (560 + 150 * u)} r={s * (10 + 24 * u)} fill={C.white} opacity={0.8 * (1 - u)} />;
};

// ---------------------------------------------------------------- the street: the post office and the line
const SW = FLOOR;
const Street: React.FC<{t: number; jx: number | null; jwalk?: boolean; extra?: number; boxTape?: number; jy?: number; js?: number}> = ({t, jx, jwalk = false, extra = 0, boxTape = 0, jy = SW, js = SP}) => {
  const n = N_LINE + extra;
  return (
    <g>
      <rect x={-2400} y={-1400} width={5600} height={SW + 1400} fill={SKY_W} />
      {/* the building next door, behind the line */}
      <rect x={-2400} y={120} width={2920} height={SW - 120} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
      {Array.from({length: 7}, (_, c) => [0, 1].map((r) => (
        <g key={`${c}${r}`}>
          <rect x={-2250 + c * 380} y={250 + r * 300} width={200} height={190} rx={6} fill={C.glass} stroke={C.ink} strokeWidth={5} />
          <line x1={-2150 + c * 380} y1={250 + r * 300} x2={-2150 + c * 380} y2={440 + r * 300} stroke={C.ink} strokeWidth={4} />
          <rect x={-2262 + c * 380} y={440 + r * 300} width={224} height={14} fill={C.metal} stroke={C.ink} strokeWidth={4} />
          <path d={`M ${-2252 + c * 380} ${438 + r * 300} q 50 -22 100 0 q 50 -22 100 0`} fill={C.white} stroke={C.ink} strokeWidth={3} />
        </g>
      )))}
      <rect x={-2400} y={SW - 60} width={2920} height={60} fill={C.wallDark} stroke={C.ink} strokeWidth={4} />
      {/* the post office */}
      <rect x={520} y={220} width={1000} height={SW - 220} fill={BRICK} stroke={C.ink} strokeWidth={OW} />
      {Array.from({length: 14}, (_, r) => <line key={r} x1={520} y1={290 + r * 62} x2={1520} y2={290 + r * 62} stroke={BRICK_D} strokeWidth={3} opacity={0.5} />)}
      <rect x={500} y={196} width={1040} height={40} fill={BRICK_D} stroke={C.ink} strokeWidth={OW} />
      <path d="M 500 196 q 60 -26 130 0 q 70 -26 140 0 q 70 -26 140 0 q 70 -26 140 0 q 70 -26 140 0 q 70 -26 140 0 q 70 -26 210 0 Z" fill={C.white} stroke={C.ink} strokeWidth={4} />
      <rect x={560} y={300} width={620} height={130} rx={10} fill={C.white} stroke={C.ink} strokeWidth={OW} />
      <text x={870} y={392} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={80} fill={C.ink} letterSpacing={3}>POST OFFICE</text>
      {/* windows with the line inside */}
      {[790, 1150].map((wx) => (
        <g key={wx}>
          <rect x={wx} y={540} width={300} height={380} rx={6} fill={LAMP} stroke={C.ink} strokeWidth={OW} />
          {[0, 1, 2].map((k) => (
            <g key={k} opacity={0.5}>
              <circle cx={wx + 60 + k * 95} cy={760} r={28} fill={C.shade} />
              <rect x={wx + 30 + k * 95} y={792} width={60} height={130} rx={24} fill={C.shade} />
            </g>
          ))}
          <line x1={wx + 150} y1={540} x2={wx + 150} y2={920} stroke={C.ink} strokeWidth={5} />
          <rect x={wx - 12} y={920} width={324} height={18} fill={C.metal} stroke={C.ink} strokeWidth={4} />
        </g>
      ))}
      {/* the open door, warm light inside */}
      <rect x={DOOR_X - 85} y={640} width={170} height={SW - 640} fill={LAMP} stroke={C.ink} strokeWidth={OW} />
      <path d={`M ${DOOR_X - 85} 640 L ${DOOR_X - 140} 612 L ${DOOR_X - 140} ${SW + 14} L ${DOOR_X - 85} ${SW}`} fill={C.glass} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      {/* wreath above the door */}
      <circle cx={DOOR_X} cy={570} r={44} fill="none" stroke={C.green} strokeWidth={24} />
      <circle cx={DOOR_X} cy={570} r={44} fill="none" stroke={C.ink} strokeWidth={3} strokeDasharray="6 10" />
      <path d={`M ${DOOR_X - 22} 618 L ${DOOR_X} 604 L ${DOOR_X + 22} 618 L ${DOOR_X + 14} 592 L ${DOOR_X - 14} 592 Z`} fill={C.coral} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
      {/* sidewalk, snow, street */}
      <rect x={-2400} y={SW} width={5600} height={240} fill={C.metal} />
      <line x1={-2400} y1={SW} x2={3200} y2={SW} stroke={C.ink} strokeWidth={OW} />
      {Array.from({length: 20}, (_, i) => <line key={i} x1={-2300 + i * 280} y1={SW} x2={-2360 + i * 280} y2={SW + 240} stroke={C.floorLine} strokeWidth={3} opacity={0.6} />)}
      <path d={`M -2400 ${SW + 240} ${Array.from({length: 40}, (_, i) => `q 70 ${-30 - 20 * rnd(i)} 140 0`).join(' ')} L 3200 ${SW + 290} L -2400 ${SW + 290} Z`} fill={C.white} stroke={C.ink} strokeWidth={4} />
      <rect x={-2400} y={SW + 290} width={5600} height={1400} fill={STREET} />
      {/* the line */}
      {Array.from({length: n}, (_, i) => {
        const x = LINE_X(i);
        const nb = NB[(i * 4 + 1) % 9];
        const pose = POSES[i % POSES.length];
        const sway = 3 * Math.sin(t * 1.7 + i * 1.3);
        return (
          <g key={i}>
            <Person x={x + sway} y={SW} s={SP} face={1} look={nb.look} pose={pose} poseK={0.5} hideBasket expr={i % 3 === 0 ? 'annoyed' : 'tired'} blink={mod(t + i * 0.7, 2.6) > 2.47} tap={i % 4 === 1 ? t * 9 : 0} />
            {pose === 'carry' && <HeldBox x={x + sway} y={SW} s={SP} gift={i % 3 === 2 ? GIFT_COLS[i % 7] : undefined} />}
          </g>
        );
      })}
      {jx !== null && (
        <g>
          <Person x={jx} y={jy} s={js} face={jwalk ? -1 : 1} look={JONAS} pose="carry" hideBasket walk={jwalk ? t * 15 : null} expr="tired" blink={mod(t, 2.3) > 2.18} tap={jwalk ? 0 : t * 10} />
          <HeldBox x={jx} y={jy} s={js} face={jwalk ? -1 : 1} w={jwalk ? 160 : 190} h={jwalk ? 130 : 160} tapeX={boxTape} label={false} />
          {!jwalk && <Breath x={jx} y={jy} t={t} s={js} ph={0.4} />}
        </g>
      )}
    </g>
  );
};

/** Stamp (white card, coral border), as in cases 11-14. */
const Stamp: React.FC<{t: number; at: number; until: number; text: string; x: number; y: number; rot?: number; w?: number}> = ({t, at, until, text, x, y, rot = -7, w = 560}) => {
  const k = tw(t, at, 0.2, backOut);
  if (k <= 0 || t > until) return null;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
      <g transform={`translate(${x},${y}) rotate(${rot}) scale(${lerp(2.2, 1, k)})`} opacity={Math.min(1, k * 2) * (1 - tw(t, until - 0.25, 0.2))}>
        <rect x={-w / 2 + 8} y={-52} width={w} height={110} rx={12} fill={C.ink} opacity={0.25} />
        <rect x={-w / 2} y={-60} width={w} height={110} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
        <text x={0} y={28} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={80} fill={C.coral}>{text}</text>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene A: Dec 14, Jonas at the end of the line (frame 0)
const SceneA: React.FC<{t: number}> = ({t}) => {
  const z = lerp(1.24, 1.32, tw(t, -0.6, T.reveal + 0.6, easeInOut));
  const shiver = Math.sin(t * 61) * 2.2;
  const cx = JX0 + 190, cy = SW - 258;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(${540 + shiver},880) scale(${z}) translate(${-cx},${-cy})`}>
        <Street t={t} jx={JX0} />
      </g>
      <Flakes t={t} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: wide, the line runs out of the door
const SceneB: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sB[0];
  const z = lerp(0.55, 0.47, tw(lt, 0, 0.7, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,930) scale(${z}) translate(${-108},${-800})`}>
        <Street t={t} jx={JX0} />
        {/* Jonas, ringed */}
        <circle cx={JX0 + 50} cy={SW - 210} r={220} fill="none" stroke={C.coral} strokeWidth={16} opacity={tw(lt, 0.2, 0.2)} />
      </g>
      <Flakes t={t} n={60} o={0.8} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: inside at the counter, WRONG SIZE!
const SceneC: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC[0];
  const z = lerp(1.12, 1.02, tw(lt, 0, 0.7, easeOut)) * lerp(1, 1.08, tw(t, T.wwrong - 0.4, 0.5, easeInOut));
  const CT = 860;                                   // counter top
  const slide = tw(t, T.wbox - 0.2, T.wwrong - 0.12 - T.wbox + 0.2, easeInOut);
  const bounce = t > T.wwrong - 0.12 ? Math.sin(clamp01((t - T.wwrong + 0.12) / 0.5) * Math.PI) * 50 * (1 - clamp01((t - T.wwrong) / 0.8)) : 0;
  const bx = lerp(250, 372, slide) - bounce;
  const minutes = minutesAt(t);
  const shake = Math.abs(t - T.wwrong) < 0.25 ? Math.sin(t * 90) * 4 : 0;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(${540 + shake},900) scale(${z}) translate(-440,-900)`}>
        <rect x={-400} y={-300} width={1900} height={1500} fill={C.wall} />
        {/* garland */}
        <path d={`M -400 330 ${Array.from({length: 10}, () => 'q 95 70 190 0').join(' ')}`} stroke={C.green} strokeWidth={26} fill="none" />
        {Array.from({length: 10}, (_, i) => <circle key={i} cx={-305 + i * 190} cy={366} r={13} fill={[C.coral, C.gold, C.sky][i % 3]} stroke={C.ink} strokeWidth={3} />)}
        <Clock x={720} y={500} r={86} minutes={minutes} />
        {/* the NEXT sign */}
        <rect x={150} y={440} width={250} height={96} rx={10} fill={C.ink} />
        <text x={275} y={508} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={56} fill={C.gold} letterSpacing={4}>NEXT</text>
        {/* clerk behind the counter */}
        <Person x={790} y={1160} s={0.86} face={-1} look={CLERK} pose={t > T.wwrong + 0.1 ? 'shrug' : 'idle'} expr={t > T.wwrong - 0.1 ? 'annoyed' : 'neutral'} blink={mod(lt, 2.1) > 1.98} />
        {/* counter */}
        <rect x={-400} y={CT} width={1900} height={30} fill={C.white} stroke={C.ink} strokeWidth={OW} />
        <rect x={-400} y={CT + 30} width={1900} height={500} fill={C.tealLight} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 9}, (_, i) => <line key={i} x1={-300 + i * 220} y1={CT + 30} x2={-300 + i * 220} y2={CT + 530} stroke={C.ink} strokeWidth={4} opacity={0.35} />)}
        {/* the size frame */}
        <g>
          <rect x={430} y={CT - 190} width={22} height={190} fill={C.metal} stroke={C.ink} strokeWidth={5} />
          <rect x={608} y={CT - 190} width={22} height={190} fill={C.metal} stroke={C.ink} strokeWidth={5} />
          <rect x={430} y={CT - 200} width={200} height={22} fill={C.metal} stroke={C.ink} strokeWidth={5} />
          <rect x={470} y={CT - 262} width={120} height={44} rx={6} fill={C.white} stroke={C.ink} strokeWidth={4} />
          <text x={530} y={CT - 228} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink}>MAX</text>
        </g>
        {/* Jonas's box on the counter, too big */}
        <SmallBox x={bx - 60} y={CT} w={250} h={210} sw={OW} print={false} />
        {t > T.wwrong - 0.12 && <path d={`M ${bx + 80} ${CT - 230} l 30 -30 M ${bx + 100} ${CT - 200} l 40 -12 M ${bx + 70} ${CT - 250} l 6 -40`} stroke={C.coral} strokeWidth={8} strokeLinecap="round" opacity={1 - clamp01((t - T.wwrong) / 0.6)} />}
        {/* Jonas */}
        <Person x={40} y={1160} s={0.86} face={1} look={JONAS} pose="reach" poseK={lerp(0.35, 0.6, slide)} expr={t > T.wwrong ? 'shock' : 'tired'} blink={mod(lt, 2.4) > 2.28} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: repacked, back to the end of the line
const SceneD: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD[0];
  const walk = tw(t, T.wrepack + 0.55, T.wagain - 0.05 - T.wrepack - 0.55, easeInOut);
  const jx = lerp(DOOR_X - 40, JX1, walk);
  const walking = walk > 0.01 && walk < 0.99;
  const z = lerp(1.05, 0.9, tw(lt, 0, 0.6, easeOut));
  const cx = Math.min(jx + 180, DOOR_X + 40), cy = SW - 300;
  const tape = tw(t, T.wrepack - 0.05, 0.6, easeOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(${-cx},${-cy})`}>
        <Street t={t} jx={jx} jwalk={walking || walk < 0.01} extra={2} boxTape={tape} jy={SW + 90} js={0.7} />
      </g>
      <Flakes t={t} n={50} o={0.85} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: the whole building, night, 10 windows
const WIN = {w: 260, h: 150, cols: [180, 640], row0: 440, rowH: 172};
const APTS = ['5A', '5B', '4A', '4B', '3A', '3B', '2A', '2B', '1A', '1B'];
const litAt = (t: number) => {
  let n = 0;
  for (const w of T.wins) if (t >= w) n++;
  return n;
};
const SceneE: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sE[0];
  const z = lerp(1.12, 1.0, tw(lt, 0, 0.8, easeOut));
  const n = litAt(t);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-540,-880)`}>
        <rect x={-200} y={-200} width={1480} height={1500} fill={SKY_NIGHT} />
        {Array.from({length: 14}, (_, i) => <circle key={i} cx={40 + rnd(i + 3) * 1000} cy={120 + rnd(i + 40) * 220} r={3 + 2 * rnd(i + 9)} fill={C.white} opacity={0.7} />)}
        <rect x={110} y={400} width={860} height={900} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
        <rect x={90} y={380} width={900} height={30} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        <path d="M 90 382 q 60 -34 130 -6 q 80 -30 160 -2 q 80 -34 170 -4 q 90 -30 170 -2 q 70 -26 170 0 L 990 384 Z" fill={C.white} stroke={C.ink} strokeWidth={4} />
        {APTS.map((apt, k) => {
          const r = 5 - parseInt(apt[0], 10), c = apt[1] === 'A' ? 0 : 1;
          const x = WIN.cols[c], y = WIN.row0 + r * WIN.rowH;
          const on = k < n;
          const pk = tw(t, T.wins[k], 0.3, backOut);
          const nbk = NB[(k * 2 + 3) % 9];
          return (
            <g key={apt}>
              <rect x={x} y={y} width={WIN.w} height={WIN.h} rx={6} fill={on ? LAMP : C.ink} stroke={C.ink} strokeWidth={5} />
              <clipPath id={`c15w${apt}`}><rect x={x + 3} y={y + 3} width={WIN.w - 6} height={WIN.h - 6} /></clipPath>
              {on && (
                <g clipPath={`url(#c15w${apt})`}>
                  {k === 0
                    ? <Person x={x + 70} y={y + WIN.h + 120} s={0.32} face={1} look={JONAS} expr="tired" ow={3} />
                    : <Person x={x + 70} y={y + WIN.h + 120} s={0.32} face={1} look={nbk.look} expr={k % 2 ? 'annoyed' : 'tired'} ow={3} />}
                  <g transform={`translate(${x + 180},${y + WIN.h - 4}) scale(${lerp(0.4, 1, pk)}) translate(${-x - 180},${-y - WIN.h + 4})`}>
                    <SmallBox x={x + 160} y={y + WIN.h - 4} w={84} h={58} sw={3.5} print={false} />
                    <rect x={x + 196} y={y + WIN.h - 52} width={44} height={48} rx={3} fill={GIFT_COLS[k % 7]} stroke={C.ink} strokeWidth={3.5} />
                    <rect x={x + 213} y={y + WIN.h - 52} width={10} height={48} fill={C.gold} stroke={C.ink} strokeWidth={2} />
                    <SmallBox x={x + 168} y={y + WIN.h - 66} w={64} h={44} sw={3.5} print={false} />
                  </g>
                </g>
              )}
              <rect x={x - 10} y={y + WIN.h} width={WIN.w + 20} height={12} fill={C.metal} stroke={C.ink} strokeWidth={4} />
              <path d={`M ${x - 10} ${y + WIN.h} q ${WIN.w / 4} -14 ${WIN.w / 2 + 10} 0 q ${WIN.w / 4} -14 ${WIN.w / 2 + 10} 0`} fill={C.white} stroke={C.ink} strokeWidth={3} />
              <text x={x + 14} y={y + 34} fontFamily={FONT.sans} fontWeight={900} fontSize={26} fill={on ? C.ink : C.white} opacity={0.75}>{apt}</text>
              {k === 0 && <rect x={x - 6} y={y - 6} width={WIN.w + 12} height={WIN.h + 12} rx={10} fill="none" stroke={C.gold} strokeWidth={8} />}
            </g>
          );
        })}
        <rect x={488} y={1160} width={104} height={140} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        <rect x={-200} y={1300} width={1480} height={1200} fill={C.metal} />
        <line x1={-200} y1={1300} x2={1280} y2={1300} stroke={C.ink} strokeWidth={OW} />
        <path d={`M -200 1300 ${Array.from({length: 12}, (_, i) => `q 60 ${-24 - 14 * rnd(i + 5)} 124 0`).join(' ')} L 1280 1330 L -200 1330 Z`} fill={C.white} stroke={C.ink} strokeWidth={4} />
      </g>
      <Flakes t={t} n={40} o={0.8} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene F: Sunday, the lobby: Jonas packs and labels
const N_F = 50;
const boxAt = (k: number) => T.boxesF[k];
const packedBy = (t: number) => {
  let n = 0;
  for (let k = 0; k < N_F; k++) if (t >= boxAt(k)) n = k + 1;
  return n;
};
const STACK = (k: number): [number, number] => [640 + (k % 5) * 84, FLOOR - Math.floor(k / 5) * 60];
const TABLE_Y = 900;
const SceneF: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sF[0];
  const z = lerp(1.1, 1.0, tw(lt, 0, 0.6, easeOut));
  const n = packedBy(t);
  const prevAt = n > 0 ? boxAt(n - 1) : T.sF[0];
  const nextAt = n < N_F ? boxAt(n) : T.cardOut + 1;
  const pk = clamp01((t - prevAt) / Math.max(0.12, nextAt - prevAt));   // progress on the box on the table
  const labelOut = clamp01((pk - 0.15) / 0.5);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-540,-880)`}>
        <rect x={-300} y={-300} width={1700} height={FLOOR + 300} fill={C.wall} />
        {/* mailboxes on the lobby wall */}
        <rect x={110} y={320} width={420} height={300} rx={8} fill={C.metal} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 10}, (_, i) => {
          const mx = 130 + (i % 5) * 78, my = 340 + Math.floor(i / 5) * 136;
          return (
            <g key={i}>
              <rect x={mx} y={my} width={68} height={120} rx={4} fill={C.white} stroke={C.ink} strokeWidth={4} />
              <text x={mx + 34} y={my + 30} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={20} fill={C.ink}>{APTS[i]}</text>
              <circle cx={mx + 52} cy={my + 70} r={6} fill={C.ink} />
            </g>
          );
        })}
        <Note x={800} y={420} text="Packing: $4 a box" rot={-4} k={1.12} size={30} />
        <rect x={-300} y={FLOOR - 70} width={1700} height={70} fill={C.wallDark} />
        <rect x={-300} y={FLOOR} width={1700} height={900} fill={C.floor} />
        <line x1={-300} y1={FLOOR} x2={1400} y2={FLOOR} stroke={C.ink} strokeWidth={OW} />
        {[1215, 1300, 1420].map((ly) => <line key={ly} x1={-300} y1={ly} x2={1400} y2={ly} stroke={C.floorLine} strokeWidth={3} />)}
        {/* Jonas behind the table */}
        <Person x={170} y={FLOOR} s={0.78} face={1} look={JONAS} pose="reach" poseK={0.35 + 0.25 * Math.abs(Math.sin(pk * Math.PI))} expr="happy" blink={mod(lt, 2.2) > 2.08} />
        {/* the folding table */}
        <rect x={60} y={TABLE_Y} width={520} height={26} rx={6} fill={CARD_D} stroke={C.ink} strokeWidth={OW} />
        <path d={`M 110 ${TABLE_Y + 26} L 170 ${FLOOR} M 530 ${TABLE_Y + 26} L 470 ${FLOOR} M 170 ${TABLE_Y + 26} L 110 ${FLOOR} M 470 ${TABLE_Y + 26} L 530 ${FLOOR}`} stroke={C.ink} strokeWidth={9} strokeLinecap="round" />
        {/* the label printer */}
        <rect x={96} y={TABLE_Y - 92} width={130} height={92} rx={12} fill={C.metal} stroke={C.ink} strokeWidth={OW} />
        <rect x={116} y={TABLE_Y - 80} width={46} height={18} rx={4} fill={C.green} stroke={C.ink} strokeWidth={3} />
        <g transform={`translate(226,${TABLE_Y - 56})`}>
          <rect x={-4} y={0} width={20 + 70 * labelOut} height={44} fill={C.white} stroke={C.ink} strokeWidth={3} />
          {labelOut > 0.5 && [0, 1].map((r) => <line key={r} x1={8} y1={14 + r * 14} x2={8 + 50 * labelOut} y2={14 + r * 14} stroke={C.ink} strokeWidth={3} opacity={0.6} />)}
        </g>
        {/* tape gun */}
        <g transform={`translate(520,${TABLE_Y - 8}) rotate(${-10 + 8 * Math.sin(t * 9)})`}>
          <circle cx={0} cy={-34} r={30} fill={nc('#D8B57A', '#6A5A90')} stroke={C.ink} strokeWidth={5} />
          <circle cx={0} cy={-34} r={12} fill={C.wall} stroke={C.ink} strokeWidth={4} />
          <path d="M -26 -6 L 30 -6 L 18 10 L -20 10 Z" fill={C.coral} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
        </g>
        {/* the box on the table: gets taped, then labeled */}
        {n < N_F && t >= T.go - 0.4 && (
          <g>
            <SmallBox x={380} y={TABLE_Y} w={170} h={120} sw={OW * 0.8} print={false} />
            <rect x={295} y={TABLE_Y - 66} width={170 * clamp01(pk / 0.4)} height={18} fill={nc('#D8B57A', '#6A5A90')} opacity={0.9} />
            {pk > 0.55 && <rect x={330} y={TABLE_Y - 102} width={78} height={44} fill={C.white} stroke={C.ink} strokeWidth={3} />}
          </g>
        )}
        {/* the stack of done boxes */}
        {Array.from({length: n}, (_, k) => {
          const [sx, sy] = STACK(k);
          const fk = tw(t, boxAt(k), 0.22, easeOut);
          const x = lerp(380, sx, fk), y = lerp(TABLE_Y, sy, fk) - Math.sin(fk * Math.PI) * 90;
          return (
            <g key={k}>
              <SmallBox x={x} y={y} w={70} h={52} sw={3.5} print={false} />
              <rect x={x - 22} y={y - 40} width={28} height={18} fill={C.white} stroke={C.ink} strokeWidth={2.5} />
            </g>
          );
        })}
        {Array.from({length: n}, (_, k) => {
          const hk = clamp01((t - boxAt(k)) / 0.7);
          if (hk >= 1 || (k > 12 && k % 4 !== 0)) return null;
          const [sx, sy] = STACK(k);
          return <text key={`p${k}`} x={sx} y={sy - 90 - 60 * hk} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={46} fill={C.teal} stroke={C.ink} strokeWidth={3} paintOrder="stroke" opacity={1 - hk * hk}>+$4</text>;
        })}
      </g>
      <rect x={0} y={0} width={1080} height={1920} fill={C.shade} opacity={(LOOK === 'neon' ? 2.4 : 1) * 0.14 * tw(t, T.rcpt, 0.3)} />
    </svg>
  );
};

/** Price receipt (scene F, from "for 4 dollars each"). */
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
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>PACKING ONE BOX</div>
        {row(T.pros, 'Stores (US)', '$5-$25')}
        {row(T.charge, 'Jonas', '$4', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.n50 - 0.1, 0.2)}} />
        {row(T.n50, '50 boxes', '$200', {big: true, color: C.coral, rAt: T.pay})}
        <div style={{fontFamily: FONT.mono, fontWeight: 600, fontSize: 30, color: nc(C.navy, BRAND.haze), opacity: tw(t, T.n50 + 0.15, 0.25)}}>10 apartments, 5 boxes each</div>
      </div>
    </div>
  );
};

/** Counter top right on a small card (same as cases 11-14). */
const PlateCounter: React.FC<{label: string; text: string; bump: number; op: number; color: string; sub?: string}> = ({label, text, bump, op, color, sub}) => (
  <div style={{position: 'absolute', right: 52, top: 186, textAlign: 'right', opacity: op, background: C.white, border: `5px solid ${C.ink}`, borderRadius: 16, boxShadow: `6px 6px 0 ${C.ink}`, padding: '8px 18px 4px'}}>
    <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 26, color: C.ink, letterSpacing: 2}}>{label}</div>
    <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: text.length > 6 ? 62 : 72, lineHeight: '84px', color, letterSpacing: '-0.03em', transform: `scale(${1 + 0.12 * bump})`, transformOrigin: '100% 50%', fontVariantNumeric: 'tabular-nums'}}>{text}</div>
    {sub && <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 24, color: C.coral, marginBottom: 6, letterSpacing: 1}}>{sub}</div>}
  </div>
);

// ---------------------------------------------------------------- the running number: TIME IN LINE
type KP = [number, number];
const KF: KP[] = [[-0.4, 0], [T.reveal, 7], [T.sC[0] - 0.01, 14], [T.sC[0], 60], [T.sC[1], 66], [T.wagain, 120]];
function minutesAt(t: number): number {
  if (t >= T.sE[0]) return 120 * Math.max(1, litAt(t));
  if (t <= KF[0][0]) return 0;
  for (let i = 1; i < KF.length; i++) {
    if (t <= KF[i][0]) return lerp(KF[i - 1][1], KF[i][1], (t - KF[i - 1][0]) / (KF[i][0] - KF[i - 1][0]));
  }
  return 120;
}
const fmtTime = (m: number) => {
  const mm = Math.max(0, Math.floor(m));
  return `${Math.floor(mm / 60)}h ${String(mm % 60).padStart(2, '0')}m`;
};

/** The opening hook, big (also the last frames, for the loop). */
const BigHook: React.FC<{t: number}> = ({t}) => {
  if (t >= T.h1 + 0.15) return null;
  const o = (1 - tw(t, T.h1 - 0.05, 0.18)) * (t < 0 ? clamp01((t + (T.end - T.cardOut)) / 0.3) : 1);
  const breathe = 1 + 0.015 * Math.sin(t * 5);
  return (
    <div style={{position: 'absolute', left: 40, width: 1000, top: 1220, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 26, boxShadow: `9px 9px 0 ${C.ink}`, padding: '22px 34px 28px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 60, lineHeight: '70px', color: C.ink, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How one box</div>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 80, lineHeight: '94px', whiteSpace: 'nowrap', textTransform: 'uppercase', color: C.coral}}>became 2 hours.</div>
      </div>
    </div>
  );
};

export const Case15P1: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sC[0]) scene = <SceneB t={t} />;
  else if (t < T.sD[0]) scene = <SceneC t={t} />;
  else if (t < T.sE[0]) scene = <SceneD t={t} />;
  else if (t < T.sF[0]) scene = <SceneE t={t} />;
  else if (t < T.cardOut) scene = <SceneF t={t} />;
  else scene = <SceneA t={t - T.end} />;
  const cuts = [T.sB[0], T.sC[0], T.sD[0], T.sE[0], T.sF[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  const loopT = t >= T.cardOut ? t - T.end : t;
  let hud: React.ReactNode;
  if (t < T.sF[0] || t >= T.cardOut) {
    const mins = minutesAt(loopT);
    const jumps = [T.reveal, T.sC[0], T.wagain, ...T.wins];
    const bump = t < T.cardOut ? Math.max(0, ...jumps.map((j) => 1 - Math.abs(t - j - 0.05) / 0.15)) : 0;
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <PlateCounter label="TIME IN LINE" text={fmtTime(mins)} bump={bump} op={op} color={mins >= 120 ? C.coral : C.ink} sub={t >= T.wins[9] && t < T.sF[0] ? '10 APARTMENTS' : undefined} />;
  } else {
    const n = packedBy(t);
    const pay = t >= T.pay ? 200 : 4 * Math.min(49, n);
    const bump = Math.max(0, 1 - Math.abs(t - T.pay - 0.05) / 0.2) + (n > 0 && n < 12 ? 0.5 * Math.max(0, 1 - (t - boxAt(n - 1)) / 0.15) : 0);
    hud = <PlateCounter text={`$${pay.toLocaleString('en-US')}`} bump={bump} label="HIS PAY" color={C.teal} op={tw(t, T.sF[0] + 0.1, 0.3) * (1 - tw(t, T.cardOut - 0.25, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Stamp t={t} at={T.reveal} until={T.sB[1]} text="OUT THE DOOR!" x={540} y={560} w={640} />
        <Stamp t={t} at={T.wwrong} until={T.sC[1]} text="WRONG SIZE!" x={560} y={420} rot={6} w={580} />
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 15" />
        {hud}
        <Tag t={t} at={T.sB[0] + 0.15} until={T.sB[1] - 0.1} text="DEC 14" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.sD[1] - 0.1} text="BACK OF THE LINE" y={300} />
        <Tag t={t} at={T.sF[0] + 0.15} until={T.rcpt - 0.1} text="SUNDAY, THE LOBBY" y={300} />
        <BigHook t={loopT} />
        {t < T.cardOut && <WordCaps t={t} chunks={CAPS as CapChunk[]} />}
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
