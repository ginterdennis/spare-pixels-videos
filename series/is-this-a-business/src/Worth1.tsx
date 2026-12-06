import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './w1.json';
import CAPS from './w1caps.json';
import {backOut, BG_FILE, BRAND, C, easeInOut, easeOut, FONT, FPS, lerp, nc, OW, tw} from './theme';
import {JONAS, Look, Person} from './Person';
import {LabelFont, SeriesPill, Tag} from './UI';
import {Clock} from './Props';
import {rnd} from './Case4P1';
import {NEIGHBOURS} from './Part1';
import {BIKE, BikeLines, Bit, BK, barGrip, barPath, CapChunk, CARD, CARD_D, FLOOR, P, Saddle, Tube, V, Wheel, WordCaps} from './Case13P1';
import {LedgerPaper, PriceTag, Stamp} from './worth/Ledger';
import {DiyReceipt} from './worth/DiyReceipt';
import {CostCounter} from './worth/CostCounter';
import {ValueRuler} from './worth/ValueRuler';
import {BreakEven} from './worth/BreakEven';

// "Worth paying for?" episode 1 (069, Tue 8 Dec 2026): "Worth $100 to build a bike?" The payoff to Business case 13
// (065): Jonas took 4 hours (his story); if his time is worth $30 an hour, his cost was $120. A bike mechanic needs
// about 45 minutes (BikeTips: 30-45 min experienced, 60-90 beginner) thanks to PRACTICE; her pay (BLS OEWS May 2025,
// bicycle repairers, median $20.57/h: ~$15) plus our estimate for the stand, tools and rent (~$25) = the shop's cost
// ~$40. Value created $80; the price ($100; US shops $75-$120) splits it: the shop +$60, Jonas +$20. His break-even
// hour $100 / 4 h = $25, so he should pay. Twist: build it right in an hour and the break-even hour is $100: do it
// yourself. Paper ledger look; word captions (A8); stamp + cut at 1.4 s (A9); seamless loop into frame 0.
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const MECH: Look = {hoodie: C.teal, pants: C.navy, hair: C.hair, skin: C.skin3, shoes: C.ink, hairStyle: 'long'};
const YOU: Look = NEIGHBOURS[2].look;                       // the neighbor in the coral hoodie (case 1's house)
const WOOD = nc('#C99A62', '#3A2E5C');
const WOOD_D = nc('#A87A46', '#2A1F52');

// ---------------------------------------------------------------- a bike that gets built part by part
type Parts = {rw: number; fw: number; bars: number; seat: number; crank: number};
const ALL: Parts = {rw: 1, fw: 1, bars: 1, seat: 1, crank: 1};
const pop = (k: number, a: V, node: React.ReactNode) => (k <= 0 ? null : <g transform={`translate(${a[0]},${a[1]}) scale(${k}) translate(${-a[0]},${-a[1]})`}>{node}</g>);
const BikeBuild: React.FC<{x: number; y: number; s?: number; col?: string; backwards?: boolean; spin?: number; crank?: number; parts?: Parts}> = ({x, y, s = 1, col = BIKE, backwards = false, spin = 0, crank = 0.7, parts = ALL}) => {
  const sw = OW / s;
  const {rw, fw, bb, st, ht, hb, post} = BK;
  const pc: V = [bb[0] + 46 * Math.cos(crank), bb[1] + 46 * Math.sin(crank)];
  const g = barGrip(backwards);
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      {pop(parts.rw, rw, <Wheel x={rw[0]} y={rw[1]} r={BK.R} spin={spin} />)}
      {pop(parts.fw, fw, <g><Wheel x={fw[0]} y={fw[1]} r={BK.R} spin={spin} /><Tube d={P([hb, fw])} w={18} col={col} sw={sw} /></g>)}
      <path d={`M ${bb[0]} ${bb[1] - 28} L ${rw[0]} ${rw[1] - 16} M ${bb[0]} ${bb[1] + 28} L ${rw[0]} ${rw[1] + 16}`} stroke={C.ink} strokeWidth={6} opacity={parts.rw > 0.5 ? 1 : 0} />
      {pop(parts.seat, st, <g><Tube d={P([st, post])} w={13} col={C.metal} sw={sw * 0.7} /><Saddle x={post[0]} y={post[1]} sw={sw} /></g>)}
      {pop(parts.bars, ht, <g><Tube d={P([ht, BK.stem])} w={13} col={C.metal} sw={sw * 0.7} /><Tube d={barPath(backwards)} w={13} col={C.metal} sw={sw * 0.7} /><circle cx={g[0]} cy={g[1]} r={13} fill={C.ink} /></g>)}
      <Tube d={P([rw, bb, st, rw])} w={22} col={col} sw={sw} />
      <Tube d={P([st, ht])} w={22} col={col} sw={sw} />
      <Tube d={P([bb, hb])} w={24} col={col} sw={sw} />
      <Tube d={P([ht, hb])} w={18} col={col} sw={sw} />
      <circle cx={bb[0]} cy={bb[1]} r={30} fill={C.metal} stroke={C.ink} strokeWidth={sw * 0.8} />
      {pop(parts.crank, bb, <g><Tube d={P([bb, pc])} w={10} col={C.ink} sw={2} /><rect x={pc[0] - 22} y={pc[1] - 8} width={44} height={16} rx={4} fill={C.navy} stroke={C.ink} strokeWidth={sw * 0.7} /></g>)}
    </g>
  );
};
/** Screen position of the handlebar grip of a BikeBuild at (x, y, s). */
const gripAt = (x: number, y: number, s: number, backwards: boolean): V => {
  const g = barGrip(backwards);
  return [x + g[0] * s, y + g[1] * s];
};

