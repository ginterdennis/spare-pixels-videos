import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c12p1.json';
import CAPS from './c12caps.json';
import {backOut, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, BRAND, LOOK} from './theme';
import {JONAS, Look, Person} from './Person';
import {LabelFont, SeriesPill, Tag} from './UI';
import {Car} from './Case9P1';
import {rnd} from './Case4P1';
import {NEIGHBOURS} from './Part1';

// Case 12 "Dead batteries" (US-first, 4 Dec 2026; a problem people anywhere know, <= 22 s, payoff in the last 3 s).
// A cold morning: Jonas's car won't start (stamp at 1.4 s, A9). In this cold a battery loses about 60 percent of its
// power (AAA Automotive Research Center: about 35 % at 32 F, about 60 % at 0 F). Roadside help is 2 hours away (story).
// His neighbor's car dies too, then the next one: by 8 AM, 12 cars on his street are dead. Idea: Jonas buys a jump
// starter and goes car to car, $15 a car (fiction, his pitch); a jump-start without roadside coverage costs about
// $50-$100 (State Farm). 12 cars = $180 a morning.
// New (4 Dec report, A8): word-by-word captions synced to Whisper word times of the final voice track (c12caps.json,
// written by caps_c12.py), instead of the caption cards.
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const LAMP = nc('#FFE7A0', '#2B2152');      // a lit window
const FROST = nc('#EAF4FF', '#CFE9FF');     // frost and breath
const JCAR = C.gold;                         // Jonas's car
const CAR_COLS = [C.lilac, C.sky, C.pink, C.teal, C.coral, C.metal];
const GROUND = 1180;

// ---------------------------------------------------------------- shared pieces
/** The street on a frosty morning: building wall with lit windows, sidewalk, curb, road. x0..x1 = world width. */
const ColdStreet: React.FC<{x0?: number; x1?: number}> = ({x0 = -400, x1 = 1480}) => {
  const wins: number[] = [];
  for (let x = Math.floor(x0 / 310) * 310 + 60; x < x1; x += 310) wins.push(x);
  return (
    <g>
      <rect x={x0} y={180} width={x1 - x0} height={GROUND - 380} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
      {wins.map((x, k) => (
        <g key={x}>
          <rect x={x} y={300} width={200} height={150} rx={6} fill={k % 2 ? LAMP : C.glass} stroke={C.ink} strokeWidth={5} />
          <rect x={x} y={600} width={200} height={150} rx={6} fill={k % 3 === 1 ? C.glass : LAMP} stroke={C.ink} strokeWidth={5} />
          <line x1={x + 100} y1={300} x2={x + 100} y2={450} stroke={C.ink} strokeWidth={4} />
          <line x1={x + 100} y1={600} x2={x + 100} y2={750} stroke={C.ink} strokeWidth={4} />
        </g>
      ))}
      <rect x={x0} y={GROUND - 200} width={x1 - x0} height={110} fill={C.floor} />
      <line x1={x0} y1={GROUND - 200} x2={x1} y2={GROUND - 200} stroke={C.ink} strokeWidth={OW} />
      {wins.map((x) => <path key={`f${x}`} d={`M ${x - 30} ${GROUND - 150} l 40 -6 M ${x + 120} ${GROUND - 120} l 50 4`} stroke={FROST} strokeWidth={6} strokeLinecap="round" />)}
      <rect x={x0} y={GROUND - 90} width={x1 - x0} height={16} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      <rect x={x0} y={GROUND - 74} width={x1 - x0} height={1400} fill={C.earth} />
      {wins.map((x) => <rect key={`l${x}`} x={x - 50} y={GROUND + 150} width={100} height={12} rx={6} fill={C.floorLine} />)}
    </g>
  );
};

/** Head of a driver seen through the side window (car local coords, face = 1: the car faces left). */
const Driver: React.FC<{look: Look; dx?: number}> = ({look, dx = 0}) => (
  <g transform={`translate(${-12 + dx},-128)`}>
    <circle r={20} fill={look.skin} stroke={C.ink} strokeWidth={4} />
    <path d="M -21 -4 Q -22 -30 0 -27 Q 22 -26 21 -6 Q 4 -16 -21 -4 Z" fill={look.hair} stroke={C.ink} strokeWidth={3} />
  </g>
);

