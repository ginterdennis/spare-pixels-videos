import React from 'react';
import {C, clamp, mixc, mod, nightAt, rng, skyAt} from './lib';

const W = 1080;
const H = 1920;

type Star = {x: number; y: number; r: number; ph: number; sp: number; sparkle: boolean};
const STARS: Star[] = (() => {
  const r = rng(7);
  const out: Star[] = [];
  for (let i = 0; i < 90; i++) {
    const sparkle = r() < 0.16;
    out.push({x: 20 + r() * 1040, y: 40 + Math.pow(r(), 1.25) * 1380, r: sparkle ? 9 + r() * 9 : 1.6 + r() * 3.2, ph: r() * 6.28, sp: 1.2 + r() * 2.2, sparkle});
  }
  return out;
})();

const sparklePath = (r: number) => {
  const k = r * 0.28;
  return `M0 ${-r} Q${k} ${-k} ${r} 0 Q${k} ${k} 0 ${r} Q${-k} ${k} ${-r} 0 Q${-k} ${-k} 0 ${-r} Z`;
};

/** position on the sky arc: rises at 6 on the left, highest at 12, sets at 18 on the right */
export const arcPos = (h: number) => {
  const a = (Math.PI * (h - 6)) / 12;
  return {x: 540 - 470 * Math.cos(a), y: 1580 - 1220 * Math.sin(a)};
};

export const SunFace: React.FC<{r: number; t: number; face?: boolean}> = ({r, t, face = true}) => {
  const rays = [];
  for (let i = 0; i < 12; i++) {
    const a = (i * 30 + t * 12) % 360;
    rays.push(
      <rect key={i} x={-r * 0.13} y={-r * 1.62} width={r * 0.26} height={r * 0.42} rx={r * 0.13} fill={C.awake} transform={`rotate(${a})`} />,
    );
  }
  const s = r / 100;
  return (
    <g>
      {rays}
      <circle r={r} fill="url(#sunBody)" stroke={C.awakeD} strokeWidth={r * 0.06} />
      {face && (
        <g transform={`scale(${s})`}>
          <path d="M-42 -8 Q-30 -22 -18 -8" stroke={C.ink} strokeWidth={8} fill="none" strokeLinecap="round" />
          <path d="M18 -8 Q30 -22 42 -8" stroke={C.ink} strokeWidth={8} fill="none" strokeLinecap="round" />
          <ellipse cx={-52} cy={18} rx={16} ry={10} fill={C.pink} opacity={0.9} />
          <ellipse cx={52} cy={18} rx={16} ry={10} fill={C.pink} opacity={0.9} />
          <path d="M-14 22 Q0 36 14 22" stroke={C.ink} strokeWidth={8} fill="none" strokeLinecap="round" />
        </g>
      )}
    </g>
  );
};

export const MoonFace: React.FC<{r: number; face?: boolean; id: string}> = ({r, face = true, id}) => {
  const s = r / 100;
  return (
    <g>
      <defs>
        <mask id={id}>
          <circle r={r} fill="#fff" />
          <circle cx={r * 0.62} cy={-r * 0.38} r={r * 0.82} fill="#000" />
        </mask>
      </defs>
      <circle r={r} fill="#FFF1B8" mask={`url(#${id})`} />
      {face && (
        <g transform={`scale(${s})`}>
          <path d="M-62 4 Q-50 14 -38 4" stroke={C.ink} strokeWidth={7} fill="none" strokeLinecap="round" />
          <ellipse cx={-62} cy={30} rx={13} ry={8} fill={C.pink} opacity={0.9} />
          <path d="M-46 44 Q-38 50 -30 44" stroke={C.ink} strokeWidth={6} fill="none" strokeLinecap="round" />
        </g>
      )}
    </g>
  );
};

const Cloud: React.FC<{x: number; y: number; s: number; fill: string; op: number}> = ({x, y, s, fill, op}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={op}>
    <ellipse cx={60} cy={58} rx={150} ry={16} fill="#000" opacity={0.05} />
    <circle cx={0} cy={0} r={52} fill={fill} />
    <circle cx={58} cy={-30} r={66} fill={fill} />
    <circle cx={122} cy={-4} r={50} fill={fill} />
    <rect x={-52} y={0} width={226} height={50} rx={25} fill={fill} />
  </g>
);

const CLOUDS = [
  {y: 520, s: 1.0, sp: 16, x0: 80},
  {y: 860, s: 0.72, sp: 11, x0: 690},
  {y: 1130, s: 0.9, sp: 19, x0: 260},
  {y: 330, s: 0.62, sp: 9, x0: 900},
  {y: 1330, s: 0.66, sp: 13, x0: 1020},
];

const Tree: React.FC<{x: number; y: number; s: number; n: number}> = ({x, y, s, n}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-7} y={-40} width={14} height={44} rx={7} fill={mixc('#B97A56', '#3A3463', n)} />
    <circle cx={0} cy={-62} r={38} fill={mixc('#5FC58F', '#2A5A70', n)} />
    <circle cx={-12} cy={-74} r={12} fill="#fff" opacity={0.25 * (1 - n)} />
  </g>
);

