import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import T from './c5us.json';
import {backOut, BRAND, C, easeInOut, easeOut, FONT, FPS, lerp, OW, tw, BG_FILE, nc, HARD_SHADOW, LOOK} from './theme';
import {JONAS, Look, Person} from './Person';
import {FLOOR_Y} from './Props';
import {Landing} from './Case2P1';
import {Building, along, LV, SA, SB, DOOR_L, DOOR_R} from './Building';
import {Stairwell, stairY, rnd} from './Case4P1';
import {Cap, Captions, Counter, Em, EndCard, LabelFont, SeriesPill, Tag} from './UI';

// Case 5, US version (29 Nov 2026, American audience first): Jonas lives 80 stairs up, the elevator has been broken
// since June, and he carries cases of water up: a 24-pack of 16.9 oz bottles is 405.6 fl oz = 3.17 gal x 8.34 lb/gal
// = 26.4 lb of water, ~27 lb with the bottles. Seven a month = 84 a year x 27 lb = 2,268 lb, "over 2,000 pounds", more
// than a small car (2024 Mitsubishi Mirage hatchback: 2,084-2,106 lb curb weight, KBB). Idea: one Saturday a week,
// Jonas runs the water up for the whole building, $3 a case: 10 apartments x 7 = $210 a month (fiction).
const inS = (t: number, s: number[]) => t >= s[0] && t < s[1];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

const CRATE = nc('#3E7CC0', '#16204A');
const GRANNY: Look = {hoodie: C.lilac, pants: C.navy, hair: nc('#C9C9C9', '#D8D4EE'), skin: C.skin, shoes: C.ink, hairStyle: 'bun'};

/** A US case of water: 24 plastic bottles in shrink wrap, seen from the front (local origin = bottom centre). */
const Crate: React.FC<{x: number; y: number; s?: number; empty?: boolean; rot?: number}> = ({x, y, s = 1, rot = 0}) => (
  <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
    {[-57, -34, -11, 12, 35, 58].map((bx, i) => (
      <g key={i}>
        <rect x={bx - 10} y={-100} width={20} height={98} rx={8} fill={C.sky} fillOpacity={0.5} stroke={C.ink} strokeWidth={3} />
        <rect x={bx - 6} y={-110} width={12} height={11} rx={3} fill={C.white} stroke={C.ink} strokeWidth={2.5} />
      </g>
    ))}
    <rect x={-72} y={-66} width={144} height={30} rx={6} fill={CRATE} stroke={C.ink} strokeWidth={4} />
    <rect x={-74} y={-104} width={148} height={104} rx={12} fill="none" stroke={C.ink} strokeWidth={5} opacity={0.85} />
    <path d="M -30 -104 Q 0 -128 30 -104" fill="none" stroke={C.ink} strokeWidth={5} />
  </g>
);

const TRIPS = 7, LB = 27;
const kgAt = (t: number) => {
  if (t < T.sA[1] - 1.0) return 0;
  if (t < T.sB[0]) return LB;
  if (t < T.sC[0]) {
    const trips = Math.min(TRIPS, Math.floor(((t - T.sB[0] - 0.15) / (T.sB[1] - T.sB[0] - 0.4)) * TRIPS) + 1);
    return LB * Math.max(1, trips);
  }
  if (t < T.sD[0]) return Math.round(lerp(LB * TRIPS, LB * TRIPS * 12, tw(t, T.sC[0] + 0.2, T.car - T.sC[0], easeInOut)));
  return LB * TRIPS * 12;
};

// ---------------------------------------------------------------- scene A: up the stairs with one crate
const PSA = 0.78;
const climbX = (t: number) => lerp(120, 560, clamp01((t + 1.0) / (T.sA[1] - 0.4 + 1.0)) ** 0.9);
const stairNo = (t: number) => Math.round(80 * clamp01((climbX(t) - 120) / 440) * 0.25 + 60 * clamp01((t + 1.0) / (T.sA[1] - 0.4 + 1.0)));