/** Dead-battery badge (coral battery with an X) or, when started, a green tick. Screen coords. */
const Badge: React.FC<{x: number; y: number; k: number; ok?: number; s?: number}> = ({x, y, k, ok = 0, s = 1}) => {
  if (k <= 0) return null;
  const flip = ok > 0 ? Math.abs(Math.cos(ok * Math.PI)) : 1;     // turns over when it changes
  const good = ok >= 0.5;
  return (
    <g transform={`translate(${x},${y}) scale(${s * lerp(0.3, 1, k) * (ok > 0 ? flip : 1)},${s * lerp(0.3, 1, k)})`} opacity={clamp01(k * 3)}>
      {good ? (
        <g>
          <circle r={34} fill={C.green} stroke={C.ink} strokeWidth={5} />
          <path d="M -15 1 L -4 13 L 17 -12" stroke={C.white} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </g>
      ) : (
        <g>
          <rect x={-40} y={-24} width={74} height={48} rx={8} fill={C.white} stroke={C.coral} strokeWidth={6} />
          <rect x={34} y={-10} width={10} height={20} rx={3} fill={C.coral} />
          <path d="M -16 -12 L 10 12 M 10 -12 L -16 12" stroke={C.coral} strokeWidth={7} strokeLinecap="round" />
        </g>
      )}
    </g>
  );
};

/** Exhaust puffs behind a running (or sputtering) car. Car local coords (rear at +x). */
const Exhaust: React.FC<{t: number; on: number; seed?: number}> = ({t, on, seed = 0}) => {
  if (on <= 0) return null;
  return (
    <g>
      {Array.from({length: 5}, (_, i) => {
        const ph = (t * 1.6 + i / 5 + rnd(seed + i) * 0.1) % 1;
        return <circle key={i} cx={182 + ph * 120} cy={-44 - ph * 70} r={12 + ph * 30} fill={FROST} stroke={C.ink} strokeWidth={3} opacity={on * 0.85 * (1 - ph)} />;
      })}
    </g>
  );
};

/** A parked car on a frosty morning, with frost, a driver, headlights, exhaust and a badge. */
const ColdCar: React.FC<{t: number; x: number; y?: number; s?: number; col: string; driver?: Look | null; crank?: boolean; running?: number; dead?: number; ok?: number; hood?: number; frost?: number; seed?: number}> = ({t, x, y = GROUND, s = 0.9, col, driver = null, crank = false, running = 0, dead = 0, ok = 0, hood = 0, frost = 1, seed = 0}) => {
  const shake = crank ? 3 * Math.sin(t * 70 + seed) : running > 0 ? 1.2 * Math.sin(t * 50 + seed) * running : 0;
  return (
    <g>
      {running > 0 && <ellipse cx={x - 230 * s} cy={y - 66 * s} rx={110 * s} ry={34 * s} fill={C.gold} opacity={0.45 * running} />}
      <g transform={`translate(0,${shake})`}>
        <Car x={x} y={y} s={s} col={col} />
        <g transform={`translate(${x},${y}) scale(${s})`}>
          {driver && <Driver look={driver} />}
          {/* frosted glass */}
          <path d="M -54 -122 L -24 -160 L 22 -160 L 22 -122 Z" fill={FROST} opacity={0.5 * frost} stroke={C.ink} strokeWidth={4 / s} />
          <path d="M 34 -122 L 34 -160 L 74 -160 L 104 -122 Z" fill={FROST} opacity={0.7 * frost} stroke={C.ink} strokeWidth={4 / s} />
          {/* frost on the roof and hood */}
          <path d="M -26 -170 L 78 -170" stroke={FROST} strokeWidth={10} strokeLinecap="round" opacity={frost} />
          <path d="M -150 -100 Q -120 -114 -80 -116" stroke={FROST} strokeWidth={9} strokeLinecap="round" fill="none" opacity={frost} />
          {running > 0 && <rect x={-168} y={-76} width={24} height={16} rx={3} fill={C.gold} stroke={C.ink} strokeWidth={3} />}
          {hood > 0 && (
            <g>
              <path d="M -160 -88 Q -150 -112 -110 -116 L -70 -118 L -74 -98 L -156 -76 Z" fill={C.navy} stroke={C.ink} strokeWidth={4 / s} strokeLinejoin="round" />
              <path d="M -70 -118 L -126 -206 L -110 -216 L -56 -128 Z" fill={col} stroke={C.ink} strokeWidth={OW / s} strokeLinejoin="round" />
            </g>
          )}
          <Exhaust t={t} on={running} seed={seed} />
          {crank && <Exhaust t={t * 1.7} on={0.35} seed={seed + 7} />}
        </g>
      </g>
      <Badge x={x} y={y - 250 * s} k={dead} ok={ok} s={s} />
    </g>
  );
};

