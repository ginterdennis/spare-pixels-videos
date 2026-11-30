import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c8p1.json';
import {backOut, BRAND, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, LOOK} from './theme';
import {JONAS, Person} from './Person';
import {FLOOR_Y} from './Props';
import {Landing} from './Case2P1';
import {NEIGHBOURS} from './Part1';
import {LANDLORD} from './Part5';
import {Captions, Cap, Counter, Em, EndCard, LabelFont, SeriesPill, Tag} from './UI';
import {rnd} from './Case4P1';

// Case 8 "Snow duty" (US-first, 30 Nov 2026): New York's rule: a sidewalk must be cleared within 4 hours after the snow
// stops (snow ending 7 AM-4:59 PM; NYC DSNY "Snow and Ice Removal from Sidewalks"). Fines $100 first offense, $150
// second, $250 third and later (same page): $500 in one winter. Idea: Jonas clears every sidewalk on the block before
// sunrise, $25 a building per storm (fiction); pros charge $30-$70 per visit (HomeGuide snow removal cost guide, 2026).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const SNOW = nc('#FFFFFF', BRAND.starlight);
const NB = NEIGHBOURS[2].look;

// ---------------------------------------------------------------- falling snow (periodic over the video length)
const Flakes: React.FC<{t: number; n?: number; heavy?: number}> = ({t, n = 110, heavy = 1}) => {
  const P = T.end / 3; // three full falls per video, so the loop point is seamless
  const tt = ((t % P) + P) % P;
  return (
    <g>
      {Array.from({length: n}, (_, i) => {
        const x0 = rnd(i) * 1180 - 50;
        const ph = rnd(i + 300);
        const sp = 0.6 + 0.8 * rnd(i + 600);           // relative speed (integer cycles keep it periodic)
        const cyc = Math.max(1, Math.round(sp * 2));
        const u = ((tt / P) * cyc + ph) % 1;
        const y = lerp(-40, 1980, u);
        const x = x0 + 26 * Math.sin(u * Math.PI * 2 * cyc + i);
        const r = 3 + 5 * rnd(i + 900);
        return <circle key={i} cx={x} cy={y} r={r} fill={SNOW} stroke={nc(C.ink, 'none')} strokeWidth={1.5} opacity={(0.55 + 0.4 * rnd(i + 50)) * (i < n * heavy ? 1 : 0)} />;
      })}
    </g>
  );
};

/** A snow layer: a soft lumpy band sitting on y (its top at y - h). */
const SnowBand: React.FC<{x0: number; x1: number; y: number; h: number; seed?: number; o?: number}> = ({x0, x1, y, h, seed = 1, o = 1}) => {
  if (h <= 0.5) return null;
  const n = Math.max(4, Math.round((x1 - x0) / 60));
  let d = `M ${x0} ${y + 4} L ${x0} ${y - h * 0.6}`;
  for (let k = 0; k <= n; k++) {
    const x = lerp(x0, x1, k / n);
    const yy = y - h * (0.85 + 0.3 * rnd(k + seed * 17));
    d += ` Q ${x - (x1 - x0) / n / 2} ${yy - h * 0.25} ${x} ${yy}`;
  }
  d += ` L ${x1} ${y + 4} Z`;
  return <path d={d} fill={SNOW} opacity={0.93 * o} stroke={nc(C.ink, 'none')} strokeWidth={3} style={{filter: LOOK === 'neon' ? 'drop-shadow(0 0 10px rgba(242,247,255,0.35))' : undefined}} />;
};

