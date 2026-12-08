import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {clamp, easeInOut, easeOut, focusIn, prog} from '../anim';
import {SANS, SERIF} from '../fonts';
import {C, GRAD} from '../theme';
import {DarkStage, PeachStage, WarmStage} from '../components/Stages';
import {GradWord} from '../components/Captions';
import {Browser, Cursor, Float, FocusIn, IMG, Pan, Ring, Stock} from '../components/Media';

export type Beat = {kind: string; start: number; end: number; [k: string]: any};

/* ------------------------------------------------------------------ */
/* text treatments (reference: heavy sans keyword + light serif lead)  */
/* ------------------------------------------------------------------ */

/** Heavy keyword with horizontal gradient that rack-focuses in. */
const Key: React.FC<{text: string; size: number; at: number; grad?: string; top: number; align?: 'center' | 'left'; left?: number}> = ({
  text, size, at, grad = GRAD.og, top, align = 'center', left = 90,
}) => {
  const f = useCurrentFrame();
  const e = focusIn(f, at, {dur: 8, blur: 20, y: 20, scale: 1.1});
  return (
    <div style={{position: 'absolute', top, left: align === 'center' ? 0 : left, right: align === 'center' ? 0 : undefined,
      display: 'flex', justifyContent: align === 'center' ? 'center' : 'flex-start', opacity: e.opacity, transform: e.transform, filter: e.filter}}>
      <GradWord text={text} size={size} grad={grad} />
    </div>
  );
};

/** Text stack overlaid INSIDE a dark media card, like the reference ("90% / mandi", "oka / pedda / mistake"). */
const CardText: React.FC<{serif?: string; big: string; sub?: string; at?: number; bottom?: number; bigSize?: number}> = ({
  serif, big, sub, at = 4, bottom = 120, bigSize,
}) => {
  const f = useCurrentFrame();
  const eb = focusIn(f, at + 5, {dur: 8, blur: 22, y: 20, scale: 1.1});
  return (
    <div style={{position: 'absolute', left: 60, right: 40, bottom, display: 'flex', flexDirection: 'column', alignItems: 'flex-start'}}>
      {serif ? (
        <div style={{...focusIn(f, at, {dur: 7, blur: 14}), fontFamily: SERIF, fontSize: 92, color: '#fff', lineHeight: 0.95, letterSpacing: '-0.02em',
          textShadow: '0 4px 20px rgba(0,0,0,0.6)'}}>{serif}</div>
      ) : null}
      <div style={{opacity: eb.opacity, transform: eb.transform, filter: eb.filter, marginTop: -4}}>
        <GradWord text={big} size={bigSize ?? (big.length > 9 ? 128 : 156)} grad={GRAD.wo} weight={900}
          style={{letterSpacing: '-0.055em', filter: 'drop-shadow(0 6px 3px rgba(0,0,0,0.45)) drop-shadow(0 4px 18px rgba(0,0,0,0.45))'}} />
      </div>
      {sub ? (
        <div style={{...focusIn(f, at + 11, {dur: 7, blur: 12}), fontFamily: SANS, fontWeight: 800, fontSize: 60, letterSpacing: '-0.04em', color: '#fff',
          marginTop: -6, textShadow: '0 4px 3px rgba(0,0,0,0.4), 0 4px 16px rgba(0,0,0,0.6)', whiteSpace: 'nowrap'}}>{sub}</div>
      ) : null}
    </div>
  );
};