/** Breath clouds from a mouth at (x, y), drifting forward. */
const Breath: React.FC<{t: number; x: number; y: number; dir?: 1 | -1}> = ({t, x, y, dir = 1}) => (
  <g>
    {Array.from({length: 3}, (_, i) => {
      const ph = (t * 0.9 + i / 3) % 1;
      return <circle key={i} cx={x + dir * ph * 80} cy={y - ph * 26} r={7 + ph * 20} fill={FROST} stroke={C.ink} strokeWidth={2} opacity={0.8 * Math.sin(ph * Math.PI)} />;
    })}
  </g>
);

/** Frost crystals in the frame corners (screen coords), growing with k. */
const FrostCorners: React.FC<{k: number}> = ({k}) => (
  <g opacity={0.85 * k}>
    {Array.from({length: 14}, (_, i) => {
      const corner = i % 4;
      const cx = corner % 2 ? 1080 - rnd(i + 5) * 170 : rnd(i + 5) * 170;
      const cy = corner < 2 ? 190 + rnd(i + 17) * 160 : 1500 + rnd(i + 17) * 240;
      const r = (18 + 26 * rnd(i + 31)) * k;
      return (
        <g key={i} transform={`translate(${cx},${cy}) rotate(${rnd(i) * 60})`}>
          {[0, 60, 120].map((a) => <line key={a} x1={-r} y1={0} x2={r} y2={0} transform={`rotate(${a})`} stroke={FROST} strokeWidth={5} strokeLinecap="round" />)}
        </g>
      );
    })}
  </g>
);

/** Temperature in F at time t (falls from frame 0 until the stamp, then stays at 0). */
const tempAt = (t: number) => Math.round(lerp(14, 0, tw(t, -0.6, T.reveal + 0.6)));

/** Wall thermometer (scene A). */
const Thermo: React.FC<{x: number; y: number; temp: number}> = ({x, y, temp}) => {
  const top = y, bot = y + 300;
  const level = lerp(bot - 20, top + 40, clamp01((temp + 10) / 60));
  return (
    <g>
      <rect x={x - 26} y={top} width={52} height={330} rx={26} fill={C.white} stroke={C.ink} strokeWidth={OW} />
      <rect x={x - 10} y={level} width={20} height={bot - level + 10} fill={C.coral} />
      <circle cx={x} cy={bot + 34} r={40} fill={C.coral} stroke={C.ink} strokeWidth={OW} />
      {[0, 32].map((v) => {
        const ly = lerp(bot - 20, top + 40, (v + 10) / 60);
        return (
          <g key={v}>
            <line x1={x + 8} y1={ly} x2={x + 26} y2={ly} stroke={C.ink} strokeWidth={4} />
            <text x={x + 38} y={ly + 10} textAnchor="start" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink}>{v}°F</text>
          </g>
        );
      })}
    </g>
  );
};