const Wrench: React.FC<{x: number; y: number; rot?: number; s?: number}> = ({x, y, rot = 0, s = 1}) => (
  <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-6} y={-8} width={86} height={16} rx={7} fill={C.metal} stroke={C.ink} strokeWidth={4} />
    <path d="M 78 -20 A 20 20 0 1 1 78 20 L 88 6 L 104 6 L 104 -6 L 88 -6 Z" fill={C.metal} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
  </g>
);

// ---------------------------------------------------------------- Jonas's living room (as in case 13)
const ROOM_CLOCK: V = [800, 540];
const LivingRoom: React.FC<{clockMin: number; night?: number; children?: React.ReactNode; clock?: boolean; clockR?: number; clockAt?: V; win?: boolean}> = ({clockMin, night = 0, children, clock = true, clockR = 62, clockAt = ROOM_CLOCK, win = true}) => (
  <g>
    <rect x={-400} y={-300} width={1900} height={1450} fill={C.wall} />
    {win && <g>
    <rect x={110} y={400} width={250} height={220} rx={8} fill={C.navy} stroke={C.ink} strokeWidth={OW} />
    {[[150, 440], [240, 490], [310, 430], [180, 560], [290, 580]].map(([sx, sy], i) => <circle key={i} cx={sx} cy={sy} r={4} fill={C.white} opacity={0.85} />)}
    <circle cx={270} cy={460} r={26} fill={nc('#FFF6C8', BRAND.starlight)} />
    <circle cx={282} cy={452} r={22} fill={C.navy} />
    <line x1={235} y1={400} x2={235} y2={620} stroke={C.ink} strokeWidth={5} />
    <rect x={98} y={620} width={274} height={14} fill={C.metal} stroke={C.ink} strokeWidth={4} />
    </g>}
    {clock && <Clock x={clockAt[0]} y={clockAt[1]} r={clockR} minutes={clockMin} />}
    {night > 0 && <rect x={-400} y={-300} width={1900} height={1450} fill={C.shade} opacity={0.22 * night} />}
    <rect x={-400} y={FLOOR} width={1900} height={900} fill={C.floor} />
    <line x1={-400} y1={FLOOR} x2={1500} y2={FLOOR} stroke={C.ink} strokeWidth={OW} />
    {[1215, 1300, 1420, 1580].map((ly) => <line key={ly} x1={-400} y1={ly} x2={1500} y2={ly} stroke={C.floorLine} strokeWidth={3} />)}
    {children}
  </g>
);

/** The open bike box (3/4 view) with the shop's build price tag swinging on it. Origin = bottom left of the front. */
const OpenBox: React.FC<{x: number; t: number; w?: number; h?: number}> = ({x, t, w = 300, h = 230}) => {
  const d = 70, dy = d * 0.6, x1 = x + w, yt = FLOOR - h;
  const sway = 7 * Math.sin(t * 3.1);
  return (
    <g>
      <path d={`M ${x + d} ${yt - dy} L ${x1 + d} ${yt - dy} L ${x1 + d - 16} ${yt - dy - 110} L ${x + d + 16} ${yt - dy - 110} Z`} fill={CARD_D} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <path d={`M ${x1} ${yt} L ${x1 + d} ${yt - dy} L ${x1 + d} ${FLOOR - dy} L ${x1} ${FLOOR} Z`} fill={CARD_D} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <path d={`M ${x} ${yt} L ${x + d} ${yt - dy} L ${x1 + d} ${yt - dy} L ${x1} ${yt} Z`} fill={C.ink} opacity={0.8} />
      <rect x={x} y={yt} width={w} height={h} fill={CARD} stroke={C.ink} strokeWidth={OW} />
      <BikeLines x={x + w * 0.5} y={FLOOR - 26} s={0.42} w={4} />
      <path d={`M ${x} ${yt} L ${x1} ${yt} L ${x1 - 14} ${yt - 96} L ${x + 14} ${yt - 96} Z`} fill={CARD} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <PriceTag x={x1 - 130} y={yt - 96} top="SHOP BUILD" big="$100" rot={12 + sway} s={1.05} />
    </g>
  );
};