/** The reference's black-background rounded media card (pops in with blur, keeps a slow push). */
const DarkFrame: React.FC<{children: React.ReactNode; shade?: number; bg?: string; strong?: boolean}> = ({children, shade = 1, bg = '#111', strong}) => {
  const f = useCurrentFrame();
  const e = focusIn(f, 0, {dur: 8, blur: 22, y: 0, scale: 0.88});
  const push = interpolate(f, [0, 75], [1, 1.035], clamp);
  return (
    <div style={{position: 'absolute', inset: 0, opacity: e.opacity, filter: e.filter, transform: `${e.transform} scale(${push})`}}>
      <div style={{position: 'absolute', left: 45, top: 390, width: 990, height: 1130, borderRadius: 46, overflow: 'hidden', background: bg,
        boxShadow: '0 0 0 1px rgba(255,255,255,0.07), 0 40px 90px rgba(0,0,0,0.6)'}}>
        {children}
        {/* bottom shade so the overlaid text always reads */}
        <div style={{position: 'absolute', inset: 0, opacity: shade,
          background: strong ? 'linear-gradient(180deg, rgba(0,0,0,0) 30%, rgba(5,5,8,0.8) 52%, rgba(3,3,5,0.97) 72%)' : 'linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(5,5,8,0.55) 62%, rgba(3,3,5,0.92) 100%)'}} />
        <div style={{position: 'absolute', inset: 0, borderRadius: 46, boxShadow: 'inset 0 0 60px rgba(0,0,0,0.45)'}} />
      </div>
    </div>
  );
};

/** card entrance used on the warm / peach paper stages */
const PopCard: React.FC<{children: React.ReactNode; x: number; y: number; w: number; h: number; radius?: number; at?: number; bg?: string}> = ({
  children, x, y, w, h, radius = 34, at = 0, bg = '#fff',
}) => {
  const f = useCurrentFrame();
  const e = focusIn(f, at, {dur: 9, blur: 24, y: 30, scale: 0.84});
  const push = interpolate(f, [at, at + 75], [1, 1.03], clamp);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: radius, overflow: 'hidden', background: bg,
      opacity: e.opacity, filter: e.filter, transform: `${e.transform} scale(${push})`,
      boxShadow: '0 36px 80px rgba(70,30,5,0.38), 0 10px 22px rgba(70,30,5,0.22)'}}>
      {children}
      <div style={{position: 'absolute', inset: 0, borderRadius: radius, boxShadow: 'inset 0 0 36px rgba(0,0,0,0.12)', pointerEvents: 'none'}} />
    </div>
  );
};

/** soft light sweep across a surface (premium "sheen") */
const Sheen: React.FC<{at: number; dur?: number}> = ({at, dur = 18}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + dur], [-0.4, 1.4], {...clamp, easing: easeInOut});
  if (f < at || f > at + dur) return null;
  return <div style={{position: 'absolute', inset: 0, background: `linear-gradient(105deg, transparent ${p * 100 - 18}%, rgba(255,255,255,0.75) ${p * 100}%, transparent ${p * 100 + 18}%)`, mixBlendMode: 'soft-light'}} />;
};

/* ------------------------------------------------------------------ */
/* scenes                                                              */
/* ------------------------------------------------------------------ */

/** HOOK 1 — "management ki ekkuva use chese oka screen": the real Taara admin desk in a browser. */
const ScreenHook: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <WarmStage seed={1} />
    <Key text="management ki" size={88} at={3} top={430} />
    <PopCard x={70} y={580} w={940} h={700} radius={30}>
      <Browser w={940} h={700} url="taaraerp.com/app/desk">
        <Pan name="desk_screen" w={940} h={636} from={{cx: 0.5, cy: 0.45, z: 1}} to={{cx: 0.6, cy: 0.33, z: 1.55}} dur={46} delay={6} />
      </Browser>
      <Sheen at={8} />
    </PopCard>
    <Key text={b.below} size={128} at={14} top={1330} />
  </AbsoluteFill>
);

/** HOOK 2 — "ade Fees": peach stage, orange disc, real KPI cut-outs (reference's product-on-disc beat). */
const FeesPeach: React.FC = () => {
  const f = useCurrentFrame();
  const d = focusIn(f, 0, {dur: 8, blur: 10, y: 0, scale: 0.7});
  return (
    <AbsoluteFill>
      <PeachStage />
      <div style={{position: 'absolute', left: 190, top: 470, width: 700, height: 700, borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #FFB570, #F47A1C 60%, #E2600A)',
        boxShadow: '0 30px 80px rgba(226,96,10,0.35)', ...d}} />
      <Float name="kpi_outstanding" x={250} y={560} w={600} at={2} rot={6} from={{y: -80, s: 0.8}} />
      <Float name="kpi_collected" x={200} y={790} w={680} at={5} rot={-4} from={{y: 90, s: 0.8}} />
      <Key text="ade..." size={70} at={0} top={330} />
      <Key text="Fees" size={230} at={6} top={1250} grad={GRAD.gold} />
    </AbsoluteFill>
  );
};