const SceneA: React.FC<{t: number}> = ({t}) => {
  const push = lerp(1.0, 1.07, tw(t, -0.6, 5.0, easeInOut));
  const x = climbX(t);
  const y = stairY(x);
  const sway = 3 * Math.sin(t * 4);
  const cx = x + PSA * 128, cy = y - PSA * 318 + PSA * 60;
  const stamp = tw(t, T.reveal, 0.22, backOut);
  const tag = tw(t, T.kg15, 0.3, backOut);
  const puff = t > T.reveal + 0.2 && t < T.reveal + 1.6;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,800) scale(${push}) translate(-540,-800)`}>
        <Stairwell t={t}>
          <Person x={x} y={y} s={PSA} face={1} look={JONAS} walk={t * 6 + 20} pose="carry" hideBasket expr={t > T.reveal ? 'tired' : 'neutral'} sweat={clamp01((t + 0.5) / 4)} />
          <Crate x={cx} y={cy + 40} s={0.95} rot={sway} />
          {tag > 0 && (
            <g transform={`translate(${cx + 40},${cy - 170}) rotate(6) scale(${tag})`}>
              <rect x={-74} y={-40} width={148} height={72} rx={14} fill={C.white} stroke={C.coral} strokeWidth={6} />
              <text x={0} y={14} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={44} fill={C.coral}>27 LB</text>
            </g>
          )}
          {puff && [0, 1, 2].map((k) => {
            const u = ((t - T.reveal - 0.2) * 1.4 + k * 0.33) % 1;
            return <circle key={k} cx={x + 120 + 50 * u} cy={y - PSA * 600 - 30 * u} r={10 + 16 * u} fill={C.ink} opacity={0.35 * (1 - u)} />;
          })}
          {stamp > 0 && (
            <g transform={`translate(300,390) rotate(-9) scale(${lerp(2.2, 1, stamp)})`} opacity={Math.min(1, stamp * 2)}>
              <rect x={-200} y={-52} width={400} height={96} rx={12} fill={C.white} stroke={C.coral} strokeWidth={9} />
              <text x={0} y={24} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={66} fill={C.coral}>80 STAIRS</text>
            </g>
          )}
        </Stairwell>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene B: six trips a month (overview)
const UPDOWN = (() => {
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
const DOWN = [...UPDOWN].reverse();

const SceneB: React.FC<{t: number}> = ({t}) => {
  const dur = T.sB[1] - T.sB[0] - 0.3;
  const trip = (t - T.sB[0] - 0.15) / dur * TRIPS;
  const i = Math.max(0, Math.min(TRIPS - 1, Math.floor(trip)));
  const ph = clamp01(trip - i);
  const up = ph < 0.5;
  const a = along(up ? UPDOWN : DOWN, up ? ph * 2 : (ph - 0.5) * 2);
  const z = 1.18;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-520,-760)`}>
        <Building t={t} walkers={[]} hiDoor>
          <Person x={a.x} y={a.y} s={0.16} face={a.face} walk={a.dist / 20} pose="carry" hideBasket look={JONAS} expr="tired" ow={3.4} sweat={0.8} />
          {up && <Crate x={a.x + a.face * 0.16 * 128} y={a.y - 0.16 * 318 + 18} s={0.24} />}
          {/* month calendar: one tick per trip */}
          <g transform="translate(540,300)">
            {Array.from({length: TRIPS}, (_, k) => (
              <g key={k} transform={`translate(${(k - (TRIPS - 1) / 2) * 66},0)`} opacity={k <= i ? 1 : 0.3}>
                <Crate x={0} y={0} s={0.3} />
              </g>
            ))}
          </g>
        </Building>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene C: a year of crates vs a small car