// ---------------------------------------------------------------- the running numbers
/** Minutes Jonas has spent building (9 PM + this = the wall clock). */
const minutesAt = (t: number) => {
  if (t <= -0.33) return 0;
  if (t <= T.reveal) return lerp(0, 10, (t + 0.33) / (T.reveal + 0.33));
  return lerp(10, 240, tw(t, T.reveal, T.sB[1] - T.reveal, (x) => x * x * (3 - 2 * x)));
};
const hisCost = (t: number) => Math.min(120, minutesAt(t) * 0.5);
const shopCost = (t: number) => (t < T.wprac ? 0 : t < T.wsoP ? lerp(0, 15, tw(t, T.wprac, T.w45 + 0.4 - T.wprac, easeOut)) : lerp(15, 40, tw(t, T.wshop, T.w40 - T.wshop, easeInOut)));

// ---------------------------------------------------------------- scene A (frame 0): 9 PM, Jonas builds it himself
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.03, 1.13, tw(t, -0.6, T.reveal + 1.2, easeInOut));
  const k = 0.82 + 0.16 * Math.sin(t * 11);                    // turning the wrench at the head tube
  const js = 0.95, jx = 560;
  const hand: V = [jx + js * (195 + 45 * k), FLOOR + js * (-185 - 140 * k)];
  const spin = t * 2.2;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${push}) translate(-560,-880)`}>
        <LivingRoom clockMin={minutesAt(t)}>
          <OpenBox x={-20} t={t} />
          <Person x={jx} y={FLOOR} s={js} face={1} look={JONAS} pose="reach" poseK={k} expr="neutral" />
          <BikeBuild x={720} y={FLOOR} s={1.02} spin={spin} parts={{rw: 1, fw: 0, bars: 0, seat: 1, crank: 1}} />
          <Wrench x={hand[0] - 10} y={hand[1]} rot={-60 + 30 * Math.sin(t * 11)} s={1.1} />
          {/* the front wheel, still waiting, leaning on the wall */}
          <g transform="translate(985,1042) rotate(6)"><Wheel r={104} spin={-0.4} /></g>
          {[[300, 1176, 0], [470, 1186, 1], [900, 1180, 2], [960, 1172, 0], [560, 1190, 2]].map(([bx, by, kd], i) => <Bit key={i} x={bx} y={by} kind={kd} rot={i * 70} s={1.5} />)}
        </LivingRoom>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: the time-lapse, 9 PM to 1 AM
const B_POSES: {pose: 'reach' | 'shrug' | 'phone' | 'idle'; x: number; face: 1 | -1; expr: 'neutral' | 'annoyed' | 'tired'; sit?: boolean}[] = [
  {pose: 'phone', x: 430, face: 1, expr: 'annoyed'},
  {pose: 'reach', x: 470, face: 1, expr: 'neutral'},
  {pose: 'shrug', x: 900, face: -1, expr: 'annoyed'},
  {pose: 'reach', x: 470, face: 1, expr: 'tired'},
  {pose: 'idle', x: 250, face: 1, expr: 'tired', sit: true},
];
const SceneB: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sB[0];
  const dur = T.sB[1] - T.sB[0];
  const hit = lerp(1.12, 1.0, tw(lt, 0, 0.45, easeOut));
  const p = clamp01(lt / dur);
  const pi = Math.min(B_POSES.length - 1, Math.floor(p * B_POSES.length));
  const bp = B_POSES[pi];
  const parts: Parts = {rw: 1, fw: tw(t, T.sB[0] + 0.45, 0.25, backOut), bars: tw(t, T.sB[0] + 1.25, 0.25, backOut), seat: 1, crank: 1};
  const zk = tw(t, T.sB[1] - 0.75, 0.4, easeInOut);
  const bx = 640, bs = 1.08;
  const grip = gripAt(bx, FLOOR, bs, true);
  const z = hit * lerp(1.12, 1.5, zk);
  const fx = lerp(600, grip[0] - 60, zk), fy = lerp(860, grip[1] + 90, zk);
  const ring = tw(t, T.sB[1] - 0.45, 0.3, backOut);
  const k = 0.7 + 0.25 * Math.sin(t * 17);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(${-fx},${-fy})`}>
        <LivingRoom clockMin={minutesAt(t)} night={lerp(0.2, 1.4, p)} clockR={100} clockAt={[250, 560]} win={false}>
          {bp.sit
            ? <Person x={bp.x} y={FLOOR} s={0.92} face={1} look={JONAS} sit expr="tired" pose="idle" />
            : <Person x={bp.x} y={FLOOR} s={0.95} face={bp.face} look={JONAS} pose={bp.pose} poseK={k} expr={bp.expr} />}
          <BikeBuild x={bx} y={FLOOR} s={bs} backwards parts={parts} />
          {/* parts and screws pile up, then thin out */}
          {Array.from({length: 10}, (_, i) => <Bit key={i} x={150 + rnd(i + 70) * 820} y={1172 + rnd(i + 90) * 30} kind={i % 3} rot={rnd(i + 10) * 300} s={1.5} />)}
          {ring > 0 && <circle cx={grip[0] - 30} cy={grip[1] + 10} r={95 * ring} fill="none" stroke={C.coral} strokeWidth={10} strokeDasharray="22 12" />}
        </LivingRoom>
      </g>
      {/* time-lapse streaks */}
      {Array.from({length: 4}, (_, i) => {
        const ph = ((lt * 2.4 + i / 4) % 1);
        return <rect key={i} x={0} y={300 + ph * 1100} width={1080} height={6} fill={C.white} opacity={0.12 * (1 - zk)} />;
      })}
    </svg>
  );
};