/** Emphasis — the reference's tilted black & white speaker card. */
const BW: React.FC<{b: Beat; srcFrom: number}> = ({b, srcFrom}) => {
  const f = useCurrentFrame();
  const p = prog(f, 0, 7);
  const sc = interpolate(p, [0, 1], [1, 0.8]);
  const rot = interpolate(p, [0, 1], [0, -3.2]);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <div style={{position: 'absolute', inset: 0, transform: `scale(${sc}) rotate(${rot}deg)`, borderRadius: 40 * p, overflow: 'hidden',
        filter: `grayscale(${p}) contrast(1.15) brightness(0.95)`, boxShadow: '0 40px 90px rgba(0,0,0,0.6)'}}>
        <OffthreadVideo src={staticFile('raw/speaker.mp4')} startFrom={srcFrom} muted
          style={{width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(1.12)', transformOrigin: '510px 880px'}} />
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg,rgba(0,0,0,0) 50%,rgba(0,0,0,0.75) 100%)'}} />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1230, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: 'rotate(-3.2deg)'}}>
        <div style={{...focusIn(f, 3, {blur: 14}), fontFamily: SERIF, fontStyle: 'italic', fontSize: 100, color: '#fff', textShadow: '0 4px 20px rgba(0,0,0,0.7)'}}>{b.line}</div>
        <div style={{...focusIn(f, 10, {blur: 24, scale: 1.2}), marginTop: -6}}>
          <GradWord text={b.big} size={200} grad={GRAD.wo} weight={900}
            style={{letterSpacing: '-0.06em', filter: 'drop-shadow(0 8px 4px rgba(0,0,0,0.5)) drop-shadow(0 6px 24px rgba(0,0,0,0.5))'}} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** "ee month entha collect?" — coins footage in the dark card + the real "Total Collected" card floating over it. */
const Collect: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkFrame>
      <Stock name="coins" ox="50% 40%" />
    </DarkFrame>
    <Float name="kpi_collected" x={380} y={300} w={620} at={9} rot={3} from={{x: 140, y: -20, s: 0.85}} />
    <div style={{position: 'absolute', left: 45, top: 390, width: 990, height: 1130}}>
      <CardText serif={b.serif} big={b.big} at={4} />
    </div>
  </AbsoluteFill>
);

/** "inka entha pending?" — real fee-settlement donut (Collected / Pending / Overdue). */
const Pending: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkFrame bg="#fff" strong>
      <div style={{position: 'absolute', left: 0, top: 30, width: 990, height: 700}}>
        <Pan name="fees_donut" w={990} h={700} from={{cx: 0.5, cy: 0.55, z: 1}} to={{cx: 0.62, cy: 0.62, z: 1.22}} dur={40} />
      </div>
    </DarkFrame>
    <Float name="kpi_outstanding" x={70} y={300} w={600} at={8} rot={-3} from={{x: -140, y: -20, s: 0.85}} />
    <div style={{position: 'absolute', left: 45, top: 390, width: 990, height: 1130}}>
      <CardText serif={b.serif} big={b.big} at={3} />
    </div>
  </AbsoluteFill>
);

/** "evariki due undi?" — the real "Dues to follow up" list; each overdue amount gets ringed. */
const Dues: React.FC<{b: Beat}> = ({b}) => {
  const k = 760 / 712;
  const ys = [176, 326, 474, 624, 772];
  return (
    <AbsoluteFill>
      <WarmStage seed={3} tone="tan" />
      <Key text={b.serif} size={92} at={2} top={250} />
      <PopCard x={160} y={380} w={760} h={912 * k} radius={30} bg="#FBFBF6">
        <Img src={staticFile('taara/desk_dues.png')} style={{width: 760, height: 912 * k}} />
        {ys.map((y, i) => (
          <Ring key={i} x={568 * k} y={(y - 26) * k} w={122 * k} h={52 * k} at={7 + i * 3} radius={14} />
        ))}
      </PopCard>
      <Key text={b.big} size={136} at={9} top={1420} />
    </AbsoluteFill>
  );
};

