import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './w2.json';
import CAPS from './w2caps.json';
import {backOut, BG_FILE, C, easeInOut, easeOut, FONT, FPS, lerp, nc, OW, tw} from './theme';
import {Look, Person} from './Person';
import {LabelFont, SeriesPill, Tag} from './UI';
import {Clock} from './Props';
import {rnd} from './Case4P1';
import {NEIGHBOURS} from './Part1';
import {CapChunk, LAMP, V, WordCaps} from './Case13P1';
import {LedgerPaper, Stamp} from './worth/Ledger';
import {DiyReceipt} from './worth/DiyReceipt';
import {CostCounter} from './worth/CostCounter';
import {BreakEven} from './worth/BreakEven';
import {Flakes, SNOW, SNOW_SHADE, SnowBand} from './worth/Snow';

// "Worth paying for?" episode 2 (077, Sat 12 Dec 2026): "Worth $50 to plow your driveway?" A plow visit costs about
// $50 (eden.studio contractor guide $50-$75 for a standard driveway; HomeGuide $30-$70). Shoveling 4 inches took 25
// minutes in a timed test (Low Technology Institute), so if your time is worth $30 an hour (BLS median weekly pay
// 2025 $1,204), your cost is about $13. SCALE makes the plow fast, but with the drive between houses it's 15 minutes
// of a driver (BLS 2025 median $18.82/h: ~$5) and a truck that costs ~$36 an hour to run (~$9): their cost ~$14,
// about the same as yours, so there's almost no value created and the price buys convenience. Break-even hour
// $50 / 25 min = $120. Twist: a big storm can take hours to shovel (Angi), and then the plow is worth it.
// Paper ledger look (a snowy suburban driveway at dawn + receipts, the ruler, stamps); word captions (A8); stamp +
// cut at 1.4 s (A9); seamless loop into frame 0. Colours only via C.*, BRAND.* or nc().
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const SHOVELER: Look = {...NEIGHBOURS[2].look, hairStyle: 'cap', cap: C.navy};   // the coral-hoodie neighbor, in a beanie
const SKY = nc('#D3E1EC', '#1E1636');
const ASPH = nc('#6E7282', '#2A1F52');
const ASPH_D = nc('#4F5363', '#1E1636');
const WOOD = nc('#C99A62', '#3A2E5C');
const PERIOD = T.end / 3;                                    // falling snow: 3 full cycles over the video (loop)
const GROUND = 1150;                                          // the driveway's surface (side view)
const FEET = GROUND + 18;

// ---------------------------------------------------------------- the house, the driveway, the yard sign
const House: React.FC<{snowRoof?: number}> = ({snowRoof = 1}) => (
  <g>
    <rect x={-160} y={560} width={760} height={GROUND - 560} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
    {Array.from({length: 9}, (_, i) => <line key={i} x1={-154} y1={620 + i * 60} x2={594} y2={620 + i * 60} stroke={C.floorLine} strokeWidth={3} opacity={0.55} />)}
    <path d="M -220 572 L 220 318 L 660 572 Z" fill={C.navy} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
    <path d={`M -232 578 L 220 ${318 - 26 * snowRoof} L 672 578 L 612 578 L 220 352 L -172 578 Z`} fill={SNOW} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
    {/* upstairs window, lit */}
    <rect x={130} y={620} width={170} height={130} rx={6} fill={LAMP} stroke={C.ink} strokeWidth={5} />
    <line x1={215} y1={620} x2={215} y2={750} stroke={C.ink} strokeWidth={4} />
    <SnowBand x0={120} x1={310} y={756} h={16} seed={3} />
    {/* the garage door */}
    <rect x={60} y={810} width={440} height={GROUND - 810} fill={C.white} stroke={C.ink} strokeWidth={OW} />
    {[870, 930, 990, 1050, 1110].map((y) => <line key={y} x1={66} y1={y} x2={494} y2={y} stroke={C.ink} strokeWidth={3} opacity={0.55} />)}
    <rect x={40} y={790} width={480} height={26} fill={C.wallDark} stroke={C.ink} strokeWidth={4} />
    <SnowBand x0={36} x1={524} y={792} h={18} seed={5} />
    {/* porch light */}
    <rect x={540} y={850} width={28} height={40} rx={6} fill={LAMP} stroke={C.ink} strokeWidth={4} />
  </g>
);

/** The ground: the driveway slab (asphalt) with its front face, the snowy lawn below. */
const Ground: React.FC = () => (
  <g>
    <rect x={-300} y={GROUND} width={1700} height={44} fill={ASPH} stroke={C.ink} strokeWidth={OW} />
    <rect x={-300} y={GROUND + 44} width={1700} height={900} fill={SNOW} />
    <line x1={-300} y1={GROUND + 44} x2={1400} y2={GROUND + 44} stroke={C.ink} strokeWidth={4} />
    {[1250, 1330, 1440].map((y, i) => <path key={y} d={`M ${-100 + i * 140} ${y} Q ${300 + i * 60} ${y - 26} ${700 + i * 40} ${y} T ${1300} ${y - 10}`} stroke={SNOW_SHADE} strokeWidth={10} fill="none" strokeLinecap="round" />)}
  </g>
);

