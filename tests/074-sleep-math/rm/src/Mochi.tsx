import React from 'react';
import {C, clamp, mod} from './lib';

export type Mood = 'happy' | 'asleep' | 'sleepy' | 'tired' | 'wow' | 'sad';

const SW = 7;

const Eyes: React.FC<{mood: Mood; blink: boolean}> = ({mood, blink}) => {
  if (mood === 'asleep' || (blink && mood !== 'wow')) {
    return (
      <g stroke={C.ink} strokeWidth={SW} fill="none" strokeLinecap="round">
        <path d="M-56 -4 Q-42 8 -28 -4" />
        <path d="M28 -4 Q42 8 56 -4" />
      </g>
    );
  }
  if (mood === 'sleepy') {
    return (
      <g>
        <path d="M-55 -6 A13 13 0 0 0 -29 -6 Z" fill={C.ink} />
        <path d="M29 -6 A13 13 0 0 0 55 -6 Z" fill={C.ink} />
        <path d="M-58 -7 L-26 -7 M26 -7 L58 -7" stroke={C.ink} strokeWidth={6} strokeLinecap="round" />
      </g>
    );
  }
  const r = mood === 'wow' ? 1.25 : 1;
  return (
    <g>
      <ellipse cx={-42} cy={-8} rx={11 * r} ry={15 * r} fill={C.ink} />
      <ellipse cx={42} cy={-8} rx={11 * r} ry={15 * r} fill={C.ink} />
      <circle cx={-38} cy={-14} r={4.5} fill="#fff" />
      <circle cx={46} cy={-14} r={4.5} fill="#fff" />
      {mood === 'tired' && (
        <g stroke={C.sleepL} strokeWidth={5} fill="none" strokeLinecap="round">
          <path d="M-56 14 Q-42 22 -28 14" />
          <path d="M28 14 Q42 22 56 14" />
        </g>
      )}
      {mood === 'sad' && (
        <g stroke={C.ink} strokeWidth={6} strokeLinecap="round">
          <path d="M-58 -36 L-30 -30" />
          <path d="M58 -36 L30 -30" />
        </g>
      )}
    </g>
  );
};

const Mouth: React.FC<{mood: Mood}> = ({mood}) => {
  const p = {stroke: C.ink, strokeWidth: SW, fill: 'none', strokeLinecap: 'round' as const};
  switch (mood) {
    case 'asleep':
      return <ellipse cx={0} cy={28} rx={7} ry={8} fill={C.ink} />;
    case 'wow':
      return <ellipse cx={0} cy={30} rx={11} ry={14} fill={C.ink} />;
    case 'sleepy':
      return <ellipse cx={0} cy={30} rx={9} ry={11} fill={C.ink} />;
    case 'tired':
      return <path d="M-16 30 Q-8 24 0 30 Q8 36 16 30" {...p} />;
    case 'sad':
      return <path d="M-14 34 Q0 22 14 34" {...p} />;
    default:
      return <path d="M-16 20 Q0 38 16 20" {...p} />;
  }
};

/** the mascot: a soft round dumpling with a nightcap. Origin = body centre. */
export const Mochi: React.FC<{x: number; y: number; s?: number; mood?: Mood; cap?: number; t: number; arms?: number; zzz?: boolean; headOnly?: boolean}> = ({
  x, y, s = 1, mood = 'happy', cap = 0, t, arms = 0, zzz = false, headOnly = false,
}) => {
  const br = 1 + (mood === 'asleep' ? 0.04 : 0.022) * Math.sin(t * (mood === 'asleep' ? 2.0 : 3.0));
  const blink = mod(t + x * 0.0013, 3.3) < 0.12;
  const armA = -20 - 120 * arms;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {!headOnly && <ellipse cx={0} cy={112} rx={108} ry={16} fill="#1A1440" opacity={0.16} />}
      {!headOnly && (
        <g fill={C.cream} stroke={C.ink} strokeWidth={SW}>
          <ellipse cx={-46} cy={98} rx={28} ry={17} />
          <ellipse cx={46} cy={98} rx={28} ry={17} />
        </g>
      )}
      <g transform={`translate(0 104) scale(${1 / Math.sqrt(br)} ${br}) translate(0 -104)`}>
        {!headOnly && (
          <g fill={C.cream} stroke={C.ink} strokeWidth={SW}>
            <ellipse cx={-112} cy={30} rx={20} ry={28} transform={`rotate(${-armA} -100 10)`} />
            <ellipse cx={112} cy={30} rx={20} ry={28} transform={`rotate(${armA} 100 10)`} />
          </g>
        )}
        <path
          d="M-122 12 C-122 -66 -66 -104 0 -104 C66 -104 122 -66 122 12 C122 72 72 104 0 104 C-72 104 -122 72 -122 12 Z"
          fill={C.cream}
          stroke={C.ink}
          strokeWidth={SW}
        />
        <ellipse cx={-34} cy={-66} rx={26} ry={13} fill="#fff" opacity={0.8} transform="rotate(-20 -34 -66)" />
        <ellipse cx={-74} cy={20} rx={19} ry={11} fill={C.pink} opacity={0.9} />
        <ellipse cx={74} cy={20} rx={19} ry={11} fill={C.pink} opacity={0.9} />
        <Eyes mood={mood} blink={blink} />
        <Mouth mood={mood} />
        {cap > 0 && (
          <g opacity={clamp(cap)} transform={`translate(0 ${-60 * (1 - clamp(cap))}) rotate(${-8 * (1 - clamp(cap))})`}>
            <path d="M-96 -72 Q-66 -182 56 -158 Q140 -138 168 -52 Q124 -116 78 -94 Z" fill={C.sleep} stroke={C.ink} strokeWidth={SW} strokeLinejoin="round" />
            <circle cx={-20} cy={-130} r={7} fill="#fff" opacity={0.9} />
            <circle cx={30} cy={-140} r={6} fill="#fff" opacity={0.9} />
            <circle cx={90} cy={-118} r={6} fill="#fff" opacity={0.9} />
            <circle cx={10} cy={-102} r={5} fill="#fff" opacity={0.9} />
            <rect x={-104} y={-96} width={190} height={34} rx={17} fill={C.cream} stroke={C.ink} strokeWidth={SW} transform="rotate(-7 -10 -79)" />
            <circle cx={170} cy={-48} r={21} fill={C.cream} stroke={C.ink} strokeWidth={SW} />
          </g>
        )}
      </g>
      {zzz &&
        [0, 1, 2].map((i) => {
          const ph = mod(t * 0.55 + i / 3, 1);
          return (
            <text
              key={i}
              x={120 + 50 * ph}
              y={-120 - 150 * ph}
              fontFamily="Fredoka"
              fontWeight={600}
              fontSize={38 + 26 * ph}
              fill="#fff"
              stroke={C.ink}
              strokeWidth={7}
              paintOrder="stroke"
              opacity={Math.sin(Math.PI * ph)}
            >
              z
            </text>
          );
        })}
    </g>
  );
};
