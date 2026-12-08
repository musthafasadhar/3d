import React from 'react';
import {AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, easeInOut} from '../anim';

export type Zoom = {at: number; scale: number; ox?: number; oy?: number; ramp?: number};

/** Talking head: graded, punch-in jump cuts on every removed pause, slow push, rack-defocus before b-roll. */
export const Speaker: React.FC<{zooms: Zoom[]; defocusAt: number[]; bw?: [number, number][]}> = ({zooms, defocusAt}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  let z: Zoom = zooms[0];
  let prev: Zoom = zooms[0];
  for (let i = 0; i < zooms.length; i++) {
    if (zooms[i].at <= t) {
      prev = i > 0 ? zooms[i - 1] : zooms[i];
      z = zooms[i];
    }
  }
  // optional smooth ramp (otherwise hard punch like the reference)
  let scale = z.scale;
  if (z.ramp) {
    scale = interpolate(t, [z.at, z.at + z.ramp], [prev.scale, z.scale], {...clamp, easing: easeInOut});
  }
  // subtle continuous push so static shots never feel frozen
  const drift = 1 + 0.018 * ((t - z.at) / 3);
  const ox = z.ox ?? 470;
  const oy = z.oy ?? 640;
  // rack defocus over the 3 frames before each b-roll cut (as in the reference at 2.10–2.11, 6.03–6.04)
  let blur = 0;
  for (const d of defocusAt) {
    const fd = d * fps;
    if (frame >= fd - 4 && frame < fd) blur = Math.max(blur, interpolate(frame, [fd - 4, fd], [0, 14], clamp));
  }
  return (
    <AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          transform: `scale(${scale * Math.min(drift, 1.06)})`,
          transformOrigin: `${ox}px ${oy}px`,
          filter: `contrast(1.1) saturate(0.97) brightness(1.03) blur(${blur}px)`,
        }}
      >
        <OffthreadVideo src={staticFile('raw/speaker.mp4')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
      {/* soft vignette + the reference's deep bottom fade that seats the captions */}
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(120% 80% at 50% 38%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.28) 100%), linear-gradient(180deg, rgba(0,0,0,0) 48%, rgba(10,8,14,0.45) 66%, rgba(8,6,12,0.86) 84%, rgba(5,4,8,0.97) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};
