import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c7p1.json';
import {backOut, BRAND, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, LOOK} from './theme';
import {JONAS, Person} from './Person';
import {FLOOR_Y} from './Props';
import {Landing} from './Case2P1';
import {Building, LV, BX0, BX1, ROOF} from './Building';
import {Captions, Cap, Counter, Em, EndCard, LabelFont, SeriesPill, Tag} from './UI';
import {rnd} from './Case4P1';

// Case 7 "Holiday lights" (US-first, 29 Nov 2026): the landlord wants lights up by Friday; the string is one big
// knot (40 minutes), half of it stays dark, two hours on a ladder in the cold, and in January it all comes down again:
// 4 hours. Idea: Jonas hangs (and takes down) the lights for every building on the block. Thumbtack (Apr 2026):
// professional installation averages $260-$661 nationally; removal about half of that. Jonas: $150, 10 buildings =
// $1,500 (fiction). CPSC: ~160 holiday-decorating ER visits a day in the 2022-23 season, nearly half from falls (caption).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const BULB = [BRAND.cyan, BRAND.magenta, BRAND.ultraviolet, BRAND.sunPink];

/** One bulb: dark glass when off, a glowing brand colour when on. */
const Bulb: React.FC<{x: number; y: number; i: number; on: number; r?: number; t: number}> = ({x, y, i, on, r = 9, t}) => {
  const tw_ = on > 0 ? 0.8 + 0.2 * Math.sin(t * 5 + i * 1.7) : 0;
  const c = BULB[i % 4];
  return (
    <g>
      {on > 0 && <circle cx={x} cy={y + r * 0.3} r={r * 2.6} fill={c} opacity={0.28 * on * tw_} />}
      <ellipse cx={x} cy={y + r * 0.3} rx={r * 0.75} ry={r} fill={on > 0 ? c : nc('#5A5F7A', '#241C44')} opacity={on > 0 ? 0.55 + 0.45 * on * tw_ : 1} stroke={C.ink} strokeWidth={2} />
      <rect x={x - r * 0.45} y={y - r * 0.9} width={r * 0.9} height={r * 0.5} fill={C.ink} />
    </g>
  );
};