/** A plow company's yard sign stuck in the snowbank: DRIVEWAY PLOWING $50. Origin = foot of the post. */
const YardSign: React.FC<{x: number; t: number}> = ({x, t}) => {
  const sway = 2.2 * Math.sin(t * 2.6);
  return (
    <g transform={`translate(${x},${GROUND + 10}) rotate(${sway})`}>
      <rect x={-8} y={-300} width={16} height={300} fill={WOOD} stroke={C.ink} strokeWidth={4} />
      <g transform="translate(0,-330) rotate(-3)">
        <rect x={-124} y={-88} width={248} height={176} rx={10} fill={nc('#FFF6C8', '#221B44')} stroke={C.ink} strokeWidth={OW} />
        <text x={0} y={-36} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={28} fill={C.ink} letterSpacing={1}>DRIVEWAY</text>
        <text x={0} y={-4} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={28} fill={C.ink} letterSpacing={1}>PLOWING</text>
        <text x={0} y={66} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={66} fill={C.coral}>$50</text>
      </g>
    </g>
  );
};

// ---------------------------------------------------------------- the shovel and the shoveling cycle
const P_SHOVEL = 0.92;                                        // one scoop + throw
/** 0 = blade on the ground (scoop), 1 = raised (throw). */
const scoopK = (t: number, rate = 1) => Math.pow(Math.max(0, Math.sin((2 * Math.PI * t * rate) / P_SHOVEL)), 1.6);
const handAt = (x: number, y: number, s: number, face: 1 | -1, k: number): V => [x + face * s * (195 + 45 * k), y + s * (-185 - 140 * k)];
const Shovel: React.FC<{h: V; ang: number; s: number; face?: 1 | -1; load?: number}> = ({h, ang, s, face = 1, load = 0}) => {
  const dx = Math.cos(ang) * face, dy = Math.sin(ang);
  const L = 225 * s, back = 70 * s;
  const g: V = [h[0] - dx * back, h[1] - dy * back];
  const b: V = [h[0] + dx * L, h[1] + dy * L];
  const deg = (Math.atan2(dy, dx) * 180) / Math.PI;
  return (
    <g>
      <line x1={g[0]} y1={g[1]} x2={b[0]} y2={b[1]} stroke={C.ink} strokeWidth={15 * s} strokeLinecap="round" />
      <line x1={g[0]} y1={g[1]} x2={b[0]} y2={b[1]} stroke={WOOD} strokeWidth={7 * s} strokeLinecap="round" />
      <g transform={`translate(${b[0]},${b[1]}) rotate(${deg}) scale(${s})`}>
        <path d={`M -6 -10 L 84 ${face === 1 ? -26 : 26} L 92 ${face === 1 ? 30 : -30} L -6 18 Z`} fill={C.teal} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
        {load > 0 && <ellipse cx={46} cy={face === 1 ? -26 : 26} rx={52 * load} ry={24 * load} fill={SNOW} stroke={C.ink} strokeWidth={3} />}
      </g>
    </g>
  );
};
/** A person shoveling: pose 'reach' driven by the scoop cycle, the shovel in the hands, thrown snow arcing to the right. */
const Shoveler: React.FC<{t: number; x: number; s?: number; expr?: 'neutral' | 'tired' | 'happy' | 'annoyed'; rate?: number; throwTo?: number}> = ({t, x, s = 0.95, expr = 'neutral', rate = 1, throwTo = 260}) => {
  const k = scoopK(t, rate);
  const h = handAt(x, FEET, s, 1, k);
  const ang = lerp(0.82, -0.32, k);
  const rising = Math.cos((2 * Math.PI * t * rate) / P_SHOVEL) > 0;
  const load = rising && k > 0.05 ? 1 : 0;
  // the last two throws: particles leave the blade at the top of the swing
  const cyc = (t * rate) / P_SHOVEL;
  const parts: React.ReactNode[] = [];
  for (let back = 0; back < 2; back++) {
    const n = Math.floor(cyc - 0.25) - back;
    const tau = (cyc - 0.25 - n) * (P_SHOVEL / rate);
    if (tau < 0 || tau > 0.75) continue;
    const b0: V = [h[0] + 220 * s, FEET - s * 345];
    for (let i = 0; i < 9; i++) {
      const vx = (throwTo + 120 * rnd(i + n * 13)) * 1.3, vy = 520 + 260 * rnd(i + n * 7 + 3);
      const px = b0[0] + vx * tau, py = b0[1] - vy * tau + 0.5 * 2600 * tau * tau;
      if (py > GROUND + 10) continue;
      parts.push(<circle key={`${back}-${i}`} cx={px} cy={py} r={(7 + 9 * rnd(i + 40)) * s} fill={SNOW} stroke={C.ink} strokeWidth={2.5} opacity={clamp01(2.5 * (0.75 - tau))} />);
    }
  }
  return (
    <g>
      <Person x={x} y={FEET} s={s} face={1} look={SHOVELER} pose="reach" poseK={k} expr={expr} />
      <Shovel h={h} ang={ang} s={s} load={load} />
      {parts}
    </g>
  );
};

