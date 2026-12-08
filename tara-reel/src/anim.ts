import {Easing, interpolate} from 'remotion';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

/** The reference reel's signature entrance: a rack-focus (blur -> sharp) + fade + slight settle. */
export const focusIn = (
  frame: number,
  start: number,
  opts: {dur?: number; blur?: number; y?: number; scale?: number; x?: number} = {},
): React.CSSProperties => {
  const {dur = 7, blur = 16, y = 16, scale = 1.06, x = 0} = opts;
  const p = interpolate(frame, [start, start + dur], [0, 1], {...clamp, easing: easeOut});
  return {
    opacity: interpolate(p, [0, 0.55], [0, 1], clamp),
    filter: `blur(${(1 - p) * blur}px)`,
    transform: `translate(${(1 - p) * x}px, ${(1 - p) * y}px) scale(${scale + (1 - scale) * p})`,
  };
};

export const fadeOut = (frame: number, end: number, dur = 4) =>
  interpolate(frame, [end - dur, end], [1, 0], clamp);

export const pop = (frame: number, start: number, dur = 10) =>
  interpolate(frame, [start, start + dur * 0.6, start + dur], [0, 1.08, 1], {...clamp, easing: easeOut});

export const prog = (frame: number, start: number, dur: number, easing = easeOut) =>
  interpolate(frame, [start, start + dur], [0, 1], {...clamp, easing});