// ---------------------------------------------------------------- the street in front of Jonas's building
const SW = 1080; // sidewalk top
const STREET = 1180;
const Facade: React.FC<{t: number; depth: number; doorOpen?: number; tickets?: number; children?: React.ReactNode}> = ({t, depth, doorOpen = 0, tickets = 0, children}) => {
  const win = (x: number, y: number, lit: boolean, k: number) => (
    <g key={`${x}-${y}`}>
      <rect x={x} y={y} width={150} height={180} rx={6} fill={lit ? nc('#FFE7A0', '#2B2152') : C.glass} stroke={C.ink} strokeWidth={5} />
      {lit && LOOK === 'neon' && <rect x={x + 8} y={y + 8} width={134} height={164} rx={4} fill={nc(C.lilac, BRAND.ultraviolet)} opacity={0.18 + 0.05 * Math.sin(t * 2 + k)} />}
      <line x1={x + 75} y1={y} x2={x + 75} y2={y + 180} stroke={C.ink} strokeWidth={4} />
      <line x1={x} y1={y + 90} x2={x + 150} y2={y + 90} stroke={C.ink} strokeWidth={4} />
      <SnowBand x0={x - 12} x1={x + 162} y={y + 190} h={depth * 16} seed={x + y} />
      <rect x={x - 12} y={y + 180} width={174} height={12} fill={C.metal} stroke={C.ink} strokeWidth={4} />
    </g>
  );
  return (
    <g>
      {/* facade */}
      <rect x={70} y={250} width={940} height={SW - 250} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
      {Array.from({length: 13}, (_, r) => <line key={r} x1={76} y1={300 + r * 60} x2={1004} y2={300 + r * 60} stroke={C.floorLine} strokeWidth={2} opacity={0.6} />)}
      {win(150, 300, true, 1)}{win(465, 300, false, 2)}{win(780, 300, true, 3)}
      {win(150, 560, false, 4)}{win(780, 560, true, 5)}
      <text x={540} y={600} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={54} fill={C.ink} opacity={0.9}>No. 14</text>
      {/* door + stoop */}
      <rect x={430} y={700} width={220} height={SW - 140 - 700} fill={C.ink} />
      <rect x={444} y={716} width={192} height={SW - 140 - 716} fill={nc(C.lilac, BRAND.ultraviolet)} opacity={0.3 * doorOpen} />
      <g transform={`translate(430,0) scale(${lerp(1, 0.16, doorOpen)},1)`}>
        <rect x={0} y={700} width={220} height={SW - 140 - 700} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
        <rect x={26} y={730} width={168} height={70} rx={6} fill={C.glass} stroke={C.ink} strokeWidth={4} />
        <circle cx={190} cy={850} r={12} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      </g>
      {/* tickets on the door */}
      {Array.from({length: tickets}, (_, k) => (
        <g key={k} transform={`translate(${470 + k * 52},${790 + k * 14}) rotate(${-8 + k * 9})`}>
          <rect x={-34} y={-46} width={68} height={92} rx={5} fill={nc(C.white, BRAND.night)} stroke={nc(C.coral, BRAND.sunPink)} strokeWidth={5} />
          <text x={0} y={10} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={22} fill={nc(C.coral, BRAND.sunPink)}>${[100, 150, 250][k]}</text>
        </g>
      ))}
      {/* steps */}
      {[0, 1, 2].map((k) => (
        <g key={k}>
          <rect x={410 - k * 22} y={SW - 140 + k * 46} width={260 + k * 44} height={46} fill={C.stair} stroke={C.ink} strokeWidth={5} />
          <SnowBand x0={410 - k * 22} x1={670 + k * 22} y={SW - 140 + k * 46 + 3} h={depth * 22} seed={k + 40} />
        </g>
      ))}
      {/* sidewalk, curb, street */}
      <rect x={0} y={SW} width={1080} height={STREET - SW} fill={C.floor} />
      <line x1={0} y1={SW} x2={1080} y2={SW} stroke={C.ink} strokeWidth={OW} />
      {[180, 380, 700, 900].map((x) => <line key={x} x1={x} y1={SW} x2={x - 30} y2={STREET} stroke={C.floorLine} strokeWidth={3} />)}
      <rect x={0} y={STREET} width={1080} height={18} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      <rect x={0} y={STREET + 18} width={1080} height={1920 - STREET - 18} fill={C.earth} />
      {/* street lamp */}
      <line x1={960} y1={SW + 10} x2={960} y2={640} stroke={C.ink} strokeWidth={10} />
      <path d="M 960 640 Q 960 600 920 600" fill="none" stroke={C.ink} strokeWidth={8} />
      <circle cx={905} cy={612} r={70} fill={nc(C.ink, BRAND.starlight)} opacity={0.08} />
      <rect x={884} y={598} width={44} height={24} rx={8} fill={nc(C.ink, BRAND.starlight)} stroke={C.ink} strokeWidth={4} />
      {children}
      <SnowBand x0={-10} x1={1090} y={SW + 8} h={depth * 40} seed={7} />
    </g>
  );
};

