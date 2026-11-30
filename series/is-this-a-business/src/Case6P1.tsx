import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c6p1.json';
import {backOut, BRAND, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, LOOK} from './theme';
import {JONAS, Person} from './Person';
import {FLOOR_Y, Clock} from './Props';
import {Building, along, LV, SA, SB, DOOR_L, DOOR_R} from './Building';
import {Cap, Captions, Counter, Em, EndCard, LabelFont, SeriesPill, Tag} from './UI';

// Case 6 "The drip" (US-first, 29 Nov 2026): Jonas's kitchen faucet drips once a second, day and night. The super
// said "next week" three weeks ago (1,814,400 drips). EPA WaterSense: a faucet dripping once a second can waste more
// than 3,000 gallons a year, the water for more than 180 showers. Seven of the ten apartments have a drip (fiction).
// Idea: on Saturdays Jonas fixes every leaky faucet in the building: a new part ~$15 (Angi: cartridge $10-$100,
// washer $2-$5), he charges $60 (a plumber averages ~$270 per leaky-faucet repair, Angi), 7 faucets = $420.
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

const WATER = C.sky;
const DROP_EVERY = 1.0;                 // one drip a second
const SPOUT = {x: 470, y: 700};
const SINK_Y = 880;

/** A water drop (local origin = its centre). */
const Drop: React.FC<{x: number; y: number; s?: number; o?: number}> = ({x, y, s = 1, o = 1}) => (
  <path d={`M ${x} ${y - 26 * s} C ${x + 6 * s} ${y - 12 * s} ${x + 15 * s} ${y - 2 * s} ${x + 15 * s} ${y + 8 * s} A ${15 * s} ${15 * s} 0 0 1 ${x - 15 * s} ${y + 8 * s} C ${x - 15 * s} ${y - 2 * s} ${x - 6 * s} ${y - 12 * s} ${x} ${y - 26 * s} Z`}
    fill={WATER} stroke={C.ink} strokeWidth={3.5} opacity={o} />
);

