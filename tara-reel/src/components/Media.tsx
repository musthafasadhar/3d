import React from 'react';
import {Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {clamp, easeInOut, easeOut, focusIn} from '../anim';
import {SANS} from '../fonts';
import {C} from '../theme';

/** natural pixel sizes of the real taaraerp.com captures (2x retina) */
export const IMG: Record<string, [number, number]> = {
  desk_screen: [2880, 1800], fees_screen: [2880, 1800], site_top: [2880, 1500],
  desk_dues: [712, 912], desk_trend: [2240, 712], desk_kpis: [2240, 280], desk_recovery: [1096, 680], desk_budget: [1096, 744],
  fees_table: [2240, 1696], fees_table5: [2240, 774], fees_donut: [1096, 720], fees_bars: [1096, 720], fees_kpis: [2240, 288],
  kpi_collected: [720, 288], kpi_outstanding: [728, 288], kpi_overdue: [728, 288],
  site_hero_illus: [1100, 1060], site_glance: [1120, 960], site_pricing: [2320, 1320], site_headline: [1152, 340],
  site_fees_card: [552, 564], login_illus: [800, 620], logo: [1075, 265], logo_mark: [275, 265],
};

type View = {cx: number; cy: number; z: number};

/** Ken-Burns camera over a still: moves the view centre (0..1 image coords) and zoom (1 = cover). Never shows an edge. */
export const Pan: React.FC<{name: string; w: number; h: number; from: View; to: View; dur: number; delay?: number}> = ({
  name, w, h, from, to, dur, delay = 0,
}) => {
  const f = useCurrentFrame();
  const [iw, ih] = IMG[name];
  const p = interpolate(f, [delay, delay + dur], [0, 1], {...clamp, easing: easeInOut});
  const cx = from.cx + (to.cx - from.cx) * p;
  const cy = from.cy + (to.cy - from.cy) * p;
  const z = from.z + (to.z - from.z) * p;
  const k = Math.max(w / iw, h / ih) * z;
  const dw = iw * k, dh = ih * k;
  const left = Math.min(0, Math.max(w - dw, w / 2 - cx * dw));
  const top = Math.min(0, Math.max(h - dh, h / 2 - cy * dh));
  return <Img src={staticFile(`taara/${name}.png`)} style={{position: 'absolute', left, top, width: dw, height: dh}} />;
};

/** Stock footage clip, cover-fit with a slow push (Mixkit, free licence). */
export const Stock: React.FC<{name: string; push?: number; ox?: string; filter?: string}> = ({name, push = 0.08, ox = '50% 50%', filter}) => {
  const f = useCurrentFrame();
  const s = 1.02 + interpolate(f, [0, 90], [0, push], clamp);
  return (
    <OffthreadVideo
      src={staticFile(`stock/${name}.mp4`)}
      muted
      style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${s})`, transformOrigin: ox, filter}}
    />
  );
};

/** A floating real-UI cut-out (KPI card etc.) with soft shadow + rack-focus entrance. */
export const Float: React.FC<{
  name: string; x: number; y: number; w: number; at?: number; rot?: number; radius?: number; from?: {x?: number; y?: number; s?: number};
  style?: React.CSSProperties;
}> = ({name, x, y, w, at = 0, rot = 0, radius = 26, from = {}, style}) => {
  const f = useCurrentFrame();
  const [iw, ih] = IMG[name];
  const h = (w * ih) / iw;
  const p = interpolate(f, [at, at + 10], [0, 1], {...clamp, easing: easeOut});
  const bob = Math.sin((f - at) / 14) * 4;
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y + bob, width: w, height: h, borderRadius: radius, overflow: 'hidden',
        opacity: interpolate(p, [0, 0.5], [0, 1], clamp), filter: `blur(${(1 - p) * 14}px)`,
        transform: `translate(${(1 - p) * (from.x ?? 0)}px, ${(1 - p) * (from.y ?? 60)}px) scale(${(from.s ?? 0.86) + (1 - (from.s ?? 0.86)) * p}) rotate(${rot}deg)`,
        boxShadow: '0 34px 70px rgba(30,15,5,0.42), 0 10px 20px rgba(30,15,5,0.25), 0 0 0 1px rgba(20,36,30,0.06)',
        background: '#fff', ...style,
      }}
    >
      <Img src={staticFile(`taara/${name}.png`)} style={{width: '100%', height: '100%'}} />
    </div>
  );
};

/** Browser chrome around a real screen capture (shows it is the live product at taaraerp.com). */
export const Browser: React.FC<{w: number; h: number; url: string; children: React.ReactNode}> = ({w, h, url, children}) => (
  <div style={{width: w, height: h, borderRadius: 30, overflow: 'hidden', background: '#fff', position: 'relative'}}>
    <div style={{height: 64, background: '#F1F0EA', display: 'flex', alignItems: 'center', gap: 12, padding: '0 24px', borderBottom: '1px solid #E3E1D8'}}>
      {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <span key={c} style={{width: 16, height: 16, borderRadius: 8, background: c}} />)}
      <div style={{marginLeft: 18, flex: 1, height: 38, borderRadius: 19, background: '#fff', display: 'flex', alignItems: 'center', padding: '0 18px', gap: 10,
        fontFamily: SANS, fontWeight: 600, fontSize: 22, color: '#55605A'}}>
        <span style={{fontSize: 18}}>🔒</span>{url}
      </div>
    </div>
    <div style={{position: 'absolute', left: 0, top: 64, width: w, height: h - 64, overflow: 'hidden'}}>{children}</div>
  </div>
);

/** Orange focus ring that draws itself around a UI element (premium "explainer" highlight). */
export const Ring: React.FC<{x: number; y: number; w: number; h: number; at: number; radius?: number; color?: string}> = ({
  x, y, w, h, at, radius = 18, color = C.orange,
}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + 9], [0, 1], {...clamp, easing: easeOut});
  if (p <= 0) return null;
  const per = 2 * (w + h);
  return (
    <svg style={{position: 'absolute', left: x - 8, top: y - 8, overflow: 'visible'}} width={w + 16} height={h + 16}>
      <rect x={8} y={8} width={w} height={h} rx={radius} fill={`rgba(243,120,12,${0.12 * p})`} />
      <rect x={8} y={8} width={w} height={h} rx={radius} fill="none" stroke={color} strokeWidth={6} strokeLinecap="round"
        strokeDasharray={`${per * p} ${per}`} style={{filter: 'drop-shadow(0 0 10px rgba(243,120,12,0.7))'}} />
    </svg>
  );
};

/** macOS-style pointer that glides to a target and taps (ripple). */
export const Cursor: React.FC<{path: [number, number][]; at: number; dur: number; tap?: boolean}> = ({path, at, dur, tap = true}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + dur], [0, 1], {...clamp, easing: easeInOut});
  const [x0, y0] = path[0];
  const [x1, y1] = path[path.length - 1];
  const x = x0 + (x1 - x0) * p, y = y0 + (y1 - y0) * p;
  const tf = f - (at + dur);
  const press = tap && tf >= 0 && tf < 6 ? 0.85 : 1;
  const rp = interpolate(tf, [0, 12], [0, 1], clamp);
  return (
    <>
      {tap && tf >= 0 && tf < 14 ? (
        <div style={{position: 'absolute', left: x1 - 40 * rp - 10, top: y1 - 40 * rp - 10, width: 80 * rp + 20, height: 80 * rp + 20, borderRadius: '50%',
          border: `4px solid rgba(243,120,12,${1 - rp})`, background: `rgba(243,120,12,${0.18 * (1 - rp)})`}} />
      ) : null}
      <svg width={54} height={66} viewBox="0 0 18 22" style={{position: 'absolute', left: x - 6, top: y - 4, transform: `scale(${press})`, transformOrigin: '6px 4px',
        filter: 'drop-shadow(0 6px 8px rgba(0,0,0,0.35))', opacity: interpolate(f, [at - 4, at], [0, 1], clamp)}}>
        <path d="M2 1 L2 17 L6.2 13.2 L9 20 L11.6 18.9 L8.9 12.3 L14.5 12.3 Z" fill="#111" stroke="#fff" strokeWidth={1.4} strokeLinejoin="round" />
      </svg>
    </>
  );
};

/** fade+blur-in wrapper */
export const FocusIn: React.FC<{at?: number; children: React.ReactNode; o?: Parameters<typeof focusIn>[2]; style?: React.CSSProperties}> = ({at = 0, children, o, style}) => {
  const f = useCurrentFrame();
  return <div style={{...focusIn(f, at, o), ...style}}>{children}</div>;
};