/** "OR 4 HOURS?" stakes stamp (A9), over the cut at 1.4 s. */
const StakesStamp: React.FC<{t: number}> = ({t}) => {
  const k = tw(t, T.reveal, 0.2, backOut);
  if (k <= 0 || t > T.wso) return null;
  const o = Math.min(1, k * 2) * (1 - tw(t, T.sB[1] - 1.0, 0.25));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(620,700) rotate(-6) scale(${lerp(2.2, 1, k)})`} opacity={o}>
        <rect x={-300} y={-62} width={600} height={116} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
        <text x={0} y={28} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={80} fill={C.coral}>OR 4 HOURS?</text>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: the DIY receipt
const SceneC: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC[0];
  const zk = tw(t, T.zC, 0.45, easeInOut);
  const z = lerp(1.05, 1.0, tw(lt, 0, 0.5, easeOut)) * lerp(1, 1.15, zk);
  const fy = lerp(860, 820, zk);
  const pk = tw(t, T.w30 + 0.75, 0.35, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,${-fy})`}>
        <LedgerPaper drift={lt * 8} />
        {/* the photo of his bike, clipped to the receipt */}
        {pk > 0 && (
          <g transform={`translate(330,1075) rotate(${lerp(-14, -6, pk)}) scale(${pk * 0.9})`}>
            <rect x={-150} y={-120} width={300} height={260} fill={C.white} stroke={C.ink} strokeWidth={OW} />
            <rect x={-128} y={-98} width={256} height={190} fill={C.wall} stroke={C.ink} strokeWidth={3} />
            <rect x={-128} y={46} width={256} height={46} fill={C.floor} />
            <BikeBuild x={-8} y={70} s={0.36} backwards />
            <circle cx={gripAt(-8, 70, 0.36, true)[0] - 10} cy={gripAt(-8, 70, 0.36, true)[1]} r={34} fill="none" stroke={C.coral} strokeWidth={6} strokeDasharray="10 6" />
            <text x={0} y={128} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={24} fill={C.ink}>1 AM</text>
          </g>
        )}
        <DiyReceipt t={t} at={T.sC[0]} x={540} y={450} w={720} title="BUILD IT YOURSELF" sub="Jonas, 9 PM to 1 AM" rows={[
          {at: T.wso + 0.05, label: 'Time', value: '4 hours'},
          {at: T.w30, label: 'If his time is worth', value: '$30/h'},
          {at: T.w30 + 0.8, label: 'Handlebars', value: 'backwards', color: C.coral},
          {at: T.wcost - 0.2, rule: true},
          {at: T.w120, label: 'HIS COST', value: '$120', big: true},
        ]} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: the bike shop, she builds it fast