/** "ee class nunchi ekkuva pending undi?" — camera travels down the real fee ledger (class + status). */
const ClassLedger: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkFrame bg="#fff" strong>
      <Pan name="fees_table" w={990} h={1130} from={{cx: 0.36, cy: 0.12, z: 1.25}} to={{cx: 0.44, cy: 0.62, z: 1.25}} dur={56} />
    </DarkFrame>
    <div style={{position: 'absolute', left: 45, top: 390, width: 990, height: 1130}}>
      <CardText serif={b.serif} big={b.big} sub={b.sub} at={3} />
    </div>
  </AbsoluteFill>
);

/** "every single time" — stressed office worker (stock) in the dark card. */
const EveryTime: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkFrame>
      <Stock name="stress" filter="saturate(0.75) contrast(1.08)" push={0.1} />
    </DarkFrame>
    <div style={{position: 'absolute', left: 45, top: 390, width: 990, height: 1130}}>
      <CardText serif={b.serif} big={b.big} at={2} />
    </div>
  </AbsoluteFill>
);

const Bubble: React.FC<{text: string; at: number; side: 'l' | 'r'; y: number}> = ({text, at, side, y}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + 8], [0, 1], {...clamp, easing: easeOut});
  if (p <= 0) return null;
  return (
    <div style={{position: 'absolute', top: y, [side === 'l' ? 'left' : 'right']: 70, maxWidth: 680, padding: '22px 30px', borderRadius: 30,
      borderBottomLeftRadius: side === 'l' ? 8 : 30, borderBottomRightRadius: side === 'r' ? 8 : 30,
      background: side === 'l' ? '#fff' : '#DCF8C6', fontFamily: SANS, fontWeight: 600, fontSize: 38, color: '#1b1b1b', letterSpacing: '-0.02em',
      boxShadow: '0 18px 40px rgba(0,0,0,0.3)', opacity: p, transform: `translateY(${(1 - p) * 30}px) scale(${0.8 + 0.2 * p})`,
      transformOrigin: side === 'l' ? '0% 100%' : '100% 100%'}}>
      {text}
    </div>
  );
};

/** "accounts team ni adige situation rakoodadu" — accountant footage + the WhatsApp back-and-forth. */
const Accounts: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <WarmStage seed={5} />
    <Key text={b.serif} size={84} at={2} top={300} />
    <PopCard x={70} y={430} w={940} h={760} radius={34} bg="#222">
      <Stock name="accountant" push={0.1} />
      <Bubble text="Sir, ee month collection entha?" at={12} side="l" y={470} />
      <Bubble text="Checking sir… 10 mins ⏳" at={30} side="r" y={600} />
    </PopCard>
    <Key text={b.big} size={150} at={8} top={1240} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 1430, display: 'flex', justifyContent: 'center'}}>
      <FocusIn at={16} o={{blur: 12}}>
        <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 60, letterSpacing: '-0.04em', color: '#5A2A08'}}>{b.sub}</div>
      </FocusIn>
    </div>
  </AbsoluteFill>
);

/** "anduke Taara lo" — the real Taara ERP logo on a white card, with a light sheen. */
const LogoBeat: React.FC = () => {
  const f = useCurrentFrame();
  const m = interpolate(f, [2, 14], [0, 1], {...clamp, easing: easeOut});
  return (
    <AbsoluteFill>
      <WarmStage seed={4} />
      <Key text="anduke" size={92} at={0} top={500} />
      <PopCard x={110} y={660} w={860} h={340} radius={44} bg="#FBFBF6">
        <div style={{position: 'absolute', left: 90, top: 85, width: 680, height: 168}}>
          <Img src={staticFile('taara/logo.png')} style={{width: 680, height: 680 * 265 / 1075,
            clipPath: `inset(0 ${(1 - m) * 74}% 0 0)`, transform: `scale(${1.08 - 0.08 * m})`, transformOrigin: '20% 50%'}} />
        </div>
        <Sheen at={14} dur={16} />
      </PopCard>
      <Key text="Taara lo" size={156} at={8} top={1090} />
    </AbsoluteFill>
  );
};