// snow depth on the ground: piles up from frame 0, stays for every storm, gone where Jonas shovels (scene E)
const depthAt = (t: number) => lerp(0.5, 1, tw(Math.max(0, t), 0, T.reveal, easeOut));

// ---------------------------------------------------------------- scene A: snow falls, the 4-hour rule, Jonas leaves
const Clock: React.FC<{t: number; at: number; dur: number; x: number; y: number; s?: number}> = ({t, at, dur, x, y, s = 1}) => {
  const k = tw(t, at, 0.3, backOut);
  if (k <= 0) return null;
  const left = 240 * (1 - clamp01((t - at - 0.3) / dur));
  const hh = Math.floor(left / 60), mm = Math.floor(left % 60);
  const a = (1 - left / 240) * Math.PI * 2 * 4 - Math.PI / 2;
  const red = left <= 0.5;
  return (
    <g transform={`translate(${x},${y}) scale(${s * k})`}>
      <circle r={150} fill={nc(C.white, BRAND.night)} stroke={red ? nc(C.coral, BRAND.sunPink) : nc(C.teal, BRAND.cyan)} strokeWidth={10} style={{filter: `drop-shadow(0 0 18px ${red ? 'rgba(255,90,223,0.6)' : 'rgba(34,230,255,0.5)'})`}} />
      {Array.from({length: 12}, (_, i) => {
        const b = (i / 12) * Math.PI * 2;
        return <line key={i} x1={Math.cos(b) * 120} y1={Math.sin(b) * 120} x2={Math.cos(b) * 136} y2={Math.sin(b) * 136} stroke={C.ink} strokeWidth={6} />;
      })}
      <line x1={0} y1={0} x2={Math.cos(a) * 104} y2={Math.sin(a) * 104} stroke={red ? nc(C.coral, BRAND.sunPink) : nc(C.teal, BRAND.cyan)} strokeWidth={9} strokeLinecap="round" />
      <circle r={12} fill={C.ink} />
      <text x={0} y={78} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={44} fill={red ? nc(C.coral, BRAND.sunPink) : nc(C.ink, BRAND.starlight)}>{`${hh}:${String(mm).padStart(2, '0')}`}</text>
    </g>
  );
};
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.06, tw(t, -0.8, T.reveal + 0.8, easeInOut));
  const zoom = lerp(1, 1.22, tw(t, T.reveal, 0.35, easeOut));
  const z = push * zoom;
  const stamp = tw(t, T.reveal, 0.22, backOut);
  const open = tw(t, T.leave - 0.4, 0.3, easeOut) * (1 - tw(t, T.leave + 1.3, 0.3));
  const walkU = tw(t, T.leave, T.sA[1] - T.leave, (x) => x);
  const jx = lerp(560, 1150, walkU);
  const jy = walkU < 0.12 ? lerp(SW - 140, SW + 30, walkU / 0.12) : SW + 30;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,820) scale(${z}) translate(-540,-820)`}>
        <Facade t={t} depth={depthAt(t)} doorOpen={open}>
          {t >= T.leave && <Person x={jx} y={jy} s={0.42} face={1} walk={t * 7} look={JONAS} expr="tired" pose="idle" />}
        </Facade>
        <Flakes t={t} />
      </g>
      <Clock t={t} at={T.reveal} dur={T.sA[1] - T.reveal - 0.6} x={540} y={540} s={0.9} />
      {stamp > 0 && (
        <g transform={`translate(540,800) rotate(-7) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2) * (1 - tw(t, T.reveal + 1.6, 0.3))}>
          <rect x={-190} y={-52} width={380} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
          <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={62} fill={C.coral}>4 HOURS!</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- the ticket (flies in, slaps on)
