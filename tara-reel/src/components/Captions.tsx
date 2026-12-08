import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {focusIn, fadeOut} from '../anim';
import {SANS} from '../fonts';
import {C, GRAD, KEY_SHADOW} from '../theme';

export type CapGroup = {
  start: number; // seconds (output timeline)
  end: number;
  top: string; // small white line
  big?: string; // heavy keyword line
  bigAt?: number; // when keyword lands (s)
  sub?: string; // optional third small line
  subAt?: number;
  tone?: 'orange' | 'gold';
  y?: number; // vertical position in px
};

/** Gradient keyword: horizontal orange->white fill + the reference's offset dark shadow. */
export const GradWord: React.FC<{text: string; size: number; grad?: string; weight?: number; style?: React.CSSProperties}> = ({
  text, size, grad = GRAD.ow, weight = 800, style,
}) => (
  <div
    style={{
      display: 'inline-block',
      fontFamily: SANS,
      fontWeight: weight,
      fontSize: size,
      letterSpacing: '-0.045em',
      lineHeight: 1,
      backgroundImage: grad,
      WebkitBackgroundClip: 'text',
      backgroundClip: 'text',
      color: 'transparent',
      whiteSpace: 'nowrap',
      padding: '0 0.04em 0.12em',
      filter: KEY_SHADOW,
      ...style,
    }}
  >
    {text}
  </div>
);

export const Captions: React.FC<{groups: CapGroup[]}> = ({groups}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const g = groups.find((x) => t >= x.start && t < x.end);
  if (!g) return null;
  const f0 = Math.round(g.start * fps);
  const fEnd = Math.round(g.end * fps);
  const fb = Math.round((g.bigAt ?? g.start) * fps);
  const fs = Math.round((g.subAt ?? g.end) * fps);
  const out = fadeOut(frame, fEnd, 3);
  return (
    <div
      style={{
        position: 'absolute', left: 0, right: 0, top: g.y ?? 1130,
        display: 'flex', flexDirection: 'column', alignItems: 'center', fontFamily: SANS, opacity: out,
      }}
    >
      <div
        style={{
          ...focusIn(frame, f0, {dur: 6, blur: 14, y: 10, scale: 1.04}),
          fontWeight: 700, fontSize: 60, letterSpacing: '-0.035em', color: C.white,
          textShadow: '0 4px 3px rgba(0,0,0,0.35), 0 3px 14px rgba(0,0,0,0.5)', lineHeight: 1, whiteSpace: 'nowrap',
        }}
      >
        {g.top}
      </div>
      {g.big && frame >= fb ? (() => {
        const e = focusIn(frame, fb, {dur: 7, blur: 20, y: 22, scale: 1.12});
        return (
          <div style={{opacity: e.opacity, transform: e.transform, filter: e.filter, marginTop: -6}}>
            <GradWord text={g.big} size={g.big.length > 14 ? 100 : 118} grad={g.tone === 'gold' ? GRAD.gold : GRAD.ow} />
          </div>
        );
      })() : null}
      {g.sub && frame >= fs ? (
        <div
          style={{
            ...focusIn(frame, fs, {dur: 6, blur: 12, y: 10}),
            marginTop: -4, fontWeight: 700, fontSize: 52, letterSpacing: '-0.03em', color: C.white,
            textShadow: '0 4px 3px rgba(0,0,0,0.35), 0 3px 12px rgba(0,0,0,0.5)', whiteSpace: 'nowrap',
          }}
        >
          {g.sub}
        </div>
      ) : null}
    </div>
  );
};