const STAND_X = 470;
const BIKE_D = {x: 610, y: 1010, s: 0.9};
const ShopRoom: React.FC<{t: number; children?: React.ReactNode; tally?: boolean}> = ({t, children, tally = true}) => (
  <g>
    <rect x={-400} y={-300} width={1900} height={1450} fill={C.wall} />
    <rect x={-400} y={330} width={1900} height={40} fill={C.wallDark} stroke={C.ink} strokeWidth={4} />
    {/* pegboard with tools */}
    <rect x={470} y={430} width={150} height={250} rx={8} fill={WOOD} stroke={C.ink} strokeWidth={OW} />
    {Array.from({length: 20}, (_, i) => <circle key={i} cx={490 + (i % 5) * 28} cy={455 + Math.floor(i / 5) * 62} r={4} fill={WOOD_D} />)}
    <Wrench x={492} y={480} rot={80} s={0.85} />
    <Wrench x={540} y={470} rot={95} s={1.0} />
    <rect x={572} y={480} width={16} height={120} rx={6} fill={C.coral} stroke={C.ink} strokeWidth={4} />
    <rect x={594} y={480} width={16} height={90} rx={6} fill={C.navy} stroke={C.ink} strokeWidth={4} />
    {/* the build tally: hundreds of bikes */}
    {tally && (
      <g transform="translate(110,410) rotate(-2)">
        <rect x={0} y={0} width={330} height={290} fill={C.white} stroke={C.ink} strokeWidth={OW} />
        <rect x={130} y={-18} width={70} height={28} fill={C.tealLight} opacity={0.9} />
        <text x={165} y={50} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink} letterSpacing={1}>BIKES BUILT</text>
        {Array.from({length: 18}, (_, g) => {
          const gx = 22 + (g % 6) * 50, gy = 78 + Math.floor(g / 6) * 66;
          return (
            <g key={g} stroke={C.ink} strokeWidth={4} strokeLinecap="round">
              {[0, 1, 2, 3].map((j) => <line key={j} x1={gx + j * 9} y1={gy} x2={gx + j * 9 + 2} y2={gy + 46} />)}
              <line x1={gx - 4} y1={gy + 38} x2={gx + 34} y2={gy + 8} />
            </g>
          );
        })}
      </g>
    )}
    <rect x={-400} y={FLOOR} width={1900} height={900} fill={C.floor} />
    <line x1={-400} y1={FLOOR} x2={1500} y2={FLOOR} stroke={C.ink} strokeWidth={OW} />
    {[1215, 1300, 1420, 1580].map((ly) => <line key={ly} x1={-400} y1={ly} x2={1500} y2={ly} stroke={C.floorLine} strokeWidth={3} />)}
    {children}
  </g>
);
const RepairStand: React.FC = () => {
  const post: V = [BIKE_D.x + BK.post[0] * BIKE_D.s, BIKE_D.y + BK.post[1] * BIKE_D.s + 40];
  return (
    <g>
      <path d={`M ${STAND_X} ${FLOOR - 70} L ${STAND_X - 90} ${FLOOR + 6} M ${STAND_X} ${FLOOR - 70} L ${STAND_X + 80} ${FLOOR + 6}`} stroke={C.ink} strokeWidth={14} strokeLinecap="round" />
      <path d={`M ${STAND_X} ${FLOOR - 70} L ${STAND_X - 90} ${FLOOR + 6} M ${STAND_X} ${FLOOR - 70} L ${STAND_X + 80} ${FLOOR + 6}`} stroke={C.navy} strokeWidth={6} strokeLinecap="round" />
      <Tube d={`M ${STAND_X} ${FLOOR} L ${STAND_X} ${post[1]} L ${post[0]} ${post[1]}`} w={16} col={C.navy} sw={5} />
      <rect x={post[0] - 22} y={post[1] - 22} width={44} height={44} rx={8} fill={C.coral} stroke={C.ink} strokeWidth={5} />
    </g>
  );
};
const D_BUILD = (t: number): Parts => {
  const a = T.sD[0] + 0.15, b = T.sD[1] - 0.5, s = (i: number) => a + ((b - a) * i) / 4;
  return {rw: tw(t, s(0), 0.22, backOut), fw: tw(t, s(1), 0.22, backOut), bars: tw(t, s(2), 0.22, backOut), seat: tw(t, s(3), 0.22, backOut), crank: tw(t, s(4), 0.22, backOut)};
};
const SceneD: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD[0];
  const z = lerp(1.12, 1.0, tw(lt, 0, 0.6, easeOut));
  const k = 0.55 + 0.4 * Math.sin(t * 26);                     // she works fast
  const parts = D_BUILD(t);
  const mx = 880, ms = 0.95;
  const hand: V = [mx - ms * (195 + 45 * k), FLOOR + ms * (-185 - 140 * k)];
  const swk = tw(t, T.w45 - 0.05, 0.3, backOut);
  const spin = t * 9;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-540,-880)`}>
        <ShopRoom t={t}>
          <Person x={mx} y={FLOOR} s={ms} face={-1} look={MECH} pose="reach" poseK={k} expr="happy" />
          <RepairStand />
          <BikeBuild x={BIKE_D.x} y={BIKE_D.y} s={BIKE_D.s} spin={spin} parts={parts} />
          <Wrench x={hand[0] + 10} y={hand[1]} rot={240 + 40 * Math.sin(t * 26)} s={1.1} />
          {/* a sparkle on every part that clicks on */}
          {(['rw', 'fw', 'bars', 'seat', 'crank'] as const).map((p, i) => {
            const pts: V[] = [BK.rw, BK.fw, BK.stem, BK.post, BK.bb];
            const at = T.sD[0] + 0.15 + ((T.sD[1] - 0.65 - T.sD[0]) * i) / 4;
            const sp = 1 - Math.abs(t - at - 0.08) / 0.16;
            if (sp <= 0 || parts[p] <= 0) return null;
            const q: V = [BIKE_D.x + pts[i][0] * BIKE_D.s, BIKE_D.y + pts[i][1] * BIKE_D.s];
            return <path key={p} transform={`translate(${q[0]},${q[1] - 30}) scale(${0.5 + sp})`} d="M 0 -50 L 12 -12 L 50 0 L 12 12 L 0 50 L -12 12 L -50 0 L -12 -12 Z" fill={C.gold} stroke={C.ink} strokeWidth={4} opacity={sp} />;
          })}
          {/* the stopwatch: 45 minutes */}
          {swk > 0 && (
            <g transform={`translate(250,905) scale(${swk}) rotate(-6)`}>
              <rect x={-18} y={-128} width={36} height={26} rx={6} fill={C.ink} />
              <circle r={104} fill={C.white} stroke={C.ink} strokeWidth={OW} />
              <path d={`M 0 0 L 0 -90 A 90 90 0 1 1 ${-90 * Math.sin(Math.PI / 2)} ${-90 * Math.cos(Math.PI / 2)} Z`} fill={C.tealLight} opacity={0.8} />
              <text x={0} y={22} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={76} fill={C.ink}>45</text>
              <text x={0} y={66} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink} letterSpacing={2}>MIN</text>
            </g>
          )}
        </ShopRoom>
        <Stamp t={t} at={T.wprac} x={275} y={560} lines={['PRACTICE']} color={C.teal} size={58} rot={-9} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D2: the shop's cost
const SceneD2: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD2[0];
  const z = lerp(1.06, 1.0, tw(lt, 0, 0.5, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <LedgerPaper drift={lt * 8} />
        <DiyReceipt t={t} at={T.sD2[0]} x={540} y={570} w={780} title="BIKE SHOP, ONE BUILD" sub="her time + her tools" accent={C.teal} rows={[
          {at: T.wshop - 0.05, label: 'Her 45 minutes', value: '$15', note: 'BLS median pay $20.57/h'},
          {at: T.wshop + 0.45, label: 'Stand, tools, rent', value: '$25', note: 'our estimate'},
          {at: T.w40 - 0.25, rule: true},
          {at: T.w40, label: "THE SHOP'S COST", value: '$40', big: true},
        ]} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: the value ruler
const SceneE: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sE[0];
  const zin = tw(t, T.wval - 0.2, 0.6, easeInOut) * (1 - tw(t, T.wprice - 0.3, 0.5, easeInOut));
  const z = lerp(1.06, 1.0, tw(lt, 0, 0.6, easeOut)) * lerp(1, 1.08, zin);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,800) scale(${z}) translate(-540,-800)`}>
        <LedgerPaper drift={lt * 8} cols={[]} />
        <ValueRuler t={t} x={168} y0={1170} k={6.2} top={135} tagX={530} barW={230}
          marks={[
            {v: 120, label: 'HIS COST|$120', at: T.sE[0] + 0.08, color: C.coral, pulse: [T.whis]},
            {v: 40, label: "THE SHOP'S COST|$40", at: T.sE[0] + 0.22, color: C.teal, pulse: [T.wshopc]},
            {v: 100, label: 'THE PRICE|$100', at: T.wprice - 0.12, color: C.navy, drop: true},
          ]}
          gap={{lo: 40, hi: 120, at: T.w80, fillAt: T.wval, label: 'VALUE CREATED'}}
          split={{at: T.wsplit, v: 100, loLabel: 'SHOP', loValue: '+$60', hiLabel: 'JONAS', hiValue: '+$20', loColor: C.teal, hiColor: C.gold}}
        />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene F: his break-even hour; F2: PAY