const Ticket: React.FC<{t: number; at: number; amount: number; x: number; y: number; rot?: number; s?: number; n: number}> = ({t, at, amount, x, y, rot = -6, s = 1, n}) => {
  const k = tw(t, at - 0.25, 0.25, easeOut);
  if (k <= 0) return null;
  const sq = 1 + 0.12 * Math.max(0, 1 - Math.abs(t - at) / 0.08);
  return (
    <g transform={`translate(${lerp(x + 700, x, k)},${lerp(y - 300, y, k)}) rotate(${lerp(rot + 50, rot, k)}) scale(${s * sq})`}>
      <rect x={-170} y={-230} width={340} height={460} rx={14} fill={nc(C.white, BRAND.night)} stroke={nc(C.coral, BRAND.sunPink)} strokeWidth={9} style={{filter: LOOK === 'neon' ? 'drop-shadow(0 0 22px rgba(255,90,223,0.45))' : undefined}} />
      <text x={0} y={-160} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={26} fill={nc(C.navy, BRAND.haze)}>NOTICE OF</text>
      <text x={0} y={-124} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={26} fill={nc(C.navy, BRAND.haze)}>VIOLATION #{n}</text>
      <line x1={-130} y1={-96} x2={130} y2={-96} stroke={nc(C.navy, BRAND.haze)} strokeWidth={3} strokeDasharray="10 8" />
      <text x={0} y={-40} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={nc(C.ink, BRAND.starlight)}>SIDEWALK</text>
      <text x={0} y={2} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={nc(C.ink, BRAND.starlight)}>NOT CLEARED</text>
      <text x={0} y={120} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={96} fill={nc(C.coral, BRAND.sunPink)}>${amount}</text>
      <text x={0} y={190} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={24} fill={nc(C.navy, BRAND.haze)}>NEW YORK CITY</text>
    </g>
  );
};

