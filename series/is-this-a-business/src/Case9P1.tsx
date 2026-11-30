import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c9p1.json';
import {backOut, BRAND, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, LOOK} from './theme';
import {JONAS, Person} from './Person';
import {Captions, Cap, Counter, Em, EndCard, LabelFont, SeriesPill, Tag} from './UI';
import {rnd} from './Case4P1';

// Case 9 "Street sweeping" (US-first, 30 Nov 2026): on Jonas's street the sweeper comes every Tuesday and every car
// has to move. A street-cleaning ticket in New York City is $65 (NYC Department of Finance, violation code 21, $65
// citywide since 2/20/2020; ABC7 NY 19 Feb 2020). Jonas forgets once a month: 12 x $65 = $780 a year. Otherwise he
// circles the block (40 minutes, story). Idea: Jonas moves every car on the street on sweeping day, $30 a month a car,
// 20 cars = $600 a month (fiction, his pitch).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const CAR_COLS = [C.lilac, C.sky, C.pink, C.teal, C.metal];

/** A car, side view, facing left (face=1) or right (face=-1). Origin = middle of the ground line. */
export const Car: React.FC<{x: number; y: number; s?: number; col: string; face?: 1 | -1; t?: number; roll?: number; ticket?: number; glow?: number}> = ({x, y, s = 1, col, face = 1, roll = 0, ticket = 0, glow = 0}) => {
  const wheel = (cx: number) => (
    <g transform={`translate(${cx},-34) rotate(${roll * 57.3})`}>
      <circle r={34} fill={C.ink} />
      <circle r={16} fill={C.metal} stroke={C.ink} strokeWidth={4} />
      <line x1={-16} y1={0} x2={16} y2={0} stroke={C.ink} strokeWidth={4} />
    </g>
  );
  return (
    <g transform={`translate(${x},${y}) scale(${s * face},${s})`}>
      {glow > 0 && <ellipse cx={0} cy={-70} rx={190} ry={90} fill={nc(C.teal, BRAND.cyan)} opacity={0.18 * glow} />}
      <path d="M -160 -40 L -160 -88 Q -150 -112 -110 -116 L -70 -118 L -30 -170 L 80 -170 L 120 -118 L 150 -112 Q 168 -104 168 -80 L 168 -40 Z" fill={col} stroke={C.ink} strokeWidth={OW / s} strokeLinejoin="round" />
      <path d="M -54 -122 L -24 -160 L 22 -160 L 22 -122 Z" fill={C.glass} stroke={C.ink} strokeWidth={4 / s} />
      <path d="M 34 -122 L 34 -160 L 74 -160 L 104 -122 Z" fill={C.glass} stroke={C.ink} strokeWidth={4 / s} />
      <rect x={-166} y={-74} width={20} height={12} rx={3} fill={nc(C.ink, BRAND.starlight)} opacity={0.8} />
      {ticket > 0 && (
        <g transform={`translate(-30,-138) scale(${ticket})`}>
          <rect x={-18} y={-16} width={36} height={30} rx={3} fill={nc(C.white, BRAND.night)} stroke={nc(C.coral, BRAND.sunPink)} strokeWidth={4} />
        </g>
      )}
      {wheel(-100)}{wheel(100)}
    </g>
  );
};