export const World: React.FC<{h: number; t: number}> = ({h, t}) => {
  const [top, bot] = skyAt(h);
  const n = nightAt(h);
  const hm = mod(h, 24);
  const sunOn = hm > 4.8 && hm < 19.2;
  const moonH = mod(hm + 12, 24);
  const moonOn = moonH > 4.8 && moonH < 19.2;
  const sp = arcPos(hm);
  const mp = arcPos(moonH);
  const cloudFill = mixc('#FFFFFF', '#8E86CF', n);
  const r = rng(11);
  const flies = Array.from({length: 12}, () => ({x: r() * 1080, y: 1440 + r() * 380, ph: r() * 6.28, sp: 0.6 + r()}));
  return (
    <g>
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={top} />
          <stop offset="1" stopColor={bot} />
        </linearGradient>
        <radialGradient id="sunGlow">
          <stop offset="0" stopColor="#FFF3B0" stopOpacity={0.85} />
          <stop offset="0.45" stopColor="#FFD86B" stopOpacity={0.35} />
          <stop offset="1" stopColor="#FFD86B" stopOpacity={0} />
        </radialGradient>
        <radialGradient id="moonGlow">
          <stop offset="0" stopColor="#FFF6CF" stopOpacity={0.55} />
          <stop offset="1" stopColor="#FFF6CF" stopOpacity={0} />
        </radialGradient>
        <radialGradient id="sunBody" cx="0.4" cy="0.35" r="0.75">
          <stop offset="0" stopColor="#FFF1A0" />
          <stop offset="1" stopColor="#FFC23D" />
        </radialGradient>
        <radialGradient id="winGlow">
          <stop offset="0" stopColor="#FFD36E" stopOpacity={0.8} />
          <stop offset="1" stopColor="#FFD36E" stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect width={W} height={H} fill="url(#sky)" />
      {/* stars */}
      <g opacity={n}>
        {STARS.map((s, i) => {
          const tw = 0.55 + 0.45 * Math.sin(t * s.sp + s.ph);
          return s.sparkle ? (
            <path key={i} d={sparklePath(s.r * (0.8 + 0.25 * tw))} transform={`translate(${s.x} ${s.y})`} fill="#FFF6D6" opacity={0.6 + 0.4 * tw} />
          ) : (
            <circle key={i} cx={s.x} cy={s.y} r={s.r} fill="#FFFFFF" opacity={0.35 + 0.6 * tw} />
          );
        })}
      </g>
      {/* sun */}
      {sunOn && (
        <g transform={`translate(${sp.x} ${sp.y})`}>
          <circle r={300} fill="url(#sunGlow)" />
          <SunFace r={92} t={t} />
        </g>
      )}
      {/* moon */}
      {moonOn && (
        <g transform={`translate(${mp.x} ${mp.y}) rotate(-12)`} opacity={clamp(n * 1.4)}>
          <circle r={220} fill="url(#moonGlow)" />
          <MoonFace r={82} id="skyMoon" />
        </g>
      )}
      {/* clouds */}
      {CLOUDS.map((c, i) => (
        <Cloud key={i} x={mod(c.x0 + t * c.sp, 1500) - 260} y={c.y} s={c.s} fill={cloudFill} op={0.92 - 0.42 * n} />
      ))}
      {/* hills */}
      <path d="M0 1545 C 200 1450, 380 1470, 560 1530 S 900 1460, 1080 1505 L1080 1920 L0 1920 Z" fill={mixc('#A6E7B4', '#2E4B78', n)} />
      <Tree x={330} y={1478} s={1.0} n={n} />
      <Tree x={420} y={1496} s={0.8} n={n} />
      <Tree x={985} y={1478} s={0.9} n={n} />
      {/* house */}
      <g transform="translate(150 1585)">
        {n > 0.05 && <circle cx={0} cy={-40} r={170} fill="url(#winGlow)" opacity={n} />}
        <rect x={34} y={-128} width={24} height={46} rx={4} fill={mixc('#F08FA0', '#6A4D86', n)} />
        <rect x={-62} y={-78} width={124} height={86} rx={10} fill={mixc('#FFF1E2', '#5C5493', n)} />
        <path d="M-80 -70 L0 -134 L80 -70 Z" fill={mixc('#FF8FA3', '#7A4F8E', n)} strokeLinejoin="round" stroke={mixc('#FF8FA3', '#7A4F8E', n)} strokeWidth={14} />
        <rect x={-38} y={-56} width={34} height={34} rx={7} fill={mixc('#A9DCFF', '#FFD36E', n)} />
        <rect x={14} y={-40} width={28} height={48} rx={8} fill={mixc('#C98762', '#3D3466', n)} />
      </g>
      <path d="M0 1655 C 220 1590, 420 1610, 620 1665 S 950 1615, 1080 1645 L1080 1920 L0 1920 Z" fill={mixc('#88D8A2', '#27406A', n)} />
      <path d="M0 1775 C 260 1715, 520 1745, 760 1785 S 1000 1745, 1080 1765 L1080 1920 L0 1920 Z" fill={mixc('#6CC892', '#1F365C', n)} />
      {/* fireflies */}
      <g opacity={n}>
        {flies.map((f, i) => (
          <circle key={i} cx={f.x + 18 * Math.sin(t * f.sp + f.ph)} cy={f.y + 12 * Math.cos(t * f.sp * 1.3 + f.ph)} r={4} fill="#FFE98A" opacity={0.5 + 0.5 * Math.sin(t * 3 * f.sp + f.ph)} />
        ))}
      </g>
    </g>
  );
};