// ---------------------------------------------------------------- scene B: 4 hours later, ticket 1 on the door
const SceneB: React.FC<{t: number}> = ({t}) => {
  const z = lerp(1.55, 1.65, tw(t, T.sB[0], T.sB[1] - T.sB[0], easeInOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${z}) translate(-540,-860)`}>
        <Facade t={t} depth={1.15} tickets={0} />
        <Flakes t={t} n={60} />
      </g>
      <Clock t={t} at={T.sB[0] - 1} dur={0.01} x={250} y={520} s={0.7} />
      <Ticket t={t} at={T.slap1} amount={100} x={560} y={760} n={1} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: storm 2, a neighbor slips, ticket 2
const SceneC: React.FC<{t: number}> = ({t}) => {
  const z = lerp(1.0, 1.05, tw(t, T.sC[0], T.sC[1] - T.sC[0], easeInOut));
  const walkU = tw(t, T.sC[0] + 0.1, T.slip - T.sC[0] - 0.1, (x) => x);
  const fall = tw(t, T.slip, 0.35, easeOut);
  const nx = lerp(-60, 330, walkU) + 70 * fall;
  const stars = t > T.slip + 0.25 ? 1 : 0;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,820) scale(${z}) translate(-540,-820)`}>
        <Facade t={t} depth={1.2} tickets={t >= T.slap2 ? 2 : 1}>
          <g transform={`translate(${nx},${SW + 40 - 60 * Math.sin(fall * Math.PI) * 0.6}) rotate(${-82 * fall}) translate(${-nx},${-(SW + 40)})`}>
            <Person x={nx} y={SW + 40} s={0.42} face={1} walk={fall > 0 ? null : t * 7} look={NB} expr={fall > 0 ? 'shock' : 'neutral'} pose={fall > 0 ? 'shrug' : 'idle'} />
          </g>
          {stars > 0 && [0, 1, 2].map((k) => {
            const a = t * 6 + (k * Math.PI * 2) / 3;
            return <text key={k} x={nx + 150 + Math.cos(a) * 60} y={SW - 10 + Math.sin(a) * 20} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={40} fill={nc(C.teal, BRAND.cyan)}>*</text>;
          })}
        </Facade>
        <Flakes t={t} n={150} />
      </g>
      <Ticket t={t} at={T.slap2} amount={150} x={780} y={560} rot={8} s={0.72} n={2} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: storm 3, the landlord's note on 4A
const SceneD: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.06, tw(t, T.sD[0], T.sD[1] - T.sD[0], easeInOut));
  const note = tw(t, T.note, 0.3, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,850) scale(${push}) translate(-540,-850)`}>
        <Landing t={t} openA={0} openB={0} labels={['4A', '4B']}>
          {note > 0 && (
            <g transform={`translate(280,700) rotate(-4) scale(${note})`}>
              <rect x={-120} y={-70} width={240} height={140} rx={10} fill={C.white} stroke={C.ink} strokeWidth={OW * 0.8} style={{filter: LOOK === 'neon' ? 'drop-shadow(0 0 12px rgba(176,92,255,0.45))' : undefined}} />
              <text x={0} y={-22} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink}>SNOW FINES</text>
              <text x={0} y={16} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.coral}>= YOUR RENT!</text>
              <text x={0} y={48} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={20} fill={nc(C.navy, BRAND.haze)}>– LANDLORD</text>
            </g>
          )}
          <Person x={440} y={FLOOR_Y} s={0.8} face={1} look={JONAS} pose="idle" expr={t > T.slap3 ? 'shock' : 'tired'} />
          <Person x={850} y={FLOOR_Y} s={0.8} face={-1} look={LANDLORD} pose="hips" expr="annoyed" />
        </Landing>
      </g>
      <Ticket t={t} at={T.slap3} amount={250} x={560} y={560} rot={-5} s={0.72} n={3} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: before sunrise, Jonas clears the block
const HOUSES = [150, 370, 590, 810, 1030];
const SceneE: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sE[0], 0.5, easeOut));
  const u = tw(t, T.sE[0] + 0.3, T.ask - T.sE[0] - 0.4, (x) => x);
  const gy = 1040;
  const jx = lerp(20, 1060, u);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${settle}) translate(-540,-900)`}>
        {HOUSES.map((hx, k) => {
          const h = 360 + 70 * rnd(k + 21), w = 190;
          const top = gy - h;
          return (
            <g key={k}>
              <rect x={hx - w / 2} y={top} width={w} height={h} fill={C.wall} stroke={C.ink} strokeWidth={OW * 0.8} />
              {[0, 1, 2].map((r) => [0, 1].map((c) => (
                <rect key={`${r}${c}`} x={hx - 58 + c * 70} y={top + 40 + r * 100} width={46} height={60} rx={4} fill={(r + c + k) % 3 === 0 ? nc('#FFE7A0', '#2B2152') : C.glass} stroke={C.ink} strokeWidth={3} />
              )))}
              <SnowBand x0={hx - w / 2 - 8} x1={hx + w / 2 + 8} y={top + 2} h={22} seed={k + 3} />
            </g>
          );
        })}
        <rect x={0} y={gy} width={1080} height={120} fill={C.floor} />
        <line x1={0} y1={gy} x2={1080} y2={gy} stroke={C.ink} strokeWidth={OW} />
        <rect x={0} y={gy + 120} width={1080} height={18} fill={C.metal} stroke={C.ink} strokeWidth={4} />
        <rect x={0} y={gy + 138} width={1080} height={1920 - gy - 138} fill={C.earth} />
        {/* the snow ahead of Jonas; behind him the sidewalk is clear */}
        <SnowBand x0={jx + 40} x1={1090} y={gy + 10} h={40} seed={9} />
        {Array.from({length: 10}, (_, i) => {
          const ph = (t * 2.2 + i * 0.1) % 1;
          return <circle key={i} cx={jx + 90 + ph * 120 * (0.6 + rnd(i))} cy={gy - 80 - 160 * ph * (1 - ph) * 2 * (0.5 + rnd(i + 7))} r={6 + 6 * rnd(i + 3)} fill={SNOW} opacity={0.9 * (1 - ph)} />;
        })}
        <g>
          <line x1={jx + 30} y1={gy - 200} x2={jx + 120} y2={gy - 6} stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
          <path d={`M ${jx + 96} ${gy - 8} L ${jx + 160} ${gy - 8} L ${jx + 150} ${gy - 40} L ${jx + 104} ${gy - 40} Z`} fill={nc(C.teal, BRAND.cyan)} stroke={C.ink} strokeWidth={4} />
        </g>
        <Person x={jx} y={gy + 40} s={0.42} face={1} walk={t * 6} look={JONAS} expr="happy" pose="reach" poseK={0.7} />
        <Flakes t={t} n={40} />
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
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>SNOW DUTY, PER STORM</div>
        {row(T.pros, 'Pros, per visit', '$30-70')}
        {row(T.charge, 'Jonas, per building', '$25', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.pay - 0.1, 0.2)}} />
        {row(T.pay, '10 buildings', '$250', {big: true, color: C.coral})}
      </div>
    </div>
  );
};