/** The driveway at the shoveler's position: clear behind (left of `clear`), snow ahead. */
const DrivewaySnow: React.FC<{clear: number; h?: number; bank?: number}> = ({clear, h = 46, bank = 120}) => (
  <g>
    <SnowBand x0={clear} x1={1400} y={GROUND + 4} h={h} seed={11} />
    {/* the snowbank by the street, growing with every throw */}
    <SnowBand x0={900} x1={1400} y={GROUND + 6} h={bank} seed={23} />
  </g>
);

// ---------------------------------------------------------------- the plow truck (side view)
const PlowTruck: React.FC<{x: number; s?: number; face?: 1 | -1; t: number; pile?: number}> = ({x, s = 1, face = -1, t, pile = 0}) => {
  const beacon = Math.sin(t * 14) > 0;
  return (
    <g transform={`translate(${x},${FEET - 4}) scale(${s * face},${s})`}>
      {/* the snow rolling in front of the blade */}
      {pile > 0 && <ellipse cx={370 + 40 * pile} cy={-50 * pile - 10} rx={70 + 90 * pile} ry={40 + 70 * pile} fill={SNOW} stroke={C.ink} strokeWidth={4} />}
      <rect x={-290} y={-200} width={270} height={120} rx={8} fill={C.teal} stroke={C.ink} strokeWidth={OW} />
      <path d="M -30 -80 L -30 -320 L 96 -320 L 160 -215 L 262 -200 L 270 -80 Z" fill={C.teal} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      <path d="M -8 -298 L 82 -298 L 132 -218 L -8 -218 Z" fill={C.glass} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
      <rect x={-300} y={-96} width={580} height={22} rx={6} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      <rect x={236} y={-188} width={30} height={26} rx={5} fill={LAMP} stroke={C.ink} strokeWidth={4} />
      {/* the beacon on the cab roof: flat amber, blinking */}
      <rect x={14} y={-342} width={54} height={24} rx={8} fill={beacon ? C.gold : C.goldDark} stroke={C.ink} strokeWidth={4} />
      {/* blade + its mount */}
      <path d="M 262 -120 L 318 -120 M 262 -60 L 318 -60" stroke={C.ink} strokeWidth={12} strokeLinecap="round" />
      <path d="M 300 -230 Q 352 -140 318 -6 L 352 -6 Q 392 -140 332 -236 Z" fill={C.gold} stroke={C.ink} strokeWidth={OW} strokeLinejoin="round" />
      {[-180, 160].map((wx) => (
        <g key={wx} transform={`translate(${wx},-50) rotate(${(t * 400) % 360})`}>
          <circle r={62} fill={C.ink} />
          <circle r={28} fill={C.metal} stroke={C.ink} strokeWidth={4} />
          <line x1={-20} y1={0} x2={20} y2={0} stroke={C.ink} strokeWidth={5} />
        </g>
      ))}
    </g>
  );
};

// ---------------------------------------------------------------- the running numbers
/** Minutes spent shoveling (6:00 AM + this = the clock). */
const minutesAt = (t: number) => {
  if (t <= -0.33) return 0;
  if (t <= T.reveal) return lerp(0, 2, (t + 0.33) / (T.reveal + 0.33));
  return lerp(2, 25, tw(t, T.reveal, T.sB[1] - 0.45 - T.reveal, (x) => x * x * (3 - 2 * x)));
};
const yourCost = (t: number) => Math.min(12.5, minutesAt(t) * 0.5);
// THEIR COST ticks while the truck plows and drives on (15 min x ($18.82 + $35.67) an hour = $13.62)
const theirCost = (t: number) => (t < T.sD[0] ? 0 : t < T.sD2[0] ? lerp(0, 13.4, tw(t, T.sD[0] + 0.1, T.sD2[0] - T.sD[0] - 0.1)) : lerp(13.4, 13.62, tw(t, T.sD2[0], 0.5)));