/** A string of lights hanging between anchor points (sagging), bulbs every `step` px. on(i, x) -> 0..1 */
const sag = (pts: [number, number][], dip: number) => {
  const out: [number, number][] = [];
  for (let k = 0; k < pts.length - 1; k++) {
    const [x0, y0] = pts[k], [x1, y1] = pts[k + 1];
    for (let j = 0; j < 24; j++) {
      const u = j / 24;
      out.push([lerp(x0, x1, u), lerp(y0, y1, u) + dip * 4 * u * (1 - u)]);
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
};
const LightString: React.FC<{pts: [number, number][]; dip?: number; step?: number; on: (i: number, x: number, y: number) => number; t: number; r?: number; drop?: number}> = ({pts, dip = 26, step = 46, on, t, r = 9, drop = 0}) => {
  const p = sag(pts, dip);
  const d = p.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
  const bulbs: React.ReactNode[] = [];
  let acc = 0, n = 0;
  for (let i = 1; i < p.length; i++) {
    acc += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (acc >= step) {
      acc = 0;
      const fall = drop > 0 ? drop * drop * (300 + 200 * rnd(n)) : 0;
      bulbs.push(<Bulb key={n} x={p[i][0]} y={p[i][1] + 8 + fall} i={n} on={on(n, p[i][0], p[i][1])} r={r} t={t} />);
      n++;
    }
  }
  return (
    <g>
      <path d={d} fill="none" stroke={C.ink} strokeWidth={3} opacity={(1 - drop) * 0.9} transform={`translate(0,${drop * drop * 260})`} />
      {bulbs}
    </g>
  );
};

// counter: MINUTES ON LIGHTS 0 > 40 (the knot) > 160 (the ladder) > 240 (January)
const minutesAt = (t: number) => {
  if (t < T.sB[0]) return Math.round(lerp(0, 40, tw(t, 0.4, T.sA[1] - 0.6, easeInOut)));
  if (t < T.sC[0]) return 40;
  if (t < T.jan) return Math.round(lerp(40, 160, tw(t, T.sC[0] + 0.2, T.jan - T.sC[0] - 0.4, easeInOut)));
  return Math.round(lerp(160, 240, tw(t, T.jan + 0.2, 1.2, easeInOut)));
};

// ---------------------------------------------------------------- scene A: the knot on the landing
const knotPts = (t: number): [number, number][] => {
  const pts: [number, number][] = [];
  for (let k = 0; k < 9; k++) {
    const a = k * 2.399 + 0.25 * Math.sin(t * 2 + k);
    const rr = 70 + 50 * rnd(k + 3);
    pts.push([Math.cos(a) * rr, Math.sin(a) * rr * 0.8]);
  }
  return pts;
};
const Knot: React.FC<{x: number; y: number; t: number; s?: number}> = ({x, y, t, s = 1}) => {
  const pts = knotPts(t);
  return (
    <g transform={`translate(${x},${y}) scale(${s}) rotate(${4 * Math.sin(t * 3)})`}>
      <LightString pts={pts} dip={18} step={30} on={() => 0} t={t} r={8} />
    </g>
  );
};
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.07, tw(t, -0.6, 6.0, easeInOut));
  const stamp = tw(t, T.reveal, 0.22, backOut);
  const tug = Math.sin(t * 7) * 6;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,850) scale(${push}) translate(-540,-850)`}>
        <Landing t={t} openA={0} openB={0} labels={['4A', '4B']}>
          {/* the landlord's note on 4B */}
          <g transform="translate(810,700) rotate(4)">
            <rect x={-118} y={-62} width={236} height={124} rx={10} fill={C.white} stroke={C.ink} strokeWidth={OW * 0.8} style={{filter: LOOK === 'neon' ? 'drop-shadow(0 0 12px rgba(176,92,255,0.45))' : undefined}} />
            <text x={0} y={-14} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.ink}>LIGHTS UP</text>
            <text x={0} y={22} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={30} fill={C.coral}>BY FRIDAY!</text>
            <text x={0} y={50} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={20} fill={nc(C.navy, BRAND.haze)}>– LANDLORD</text>
          </g>
          <Person x={410} y={FLOOR_Y} s={0.85} face={1} look={JONAS} pose="reach" poseK={0.6} expr={t > T.reveal ? 'annoyed' : 'tired'} />
          <Knot x={600 + tug * 0.4} y={860} t={t} s={1.45} />
          {stamp > 0 && (
            <g transform={`translate(560,520) rotate(-8) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2)}>
              <rect x={-210} y={-52} width={420} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
              <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={60} fill={C.coral}>ONE BIG KNOT</text>
            </g>
          )}
        </Landing>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scenes B + C: the building, half dark, the ladder