const SceneF: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sF[0];
  const z = lerp(1.06, 1.0, tw(lt, 0, 0.5, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <LedgerPaper drift={lt * 8} />
        <BreakEven t={t} at={T.sF[0]} x={540} y={740} title="HIS BREAK-EVEN HOUR" sum="$100 ÷ 4 hours" sumAt={T.sF[0] + 0.15} value="$25" valueAt={T.w25} />
      </g>
    </svg>
  );
};
const Counter: React.FC = () => (
  <g>
    <rect x={-100} y={960} width={1280} height={200} fill={WOOD} stroke={C.ink} strokeWidth={OW} />
    <rect x={-100} y={940} width={1280} height={34} fill={WOOD_D} stroke={C.ink} strokeWidth={OW} />
  </g>
);
const SceneF2: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sF2[0];
  const z = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const hand = tw(t, T.sF2[0] + 0.1, 0.5, easeInOut);
  const bill: V = [lerp(390, 600, hand), lerp(800, 790, hand)];
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <ShopRoom t={t} tally={false}>
          <Person x={250} y={FLOOR} s={0.95} face={1} look={JONAS} pose="reach" poseK={0.45 + 0.4 * hand} expr="happy" />
          <Person x={850} y={FLOOR} s={0.95} face={-1} look={MECH} pose="reach" poseK={0.5} expr="happy" />
          <Counter />
          {/* the boxed bike on the counter */}
          <g transform="translate(560,940)">
            <rect x={-170} y={-170} width={340} height={170} fill={CARD} stroke={C.ink} strokeWidth={OW} />
            <BikeLines x={0} y={-22} s={0.36} w={4} />
          </g>
          <g transform={`translate(${bill[0]},${bill[1]}) rotate(-8)`}>
            <rect x={-60} y={-30} width={120} height={60} rx={6} fill={nc('#A8D5A2', C.green)} stroke={C.ink} strokeWidth={4} />
            <text x={0} y={14} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={36} fill={C.ink}>$100</text>
          </g>
        </ShopRoom>
        <Stamp t={t} at={T.wpay - 0.05} x={540} y={1062} lines={['PAY IF HIS', 'HOUR > $25']} color={C.coral} size={76} rot={-5} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene G: built right in an hour; G2: DIY