/** Jonas's kitchen at night: window with the moon, wall clock, counter, sink and the dripping faucet. */
const Kitchen: React.FC<{t: number; children?: React.ReactNode}> = ({t, children}) => {
  const ph = (((t % DROP_EVERY) + DROP_EVERY) % DROP_EVERY) / DROP_EVERY;   // 0..1 within the current drip
  const fall = clamp01((ph - 0.45) / 0.4);
  const dy = SPOUT.y + 14 + (SINK_Y - SPOUT.y - 14) * fall * fall;
  const grow = ph < 0.45 ? 0.35 + 0.65 * (ph / 0.45) : 1;
  const splash = ph < 0.25 ? 1 - ph / 0.25 : 0;
  return (
    <g>
      <rect x={0} y={0} width={1080} height={FLOOR_Y} fill={C.wall} />
      {/* window with the night sky */}
      <rect x={110} y={330} width={260} height={250} rx={10} fill={nc('#BFDDEA', '#1A1F4A')} stroke={C.ink} strokeWidth={OW} />
      <circle cx={300} cy={400} r={30} fill={nc('#FFF3C4', '#CFC6FF')} opacity={0.9} />
      <line x1={240} y1={330} x2={240} y2={580} stroke={C.ink} strokeWidth={OW} />
      <line x1={110} y1={455} x2={370} y2={455} stroke={C.ink} strokeWidth={OW} />
      <Clock x={790} y={420} r={62} minutes={-360 + 12} />
      {/* back splash tiles */}
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <line key={i} x1={150 + i * 100} y1={650} x2={150 + i * 100} y2={840} stroke={C.floorLine} strokeWidth={3} />)}
      <line x1={110} y1={745} x2={970} y2={745} stroke={C.floorLine} strokeWidth={3} />
      {/* counter + cabinets */}
      <rect x={90} y={840} width={900} height={36} rx={8} fill={C.metal} stroke={C.ink} strokeWidth={OW} />
      <rect x={110} y={876} width={860} height={FLOOR_Y - 876} fill={C.wallDark} stroke={C.ink} strokeWidth={OW} />
      {[340, 560, 780].map((x) => <line key={x} x1={x} y1={876} x2={x} y2={FLOOR_Y} stroke={C.ink} strokeWidth={OW * 0.8} />)}
      {[300, 380, 520, 600, 740, 820].map((x) => <rect key={x} x={x - 14} y={920} width={28} height={8} rx={4} fill={C.ink} />)}
      {/* sink basin (cut into the counter) */}
      <path d={`M 360 846 L 600 846 L 588 ${SINK_Y + 6} Q 480 ${SINK_Y + 26} 372 ${SINK_Y + 6} Z`} fill={nc('#9FB4C4', '#0B0818')} stroke={C.ink} strokeWidth={OW} />
      <ellipse cx={SPOUT.x} cy={SINK_Y - 2} rx={44 * (0.4 + splash)} ry={8 * (0.4 + splash)} fill="none" stroke={WATER} strokeWidth={4} opacity={0.4 + 0.6 * splash} />
      {/* faucet: post, gooseneck, spout, lever */}
      <path d={`M 560 846 L 560 640 Q 560 590 515 590 Q ${SPOUT.x} 590 ${SPOUT.x} 640 L ${SPOUT.x} ${SPOUT.y}`} fill="none" stroke={C.ink} strokeWidth={34} strokeLinecap="round" />
      <path d={`M 560 846 L 560 640 Q 560 590 515 590 Q ${SPOUT.x} 590 ${SPOUT.x} 640 L ${SPOUT.x} ${SPOUT.y}`} fill="none" stroke={C.metal} strokeWidth={22} strokeLinecap="round" />
      <rect x={530} y={826} width={60} height={24} rx={8} fill={C.metal} stroke={C.ink} strokeWidth={OW * 0.8} />
      <path d="M 572 700 L 630 676" stroke={C.ink} strokeWidth={16} strokeLinecap="round" />
      <path d="M 572 700 L 630 676" stroke={C.metal} strokeWidth={8} strokeLinecap="round" />
      {/* the drip */}
      <Drop x={SPOUT.x} y={dy} s={0.9 * grow} />
      {splash > 0 && [-1, 1].map((d) => <circle key={d} cx={SPOUT.x + d * 26 * (1 - splash)} cy={SINK_Y - 18 * Math.sin(Math.PI * (1 - splash))} r={5} fill={WATER} opacity={splash} />)}
      {children}
    </g>
  );
};

// counter: DRIPS (1 a second) > 1,814,400 (3 weeks) > GALLONS A YEAR 3,000 > 21,000 (7 apartments)
const drips = (t: number) => Math.max(0, Math.floor(t / DROP_EVERY + 0.55));
const WEEK3 = 21 * 86400;

// ---------------------------------------------------------------- scene A: the kitchen, one drip a second
const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.08, tw(t, -0.6, 6.0, easeInOut));
  const stamp = tw(t, T.reveal, 0.22, backOut);
  const jx = lerp(980, 840, tw(t, T.walkIn, 0.8, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(470,780) scale(${push}) translate(-470,-780)`}>
        <Kitchen t={t}>
          <Person x={jx} y={FLOOR_Y} s={0.82} face={-1} look={JONAS} pose={t > T.walkIn + 0.8 ? 'hips' : 'idle'} walk={t < T.walkIn + 0.8 ? t * 6 : null} expr={t > T.reveal ? 'annoyed' : 'tired'} />
          {stamp > 0 && (
            <g transform={`translate(330,560) rotate(-8) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2)}>
              <rect x={-230} y={-52} width={460} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
              <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={60} fill={C.coral}>EVERY SECOND</text>
            </g>
          )}
        </Kitchen>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: the super's notes pile up