const Car: React.FC<{x: number; y: number; k: number}> = ({x, y, k}) => (
  <g transform={`translate(${x},${y}) scale(${k})`} opacity={Math.min(1, k * 1.5)}>
    <path d="M -190 -40 L -170 -95 Q -150 -140 -90 -150 L 40 -150 Q 100 -150 130 -95 L 185 -80 Q 205 -75 205 -50 L 205 -20 L -205 -20 L -205 -40 Z" fill={nc('#C9D6E3', '#1A1336')} stroke={C.coral} strokeWidth={7} strokeLinejoin="round" />
    <path d="M -140 -95 Q -125 -130 -85 -134 L -20 -134 L -20 -95 Z M 5 -134 L 40 -134 Q 85 -134 108 -95 L 5 -95 Z" fill={C.glass} stroke={C.ink} strokeWidth={4} />
    {[-120, 120].map((wx) => <g key={wx}><circle cx={wx} cy={-18} r={40} fill={C.ink} /><circle cx={wx} cy={-18} r={18} fill={C.metal} /></g>)}
  </g>
);

const SceneC: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sC[0], 0.5, easeOut));
  const n = Math.round(lerp(TRIPS, TRIPS * 12, tw(t, T.sC[0] + 0.2, T.car - T.sC[0], easeInOut)));
  const ck = tw(t, T.car, 0.45, backOut);
  const crates: React.ReactNode[] = [];
  for (let k = 0; k < n; k++) {
    const col = k % 12, row = Math.floor(k / 12);
    crates.push(<Crate key={k} x={110 + col * 46 + (row % 2) * 8} y={FLOOR_Y - row * 64} s={0.33} empty={false} />);
  }
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,900) scale(${settle}) translate(-540,-900)`}>
        <rect x={0} y={0} width={1080} height={FLOOR_Y} fill={nc('#2B3360', '#120D26')} />
        {[[90, 420], [990, 380], [70, 980], [1000, 700]].map(([x, y], i) => <rect key={i} x={x - 30} y={y - 16} width={60} height={32} rx={4} fill={nc('#343D72', '#1E1636')} />)}
        <rect x={0} y={FLOOR_Y} width={1080} height={1920 - FLOOR_Y} fill={nc('#9C9384', '#17112F')} />
        <line x1={0} y1={FLOOR_Y} x2={1080} y2={FLOOR_Y} stroke={C.ink} strokeWidth={OW} />
        {crates}
        <text x={360} y={FLOOR_Y - 520} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={54} fill={C.ink}>{n} CASES</text>
        <Car x={850} y={FLOOR_Y} k={ck * 0.8} />
        {ck > 0 && <text x={850} y={FLOOR_Y - 190} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={38} fill={C.coral} opacity={Math.min(1, ck)}>~2,100 LB</text>}
        {ck > 0 && <text x={850} y={FLOOR_Y - 240} textAnchor="middle" fontFamily={FONT.mono} fontWeight={700} fontSize={38} fill={C.ink} opacity={Math.min(1, ck)}>SMALL CAR</text>}
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene D: floor 3, she can't lift it
const SceneD: React.FC<{t: number}> = ({t}) => {
  const settle = lerp(1.1, 1.0, tw(t, T.sD[0], 0.5, easeOut));
  const strain = Math.sin(t * 22) * 4 * tw(t, T.sD[0] + 0.5, 0.3);
  const bubble = tw(t, T.sD[0] + 0.9, 0.3, backOut);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${settle}) translate(-540,-880)`}>
        <Landing t={t} openA={0} openB={0.85} labels={['3A', '3B']}>
          <Person x={800 + strain} y={FLOOR_Y} s={0.9} face={-1} look={GRANNY} pose="reach" poseK={0.15} expr="tired" sweat={0.8} />
          <Crate x={660 + strain * 0.3} y={FLOOR_Y + 30} s={1.0} rot={strain * 0.4} />
          {bubble > 0 && (
            <g transform={`translate(780,520) scale(${bubble})`}>
              <path d="M -200 -70 L 200 -70 Q 220 -70 220 -50 L 220 40 Q 220 60 200 60 L 40 60 L 10 110 L 0 60 L -200 60 Q -220 60 -220 40 L -220 -50 Q -220 -70 -200 -70 Z" fill={C.white} stroke={C.ink} strokeWidth={OW} />
              <text x={0} y={12} textAnchor="middle" fontFamily={FONT.sans} fontWeight={900} fontSize={46} fill={C.coral}>I can't lift it!</text>
            </g>
          )}
        </Landing>
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- scene E: the Saturday crate run (overview)
const FLATS = [0, 1, 2, 3, 4].flatMap((lv) => [{lv, x: DOOR_L}, {lv, x: DOOR_R}]);
const SceneE: React.FC<{t: number}> = ({t}) => {
  const u = tw(t, T.sE[0] + 0.2, T.rcpt - T.sE[0] - 0.4, (x) => x);
  const a = along(UPDOWN, u);
  const z = 1.18;
  const lvNow = (y: number) => LV.findIndex((ly) => Math.abs(ly - y) < 2);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(540,880) scale(${z}) translate(-520,-760)`}>
        <Building t={t} walkers={[]} hiDoor={false}>
          {FLATS.map((f, i) => {
            const reach = (4 - f.lv) / 4.2;
            const k = tw(u, reach, 0.06, (x) => x);
            return k > 0 ? (
              <g key={i}>
                <Crate x={f.x + (f.x < 540 ? 44 : -44)} y={LV[f.lv]} s={0.2 * Math.min(1, k * 1.3)} />
                <circle cx={f.x} cy={LV[f.lv] - 112} r={13} fill={C.teal} opacity={k} />
                <path d={`M ${f.x - 6} ${LV[f.lv] - 112} l 4 5 l 8 -9`} stroke={C.white} strokeWidth={3} fill="none" opacity={k} />
              </g>
            ) : null;
          })}
          {/* the sack truck with a stack of crates */}
          <g transform={`translate(${a.x + a.face * 28},${a.y})`}>
            {[0, 1, 2, 3].map((k) => <Crate key={k} x={0} y={-6 - k * 22} s={0.18} />)}
            <line x1={-a.face * 16} y1={-98} x2={-a.face * 16} y2={0} stroke={C.ink} strokeWidth={4} />
            <circle cx={-a.face * 12} cy={0} r={7} fill={C.ink} />
          </g>
          <Person x={a.x - a.face * 6} y={a.y} s={0.16} face={a.face} walk={a.dist / 20} pose="reach" poseK={0.3} look={JONAS} expr="happy" ow={3.4} />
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
        <div style={{fontFamily: FONT.sans, fontWeight: 900, fontSize: 34, color: nc(C.navy, BRAND.haze), letterSpacing: 2, marginBottom: 12}}>SATURDAY WATER RUN</div>
        {row(T.rcpt + 0.05, 'Per case', '$3', {color: C.teal})}
        {row(T.rcpt + 0.25, '10 apartments × 7 a month', '70')}
        <div style={{borderTop: `4px dashed ${C.ink}`, margin: '14px 0 10px', opacity: tw(t, T.rcpt + 1.4, 0.2)}} />
        {row(T.rcpt + 1.5, 'Jonas makes', '$210/mo', {big: true, color: C.coral})}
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
      <div style={{background: 'rgba(14,10,28,0.94)', border: '3px solid #3A2C6E', borderRadius: 26, boxShadow: '0 0 40px rgba(176,92,255,0.38)', padding: '24px 36px 28px', textAlign: 'center', transform: `scale(${breathe})`}}>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 50, lineHeight: '62px', color: BRAND.starlight, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>How one case became</div>
        <div style={{fontFamily: FONT.display, fontWeight: 900, fontSize: 80, lineHeight: '96px', textTransform: 'uppercase', backgroundImage: BRAND.gradient, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: 'drop-shadow(0 0 14px rgba(176,92,255,0.6))'}}>2,000 pounds.</div>
      </div>
    </div>
  );
};

const CAPS: Cap[] = [
  {at: T.reveal, until: T.sA[1] - 0.05, lines: ['One case: about 27 lb.', <Em>Jonas lives 80 stairs up.</Em>]},
  {at: T.sB[0] + 0.1, until: T.sB[1] - 0.05, lines: ['7 cases a month.', <Em>The elevator? Broken.</Em>]},
  {at: T.sC[0] + 0.1, until: T.sC[1] - 0.05, lines: ['Over 2,000 lb a year.', <Em>As heavy as a small car.</Em>]},
  {at: T.sD[0] + 0.1, until: T.sD[1] - 0.05, lines: ['His neighbor on floor 3', <Em>can't carry them at all.</Em>]},
  {at: T.sE[0] + 0.1, until: T.rcpt - 0.05, lines: ['Idea: every Saturday,', <Em>Jonas runs the building.</Em>]},
  {at: T.rcpt, until: T.ask - 0.05, lines: ['$3 a case.', <Em>10 apartments = $210 a month.</Em>]},
];

export const Case5US: React.FC = () => {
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
  let hud: React.ReactNode = null;
  if (t < T.sE[0] || t >= T.cardOut) {
    const tt = t >= T.cardOut ? t - T.end : t;
    const v = kgAt(tt);
    const bumpAt = [T.sA[1] - 1.0, T.car];
    const bump = Math.max(0, ...bumpAt.map((q) => 1 - Math.abs(tt - q - 0.12) / 0.2));
    const op = t >= T.cardOut ? tw(t, T.cardOut, 0.3) : 1;
    const sub = tt < T.sA[1] - 1.0 ? `STAIR ${Math.min(80, Math.max(0, Math.round(80 * clamp01((tt + 1.0) / (T.sA[1] - 1.0 + 1.0)))))} / 80` : undefined;
    hud = <Counter value={v} bump={bump} label="POUNDS CARRIED UP" color={v >= 2000 ? C.coral : C.ink} op={op} sub={sub} />;
  } else if (t < T.card) {
    const v = Math.round(lerp(0, 210, tw(t, T.rcpt + 1.5, 0.5, easeOut)));
    hud = <Counter value={v} prefix="$" bump={Math.max(0, 1 - Math.abs(t - T.rcpt - 2.0) / 0.2)} label="HIS PAY / MONTH" color={C.teal} op={tw(t, T.sE[0] + 0.2, 0.3) * (1 - tw(t, T.card - 0.2, 0.2))} />;
  }
  return (
    <LabelFont.Provider value="sans">
      <AbsoluteFill style={{backgroundColor: C.paper}}>
        <Img src={staticFile(BG_FILE)} style={{position: 'absolute', width: 1080, height: 1920}} />
        {scene}
        <Receipt t={t} />
        <AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
        <SeriesPill part={1} label="CASE 5" />
        {hud}
        <Tag t={t} at={T.sB[0] + 0.15} until={T.sB[1] - 0.1} text="EVERY MONTH" y={300} />
        <Tag t={t} at={T.sC[0] + 0.15} until={T.sC[1] - 0.1} text="ONE YEAR" y={300} />
        <Tag t={t} at={T.sE[0] + 0.15} until={T.rcpt - 0.1} text="SATURDAY, 9 AM" y={300} />
        <BigHook t={t >= T.cardOut ? t - T.end : t} />
        <Captions t={t} caps={CAPS} />
        <EndCard t={t} at={T.card} out={T.cardOut} next={6} kicker="CASE 5 · YOUR CALL" lines={['Is this a business?', <span style={{color: C.gold}}>YES or NO?</span>]} />
      </AbsoluteFill>
    </LabelFont.Provider>
  );
};
