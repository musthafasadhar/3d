import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import tl from './timeline.json';
import {loadFonts, SANS} from './fonts';
import {Speaker, Zoom} from './components/Speaker';
import {Captions, CapGroup} from './components/Captions';
import {Beat, EndCard, Scene} from './scenes/Scenes';
import {clamp, easeOut, focusIn} from './anim';

loadFonts();

const CommentCTA: React.FC = () => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 9], [0.7, 1], {...clamp, easing: easeOut});
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 300, opacity: interpolate(f, [0, 5], [0, 1], clamp), transform: `scale(${s})`, transformOrigin: '50% 100%'}}>
      <div style={{background: 'rgba(255,255,255,0.97)', borderRadius: 34, padding: '28px 32px', display: 'flex', gap: 22, alignItems: 'center', boxShadow: '0 24px 60px rgba(0,0,0,0.35)', fontFamily: SANS}}>
        <span style={{width: 76, height: 76, borderRadius: 38, background: 'linear-gradient(135deg,#76C04D,#0098DB)', display: 'grid', placeItems: 'center', color: '#fff', fontWeight: 900, fontSize: 32}}>P</span>
        <div style={{flex: 1}}>
          <div style={{fontWeight: 700, fontSize: 26, color: '#737373'}}>principal_rao · now</div>
          <div style={{fontWeight: 600, fontSize: 36, color: '#111', ...focusIn(f, 6, {blur: 8, y: 6, scale: 1})}}>Tara details kavali 🙌</div>
        </div>
        <span style={{fontSize: 40, color: '#ED4956'}}>♥</span>
      </div>
    </div>
  );
};

export const Main: React.FC = () => {
  const {fps} = useVideoConfig();
  const broll = tl.broll as Beat[];
  const fr = (s: number) => Math.round(s * fps);
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Speaker zooms={tl.zooms as Zoom[]} defocusAt={tl.defocus} />
      <Captions groups={tl.captions as CapGroup[]} />
      <Sequence from={fr(tl.cta.start)} durationInFrames={fr(tl.cta.end - tl.cta.start)}>
        <CommentCTA />
      </Sequence>
      {broll.map((b, i) => (
        <Sequence key={i} from={fr(b.start)} durationInFrames={fr(b.end) - fr(b.start)}>
          <Scene b={b} srcFrom={fr(b.start)} />
        </Sequence>
      ))}
      <Sequence from={fr(tl.speechEnd)}>
        <EndCard />
      </Sequence>
    </AbsoluteFill>
  );
};