const EDGE: [number, number][] = [[BX0 - 6, LV[4] - 20], [BX0 - 6, LV[2]], [BX0 - 6, ROOF - 8], [540, ROOF - 8], [BX1 + 6, ROOF - 8], [BX1 + 6, LV[2]], [BX1 + 6, LV[4] - 20]];
const LADDER = {x: BX1 + 40, y0: LV[4], y1: LV[2] - 60};
const SceneBC: React.FC<{t: number}> = ({t}) => {
  const z = lerp(1.14, 1.3, tw(t, T.sC[0] - 0.2, 0.8, easeInOut));
  const cx = lerp(520, 640, tw(t, T.sC[0] - 0.2, 0.8, easeInOut));
  const plugged = tw(t, T.plug, 0.25, easeOut);
  const ladderK = tw(t, T.sC[0], 0.4, backOut);
  const hang = tw(t, T.sC[0] + 0.4, T.jan - T.sC[0] - 0.7, easeInOut);   // the right half gets fixed, bulb by bulb
  const down = tw(t, T.jan + 0.25, 1.1, (x) => x);
  const climbY = lerp(LADDER.y0, LADDER.y1 + 40, Math.min(1, hang * 3));
  const on = (i: number, x: number, y: number) => {
    if (t < T.plug) return 0;
    if (x < 540) return plugged * (1 - down);
    const yy = (LV[4] - y) / (LV[4] - ROOF);
    return t >= T.sC[0] && hang > 1 - yy * 0.999 - 0.02 ? 1 - down : 0;
  };
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(${-cx},-740)`}>
        <Building t={t} walkers={[]} hiDoor={false}>
          <LightString pts={EDGE} dip={20} step={44} on={on} t={t} drop={down} />
          {/* the plug at the bottom left */}
          <rect x={BX0 - 30} y={LV[4] - 34} width={26} height={30} rx={5} fill={C.metal} stroke={C.ink} strokeWidth={3} />
          {ladderK > 0 && (
            <g opacity={Math.min(1, ladderK * 1.5) * (1 - tw(t, T.jan + 0.8, 0.4))}>
              {[-14, 14].map((dx) => <line key={dx} x1={LADDER.x + dx} y1={LADDER.y0} x2={LADDER.x + dx - 10} y2={LADDER.y1} stroke={C.ink} strokeWidth={5} />)}
              {Array.from({length: 11}, (_, k) => {
                const y = lerp(LADDER.y0 - 20, LADDER.y1 + 10, k / 10);
                return <line key={k} x1={LADDER.x - 14 - (k / 10) * 10} y1={y} x2={LADDER.x + 14 - (k / 10) * 10} y2={y} stroke={C.ink} strokeWidth={4} />;
              })}
              {t < T.jan + 0.8 && <Person x={LADDER.x - 6} y={climbY} s={0.16} face={-1} walk={t * 5} pose="reach" poseK={0.8} look={JONAS} expr="tired" ow={3.4} />}
            </g>
          )}
        </Building>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: the block lights up
const HOUSES = [130, 330, 540, 750, 950];
const SceneD: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sD[0], 0.5, easeOut));
  const u = tw(t, T.sD[0] + 0.3, T.rcpt - T.sD[0] - 0.2, (x) => x);
  const gy = 1040;
  const jx = lerp(40, 1040, u);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${settle}) translate(-540,-900)`}>
        <rect x={0} y={gy} width={1080} height={1920 - gy} fill={C.earth} />
        <line x1={0} y1={gy} x2={1080} y2={gy} stroke={C.ink} strokeWidth={OW} />
        {HOUSES.map((hx, k) => {
          const h = 330 + 60 * rnd(k + 11), w = 170;
          const top = gy - h;
          const lit = jx > hx - w / 2 ? 1 : 0;
          return (
            <g key={k}>
              <rect x={hx - w / 2} y={top} width={w} height={h} fill={C.wall} stroke={C.ink} strokeWidth={OW * 0.8} />
              {[0, 1, 2].map((r) => [0, 1].map((c) => (
                <rect key={`${r}${c}`} x={hx - 52 + c * 62} y={top + 40 + r * 92} width={42} height={54} rx={4} fill={lit ? nc('#FFE7A0', '#2B2152') : C.glass} stroke={C.ink} strokeWidth={3} />
              )))}
              <LightString pts={[[hx - w / 2 - 4, gy - 10], [hx - w / 2 - 4, top - 6], [hx + w / 2 + 4, top - 6], [hx + w / 2 + 4, gy - 10]]} dip={14} step={34} r={7} on={() => lit} t={t} />
            </g>
          );
        })}
        <Person x={jx} y={gy} s={0.42} face={1} walk={t * 7} look={JONAS} expr="happy" pose="idle" />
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
      <div style={{display: 'flex', justifyContent: 'space-between', opacity: rk, transform: `translateX(${lerp(-30, 0, rk)}px)`, fontFamily: FONT.mono, fontWeight: 700, fontSize: opts.big ? 46 : 38, lineHeight: opts.big ? '66px' : '58px', color: opts.color ?? C.ink}}>
        <span>{l}</span>
        <span>{r}</span>
      </div>
    );
  };
  return (
    <div style={{position: 'absolute', left: 110, top: 360, width: 830, opacity: o, transform: `translateY(${lerp(120, 0, k)}px) rotate(-1.5deg)`}}>
      <div style={{background: C.white, border: `6px solid ${C.ink}`, borderRadius: 10, padding: '32px 44px 38px', boxShadow: nc(`10px 10px 0 ${C.ink}`, HARD_SHADOW)}}>
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>HOLIDAY LIGHTS, UP + DOWN</div>
        {row(T.pros, 'Pros (US avg.)', '$260-660')}
        {row(T.charge, 'Jonas charges', '$150', {color: C.teal})}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.pay - 0.1, 0.2)}} />
        {row(T.pay, '10 buildings', '$1,500', {big: true, color: C.coral})}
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
      <div style={{background: 'rgba(14,10,28,0.94)', border: '3px solid #3A2C6E', borderRadius: 26, boxShadow: '0 0 40px rgba(176,92,255,0.38)', padding: '24px 30px 28px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 50, lineHeight: '62px', color: BRAND.starlight, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How Christmas lights</div>
        <div style={{fontFamily: FONT.display, fontWeight: 900, fontSize: 66, lineHeight: '84px', whiteSpace: 'nowrap', textTransform: 'uppercase', backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: 'drop-shadow(0 0 14px rgba(176,92,255,0.6))'}}>became 4 hours.</div>
      </div>
    </div>
  );
};