// ---------------------------------------------------------------- scene A (frame 0): 6 AM, shoveling the driveway
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.02, 1.1, tw(t, -0.6, T.reveal + 1.2, easeInOut));
  const jx = 500 + 14 * t;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${push}) translate(-560,-900)`}>
        <rect x={-300} y={-300} width={1700} height={1500} fill={SKY} />
        <circle cx={920} cy={1010} r={70} fill={nc('#F6D9A8', '#3A2E5C')} />
        <House />
        <Ground />
        <DrivewaySnow clear={jx + 300} />
        <YardSign x={830} t={t} />
        <Shoveler t={t} x={jx} />
        <Flakes t={t} period={PERIOD} n={90} />
      </g>
    </svg>
  );
};

/** "OR 25 MINUTES?" stakes stamp (A9), over the cut at 1.4 s. */
const StakesStamp: React.FC<{t: number}> = ({t}) => {
  const k = tw(t, T.reveal, 0.2, backOut);
  if (k <= 0 || t > T.wso) return null;
  const o = Math.min(1, k * 2) * (1 - tw(t, T.sB[1] - 1.0, 0.25));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(560,720) rotate(-6) scale(${lerp(2.2, 1, k)})`} opacity={o}>
        <rect x={-330} y={-62} width={660} height={116} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
        <text x={0} y={28} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={76} fill={C.coral}>OR 25 MINUTES?</text>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: the time-lapse, 6:00 to 6:25 AM
const SceneB: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sB[0];
  const dur = T.sB[1] - T.sB[0];
  const hit = lerp(1.12, 1.0, tw(lt, 0, 0.45, easeOut));
  const p = clamp01(lt / (dur - 0.45));
  const done = tw(t, T.sB[1] - 0.6, 0.2);
  const jx = lerp(520, 800, Math.floor(p * 6) / 6);           // jumps along the driveway (time-lapse)
  const zk = tw(t, T.sB[1] - 0.7, 0.45, easeInOut);
  const z = hit * lerp(1.0, 1.32, zk);
  const fx = lerp(560, jx + 40, zk), fy = lerp(900, 760, zk);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${z}) translate(${-fx},${-fy})`}>
        <rect x={-300} y={-300} width={1700} height={1500} fill={SKY} />
        <circle cx={920} cy={lerp(1010, 900, p)} r={70} fill={nc('#F6D9A8', '#3A2E5C')} />
        <House />
        <Ground />
        <DrivewaySnow clear={lerp(jx + 300, 1400, done)} bank={lerp(120, 210, p)} />
        <YardSign x={830} t={t} />
        {done > 0.5
          ? <g><Person x={jx} y={FEET} s={0.95} face={1} look={SHOVELER} pose="hips" expr="tired" />
              <Shovel h={[jx + 236, FEET - 232]} ang={1.45} s={0.95} /></g>
          : <Shoveler t={t * 2.2} x={jx} expr={p > 0.6 ? 'tired' : 'neutral'} />}
        <Flakes t={t} period={PERIOD} n={60} />
      </g>
      {/* time-lapse streaks */}
      {Array.from({length: 4}, (_, i) => {
        const ph = ((lt * 2.4 + i / 4) % 1);
        return <rect key={i} x={0} y={300 + ph * 1100} width={1080} height={6} fill={C.white} opacity={0.14 * (1 - zk)} />;
      })}
      <g opacity={1 - zk}><Clock x={250} y={560} r={96} minutes={minutesAt(t) - 180} /></g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: the DIY receipt
const SceneC: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sC[0];
  const zk = tw(t, T.zC, 0.45, easeInOut);
  const z = lerp(1.05, 1.0, tw(lt, 0, 0.5, easeOut)) * lerp(1, 1.15, zk);
  const fy = lerp(860, 840, zk);
  const pk = tw(t, T.w30 + 0.7, 0.35, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,${-fy})`}>
        <LedgerPaper drift={lt * 8} />
        {/* a photo of the cleared driveway, clipped to the receipt */}
        {pk > 0 && (
          <g transform={`translate(300,1085) rotate(${lerp(-14, -6, pk)}) scale(${pk * 0.9})`}>
            <rect x={-150} y={-120} width={300} height={260} fill={C.white} stroke={C.ink} strokeWidth={OW} />
            <defs><clipPath id="w2photo"><rect x={-128} y={-98} width={256} height={190} /></clipPath></defs>
            <rect x={-128} y={-98} width={256} height={190} fill={SKY} />
            <g clipPath="url(#w2photo)"><g transform="translate(-128,-128) scale(0.27)">
              <rect x={0} y={0} width={1080} height={800} fill={SKY} />
              <g transform="translate(-60,-300)"><House /><Ground /><SnowBand x0={900} x1={1400} y={GROUND + 6} h={210} seed={23} /></g>
            </g></g>
            <rect x={-128} y={-98} width={256} height={190} fill="none" stroke={C.ink} strokeWidth={3} />
            <text x={0} y={128} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={24} fill={C.ink}>6:25 AM</text>
          </g>
        )}
        <DiyReceipt t={t} at={T.sC[0]} x={540} y={450} w={740} title="SHOVEL IT YOURSELF" sub="4 inches of snow, 6:00 AM" rows={[
          {at: T.wso + 0.05, label: 'Time', value: '25 min', note: 'timed test, 875 sq ft'},
          {at: T.w30, label: 'If your time is worth', value: '$30/h'},
          {at: T.w30 + 0.8, label: 'Your back', value: 'sore', color: C.coral},
          {at: T.wcost - 0.2, rule: true},
          {at: T.w13, label: 'YOUR COST', value: '$13', big: true},
        ]} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: the plow truck clears it (SCALE)