/** The opening hook, big, in the brand's display face. */
const BigHook: React.FC<{t: number}> = ({t}) => {
  if (t >= T.reveal + 0.15) return null;
  const o = (1 - tw(t, T.reveal - 0.05, 0.18)) * (t < 0 ? clamp01((t + (T.end - T.cardOut)) / 0.3) : 1);
  const breathe = 1 + 0.015 * Math.sin(t * 5);
  return (
    <div style={{position: 'absolute', left: 40, width: 1000, top: 1236, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: nc(C.white, 'rgba(14,10,28,0.94)'), border: nc(`6px solid ${C.ink}`, '3px solid #3A2C6E'), borderRadius: 26, boxShadow: nc(`9px 9px 0 ${C.ink}`, '0 0 40px rgba(176,92,255,0.38)'), padding: '24px 30px 28px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: nc(FONT.sans, FONT.display), fontWeight: nc('900', '800') as any, fontSize: 56, lineHeight: '68px', color: nc(C.ink, BRAND.starlight), textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How snow became</div>
        <div style={{fontWeight: 900, fontSize: 60, lineHeight: '80px', whiteSpace: 'nowrap', textTransform: 'uppercase', ...(LOOK === 'neon' ? {fontFamily: FONT.display, backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: 'drop-shadow(0 0 14px rgba(176,92,255,0.6))'} : {fontFamily: FONT.sans, color: C.coral})}}>$500 in fines.</div>
      </div>
    </div>
  );
};

const CAPS: Cap[] = [
  {at: T.reveal, until: T.sA[1] - 0.05, lines: ['The rule: clear the sidewalk', <Em>4 hours after the snow stops.</Em>]},
  {at: T.sB[0] + 0.1, until: T.sB[1] - 0.05, lines: ['Jonas was at work.', <Em>Ticket 1: $100.</Em>]},
  {at: T.sC[0] + 0.1, until: T.sC[1] - 0.05, lines: ['Storm 2: $150.', <Em>A neighbor slips.</Em>]},
  {at: T.sD[0] + 0.1, until: T.sD[1] - 0.05, lines: ['Storm 3: $250.', <Em>The landlord: tenants pay.</Em>]},
  {at: T.sE[0] + 0.1, until: T.rcpt - 0.05, lines: ['Idea: Jonas clears the', <Em>whole block before sunrise.</Em>]},
  {at: T.rcpt, until: T.ask - 0.05, lines: ['$25 a building.', <Em>10 buildings = $250 a storm.</Em>]},
];

const finesAt = (t: number) => (t >= T.slap3 ? 500 : t >= T.slap2 ? 250 : t >= T.slap1 ? 100 : 0);

export const Case8P1: React.FC = () => {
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
    const v = finesAt(Math.max(0, loopT));
    const bump = Math.max(0, ...[T.slap1, T.slap2, T.slap3].map((s) => 1 - Math.abs(loopT - s - 0.05) / 0.2));
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <Counter value={v} prefix="$" bump={bump} label="SNOW FINES" color={v >= 500 ? C.coral : C.ink} op={op} sub={v >= 500 ? 'ONE WINTER' : undefined} />;
  } else if (t < T.card) {
    const v = Math.round(lerp(0, 250, tw(t, T.pay, 0.5, easeOut)));
    hud = <Counter value={v} prefix="$" bump={Math.max(0, 1 - Math.abs(t - T.pay - 0.5) / 0.2)} label="HIS PAY / STORM" color={C.teal} op={tw(t, T.sE[0] + 0.2, 0.3) * (1 - tw(t, T.card - 0.2, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 8" />
        {hud}
        <Tag t={t} at={T.sB[0] + 0.15} until={T.sB[1] - 0.1} text="4 HOURS LATER" y={300} />
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="STORM 2" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.sD[1] - 0.1} text="STORM 3" y={300} />
        <Tag t={t} at={T.sE[0] + 0.15} until={T.rcpt - 0.1} text="5:30 AM" y={300} />
        <BigHook t={loopT} />
        <Captions t={t} caps={CAPS} />
        <EndCard t={t} at={T.card} out={T.cardOut} next={9} kicker="CASE 8 · YOUR CALL" lines={['Is this a business?', <span style={{color: C.gold}}>YES or NO?</span>]} />
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