/** The street sweeper, side view, driving left. Origin = ground under the front. */
const Sweeper: React.FC<{x: number; y: number; s?: number; t: number}> = ({x, y, s = 1, t}) => {
  const flash = Math.sin(t * 12) > 0 ? 1 : 0.25;
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      {Array.from({length: 14}, (_, i) => {
        const ph = (t * 3 + i / 14) % 1;
        return <circle key={i} cx={-30 - ph * 120} cy={-20 - 50 * ph * (1 - ph) * 4 * rnd(i)} r={5} fill={nc(C.teal, BRAND.cyan)} opacity={0.7 * (1 - ph)} />;
      })}
      <rect x={60} y={-250} width={300} height={190} rx={18} fill={C.metal} stroke={C.ink} strokeWidth={OW} />
      <rect x={60} y={-150} width={300} height={16} fill={nc(C.teal, BRAND.mint)} opacity={0.85} />
      <path d="M 0 -60 L 0 -210 Q 0 -240 30 -240 L 80 -240 L 80 -60 Z" fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
      <rect x={14} y={-226} width={52} height={64} rx={6} fill={C.glass} stroke={C.ink} strokeWidth={4} />
      <rect x={140} y={-282} width={46} height={32} rx={8} fill={nc(C.coral, BRAND.sunPink)} opacity={flash} stroke={C.ink} strokeWidth={4} />
      <g transform={`translate(30,-30) rotate(${t * 720})`}>
        <circle r={36} fill={C.wall} stroke={nc(C.teal, BRAND.cyan)} strokeWidth={5} />
        {Array.from({length: 8}, (_, i) => <line key={i} x1={0} y1={0} x2={Math.cos(i * 0.785) * 36} y2={Math.sin(i * 0.785) * 36} stroke={nc(C.teal, BRAND.cyan)} strokeWidth={4} />)}
      </g>
      {[120, 300].map((cx) => <circle key={cx} cx={cx} cy={-34} r={34} fill={C.ink} />)}
    </g>
  );
};

const GROUND = 1100;
/** The street: building base, sidewalk, curb, road; the no-parking sign. */
const Street: React.FC<{t: number; children?: React.ReactNode}> = ({t, children}) => (
  <g>
    <rect x={0} y={260} width={1080} height={GROUND - 200 - 260} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
    {[110, 420, 730].map((x, k) => (
      <g key={x}>
        <rect x={x} y={330} width={220} height={150} rx={6} fill={(k + 1) % 2 ? nc('#FFE7A0', '#2B2152') : C.glass} stroke={C.ink} strokeWidth={5} />
        <rect x={x} y={560} width={220} height={150} rx={6} fill={k % 2 ? nc('#FFE7A0', '#2B2152') : C.glass} stroke={C.ink} strokeWidth={5} />
      </g>
    ))}
    <rect x={0} y={GROUND - 200} width={1080} height={110} fill={C.floor} />
    <line x1={0} y1={GROUND - 200} x2={1080} y2={GROUND - 200} stroke={C.ink} strokeWidth={OW} />
    <rect x={0} y={GROUND - 90} width={1080} height={16} fill={C.metal} stroke={C.ink} strokeWidth={4} />
    <rect x={0} y={GROUND - 74} width={1080} height={1920 - GROUND + 74} fill={C.earth} />
    {[60, 300, 540, 780, 1020].map((x) => <rect key={x} x={x - 50 + ((-t * 0) % 1)} y={GROUND + 150} width={100} height={12} rx={6} fill={C.floorLine} />)}
    {/* the sign */}
    <line x1={880} y1={GROUND - 120} x2={880} y2={GROUND - 520} stroke={C.ink} strokeWidth={9} />
    <rect x={768} y={GROUND - 700} width={224} height={190} rx={10} fill={C.white} stroke={nc(C.coral, BRAND.sunPink)} strokeWidth={6} />
    <text x={880} y={GROUND - 650} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={nc(C.coral, BRAND.sunPink)}>NO PARKING</text>
    <text x={880} y={GROUND - 604} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={30} fill={C.ink}>TUESDAY</text>
    <text x={880} y={GROUND - 560} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={28} fill={C.ink}>9-10:30 AM</text>
    {children}
  </g>
);