const SceneD: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD[0];
  const dur = T.sD[1] - T.sD[0];
  const z = lerp(1.12, 1.0, tw(lt, 0, 0.6, easeOut));
  const u = tw(lt, 0.05, dur - 0.35, easeInOut);
  const tx = lerp(1250, 160, u);                              // the truck drives in toward the garage
  const front = tx - 370;                                    // the blade's front edge
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-540,-880)`}>
        <rect x={-300} y={-300} width={1700} height={1500} fill={SKY} />
        <House />
        <Ground />
        <SnowBand x0={-300} x1={Math.max(-300, front)} y={GROUND + 4} h={50} seed={11} />
        <PlowTruck x={tx} s={0.95} t={t} pile={u} />
        {/* spray off the blade */}
        {Array.from({length: 12}, (_, i) => {
          const ph = ((lt * 2.6 + i / 12) % 1);
          return <circle key={i} cx={front - 20 - 160 * ph * (0.4 + rnd(i))} cy={GROUND - 120 - 260 * ph * (1 - ph) * (0.6 + rnd(i + 5))} r={6 + 8 * rnd(i + 9)} fill={SNOW} stroke={C.ink} strokeWidth={2} opacity={(1 - ph) * (u > 0.02 && u < 0.98 ? 1 : 0)} />;
        })}
        <Flakes t={t} period={PERIOD} n={50} />
      </g>
      <svg width={1080} height={1920} style={{position: 'absolute'}}>
        <Stamp t={t} at={T.wscale} x={330} y={560} lines={['SCALE']} color={C.teal} size={70} rot={-8} />
      </svg>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D1: the route, 20 driveways a night
const N_ROW = 10;
const SceneD1: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD1[0];
  const dur = T.sD1[1] - T.sD1[0];
  const z = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const u = tw(lt, 0.1, dur - 0.25, (x) => x);
  const street = 860;
  const tx = lerp(40, 1040, u);
  const sw = tw(t, T.wdrive, 0.3, backOut);
  const xs = Array.from({length: N_ROW}, (_, i) => 70 + i * 104);
  const done = (x: number) => tx > x + 10;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <rect x={-200} y={-200} width={1480} height={2320} fill={SNOW} />
        {[0, 1].map((side) => xs.map((x, i) => {
          const hy = side ? street + 250 : street - 330;
          const dy0 = side ? street + 70 : street - 230, dh = 160;
          return (
            <g key={`${side}-${i}`}>
              <rect x={x - 20} y={dy0} width={40} height={dh} fill={done(x) ? ASPH : SNOW_SHADE} stroke={C.ink} strokeWidth={4} />
              <rect x={x - 44} y={hy} width={88} height={80} rx={6} fill={[C.navy, C.coral, C.teal, C.lilac][(i + side) % 4]} stroke={C.ink} strokeWidth={5} />
              <line x1={x - 44} y1={hy + 40} x2={x + 44} y2={hy + 40} stroke={C.ink} strokeWidth={3} opacity={0.6} />
              {done(x) && <path d={`M ${x - 12} ${dy0 + dh / 2} l 9 10 l 16 -20`} stroke={C.green} strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />}
            </g>
          );
        }))}
        <rect x={-200} y={street - 70} width={1480} height={140} fill={ASPH} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 12}, (_, i) => <rect key={i} x={i * 110 - 20} y={street - 5} width={60} height={10} fill={C.gold} opacity={0.8} />)}
        {/* the route so far + the truck (top view) */}
        <line x1={40} y1={street + 30} x2={tx} y2={street + 30} stroke={C.teal} strokeWidth={8} strokeDasharray="18 14" />
        <g transform={`translate(${tx},${street + 30})`}>
          <rect x={-70} y={-34} width={120} height={68} rx={10} fill={C.teal} stroke={C.ink} strokeWidth={5} />
          <rect x={-10} y={-28} width={44} height={56} rx={6} fill={C.glass} stroke={C.ink} strokeWidth={4} />
          <rect x={56} y={-50} width={18} height={100} rx={5} fill={C.gold} stroke={C.ink} strokeWidth={4} />
        </g>
      </g>
      {/* 15 MIN EACH, WITH THE DRIVE */}
      {sw > 0 && (
        <g transform={`translate(540,${street}) scale(${sw}) rotate(-4)`}>
          <rect x={-320} y={-80} width={640} height={160} rx={18} fill={C.white} stroke={C.ink} strokeWidth={OW} />
          <circle cx={-232} cy={0} r={56} fill={C.white} stroke={C.ink} strokeWidth={OW} />
          <rect x={-246} y={-74} width={28} height={18} rx={4} fill={C.ink} />
          <path d={`M -232 0 L -232 -46 A 46 46 0 0 1 -186 0 Z`} fill={C.tealLight} />
          <line x1={-232} y1={0} x2={-232} y2={-44} stroke={C.ink} strokeWidth={6} strokeLinecap="round" />
          <text x={40} y={-8} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={62} fill={C.ink}>15 MIN EACH</text>
          <text x={40} y={50} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={C.teal} letterSpacing={1}>WITH THE DRIVE</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- scene D2: their cost
const SceneD2: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sD2[0];
  const z = lerp(1.06, 1.0, tw(lt, 0, 0.5, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <LedgerPaper drift={lt * 8} />
        <DiyReceipt t={t} at={T.sD2[0]} x={540} y={640} w={800} title="PLOW TRUCK, ONE DRIVEWAY" sub="15 minutes with the drive" accent={C.teal} rows={[
          {at: T.wtheir - 0.05, label: 'Driver, 15 min', value: '$5', note: 'BLS median pay $18.82/h'},
          {at: T.wtheir + 0.35, label: 'Truck + plow, 15 min', value: '$9', note: 'contractor guide, about $36/h'},
          {at: T.wsame - 0.3, rule: true},
          {at: T.wsame - 0.1, label: 'THEIR COST', value: '$14', big: true},
        ]} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: the value ruler (no gap; the price buys convenience)
const Y0 = 1150, KK = 14;                                     // $0 at y 1150, 14 px per dollar
const RY = (v: number) => Y0 - v * KK;
const BAR_YOU = {x: 250, w: 150}, BAR_THEM = {x: 450, w: 150};
const SceneE: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sE[0];
  const z = lerp(1.05, 1.0, tw(lt, 0, 0.6, easeOut));
  const yk = tw(t, T.sE[0] + 0.05, 0.45, backOut);
  const hk = tw(t, T.sE[0] + 0.25, 0.45, backOut);
  const pk = tw(t, T.wprice - 0.15, 0.4, backOut);
  const ck = tw(t, T.wconv - 0.05, 0.5, easeOut);
  const rx = 150;
  const ticks: React.ReactNode[] = [];
  for (let v = 0; v <= 55; v += 5) {
    const major = v % 10 === 0;
    ticks.push(<line key={v} x1={rx + 70} y1={RY(v)} x2={rx + 70 - (major ? 36 : 18)} y2={RY(v)} stroke={C.ink} strokeWidth={major ? 5 : 3} />);
    if (major) ticks.push(<text key={`l${v}`} x={rx - 8} y={RY(v) + 9} textAnchor="end" fontFamily={FONT.mono} fontWeight={700} fontSize={26} fill={C.ink}>${v}</text>);
  }
  const bar = (b: {x: number; w: number}, v: number, k: number, col: string, lab: string, val: string) => {
    if (k <= 0) return null;
    const top = lerp(Y0, RY(v), clamp01(k));
    return (
      <g>
        <rect x={b.x} y={top} width={b.w} height={Y0 - top} fill={col} stroke={C.ink} strokeWidth={OW} />
        <g transform={`translate(${b.x + b.w / 2},${top - 18}) scale(${lerp(0.6, 1, clamp01(k))})`} opacity={clamp01(k * 2)}>
          <text x={0} y={-52} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={27} fill={C.ink} letterSpacing={1}>{lab}</text>
          <text x={0} y={0} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={54} fill={col}>{val}</text>
        </g>
      </g>
    );
  };
  const py = lerp(RY(50) - 240, RY(50), pk);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,800) scale(${z}) translate(-540,-800)`}>
        <LedgerPaper drift={lt * 8} cols={[]} />
        {/* the ruler strip */}
        <rect x={rx} y={RY(55) - 26} width={70} height={RY(0) - RY(55) + 52} rx={8} fill={nc('#EFD9A7', '#2B2152')} stroke={C.ink} strokeWidth={OW} />
        {ticks}
        <line x1={rx + 70} y1={Y0} x2={640} y2={Y0} stroke={C.ink} strokeWidth={OW} />
        {/* the convenience: what the price pays above your cost */}
        {ck > 0 && (
          <g opacity={ck}>
            <rect x={BAR_YOU.x} y={RY(50)} width={BAR_YOU.w} height={(RY(12.5) - RY(50)) * ck} fill={C.coral} opacity={0.22} />
            <rect x={BAR_YOU.x} y={RY(50)} width={BAR_YOU.w} height={RY(12.5) - RY(50)} fill="none" stroke={C.coral} strokeWidth={6} strokeDasharray="16 12" />
            <path d={`M 640 ${RY(50) + 4} Q 668 ${RY(50) + 4} 668 ${RY(50) + 40} L 668 ${RY(31) - 26} Q 668 ${RY(31)} 692 ${RY(31)} Q 668 ${RY(31)} 668 ${RY(31) + 26} L 668 ${RY(12.5) - 40} Q 668 ${RY(12.5) - 4} 640 ${RY(12.5) - 4}`} stroke={C.coral} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
            <g transform={`translate(704,${RY(31)})`}>
              <text x={0} y={-30} fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.coral} letterSpacing={1}>BUYS</text>
              <text x={0} y={10} fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={C.coral} letterSpacing={1}>CONVENIENCE</text>
              <text x={0} y={88} fontFamily={FONT.sans} fontWeight={900} fontSize={78} fill={C.coral}>$37</text>
            </g>
          </g>
        )}
        {bar(BAR_YOU, 12.5, yk, C.coral, 'YOUR COST', '$13')}
        {bar(BAR_THEM, 13.62, hk, C.teal, 'THEIR COST', '$14')}
        {/* the price drops in far above */}
        {pk > 0 && (
          <g opacity={clamp01(pk * 2)}>
            <line x1={rx + 70} y1={py} x2={640} y2={py} stroke={C.navy} strokeWidth={8} strokeDasharray="22 12" strokeLinecap="round" />
            <circle cx={rx + 70} cy={py} r={10} fill={C.navy} stroke={C.ink} strokeWidth={4} />
            <g transform={`translate(410,${py - 34})`}>
              <text x={0} y={0} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink} letterSpacing={1}>THE PRICE</text>
            </g>
            <text x={700} y={py + 20} fontFamily={FONT.sans} fontWeight={900} fontSize={66} fill={C.navy}>$50</text>
          </g>
        )}
      </g>
      <svg width={1080} height={1920} style={{position: 'absolute'}}>
        <Stamp t={t} at={T.walmost} x={772} y={1010} lines={['VALUE', 'CREATED:', 'ABOUT $0']} color={C.green} size={42} rot={-7} />
      </svg>
    </svg>
  );
};