const CAPS: Cap[] = [
  {at: T.reveal, until: T.sA[1] - 0.05, lines: ['Lights up by Friday.', <Em>The string: one big knot.</Em>]},
  {at: T.sB[0] + 0.1, until: T.sB[1] - 0.05, lines: ['40 minutes later:', <Em>half of it stays dark.</Em>]},
  {at: T.sC[0] + 0.1, until: T.jan - 0.05, lines: ['2 hours on a ladder,', <Em>two floors up.</Em>]},
  {at: T.jan + 0.05, until: T.sD[0] - 0.05, lines: ['January:', <Em>all of it comes down again.</Em>]},
  {at: T.sD[0] + 0.1, until: T.rcpt - 0.05, lines: ['Idea: Jonas lights', <Em>every building on the block.</Em>]},
  {at: T.rcpt, until: T.ask - 0.05, lines: ['$150 a building.', <Em>10 buildings = $1,500.</Em>]},
];

export const Case7P1: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sD[0]) scene = <SceneBC t={t} />;
  else if (t < T.cardOut) scene = <SceneD t={t} />;
  else scene = <SceneA t={t - T.end} />;
  const cuts = [T.sB[0], T.sD[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  const loopT = t >= T.cardOut ? t - T.end : t;
  let hud: React.ReactNode = null;
  if (t < T.sD[0] || t >= T.cardOut) {
    const v = minutesAt(Math.max(0, loopT));
    const bump = Math.max(0, 1 - Math.abs(loopT - T.sA[1] + 0.2) / 0.2, 1 - Math.abs(loopT - T.jan - 1.5) / 0.2);
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <Counter value={v} bump={bump} label="MINUTES ON LIGHTS" color={v >= 240 ? C.coral : C.ink} op={op} sub={v >= 240 ? '= 4 HOURS' : undefined} />;
  } else if (t < T.card) {
    const v = Math.round(lerp(0, 1500, tw(t, T.pay, 0.5, easeOut)));
    hud = <Counter value={v} prefix="$" bump={Math.max(0, 1 - Math.abs(t - T.pay - 0.5) / 0.2)} label="HIS PAY / SEASON" color={C.teal} op={tw(t, T.sD[0] + 0.2, 0.3) * (1 - tw(t, T.card - 0.2, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 7" />
        {hud}
        <Tag t={t} at={T.sB[0] + 0.15} until={T.sB[1] - 0.1} text="40 MINUTES LATER" y={300} />
        <Tag t={t} at={T.sC[0] + 0.15} until={T.jan - 0.1} text="FRIDAY, 28°F" y={300} />
        <Tag t={t} at={T.jan + 0.1} until={T.sD[0] - 0.1} text="JANUARY" y={300} />
        <Tag t={t} at={T.sD[0] + 0.15} until={T.rcpt - 0.1} text="THE WHOLE BLOCK" y={300} />
        <BigHook t={loopT} />
        <Captions t={t} caps={CAPS} />
        <EndCard t={t} at={T.card} out={T.cardOut} next={8} kicker="CASE 7 · YOUR CALL" lines={['Is this a business?', <span style={{color: C.gold}}>YES or NO?</span>]} />
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