const NOTES = [
  {d: 'NOV 8', x: 500, y: 390, r: -7},
  {d: 'NOV 15', x: 530, y: 430, r: 5},
  {d: 'NOV 22', x: 560, y: 470, r: -3},
];
const SceneB: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.12, 1.0, tw(t, T.sB[0], 0.5, easeOut));
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,800) scale(${settle}) translate(-540,-800)`}>
        <Kitchen t={t}>
          <Person x={860} y={FLOOR_Y} s={0.82} face={-1} look={JONAS} pose="shrug" expr="annoyed" />
          {NOTES.map((n, i) => {
            const k = tw(t, T.sB[0] + 0.25 + i * T.noteGap, 0.3, backOut);
            const crossed = tw(t, T.sB[0] + 0.25 + (i + 1) * T.noteGap - 0.1, 0.2, easeOut);
            return k > 0 ? (
              <g key={i} transform={`translate(${n.x},${n.y}) rotate(${n.r}) scale(${k})`}>
                <rect x={-150} y={-70} width={300} height={140} rx={10} fill={C.white} stroke={C.ink} strokeWidth={OW * 0.8} style={{filter: LOOK === 'neon' ? 'drop-shadow(0 0 12px rgba(176,92,255,0.45))' : undefined}} />
                <text x={0} y={-12} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={42} fill={C.ink}>NEXT WEEK!</text>
                <text x={0} y={40} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={30} fill={nc(C.navy, BRAND.haze)}>{`– SUPER, ${n.d}`}</text>
                {i < 2 && crossed > 0 && <line x1={-130} y1={-24} x2={-130 + 260 * crossed} y2={-24} stroke={C.coral} strokeWidth={8} strokeLinecap="round" />}
              </g>
            ) : null;
          })}
        </Kitchen>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: a year = 3,000 gallons = 180 showers
const Shower: React.FC<{x: number; y: number; s: number; k: number}> = ({x, y, s, k}) => (
  <g transform={`translate(${x},${y}) scale(${s * k})`} opacity={Math.min(1, k * 1.5)}>
    <path d="M -6 -40 L -6 -20 Q -6 -12 -14 -12 L -30 -12" fill="none" stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
    <path d="M -50 -14 Q -30 -30 -10 -14 Z" fill={C.metal} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
    {[-44, -36, -28, -20].map((dx, i) => <line key={i} x1={dx} y1={-4 + (i % 2) * 6} x2={dx - 3} y2={10 + (i % 2) * 6} stroke={WATER} strokeWidth={4} strokeLinecap="round" />)}
  </g>
);
const SceneC: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sC[0], 0.5, easeOut));
  const n = Math.round(lerp(0, 180, tw(t, T.sC[0] + 0.5, T.s180 - T.sC[0] - 0.9, easeInOut)));
  const items: React.ReactNode[] = [];
  for (let k = 0; k < n; k++) {
    const col = k % 15, row = Math.floor(k / 15);
    items.push(<Shower key={k} x={165 + col * 56} y={530 + row * 48} s={0.74} k={1} />);
  }
  const big = tw(t, T.gal - 0.05, 0.35, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${settle}) translate(-540,-900)`}>
        <rect x={0} y={0} width={1080} height={FLOOR_Y} fill={nc('#2B3360', '#120D26')} />
        <rect x={0} y={FLOOR_Y} width={1080} height={1920 - FLOOR_Y} fill={C.floor} />
        <line x1={0} y1={FLOOR_Y} x2={1080} y2={FLOOR_Y} stroke={C.ink} strokeWidth={OW} />
        {/* one drip a second, a year long: a drop that becomes a pile of showers */}
        {items}
        <text x={540} y={1135} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={54} fill={n >= 180 ? C.coral : C.ink} opacity={n > 0 ? 1 : 0}>{n} SHOWERS</text>
        <g opacity={1 - big}><Drop x={540} y={760} s={2.2} /></g>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scenes D + E: the building overview
const DRIPPY = [{lv: 4, x: DOOR_R}, {lv: 4, x: DOOR_L}, {lv: 3, x: DOOR_R}, {lv: 2, x: DOOR_L}, {lv: 2, x: DOOR_R}, {lv: 1, x: DOOR_L}, {lv: 0, x: DOOR_R}];
const UPDOWN = (() => {       // street door (ground floor) up to the top floor, as in Case 5
  const up: {x: number; y: number}[] = [{x: 1000, y: LV[4]}];
  for (let k = 3; k >= 0; k--) {
    const xs = k % 2 === 0 ? SB : SA;
    const xe = k % 2 === 0 ? SA : SB;
    up.push({x: xs, y: LV[k + 1]});
    up.push({x: xe, y: LV[k]});
  }
  up.push({x: DOOR_L, y: LV[0]});
  return up;
})();