// ---------------------------------------------------------------- scene F: your break-even hour; F2: the verdict
const SceneF: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sF[0];
  const z = lerp(1.06, 1.0, tw(lt, 0, 0.5, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,860) scale(${z}) translate(-540,-860)`}>
        <LedgerPaper drift={lt * 8} />
        <BreakEven t={t} at={T.sF[0]} x={540} y={740} title="YOUR BREAK-EVEN HOUR" sum="$50 ÷ 25 minutes" sumAt={T.sF[0] + 0.15} value="$120" valueAt={T.w120} />
      </g>
    </svg>
  );
};
const SceneF2: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sF2[0];
  const z = lerp(1.32, 1.22, tw(lt, 0, 0.6, easeOut));
  const jx = 560;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-600,-860)`}>
        <rect x={-300} y={-300} width={1700} height={1500} fill={SKY} />
        <circle cx={920} cy={880} r={70} fill={nc('#F6D9A8', '#3A2E5C')} />
        <House />
        <Ground />
        <SnowBand x0={900} x1={1400} y={GROUND + 6} h={210} seed={23} />
        <Person x={jx} y={FEET} s={0.95} face={1} look={SHOVELER} pose="hips" expr="happy" />
        <Shovel h={[jx + 236, FEET - 232]} ang={1.45} s={0.95} />
        <Flakes t={t} period={PERIOD} n={40} />
      </g>
      <Stamp t={t} at={T.wpay - 0.05} x={540} y={1040} lines={['PAY IF YOUR', 'HOUR > $120']} color={C.coral} size={74} rot={-5} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene G: a big storm (hours); G2: the plow wins