// ---------------------------------------------------------------- scene A: Tuesday, the sweeper comes
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.06, tw(t, -0.8, T.reveal + 0.8, easeInOut));
  const zoom = lerp(1, 1.12, tw(t, T.reveal, 0.35, easeOut));
  const sx = lerp(1010, 760, tw(t, 0, T.reveal, easeOut)) - 60 * tw(t, T.reveal + 0.4, T.sA[1] - T.reveal, easeInOut);
  const stamp = tw(t, T.reveal, 0.22, backOut);
  const shake = t > T.reveal && t < T.reveal + 0.5 ? Math.sin(t * 80) * 4 : 0;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${push * zoom}) translate(-540,-900)`}>
        <Street t={t}>
          <Car x={150} y={GROUND} s={0.85} col={CAR_COLS[0]} />
          <g transform={`translate(${shake},0)`}><Car x={470} y={GROUND} s={0.85} col={C.gold} glow={1} /></g>
          <Sweeper x={sx} y={GROUND + 40} s={0.95} t={t} />
        </Street>
      </g>
      {stamp > 0 && (
        <g transform={`translate(470,640) rotate(-7) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2) * (1 - tw(t, T.reveal + 1.6, 0.3))}>
          <rect x={-190} y={-52} width={380} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
          <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={62} fill={C.coral}>MOVE IT!</text>
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- the ticket (flies in, slaps on)
const Ticket: React.FC<{t: number; at: number; x: number; y: number; rot?: number; s?: number}> = ({t, at, x, y, rot = -6, s = 1}) => {
  const k = tw(t, at - 0.25, 0.25, easeOut);
  if (k <= 0) return null;
  const sq = 1 + 0.12 * Math.max(0, 1 - Math.abs(t - at) / 0.08);
  return (
    <g transform={`translate(${lerp(x + 700, x, k)},${lerp(y - 300, y, k)}) rotate(${lerp(rot + 50, rot, k)}) scale(${s * sq})`}>
      <rect x={-170} y={-230} width={340} height={460} rx={14} fill={nc(C.white, BRAND.night)} stroke={nc(C.coral, BRAND.sunPink)} strokeWidth={9} style={{filter: LOOK === 'neon' ? 'drop-shadow(0 0 22px rgba(255,90,223,0.45))' : undefined}} />
      <text x={0} y={-160} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={26} fill={nc(C.navy, BRAND.haze)}>PARKING</text>
      <text x={0} y={-124} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={26} fill={nc(C.navy, BRAND.haze)}>VIOLATION</text>
      <line x1={-130} y1={-96} x2={130} y2={-96} stroke={nc(C.navy, BRAND.haze)} strokeWidth={3} strokeDasharray="10 8" />
      <text x={0} y={-40} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={nc(C.ink, BRAND.starlight)}>STREET</text>
      <text x={0} y={2} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={34} fill={nc(C.ink, BRAND.starlight)}>CLEANING</text>
      <text x={0} y={120} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={96} fill={nc(C.coral, BRAND.sunPink)}>$65</text>
      <text x={0} y={190} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={24} fill={nc(C.navy, BRAND.haze)}>NEW YORK CITY</text>
    </g>
  );
};