// ---------------------------------------------------------------- scene A: frosty morning, the car won't start
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.08, tw(t, -0.6, T.reveal + 0.6, easeInOut));
  const temp = tempAt(t);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${push}) translate(-560,-1000)`}>
        <ColdStreet />
        <Thermo x={150} y={470} temp={temp} />
        <ColdCar t={t} x={-60} s={1.6} col={CAR_COLS[0]} seed={3} />
        <ColdCar t={t} x={560} s={1.9} col={JCAR} driver={JONAS} crank seed={1} />
      </g>
      <FrostCorners k={0.8 + 0.2 * Math.sin(t * 2)} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: under the hood, the battery drains
const SceneB: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sB[0];
  const hit = lerp(1.16, 1.0, tw(lt, 0, 0.45, easeOut));
  const zin = lerp(1, 1.07, tw(t, T.drain0, T.drain1 - T.drain0 + 0.4, easeInOut));
  const lvl = lerp(1, 0.4, tw(t, T.drain0, T.drain1 - T.drain0 + 0.15, easeInOut));
  const bars = 5;
  const pct = Math.round(lvl * 100);
  const low = lvl < 0.55;
  const tag = tw(t, T.drain1, 0.25, backOut);
  const stamp = tw(t, T.reveal, 0.2, backOut);
  const frost = clamp01(0.4 + lt / 3);
  const click = lt < 0.5 ? (Math.floor(lt * 12) % 2 ? 1 : 0) : 0;     // the starter clicks
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,800) scale(${hit * zin}) translate(-540,-800)`}>
        <rect x={-200} y={-100} width={1480} height={2400} fill={C.metal} />
        {/* the raised hood */}
        <path d="M -200 150 L 1280 150 L 1280 300 L -200 420 Z" fill={JCAR} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
        <path d="M -200 330 L 1280 230" stroke={C.goldDark} strokeWidth={14} />
        {/* engine parts */}
        <rect x={-60} y={520} width={250} height={520} rx={18} fill={C.navy} stroke={C.ink} strokeWidth={OW} />
        {[600, 700, 800, 900].map((y) => <line key={y} x1={-40} y1={y} x2={170} y2={y} stroke={C.ink} strokeWidth={5} opacity={0.5} />)}
        <rect x={880} y={560} width={170} height={250} rx={24} fill={C.tealLight} stroke={C.ink} strokeWidth={OW} />
        <path d="M 1050 900 Q 960 980 860 960" stroke={C.ink} strokeWidth={26} fill="none" strokeLinecap="round" />
        <path d="M 1050 900 Q 960 980 860 960" stroke={C.navy} strokeWidth={14} fill="none" strokeLinecap="round" />
        {/* cables to the terminals */}
        <path d="M 360 500 Q 330 420 220 430" stroke={C.ink} strokeWidth={30} fill="none" strokeLinecap="round" />
        <path d="M 360 500 Q 330 420 220 430" stroke={C.coral} strokeWidth={18} fill="none" strokeLinecap="round" />
        <path d="M 720 500 Q 760 410 880 430" stroke={C.ink} strokeWidth={30} fill="none" strokeLinecap="round" />
        <path d="M 720 500 Q 760 410 880 430" stroke={C.navy} strokeWidth={18} fill="none" strokeLinecap="round" />
        {/* the battery */}
        <rect x={250} y={540} width={580} height={520} rx={22} fill={C.navy} stroke={C.ink} strokeWidth={OW} />
        <rect x={250} y={540} width={580} height={70} rx={22} fill={C.ink} />
        <rect x={330} y={500} width={60} height={50} rx={8} fill={C.metal} stroke={C.ink} strokeWidth={5} />
        <rect x={690} y={500} width={60} height={50} rx={8} fill={C.metal} stroke={C.ink} strokeWidth={5} />
        <text x={360} y={604} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={44} fill={C.coral}>+</text>
        <text x={720} y={604} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={44} fill={C.white}>-</text>
        {/* label with the charge meter */}
        <rect x={300} y={650} width={480} height={330} rx={18} fill={C.white} stroke={C.ink} strokeWidth={5} />
        <text x={540} y={712} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={40} fill={C.ink} letterSpacing={3}>POWER</text>
        <rect x={340} y={740} width={360} height={130} rx={16} fill="none" stroke={C.ink} strokeWidth={OW} />
        <rect x={700} y={780} width={22} height={50} rx={5} fill={C.ink} />
        {Array.from({length: bars}, (_, i) => {
          const f = clamp01(lvl * bars - i);
          return <rect key={i} x={354 + i * 68} y={754} width={58 * f} height={102} rx={6} fill={low ? C.coral : C.green} />;
        })}
        <text x={540} y={950} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={66} fill={low ? C.coral : C.ink}>{pct}%</text>
        {/* frost on the battery */}
        {Array.from({length: 9}, (_, i) => {
          const fx = 270 + rnd(i + 50) * 540, fy = 560 + (i % 2 ? 480 : 0) + rnd(i + 60) * 20;
          const r = (14 + 18 * rnd(i + 70)) * frost;
          return (
            <g key={i} transform={`translate(${fx},${fy})`} opacity={frost}>
              {[0, 60, 120].map((a) => <line key={a} x1={-r} y1={0} x2={r} y2={0} transform={`rotate(${a})`} stroke={FROST} strokeWidth={5} strokeLinecap="round" />)}
            </g>
          );
        })}
        {click > 0 && <path d="M 300 470 l -40 -30 M 290 500 l -50 0 M 300 530 l -40 30" stroke={C.coral} strokeWidth={8} strokeLinecap="round" />}
      </g>
      {tag > 0 && (
        <g transform={`translate(830,640) rotate(8) scale(${tag})`}>
          <rect x={-110} y={-48} width={220} height={92} rx={46} fill={C.coral} stroke={C.ink} strokeWidth={6} />
          <text x={0} y={22} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={60} fill={C.white}>-60%</text>
        </g>
      )}
      <FrostCorners k={0.9} />
      {stamp > 0 && (
        <g transform={`translate(540,420) rotate(-7) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2) * (1 - tw(t, T.reveal + 1.5, 0.3))}>
          <rect x={-290} y={-56} width={580} height={104} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
          <text x={0} y={26} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={70} fill={C.coral}>{"WON'T START!"}</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: roadside help is 2 hours away
const SceneC: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC[0];
  const z = lerp(1.12, 1.2, tw(lt, 0, T.sC[1] - T.sC[0], easeInOut));
  const shiver = 3 * Math.sin(t * 45);
  const ph = tw(t, T.sC[0] + 0.05, 0.35, backOut);
  const wait = tw(t, T.wait, 0.25, backOut);
  const spin = t * 300;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-470,-960)`}>
        <ColdStreet />
        <g transform={`translate(${shiver},0)`}>
          <Person x={330} y={GROUND - 10} s={0.9} face={1} look={JONAS} pose="phone" expr="annoyed" />
          <Breath t={t} x={330 + 125 * 0.9} y={GROUND - 10 - 548 * 0.9} />
        </g>
        <ColdCar t={t} x={790} s={1.5} col={JCAR} hood={1} />
      </g>
      <FrostCorners k={0.8} />
      {/* the phone, big */}
      <g transform={`translate(750,650) rotate(4) scale(${0.9 * ph})`}>
        <rect x={-190} y={-300} width={380} height={600} rx={44} fill={C.ink} stroke={C.ink} strokeWidth={OW} />
        <rect x={-166} y={-262} width={332} height={530} rx={26} fill={C.white} />
        <text x={0} y={-200} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={32} fill={C.ink} letterSpacing={1}>ROADSIDE HELP</text>
        <line x1={-130} y1={-178} x2={130} y2={-178} stroke={C.floorLine} strokeWidth={4} />
        {wait <= 0 ? (
          <g transform="translate(0,20)">
            <circle r={70} fill="none" stroke={C.metal} strokeWidth={16} />
            <path d="M 0 -70 A 70 70 0 0 1 70 0" stroke={C.teal} strokeWidth={16} fill="none" strokeLinecap="round" transform={`rotate(${spin})`} />
            <text y={150} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={C.navy}>Calling...</text>
          </g>
        ) : (
          <g transform={`translate(0,20) scale(${lerp(1.6, 1, wait)})`} opacity={clamp01(wait * 2)}>
            <text y={-60} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={40} fill={C.navy}>WAIT TIME</text>
            <text y={60} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={120} fill={C.coral}>2 HRS</text>
          </g>
        )}
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: the neighbor's car dies too, then the next
const SceneD: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD[0];
  const z = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const cam = lerp(560, 1010, tw(t, T.dead2 + 0.15, 0.55, easeInOut)) + 30 * tw(t, T.dead3, 0.6, easeOut);
  const d2 = tw(t, T.dead2, 0.3, backOut), d3 = tw(t, T.dead3, 0.3, backOut);
  const s = 1.45;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(${-cam},-960)`}>
        <ColdStreet x0={-500} x1={2200} />
        <Person x={330} y={GROUND - 120} s={0.62} face={1} look={JONAS} pose="shrug" expr="tired" />
        <Breath t={t} x={330 + 125 * 0.62} y={GROUND - 120 - 548 * 0.62} />
        <ColdCar t={t} x={60} s={s} col={JCAR} hood={1} dead={1} />
        <ColdCar t={t} x={590} s={s} col={CAR_COLS[0]} driver={NEIGHBOURS[0].look} crank={t < T.dead2} dead={d2} seed={2} />
        <ColdCar t={t} x={1120} s={s} col={CAR_COLS[1]} driver={NEIGHBOURS[3].look} crank={t >= T.dead2 + 0.15 && t < T.dead3} dead={d3} seed={5} />
        <ColdCar t={t} x={1650} s={s} col={CAR_COLS[2]} seed={8} />
      </g>
      <FrostCorners k={0.8} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: 8 AM, the whole street from above
const TOP_CARS = Array.from({length: 12}, (_, i) => ({side: i % 2, row: Math.floor(i / 2)}));
const deadAtE = (i: number) => (i < 3 ? -1 : T.dead4 + ((i - 3) / 8) * (T.dead12 - T.dead4));
const TopCar: React.FC<{x: number; y: number; col: string; rot: number}> = ({x, y, col, rot}) => (
  <g transform={`translate(${x},${y}) rotate(${rot})`}>
    <rect x={-46} y={-74} width={92} height={148} rx={22} fill={col} stroke={C.ink} strokeWidth={5} />
    <path d="M -36 -40 L 36 -40 L 30 -18 L -30 -18 Z" fill={C.glass} stroke={C.ink} strokeWidth={4} />
    <rect x={-30} y={-16} width={60} height={56} rx={8} fill={col} stroke={C.ink} strokeWidth={4} />
    <rect x={-30} y={-16} width={60} height={56} rx={8} fill={FROST} opacity={0.55} />
    <path d="M -30 44 L 30 44 L 34 60 L -34 60 Z" fill={C.glass} stroke={C.ink} strokeWidth={4} />
  </g>
);
const TopHead: React.FC<{x: number; y: number; look: Look}> = ({x, y, look}) => (
  <g transform={`translate(${x},${y})`}>
    <ellipse rx={30} ry={18} fill={look.hoodie} stroke={C.ink} strokeWidth={4} />
    <circle r={15} fill={look.hair} stroke={C.ink} strokeWidth={4} />
  </g>
);
const SceneE: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sE[0];
  const z = lerp(1.15, 1.0, tw(lt, 0, 0.6, easeOut));
  const looks: Look[] = [JONAS, ...NEIGHBOURS.map((n) => n.look), NEIGHBOURS[1].look, NEIGHBOURS[6].look];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,720) scale(${z}) translate(-540,-720)`}>
        <rect x={-200} y={-100} width={1480} height={2300} fill={C.earth} />
        {/* buildings, sidewalks, road */}
        <rect x={-200} y={-100} width={330} height={2300} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
        <rect x={950} y={-100} width={330} height={2300} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
        {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
          <g key={i}>
            <rect x={-60} y={180 + i * 210} width={150} height={150} fill={C.wallDark} stroke={C.ink} strokeWidth={4} />
            <rect x={990} y={180 + i * 210} width={150} height={150} fill={C.wallDark} stroke={C.ink} strokeWidth={4} />
          </g>
        ))}
        <rect x={130} y={-100} width={180} height={2300} fill={C.floor} stroke={C.ink} strokeWidth={OW} />
        <rect x={770} y={-100} width={180} height={2300} fill={C.floor} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 14}, (_, i) => <rect key={i} x={532} y={140 + i * 130} width={16} height={70} rx={6} fill={C.white} opacity={0.8} />)}
        {TOP_CARS.map(({side, row}, i) => {
          const x = side ? 700 : 380, y = 250 + row * 152;
          const da = deadAtE(i);
          const k = da < 0 ? 1 : tw(t, da, 0.3, backOut);
          const hx = side ? 860 : 220;
          return (
            <g key={i}>
              <TopCar x={x} y={y} col={i === 0 ? JCAR : CAR_COLS[i % CAR_COLS.length]} rot={side ? 180 : 0} />
              {k > 0 && <g opacity={clamp01(k * 3)}><TopHead x={hx} y={y + 4} look={looks[i % looks.length]} /></g>}
              <Badge x={x} y={y - 6} k={k} s={0.9} />
            </g>
          );
        })}
      </g>
      <FrostCorners k={0.8} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene F: Jonas goes car to car with a jump starter