const DEEP = 250;
const SceneG: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sG[0];
  const dur = T.sG[1] - T.sG[0];
  const z = lerp(1.14, 1.0, tw(lt, 0, 0.6, easeOut));
  const p = clamp01(lt / dur);
  const jx = lerp(300, 420, p);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${z}) translate(-540,-900)`}>
        <rect x={-300} y={-300} width={1700} height={1500} fill={SKY} />
        <House snowRoof={2} />
        <Ground />
        <SnowBand x0={-300} x1={jx - 120} y={GROUND + 4} h={36} seed={31} />
        <SnowBand x0={jx + 260} x1={1400} y={GROUND + 4} h={DEEP} seed={13} />
        <Shoveler t={t} x={jx} expr="tired" rate={0.7} throwTo={120} />
        <rect x={-300} y={-300} width={1700} height={1500} fill={C.shade} opacity={0.12} />
        <Flakes t={t} period={PERIOD} n={220} speed={1.5} />
      </g>
      <Clock x={250} y={560} r={100} minutes={lerp(0, 180, tw(lt, 0.2, dur - 0.3, easeInOut)) - 180} />
    </svg>
  );
};
const SceneG2: React.FC<{t: number}> = ({t}) => {
  const lt = t - T.sG2[0];
  const dur = T.sG2[1] - T.sG2[0];
  const z = lerp(1.1, 1.0, tw(lt, 0, 0.5, easeOut));
  const u = tw(lt, 0.0, Math.min(1.3, dur - 0.4), easeInOut);
  const tx = lerp(1300, 790, u);
  const front = tx - 370;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${z}) translate(-540,-900)`}>
        <rect x={-300} y={-300} width={1700} height={1500} fill={SKY} />
        <House snowRoof={2} />
        <Ground />
        <SnowBand x0={-300} x1={Math.max(-300, front)} y={GROUND + 4} h={DEEP} seed={13} />
        <PlowTruck x={tx} s={0.95} t={t} pile={1.2 * u} />
        <Person x={95} y={FEET} s={0.8} face={1} look={SHOVELER} pose="wave" poseK={lt} expr="happy" />
        <rect x={-300} y={-300} width={1700} height={1500} fill={C.shade} opacity={0.12} />
        <Flakes t={t} period={PERIOD} n={180} speed={1.5} />
      </g>
      <Stamp t={t} at={T.wplow - 0.1} x={540} y={640} lines={['BIG STORM?', 'PAY THE PLOW']} color={C.teal} size={64} rot={-6} />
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
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 26, boxShadow: `9px 9px 0 ${C.ink}`, padding: '18px 34px 26px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 92, lineHeight: '104px', color: C.ink, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>
          Worth <span style={{color: C.coral, display: 'inline-block', borderBottom: `9px solid ${C.coral}`, lineHeight: '86px'}}>$50</span>
        </div>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 52, lineHeight: '66px', color: C.ink, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>to plow your driveway?</div>
      </div>
    </div>
  );
};