/** "fees ni oka receipt la" — paper bills footage cropped into the orange disc (peach product stage). */
const Receipt: React.FC = () => {
  const f = useCurrentFrame();
  const d = focusIn(f, 0, {dur: 7, blur: 14, y: 0, scale: 0.75});
  return (
    <AbsoluteFill>
      <PeachStage />
      <Key text="fees ni oka" size={74} at={0} top={330} />
      <div style={{position: 'absolute', left: 170, top: 470, width: 740, height: 740, borderRadius: '50%', overflow: 'hidden',
        boxShadow: '0 0 0 22px #F47A1C, 0 30px 90px rgba(226,96,10,0.45)', ...d}}>
        <Stock name="bills" ox="45% 45%" />
      </div>
      <Key text="receipt la" size={150} at={4} top={1300} />
    </AbsoluteFill>
  );
};

/** "management ki oka clear picture la design chesamu" — real admin desk, camera glides to the dues KPI. */
const Dashboard: React.FC<{b: Beat}> = ({b}) => {
  // desk_screen view: cover k = 936/1800 = 0.52; KPI "Outstanding Fee Dues" card sits at ~ (1660..2040, 570..820)px
  return (
    <AbsoluteFill>
      <WarmStage seed={6} />
      <Key text={b.above} size={96} at={2} top={290} />
      <PopCard x={60} y={430} w={960} h={1000} radius={30}>
        <Browser w={960} h={1000} url="taaraerp.com/app/desk">
          <Pan name="desk_screen" w={960} h={936} from={{cx: 0.49, cy: 0.38, z: 1.0}} to={{cx: 0.5, cy: 0.46, z: 1.16}} dur={40} />
        </Browser>
        <Sheen at={6} />
      </PopCard>
      <Key text={b.below} size={120} at={10} top={1480} />
    </AbsoluteFill>
  );
};

/** "money ekkada stand avtundo" — real monthly collection vs outstanding trend, drawn left->right. */
const Trend: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const rv = interpolate(f, [4, 30], [0, 1], {...clamp, easing: easeInOut});
  const h = (990 * 712) / 2240;
  return (
    <AbsoluteFill>
      <DarkStage />
      <DarkFrame bg="#FBFBF6">
        <div style={{position: 'absolute', left: 0, top: 70, width: 990, height: h, clipPath: `inset(0 ${(1 - rv) * 100}% 0 0)`}}>
          <Img src={staticFile('taara/desk_trend.png')} style={{width: 990, height: h}} />
        </div>
        <div style={{position: 'absolute', left: 0, top: 70, width: 990, height: h, clipPath: 'inset(0 0 0 0)', opacity: 1 - rv}}>
          <Img src={staticFile('taara/desk_trend.png')} style={{width: 990, height: h, filter: 'grayscale(1) opacity(0.12)'}} />
        </div>
      </DarkFrame>
      <Float name="kpi_collected" x={80} y={830} w={440} at={10} from={{y: 50, s: 0.85}} />
      <Float name="kpi_outstanding" x={560} y={830} w={440} at={14} from={{y: 50, s: 0.85}} />
      <div style={{position: 'absolute', left: 45, top: 390, width: 990, height: 1130}}>
        <CardText serif={b.serif} big={b.big} sub={b.sub} at={6} bottom={90} />
      </div>
    </AbsoluteFill>
  );
};