const SceneDE: React.FC<{t: number}> = ({t}) => {
  const z = 1.18;
  const fixing = t >= T.sE[0];
  const u = tw(t, T.sE[0] + 0.2, T.rcpt - T.sE[0] - 0.3, (x) => x);
  const a = along(UPDOWN, u);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-520,-760)`}>
        <Building t={t} walkers={[]} hiDoor={false}>
          {DRIPPY.map((f, i) => {
            const k = tw(t, T.sD[0] + 0.3 + i * 0.22, 0.25, backOut);
            const reach = (4 - f.lv) / 4.2;
            const fixed = fixing ? tw(u, reach, 0.05, (x) => x) : 0;
            const bob = 4 * Math.sin(t * 6 + i);
            return k > 0 ? (
              <g key={i}>
                {fixed < 1 && <g opacity={1 - fixed}><Drop x={f.x} y={LV[f.lv] - 120 + bob} s={0.5 * Math.min(1, k)} /></g>}
                {fixed > 0 && (
                  <g opacity={fixed}>
                    <circle cx={f.x} cy={LV[f.lv] - 116} r={13} fill={C.teal} />
                    <path d={`M ${f.x - 6} ${LV[f.lv] - 116} l 4 5 l 8 -9`} stroke={C.white} strokeWidth={3} fill="none" />
                  </g>
                )}
              </g>
            ) : null;
          })}
          {fixing && (
            <g>
              <Person x={a.x} y={a.y} s={0.16} face={a.face} walk={a.dist / 20} pose="reach" poseK={0.3} look={JONAS} expr="happy" ow={3.4} />
              {/* toolbox */}
              <g transform={`translate(${a.x + a.face * 18},${a.y - 26})`}>
                <rect x={-12} y={-8} width={24} height={16} rx={3} fill={C.coral} stroke={C.ink} strokeWidth={2.5} />
                <path d="M -6 -8 L -6 -13 L 6 -13 L 6 -8" fill="none" stroke={C.ink} strokeWidth={2.5} />
              </g>
            </g>
          )}
        </Building>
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
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>SATURDAY FAUCET FIX</div>
        {row(T.part, 'New part', '~$15')}
        {row(T.charge, 'Jonas charges', '$60', {color: C.teal})}
        {row(T.charge + 0.5, 'Plumber visit (avg.)', '~$270')}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.pay - 0.1, 0.2)}} />
        {row(T.pay, '7 faucets', '$420', {big: true, color: C.coral})}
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
    <div style={{position: 'absolute', left: 60, width: 960, top: 1236, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: nc(C.white, 'rgba(14,10,28,0.94)'), border: nc(`6px solid ${C.ink}`, '3px solid #3A2C6E'), borderRadius: 26, boxShadow: nc(`9px 9px 0 ${C.ink}`, '0 0 40px rgba(176,92,255,0.38)'), padding: '24px 36px 28px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: nc(FONT.sans, FONT.display), fontWeight: nc('900', '800') as any, fontSize: 50, lineHeight: '62px', color: nc(C.ink, BRAND.starlight), textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How one drip became</div>
        <div style={{fontWeight: 900, fontSize: 80, lineHeight: '96px', textTransform: 'uppercase', ...(LOOK === 'neon' ? {fontFamily: FONT.display, backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: 'drop-shadow(0 0 14px rgba(176,92,255,0.6))'} : {fontFamily: FONT.sans, color: C.coral})}}>3,000 gallons.</div>
      </div>
    </div>
  );
};

const CAPS: Cap[] = [
  {at: T.reveal, until: T.sA[1] - 0.05, lines: ['One drip every second.', <Em>All day. All night.</Em>]},
  {at: T.sB[0] + 0.1, until: T.sB[1] - 0.05, lines: ['The super: "Next week."', <Em>That was 3 weeks ago.</Em>]},
  {at: T.sC[0] + 0.1, until: T.sC[1] - 0.05, lines: ['Over 3,000 gallons a year.', <Em>That's 180 showers.</Em>]},
  {at: T.sD[0] + 0.1, until: T.sD[1] - 0.05, lines: ['7 of 10 apartments', <Em>have a drip.</Em>]},
  {at: T.sE[0] + 0.1, until: T.rcpt - 0.05, lines: ['Idea: every Saturday,', <Em>Jonas fixes them all.</Em>]},
  {at: T.rcpt, until: T.ask - 0.05, lines: ['$60 a faucet.', <Em>7 faucets = $420.</Em>]},
];

export const Case6P1: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let scene: React.ReactNode;
  if (t < T.sB[0]) scene = <SceneA t={t} />;
  else if (t < T.sC[0]) scene = <SceneB t={t} />;
  else if (t < T.sD[0]) scene = <SceneC t={t} />;
  else if (t < T.cardOut) scene = <SceneDE t={t} />;
  else scene = <SceneA t={t - T.end} />;
  const cuts = [T.sB[0], T.sC[0], T.sD[0], T.cardOut];
  const flash = Math.max(0, ...cuts.map((c) => 1 - Math.abs(t - c) / 0.07)) * 0.35;
  let hud: React.ReactNode = null;
  const loopT = t >= T.cardOut ? t - T.end : t;
  if (t < T.sC[0] || t >= T.cardOut) {
    let v = drips(loopT);
    if (loopT >= T.sB[0]) v = Math.round(lerp(drips(T.sB[0]), WEEK3, tw(loopT, T.sB[0] + 0.3, T.weeks3 - T.sB[0], easeInOut)));
    const bump = Math.max(0, 1 - ((((loopT % DROP_EVERY) + DROP_EVERY) % DROP_EVERY) - 0.55 + 1) % 1 / 0.2) * (loopT < T.sB[0] ? 1 : 0);
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    hud = <Counter value={v} bump={bump} label="DRIPS" color={v >= WEEK3 ? C.coral : C.ink} op={op} sub={loopT >= T.weeks3 ? '3 WEEKS' : undefined} />;
  } else if (t < T.sE[0]) {
    const v = t < T.sD[0] ? Math.round(lerp(0, 3000, tw(t, T.gal - 0.6, 0.8, easeOut))) : Math.round(lerp(3000, 21000, tw(t, T.sD[0] + 0.3, 1.6, easeInOut)));
    const bump = Math.max(0, 1 - Math.abs(t - T.gal - 0.25) / 0.2, 1 - Math.abs(t - T.sD[0] - 1.9) / 0.2);
    hud = <Counter value={v} bump={bump} label="GALLONS A YEAR" color={v >= 21000 ? C.coral : C.ink} />;
  } else if (t < T.card) {
    const v = Math.round(lerp(0, 420, tw(t, T.pay, 0.5, easeOut)));
    hud = <Counter value={v} prefix="$" bump={Math.max(0, 1 - Math.abs(t - T.pay - 0.5) / 0.2)} label="HIS PAY / SATURDAY" color={C.teal} op={tw(t, T.sE[0] + 0.2, 0.3) * (1 - tw(t, T.card - 0.2, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 6" />
        {hud}
        <Tag t={t} at={T.sB[0] + 0.15} until={T.sB[1] - 0.1} text="3 WEEKS LATER" y={300} />
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="ONE YEAR" y={300} />
        <Tag t={t} at={T.sE[0] + 0.15} until={T.rcpt - 0.1} text="SATURDAY, 9 AM" y={300} />
        <BigHook t={loopT} />
        <Captions t={t} caps={CAPS} />
        <EndCard t={t} at={T.card} out={T.cardOut} next={7} kicker="CASE 6 · YOUR CALL" lines={['Is this a business?', <span style={{color: C.gold}}>YES or NO?</span>]} />
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