export const Worth2: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const loopT = t >= T.cardOut ? t - T.end : t;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sC[0]) scene = <SceneB t={t} />;
  else if (t < T.sD[0]) scene = <SceneC t={t} />;
  else if (t < T.sD1[0]) scene = <SceneD t={t} />;
  else if (t < T.sD2[0]) scene = <SceneD1 t={t} />;
  else if (t < T.sE[0]) scene = <SceneD2 t={t} />;
  else if (t < T.sF[0]) scene = <SceneE t={t} />;
  else if (t < T.sF2[0]) scene = <SceneF t={t} />;
  else if (t < T.sG[0]) scene = <SceneF2 t={t} />;
  else if (t < T.sG2[0]) scene = <SceneG t={t} />;
  else if (t < T.cardOut) scene = <SceneG2 t={t} />;
  else scene = <SceneA t={loopT} />;
  const cuts = [T.sB[0], T.sC[0], T.sD[0], T.sD1[0], T.sD2[0], T.sE[0], T.sF[0], T.sF2[0], T.sG[0], T.sG2[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  // running numbers: YOUR COST from frame 0; THEIR COST joins with the plow; hidden while the ruler and the verdict show
  const showCounter = t < T.sE[0] || t >= T.cardOut;
  const cop = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1 - tw(t, T.sE[0] - 0.2, 0.2);
  const yc = yourCost(loopT);
  const yBump = Math.max(0, 1 - Math.abs(t - T.w13 - 0.05) / 0.18, ...[5, 10, 15, 20].map((m) => (t > T.reveal && t < T.sB[1] + 0.2 ? Math.max(0, 1 - Math.abs(minutesAt(t) - m) / 1.2) : 0)));
  const tBump = Math.max(0, 1 - Math.abs(t - T.wsame - 0.05) / 0.18);
  const clockTag = (m: number) => `6:${String(Math.min(25, Math.round(m))).padStart(2, '0')} AM`;
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <StakesStamp t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={2} series="WORTH PAYING FOR?" label="EP 2" />
        {showCounter && (
          <CostCounter t={t} op={cop} rows={[
            {label: 'YOUR COST', value: yc, color: C.coral, bump: yBump},
            ...(t >= T.sD[0] && t < T.cardOut ? [{label: 'THEIR COST', value: theirCost(t), color: C.teal, bump: tBump, inAt: T.sD[0] + 0.05}] : []),
          ]} />
        )}
        {t >= T.sB[0] + 0.1 && t < T.sB[1] && <Tag t={t} at={T.sB[0] + 0.1} until={T.sB[1] - 0.05} text={clockTag(minutesAt(t))} x={90} y={300} />}
        <Tag t={t} at={T.sD1[0] + 0.1} until={T.sD1[1] - 0.1} text="ONE NIGHT: 20 DRIVEWAYS" x={90} y={300} />
        <Tag t={t} at={T.sG[0] + 0.15} until={T.sG2[1] - 0.1} text="BIG STORM" x={90} y={300} />
        <BigHook t={loopT} />
        {t < T.cardOut && <WordCaps t={t} chunks={CAPS as CapChunk[]} />}
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