// ---------------------------------------------------------------- scene B: he forgot once: ticket on the windshield
const SceneB: React.FC<{t: number}> = ({t}) => {
  const z = lerp(1.6, 1.7, tw(t, T.sB[0], T.sB[1] - T.sB[0], easeInOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,980) scale(${z}) translate(-470,-${GROUND - 110})`}>
        <Street t={t}>
          <Car x={150} y={GROUND} s={0.85} col={CAR_COLS[0]} />
          <Car x={470} y={GROUND} s={0.85} col={C.gold} ticket={tw(t, T.slap1, 0.2, backOut)} />
          <Car x={800} y={GROUND} s={0.85} col={CAR_COLS[2]} />
        </Street>
      </g>
      <Ticket t={t} at={T.slap1} x={560} y={700} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: circling the block (top-down map)
const LOOP = {x0: 170, y0: 520, x1: 910, y1: 1160};
const loopPt = (u: number): [number, number, number] => {
  const {x0, y0, x1, y1} = LOOP;
  const w = x1 - x0, h = y1 - y0, P = 2 * (w + h);
  let d = (((u % 1) + 1) % 1) * P;
  if (d < w) return [x0 + d, y0, 0];
  d -= w;
  if (d < h) return [x1, y0 + d, 90];
  d -= h;
  if (d < w) return [x1 - d, y1, 180];
  d -= w;
  return [x0, y1 - d, 270];
};
const SceneC: React.FC<{t: number}> = ({t}) => {
  const z = lerp(1.08, 1.0, tw(t, T.sC[0], 0.5, easeOut));
  const u = tw(t, T.sC[0] + 0.2, T.sC[1] - T.sC[0] - 0.3, (x) => x) * 3.2;
  const [cx, cy, ang] = loopPt(u);
  const mins = Math.round(lerp(0, 40, clamp01(u / 3.2)));
  const {x0, y0, x1, y1} = LOOP;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,840) scale(${z}) translate(-540,-840)`}>
        <rect x={x0 - 60} y={y0 - 60} width={x1 - x0 + 120} height={y1 - y0 + 120} rx={20} fill={C.earth} stroke={C.ink} strokeWidth={4} />
        <rect x={x0 + 50} y={y0 + 50} width={x1 - x0 - 100} height={y1 - y0 - 100} rx={10} fill={C.wall} stroke={C.ink} strokeWidth={OW} />
        {Array.from({length: 12}, (_, i) => (
          <rect key={i} x={x0 + 80 + (i % 4) * 160} y={y0 + 80 + Math.floor(i / 4) * 170} width={120} height={130} rx={6} fill={C.wallDark} stroke={C.ink} strokeWidth={3} />
        ))}
        {/* parked cars along every curb: no free spot */}
        {Array.from({length: 40}, (_, i) => {
          const [px, py, pa] = loopPt(i / 40 + 0.0125);
          const off = 34;
          const ox = pa === 0 ? 0 : pa === 90 ? -off : pa === 180 ? 0 : off;
          const oy = pa === 0 ? off : pa === 90 ? 0 : pa === 180 ? -off : 0;
          return <rect key={i} x={px + ox - 22} y={py + oy - 12} width={44} height={24} rx={6} transform={`rotate(${pa} ${px + ox} ${py + oy})`} fill={CAR_COLS[i % 5]} stroke={C.ink} strokeWidth={3} opacity={0.85} />;
        })}
        {/* Jonas's car */}
        <g transform={`translate(${cx},${cy}) rotate(${ang})`}>
          <rect x={-30} y={-26} width={60} height={30} rx={8} fill={C.gold} stroke={C.ink} strokeWidth={4} style={{filter: 'drop-shadow(0 0 14px rgba(34,230,255,0.7))'}} />
        </g>
      </g>
      <g transform="translate(540,1330)">
        <text x={0} y={0} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={30} fill={nc(C.navy, BRAND.haze)}>{`LAP ${Math.min(3, Math.floor(u) + 1)} · ${mins} MIN · NO SPOT`}</text>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: one year, a ticket a month
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const monthAt = (t: number) => clamp01((t - T.yr0) / (T.yr1 - T.yr0)) * 12;
const SceneD: React.FC<{t: number}> = ({t}) => {
  const n = monthAt(t);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      {MONTHS.map((mo, i) => {
        const x = 130 + (i % 3) * 280, y = 420 + Math.floor(i / 3) * 200;
        const k = tw(n, i, 0.6, backOut);
        return (
          <g key={mo}>
            <rect x={x} y={y} width={250} height={170} rx={14} fill={C.white} stroke={C.ink} strokeWidth={4} style={{filter: LOOK === 'neon' ? 'drop-shadow(0 0 10px rgba(176,92,255,0.3))' : undefined}} />
            <text x={x + 20} y={y + 44} fontFamily={FONT.mono} fontWeight={700} fontSize={30} fill={nc(C.navy, BRAND.haze)}>{mo}</text>
            {k > 0 && (
              <g transform={`translate(${x + 160},${y + 100}) rotate(${-8 + 16 * rnd(i)}) scale(${k})`}>
                <rect x={-62} y={-44} width={124} height={88} rx={8} fill={nc(C.white, BRAND.night)} stroke={nc(C.coral, BRAND.sunPink)} strokeWidth={5} />
                <text x={0} y={16} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={40} fill={nc(C.coral, BRAND.sunPink)}>$65</text>
              </g>
            )}
          </g>
        );
      })}
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: sweeping day, Jonas moves every car
const SceneE: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sE[0], 0.5, easeOut));
  const u = tw(t, T.sE[0] + 0.3, T.ask - T.sE[0] - 0.4, (x) => x);
  const N = 5;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${settle}) translate(-540,-900)`}>
        <Street t={t}>
          {Array.from({length: N}, (_, i) => {
            const k = tw(u * N, i, 0.8, easeInOut);   // car i crosses to the other side of the street
            const x = -40 + i * 290;
            return <Car key={i} x={x} y={lerp(GROUND, GROUND + 190, k)} s={0.62} col={i === 2 ? C.gold : CAR_COLS[i % 5]} roll={k * 6} glow={k > 0 && k < 1 ? 1 : 0} />;
          })}
          <Sweeper x={lerp(1300, -500, clamp01(u * 1.3 - 0.3))} y={GROUND + 30} s={0.8} t={t} />
          <Person x={lerp(-60, 1100, u)} y={GROUND - 190} s={0.42} face={1} walk={t * 7} look={JONAS} expr="happy" pose="wave" poseK={0.6} />
        </Street>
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
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>SWEEPING DAY, PER MONTH</div>
        {row(T.pros, 'A ticket (NYC)', '$65')}
        {row(T.charge, 'Jonas, per car', '$30', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.pay - 0.1, 0.2)}} />
        {row(T.pay, '20 cars', '$600', {big: true, color: C.coral})}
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
        <div style={{fontFamily: nc(FONT.sans, FONT.display), fontWeight: nc('900', '800') as any, fontSize: 50, lineHeight: '62px', color: nc(C.ink, BRAND.starlight), textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How one parking spot</div>
        <div style={{fontWeight: 900, fontSize: 66, lineHeight: '84px', whiteSpace: 'nowrap', textTransform: 'uppercase', ...(LOOK === 'neon' ? {fontFamily: FONT.display, backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: 'drop-shadow(0 0 14px rgba(176,92,255,0.6))'} : {fontFamily: FONT.sans, color: C.coral})}}>became $780.</div>
      </div>
    </div>
  );
};

const CAPS: Cap[] = [
  {at: T.reveal, until: T.sA[1] - 0.05, lines: ['Every Tuesday:', <Em>the sweeper. Every car moves.</Em>]},
  {at: T.sB[0] + 0.1, until: T.sB[1] - 0.05, lines: ['He forgot once.', <Em>Ticket: $65.</Em>]},
  {at: T.sC[0] + 0.1, until: T.sC[1] - 0.05, lines: ['Now he moves it,', <Em>then circles for 40 minutes.</Em>]},
  {at: T.sD[0] + 0.1, until: T.sD[1] - 0.05, lines: ['Still forgets once a month:', <Em>12 tickets = $780.</Em>]},
  {at: T.sE[0] + 0.1, until: T.rcpt - 0.05, lines: ['Idea: Jonas moves', <Em>every car on the street.</Em>]},
  {at: T.rcpt, until: T.ask - 0.05, lines: ['$30 a month a car.', <Em>20 cars = $600.</Em>]},
];

const finesAt = (t: number) => (t >= T.sD[0] ? 65 * Math.max(1, Math.min(12, Math.ceil(monthAt(t) - 0.4))) : t >= T.slap1 ? 65 : 0);

export const Case9P1: React.FC = () => {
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
    const bump = Math.max(0, 1 - Math.abs(loopT - T.slap1 - 0.05) / 0.2, t >= T.sD[0] && t < T.sE[0] ? 1 - Math.abs(((monthAt(t) - 0.4) % 1) - 0.1) / 0.3 : 0);
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <Counter value={v} prefix="$" bump={bump} label="PARKING TICKETS" color={v >= 780 ? C.coral : C.ink} op={op} sub={v >= 780 ? 'ONE YEAR' : undefined} />;
  } else if (t < T.card) {
    const v = Math.round(lerp(0, 600, tw(t, T.pay, 0.5, easeOut)));
    hud = <Counter value={v} prefix="$" bump={Math.max(0, 1 - Math.abs(t - T.pay - 0.5) / 0.2)} label="HIS PAY / MONTH" color={C.teal} op={tw(t, T.sE[0] + 0.2, 0.3) * (1 - tw(t, T.card - 0.2, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 9" />
        {hud}
        <Tag t={t} at={T.sB[0] + 0.15} until={T.sB[1] - 0.1} text="TUESDAY, 9:05 AM" y={300} />
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="NEXT TUESDAY" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.sD[1] - 0.1} text="ONE YEAR" y={300} />
        <Tag t={t} at={T.sE[0] + 0.15} until={T.rcpt - 0.1} text="SWEEPING DAY" y={300} />
        <BigHook t={loopT} />
        <Captions t={t} caps={CAPS} />
        <EndCard t={t} at={T.card} out={T.cardOut} next={10} kicker="CASE 9 · YOUR CALL" lines={['Is this a business?', <span style={{color: C.gold}}>YES or NO?</span>]} />
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