/** "instant ga teliyali" — the real fee ledger, cursor taps "WhatsApp Reminder" on an overdue row. */
const Instant: React.FC<{b: Beat}> = ({b}) => {
  // fees_table5 (2240x774) cover-fit into 940x560 -> k = 0.7235, view starts 535px in (status + action columns)
  const k = 560 / 774, ox = -535;
  return (
    <AbsoluteFill>
      <PeachStage />
      <Key text={b.above} size={88} at={0} top={330} />
      <PopCard x={70} y={480} w={940} h={560} radius={30}>
        <Img src={staticFile('taara/fees_table5.png')} style={{position: 'absolute', left: ox, top: 0, width: 2240 * k, height: 560}} />
        <Ring x={1676 * k + ox} y={148 * k} w={308 * k} h={88 * k} at={14} radius={12} />
        <Cursor path={[[420, 470], [1830 * k + ox, 192 * k]]} at={3} dur={11} />
      </PopCard>
      <Key text={b.below} size={156} at={6} top={1130} grad={GRAD.gold} />
    </AbsoluteFill>
  );
};

/** "next video lo exams tarvata vache headache" — classroom exam footage. */
const NextVideo: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkFrame>
      <Stock name="classroom" push={0.1} />
    </DarkFrame>
    <div style={{position: 'absolute', left: 45, top: 390, width: 990, height: 1130}}>
      <CardText serif={b.serif} big={b.big} at={3} bigSize={140} />
    </div>
  </AbsoluteFill>
);

/** "Taara gurinchi" — the real taaraerp.com homepage. */
const SiteHero: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <WarmStage seed={8} />
    <Key text="taaraerp.com" size={74} at={0} top={420} />
    <PopCard x={60} y={560} w={960} h={680} radius={30}>
      <Browser w={960} h={680} url="taaraerp.com">
        <Pan name="site_top" w={960} h={616} from={{cx: 0.42, cy: 0.42, z: 1.1}} to={{cx: 0.36, cy: 0.42, z: 1.22}} dur={30} />
      </Browser>
    </PopCard>
    <Key text={b.big} size={130} at={4} top={1300} />
  </AbsoluteFill>
);

/** Closing card — real logo, real tagline + pricing from taaraerp.com. */
export const EndCard: React.FC = () => {
  return (
    <AbsoluteFill>
      <WarmStage seed={7} />
      <PopCard x={110} y={560} w={860} h={340} radius={44} bg="#FBFBF6">
        <div style={{position: 'absolute', left: 90, top: 85}}>
          <Img src={staticFile('taara/logo.png')} style={{width: 680, height: 680 * 265 / 1075}} />
        </div>
        <Sheen at={10} />
      </PopCard>
      <Key text="Complete School ERP" size={76} at={8} top={970} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1100, display: 'flex', justifyContent: 'center'}}>
        <FocusIn at={13} o={{blur: 14, y: 20, scale: 1.08}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '28px 52px', borderRadius: 26, background: C.tGreen, color: '#fff',
            fontFamily: SANS, fontWeight: 800, fontSize: 64, letterSpacing: '-0.03em', boxShadow: '0 24px 50px rgba(35,74,54,0.45)'}}>
            taaraerp.com <span style={{color: C.tGold}}>↗</span>
          </div>
        </FocusIn>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1290, display: 'flex', justifyContent: 'center'}}>
        <FocusIn at={18} o={{blur: 12}}>
          <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 64, color: '#5A2A08'}}>plans from ₹45,000 / year</div>
        </FocusIn>
      </div>
    </AbsoluteFill>
  );
};

export const Scene: React.FC<{b: Beat; srcFrom: number}> = ({b, srcFrom}) => {
  switch (b.kind) {
    case 'screenHook': return <ScreenHook b={b} />;
    case 'feesPeach': return <FeesPeach />;
    case 'bw': return <BW b={b} srcFrom={srcFrom} />;
    case 'collect': return <Collect b={b} />;
    case 'pending': return <Pending b={b} />;
    case 'dues': return <Dues b={b} />;
    case 'ledger': return <ClassLedger b={b} />;
    case 'everyTime': return <EveryTime b={b} />;
    case 'accounts': return <Accounts b={b} />;
    case 'logo': return <LogoBeat />;
    case 'receipt': return <Receipt />;
    case 'dashboard': return <Dashboard b={b} />;
    case 'trend': return <Trend b={b} />;
    case 'instant': return <Instant b={b} />;
    case 'nextVideo': return <NextVideo b={b} />;
    case 'siteHero': return <SiteHero b={b} />;
    default: return null;
  }
};

export {IMG};
