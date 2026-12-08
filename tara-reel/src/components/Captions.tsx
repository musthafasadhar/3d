import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {focusIn, fadeOut} from '../anim';
import {SANS} from '../fonts';
import {C} from '../theme';

export type CapGroup = {
  start: number; // seconds (output timeline)
  end: number;
  top: string; // small white line
  big?: string; // heavy keyword line
  bigAt?: number; // when keyword lands (s)
  sub?: string; // optional third small line
  subAt?: number;
  tone?: 'orange' | 'gold' | 'white';
  y?: number; // vertical centre in px
};

const grad = (tone: CapGroup['tone']) =>
  tone === 'gold'
    ? `linear-gradient(180deg, #FFE066 0%, ${C.gold} 45%, ${C.goldBot} 100%)`
    : tone === 'white'
      ? 'linear-gradient(180deg,#FFFFFF 0%,#E9E4EF 100%)'
      : `linear-gradient(180deg, ${C.orangeTop} 0%, ${C.orange} 50%, ${C.orangeBot} 100%)`;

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
        position: 'absolute',
        left: 0,
        right: 0,
        top: g.y ?? 1130,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        fontFamily: SANS,
        opacity: out,
      }}
    >
      <div
        style={{
          ...focusIn(frame, f0, {dur: 6, blur: 14, y: 10, scale: 1.04}),
          fontWeight: 700,
          fontSize: 58,
          letterSpacing: '-0.035em',
          color: C.white,
          textShadow: '0 3px 14px rgba(0,0,0,0.55), 0 1px 2px rgba(0,0,0,0.6)',
          lineHeight: 1,
          whiteSpace: 'nowrap',
        }}
      >
        {g.top}
      </div>
      {g.big && frame >= fb ? (() => {
        const e = focusIn(frame, fb, {dur: 7, blur: 20, y: 22, scale: 1.12});
        return (
          <div style={{opacity: e.opacity, transform: e.transform, marginTop: -8}}>
            <div
              style={{
                filter: `${e.filter} drop-shadow(0 7px 10px rgba(0,0,0,0.45))`,
                fontWeight: 900,
                fontSize: g.big.length > 14 ? 96 : 116,
                letterSpacing: '-0.05em',
                lineHeight: 0.98,
                backgroundImage: grad(g.tone),
                WebkitBackgroundClip: 'text',
                backgroundClip: 'text',
                color: 'transparent',
                whiteSpace: 'nowrap',
                paddingBottom: 6,
              }}
            >
              {g.big}
            </div>
          </div>
        );
      })() : null}
      {g.sub && frame >= fs ? (
        <div
          style={{
            ...focusIn(frame, fs, {dur: 6, blur: 12, y: 10}),
            marginTop: -2,
            fontWeight: 700,
            fontSize: 50,
            letterSpacing: '-0.03em',
            color: C.white,
            textShadow: '0 3px 12px rgba(0,0,0,0.55)',
            whiteSpace: 'nowrap',
          }}
        >
          {g.sub}
        </div>
      ) : null}
    </div>
  );
};