const SceneG: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sG[0];
  const z = lerp(1.12, 1.0, tw(lt, 0, 0.55, easeOut));
  const dur = T.sG[1] - T.sG[0];
  const parts: Parts = {rw: 1, fw: 1, bars: tw(t, T.wbuild, 0.25, backOut), seat: tw(t, T.wbuild + 0.3, 0.25, backOut), crank: 1};
  const k = 0.75 + 0.2 * Math.sin(t * 14);
  const bx = 640, bs = 1.02;
  const ok = tw(t, T.wright, 0.3, backOut);
  const grip = gripAt(bx, FLOOR, bs, false);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-560,-880)`}>
        <LivingRoom clockMin={lerp(0, 60, clamp01(lt / dur))} clockR={96} clockAt={[800, 540]}>
          <Person x={480} y={FLOOR} s={0.95} face={1} look={YOU} pose="reach" poseK={k} expr="happy" />
          <BikeBuild x={bx} y={FLOOR} s={bs} col={C.teal} parts={parts} />
          {ok > 0 && (
            <g transform={`translate(${grip[0] + 10},${grip[1] - 80}) scale(${ok})`}>
              <circle r={42} fill={C.green} stroke={C.ink} strokeWidth={5} />
              <path d="M -18 2 L -5 16 L 20 -14" stroke={C.white} strokeWidth={10} fill="none" strokeLinecap="round" strokeLinejoin="round" />
            </g>
          )}
        </LivingRoom>
      </g>
    </svg>
  );
};
const SceneG2: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sG2[0];
  const z = lerp(1.06, 1.0, tw(lt, 0, 0.5, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <LedgerPaper drift={lt * 8} />
        <BreakEven t={t} at={T.sG2[0]} x={540} y={700} title="YOUR BREAK-EVEN HOUR" sum="$100 ÷ 1 hour" sumAt={T.sG2[0] + 0.05} value="$100" valueAt={T.sG2[0] + 0.2} color={C.teal}
          stamp={{at: T.wself - 0.45, lines: ['DO IT', 'YOURSELF'], color: C.teal, dy: 375, size: 70}} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- the hook card (frame 0 and the loop pre-roll)
const BigHook: React.FC<{t: number}> = ({t}) => {
  if (t >= T.h1 + 0.15) return null;
  const o = (1 - tw(t, T.h1 - 0.05, 0.18)) * (t < 0 ? clamp01((t + (T.end - T.cardOut)) / 0.3) : 1);
  const breathe = 1 + 0.015 * Math.sin(t * 5);
  return (
    <div style={{position: 'absolute', left: 40, width: 1000, top: 1215, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 26, boxShadow: `9px 9px 0 ${C.ink}`, padding: '18px 38px 26px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 92, lineHeight: '104px', color: C.ink, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>
          Worth <span style={{color: C.coral, display: 'inline-block', borderBottom: `9px solid ${C.coral}`, lineHeight: '86px'}}>$100</span>
        </div>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 66, lineHeight: '80px', color: C.ink, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>to build a bike?</div>
      </div>
    </div>
  );
};

export const Worth1: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const loopT = t >= T.cardOut ? t - T.end : t;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sC[0]) scene = <SceneB t={t} />;
  else if (t < T.sD[0]) scene = <SceneC t={t} />;
  else if (t < T.sD2[0]) scene = <SceneD t={t} />;
  else if (t < T.sE[0]) scene = <SceneD2 t={t} />;
  else if (t < T.sF[0]) scene = <SceneE t={t} />;
  else if (t < T.sF2[0]) scene = <SceneF t={t} />;
  else if (t < T.sG[0]) scene = <SceneF2 t={t} />;
  else if (t < T.sG2[0]) scene = <SceneG t={t} />;
  else if (t < T.cardOut) scene = <SceneG2 t={t} />;
  else scene = <SceneA t={loopT} />;
  const cuts = [T.sB[0], T.sC[0], T.sD[0], T.sD2[0], T.sE[0], T.sF[0], T.sF2[0], T.sG[0], T.sG2[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  // running numbers: HIS COST from frame 0; THE SHOP'S COST joins in the shop; hidden while the ruler and the verdict show
  const showCounter = t < T.sE[0] || t >= T.cardOut;
  const cop = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1 - tw(t, T.sE[0] - 0.2, 0.2);
  const hc = hisCost(loopT);
  const hBump = Math.max(0, 1 - Math.abs(t - T.w120 - 0.05) / 0.18, ...[60, 120, 180].map((m) => (t > T.reveal && t < T.sB[1] + 0.2 ? Math.max(0, 1 - Math.abs(minutesAt(t) - m) / 12) : 0)));
  const sBump = Math.max(0, 1 - Math.abs(t - T.w40 - 0.05) / 0.18, 1 - Math.abs(t - T.w45 - 0.3) / 0.18);
  const hourTag = (m: number) => (m < 60 ? '9 PM' : m < 120 ? '10 PM' : m < 180 ? '11 PM' : m < 235 ? 'MIDNIGHT' : '1 AM');
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <StakesStamp t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} series="WORTH PAYING FOR?" label="EP 1" />
        {showCounter && (
          <CostCounter t={t} op={cop} rows={[
            {label: 'HIS COST', value: hc, color: C.coral, bump: hBump},
            ...(t >= T.sD[0] && t < T.cardOut ? [{label: "THE SHOP'S COST", value: shopCost(t), color: C.teal, bump: sBump, inAt: T.wprac - 0.1}] : []),
          ]} />
        )}
        {inS(t, [T.sB[0] + 0.1, T.sB[1]]) && <Tag t={t} at={T.sB[0] + 0.1} until={T.sB[1] - 0.05} text={hourTag(minutesAt(t))} x={90} y={300} />}
        <Tag t={t} at={T.sD[0] + 0.15} until={T.sD[1] - 0.1} text="THE BIKE SHOP" x={90} y={300} />
        <Tag t={t} at={T.sF2[0] + 0.15} until={T.sF2[1] - 0.1} text="NEXT TIME" x={90} y={300} />
        <Tag t={t} at={T.sG[0] + 0.15} until={T.sG[1] - 0.1} text="BUILT RIGHT IN 1 HOUR" x={90} y={300} />
        <BigHook t={loopT} />
        {t < T.cardOut && <WordCaps t={t} chunks={CAPS as CapChunk[]} />}
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