const N_JUMP = 12;
const FS = 1.3;                            // car scale in scene F
const CAR_X = (k: number) => 430 + k * 520;
const startAt = (k: number) => T.starts[k];
const startedAt = (t: number) => {
  let n = 0;
  for (let k = 0; k < N_JUMP; k++) if (t >= startAt(k)) n = k + 1;
  return n;
};
/** Jonas's x in the world: still at first (holding up the jump starter), then from car front to car front. */
const jonasX = (t: number) => {
  const front = (k: number) => CAR_X(k) - 160 * FS - 50;
  if (t <= T.jump - 0.35) return front(0) - 150;
  if (t <= startAt(0)) return lerp(front(0) - 150, front(0), tw(t, T.jump - 0.35, 0.35));
  for (let k = 0; k < N_JUMP - 1; k++) {
    if (t < startAt(k + 1)) return lerp(front(k), front(k + 1), (t - startAt(k)) / (startAt(k + 1) - startAt(k)));
  }
  return front(N_JUMP - 1);
};
const JumpPack: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <path d="M -30 30 Q -50 90 -20 120 M 30 30 Q 50 90 20 120" stroke={C.ink} strokeWidth={9} fill="none" />
    <path d="M -30 30 Q -50 90 -20 120" stroke={C.coral} strokeWidth={5} fill="none" />
    <rect x={-56} y={-40} width={112} height={78} rx={14} fill={C.teal} stroke={C.ink} strokeWidth={6} />
    <path d="M 6 -30 L -14 4 L 2 4 L -6 30 L 18 -6 L 2 -6 Z" fill={C.gold} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
    <rect x={-30} y={114} width={22} height={18} rx={3} fill={C.coral} stroke={C.ink} strokeWidth={3} />
    <rect x={10} y={114} width={22} height={18} rx={3} fill={C.ink} stroke={C.ink} strokeWidth={3} />
  </g>
);
const SceneF: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sF[0];
  const settle = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const jx = jonasX(t);
  const cam = Math.max(540, jx + 300);
  const moving = t > T.jump - 0.35 && t < startAt(N_JUMP - 1);
  const s = 0.6;
  const lift = tw(t, T.sF[0] + 0.1, 0.35, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${settle * 0.95}) translate(${-cam},-960)`}>
        <ColdStreet x0={-400} x1={CAR_X(N_JUMP) + 800} />
        {Array.from({length: N_JUMP}, (_, k) => {
          const st = startAt(k);
          const on = tw(t, st, 0.3);
          return <ColdCar key={k} t={t} x={CAR_X(k)} s={FS} col={k === 0 ? JCAR : CAR_COLS[k % CAR_COLS.length]} dead={1} ok={tw(t, st, 0.3)} running={on} frost={1 - 0.6 * on} seed={k * 3} />;
        })}
        {Array.from({length: N_JUMP}, (_, k) => {
          const sp = 1 - Math.abs(t - startAt(k)) / 0.12;
          if (sp <= 0) return null;
          const fx = CAR_X(k) - 160 * FS, fy = GROUND - 90 * FS;
          return (
            <g key={`s${k}`} transform={`translate(${fx},${fy}) scale(${0.6 + sp})`} opacity={sp}>
              <path d="M 0 -60 L 14 -14 L 60 0 L 14 14 L 0 60 L -14 14 L -60 0 L -14 -14 Z" fill={C.gold} stroke={C.ink} strokeWidth={4} />
            </g>
          );
        })}
        <Person x={jx} y={GROUND + 40} s={s} face={1} look={JONAS} walk={moving ? t * 17 : null} pose="carry" hideBasket expr="happy" />
        <JumpPack x={jx + 128 * s} y={GROUND + 40 - (moving ? 330 : lerp(330, 430, lift)) * s} s={0.8} />
      </g>
      <rect x={0} y={0} width={1080} height={1920} fill={C.shade} opacity={0.14 * tw(t, T.rcpt, 0.3)} />
    </svg>
  );
};

/** Price receipt (scene F, during the pay line). */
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
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 10, padding: '32px 44px 38px', boxShadow: nc(`10px 10px 0 ${C.ink}`, HARD_SHADOW)}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>JUMP START, PER CAR</div>
        {row(T.pros, 'Roadside, no plan', '$50-$100')}
        {row(T.charge, 'Jonas', '$15', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.n12 - 0.1, 0.2)}} />
        {row(T.n12, '12 cars', '$180', {big: true, color: C.coral, rAt: T.pay})}
      </div>
    </div>
  );
};

/** Counter top right on a small card (same as case 11). */
const PlateCounter: React.FC<{label: string; text: string; bump: number; op: number; color: string; sub?: string}> = ({label, text, bump, op, color, sub}) => (
  <div style={{position: 'absolute', right: 52, top: 186, textAlign: 'right', opacity: op, background: C.white, border: `5px solid ${C.ink}`, borderRadius: 16, boxShadow: `6px 6px 0 ${C.ink}`, padding: '8px 18px 4px'}}>
    <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 26, color: C.ink, letterSpacing: 2}}>{label}</div>
    <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 72, lineHeight: '84px', color, letterSpacing: '-0.03em', transform: `scale(${1 + 0.12 * bump})`, transformOrigin: '100% 50%', fontVariantNumeric: 'tabular-nums'}}>{text}</div>
    {sub && <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 24, color: C.navy, marginBottom: 6, letterSpacing: 1}}>{sub}</div>}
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
        <div style={{fontFamily: nc(FONT.sans, FONT.display), fontWeight: nc('900', '800') as any, fontSize: 60, lineHeight: '70px', color: nc(C.ink, BRAND.starlight), textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How the cold</div>
        <div style={{fontWeight: 900, fontSize: 80, lineHeight: '94px', whiteSpace: 'nowrap', textTransform: 'uppercase', ...(LOOK === 'neon' ? {fontFamily: FONT.display, backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'} : {fontFamily: FONT.sans, color: C.coral})}}>killed 12 cars.</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- A8: word-by-word captions
type CapWord = {w: string; t: number};
type CapChunk = {at: number; until: number; words: CapWord[]};
/** Burned-in captions of the narration: 1-3 words at a time, Inter Black, white with an ink outline and a hard
 *  shadow, the word being spoken in gold. Times come from Whisper word timestamps of the final voice track. */
const WordCaps: React.FC<{t: number; chunks: CapChunk[]; y?: number}> = ({t, chunks, y = 1290}) => {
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

export const Case12P1: React.FC = () => {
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
    let dead = 0;
    if (loopT >= T.reveal) dead = 1;
    if (loopT >= T.dead2) dead = 2;
    if (loopT >= T.dead3) dead = 3;
    for (let i = 3; i < 12; i++) if (loopT >= deadAtE(i) && loopT >= T.sE[0]) dead = i + 1;
    const jumps = [T.reveal, T.dead2, T.dead3, ...Array.from({length: 9}, (_, i) => deadAtE(i + 3))];
    const bump = t < T.cardOut ? Math.max(0, ...jumps.map((j) => 1 - Math.abs(t - j - 0.05) / 0.15)) : 0;
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <PlateCounter label="DEAD CARS" text={`${dead}`} bump={bump} op={op} color={dead > 0 ? C.coral : C.ink} sub={`OUTSIDE ${tempAt(loopT)}°F`} />;
  } else {
    const n = startedAt(t);
    const bump = Math.max(0, 1 - Math.abs(t - T.pay - 0.05) / 0.2) + (n > 0 ? 0.5 * Math.max(0, 1 - (t - startAt(n - 1)) / 0.15) : 0);
    hud = <PlateCounter text={`$${15 * n}`} bump={bump} label="HIS PAY" color={C.teal} op={tw(t, T.sF[0] + 0.1, 0.3) * (1 - tw(t, T.cardOut - 0.25, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 12" />
        {hud}
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="7:05 AM" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.sD[1] - 0.1} text="7:30 AM" y={300} />
        <Tag t={t} at={T.sE[0] + 0.15} until={T.sE[1] - 0.1} text="8:00 AM" y={300} />
        <Tag t={t} at={T.sF[0] + 0.15} until={T.rcpt - 0.1} text="THE NEXT COLD MORNING" y={300} />
        <BigHook t={loopT} />
        {t < T.cardOut && <WordCaps t={t} chunks={CAPS as CapChunk[]} />}
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
