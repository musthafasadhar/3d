import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {clamp, easeOut} from '../anim';
import {C} from '../theme';

const Grid: React.FC<{color: string; size?: number; opacity?: number}> = ({color, size = 72, opacity = 0.5}) => (
  <AbsoluteFill
    style={{
      opacity,
      backgroundImage: `linear-gradient(${color} 1.5px, transparent 1.5px), linear-gradient(90deg, ${color} 1.5px, transparent 1.5px)`,
      backgroundSize: `${size}px ${size}px`,
      backgroundPosition: 'center center',
      maskImage: 'radial-gradient(70% 55% at 50% 50%, #000 30%, transparent 100%)',
      WebkitMaskImage: 'radial-gradient(70% 55% at 50% 50%, #000 30%, transparent 100%)',
    }}
  />
);

/** Warm paper stage: cream centre, brown vignette, grid, out-of-focus side shapes, sweeping orange arcs. */
export const WarmStage: React.FC<{seed?: number; tone?: 'cream' | 'tan'}> = ({seed = 0, tone = 'cream'}) => {
  const f = useCurrentFrame();
  const sweep = interpolate(f, [0, 18], [0, 1], {...clamp, easing: easeOut});
  const rot = seed * 37 + f * 0.25;
  const centre = tone === 'tan' ? '#F3D9C6' : '#FBEFE4';
  const edge = tone === 'tan' ? '#7A421A' : '#B98A68';
  return (
    <AbsoluteFill style={{background: `radial-gradient(75% 60% at 50% 48%, ${centre} 0%, ${tone === 'tan' ? '#E7B697' : '#EED8C6'} 55%, ${edge} 100%)`}}>
      <Grid color={tone === 'tan' ? 'rgba(122,66,26,0.28)' : 'rgba(150,110,80,0.22)'} />
      {/* blurred foreground shapes (the reference's defocused frame edges) */}
      <div style={{position: 'absolute', left: -420, top: 220, width: 760, height: 1500, background: 'radial-gradient(closest-side, rgba(90,60,40,0.55), rgba(90,60,40,0))'}} />
      <div style={{position: 'absolute', right: -420, top: 120, width: 760, height: 1600, background: 'radial-gradient(closest-side, rgba(90,60,40,0.5), rgba(90,60,40,0))'}} />
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        <defs>
          <linearGradient id={`arc${seed}`} x1="0" x2="1">
            <stop offset="0" stopColor="#C46A1E" stopOpacity="0" />
            <stop offset="0.5" stopColor="#B85E17" />
            <stop offset="1" stopColor="#7E3E10" />
          </linearGradient>
        </defs>
        <g transform={`rotate(${rot} 540 960)`}>
          <ellipse cx={540} cy={960} rx={720} ry={900} fill="none" stroke={`url(#arc${seed})`} strokeWidth={22} strokeLinecap="round"
            strokeDasharray={`${1300 * sweep} 9000`} />
          <ellipse cx={540} cy={960} rx={720} ry={900} fill="none" stroke={`url(#arc${seed})`} strokeWidth={22} strokeLinecap="round"
            strokeDasharray={`${900 * sweep} 9000`} strokeDashoffset={-2600} />
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** Peach stage with big orange disc (reference 12.5–16.3 product run). */
export const PeachStage: React.FC = () => (
  <AbsoluteFill style={{background: 'linear-gradient(180deg,#FCE7D8 0%, #F9DCC8 100%)'}}>
    <Grid color="rgba(214,140,90,0.18)" size={64} opacity={0.8} />
    <div style={{position: 'absolute', left: -120, top: -120, width: 300, height: 300, borderRadius: '50%', background: 'linear-gradient(135deg,#FFB067,#F07A1C)', opacity: 0.85}} />
    <div style={{position: 'absolute', right: -110, bottom: -110, width: 320, height: 320, borderRadius: '50%', background: 'linear-gradient(135deg,#FFB067,#F07A1C)', opacity: 0.85}} />
  </AbsoluteFill>
);

/** Pure black stage for the dark rounded cards (reference 10.1–12.5, 20.3–23.2, 37.1–40.3). */
export const DarkStage: React.FC = () => <AbsoluteFill style={{background: '#000'}} />;

export const Card: React.FC<{
  w: number; h: number; x?: number; y: number; radius?: number; children: React.ReactNode; style?: React.CSSProperties;
}> = ({w, h, x, y, radius = 34, children, style}) => (
  <div
    style={{
      position: 'absolute',
      left: x ?? (1080 - w) / 2,
      top: y,
      width: w,
      height: h,
      borderRadius: radius,
      overflow: 'hidden',
      boxShadow: '0 30px 60px rgba(40,20,5,0.35), 0 8px 18px rgba(40,20,5,0.25)',
      ...style,
    }}
  >
    {children}
    {/* inner edge vignette like the reference's cards */}
    <div style={{position: 'absolute', inset: 0, borderRadius: radius, boxShadow: 'inset 0 0 40px rgba(0,0,0,0.28)', pointerEvents: 'none'}} />
  </div>
);

export {C};
