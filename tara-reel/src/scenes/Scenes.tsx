import React from 'react';
import {AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {clamp, easeOut, focusIn, prog} from '../anim';
import {SANS, SERIF} from '../fonts';
import {C} from '../theme';
import {Card, DarkStage, PeachStage, WarmStage} from '../components/Stages';
import {AppFrame, ChatAsk, ClassBars, DuesList, Kpi, TaraLogo, inr} from '../components/TaraUI';

export type Beat = {kind: string; start: number; end: number; [k: string]: any};

/* ---------- shared text treatments (taken from the reference) ---------- */
const OrangeText: React.FC<{children: React.ReactNode; size: number; at: number; weight?: number; gold?: boolean}> = ({children, size, at, weight = 800, gold}) => {
  const f = useCurrentFrame();
  const e = focusIn(f, at, {dur: 8, blur: 18, y: 18, scale: 1.08});
  return (
    <div style={{opacity: e.opacity, transform: e.transform}}>
      <div
        style={{
          filter: `${e.filter} drop-shadow(0 4px 6px rgba(90,40,0,0.25))`,
          fontFamily: SANS, fontWeight: weight, fontSize: size, letterSpacing: '-0.045em', lineHeight: 1,
          backgroundImage: gold ? 'linear-gradient(180deg,#FFE15A,#F2B705 55%,#D98B00)' : 'linear-gradient(180deg,#F08A2A,#D2600F)',
          WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', whiteSpace: 'nowrap', paddingBottom: 8,
        }}
      >
        {children}
      </div>
    </div>
  );
};

/** Serif + heavy two-tone word stack used on the dark cards (ref: "oka / pedda / mistake", "90% / mandi"). */
const DarkStack: React.FC<{serif: string; big: string; sub?: string; at: number; y?: number}> = ({serif, big, sub, at, y = 1090}) => {
  const f = useCurrentFrame();
  const eb = focusIn(f, at + 5, {dur: 8, blur: 22, y: 20, scale: 1.1});
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: y, display: 'flex', flexDirection: 'column', alignItems: 'flex-start'}}>
      <div style={{...focusIn(f, at, {dur: 7, blur: 14}), fontFamily: SERIF, fontSize: 88, color: '#fff', lineHeight: 0.95, textShadow: '0 4px 20px rgba(0,0,0,0.6)'}}>{serif}</div>
      <div style={{opacity: eb.opacity, transform: eb.transform, marginTop: -6}}>
        <div style={{filter: `${eb.filter} drop-shadow(0 8px 18px rgba(0,0,0,0.55))`, fontFamily: SANS, fontWeight: 900, fontSize: big.length > 9 ? 120 : 150, letterSpacing: '-0.06em', lineHeight: 0.95,
          backgroundImage: 'linear-gradient(100deg,#FFFFFF 0%,#F1EEF5 38%,#FFB867 62%,#F3780C 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', paddingBottom: 10, whiteSpace: 'nowrap'}}>
          {big}
        </div>
      </div>
      {sub ? <div style={{...focusIn(f, at + 11, {dur: 7, blur: 12}), fontFamily: SANS, fontWeight: 800, fontSize: 62, letterSpacing: '-0.04em', color: '#fff', marginTop: -4, textShadow: '0 4px 16px rgba(0,0,0,0.6)', whiteSpace: 'nowrap'}}>{sub}</div> : null}
    </div>
  );
};

/** Rounded dark card that pops in (scale+blur) and keeps a slow push, like the reference's stock clips. */
const DarkCard: React.FC<{children: React.ReactNode; y?: number; h?: number}> = ({children, y = 230, h = 1330}) => {
  const f = useCurrentFrame();
  const e = focusIn(f, 0, {dur: 8, blur: 20, y: 0, scale: 0.9});
  const push = interpolate(f, [0, 60], [1, 1.04], clamp);
  return (
    <div style={{opacity: e.opacity, filter: e.filter, transform: `${e.transform} scale(${push})`, position: 'absolute', inset: 0}}>
      <Card w={960} h={h} y={y} radius={46} style={{boxShadow: '0 0 0 1px rgba(255,255,255,0.06)'}}>
        {children}
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0) 38%, rgba(8,8,12,0.78) 62%, rgba(4,4,6,0.96) 100%)'}} />
      </Card>
    </div>
  );
};

/* ---------------- scenes ---------------- */

const WarmScreen: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const e = focusIn(f, 0, {dur: 9, blur: 24, y: 0, scale: 0.82});
  return (
    <AbsoluteFill>
      <WarmStage seed={1} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 560, display: 'flex', justifyContent: 'center'}}>
        <OrangeText size={84} at={4}>{b.above}</OrangeText>
      </div>
      <div style={{opacity: e.opacity, filter: e.filter, transform: e.transform, position: 'absolute', inset: 0}}>
        <Card w={900} h={410} y={700} radius={30}>
          <AppFrame title="Fees">
            <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 22}}>
              <Kpi label="Collected" value={1248500} color={C.taraGreen} icon="₹" start={6} />
              <Kpi label="Pending" value={326000} color={C.orange} icon="!" start={9} />
            </div>
          </AppFrame>
        </Card>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1160, display: 'flex', justifyContent: 'center'}}>
        <OrangeText size={128} weight={900} at={12}>{b.below}</OrangeText>
      </div>
    </AbsoluteFill>
  );
};

const FeesReveal: React.FC = () => {
  const f = useCurrentFrame();
  const disc = interpolate(f, [0, 10], [0.4, 1], {...clamp, easing: easeOut});
  const e = focusIn(f, 2, {dur: 9, blur: 26, y: 0, scale: 1.35});
  return (
    <AbsoluteFill>
      <PeachStage />
      <div style={{position: 'absolute', left: 540 - 330, top: 640, width: 660, height: 660, borderRadius: '50%', transform: `scale(${disc})`, opacity: Math.min(1, disc * 1.6),
        background: 'radial-gradient(circle at 35% 30%, #FFB25E 0%, #F57C1F 55%, #E0620E 100%)', boxShadow: '0 40px 80px rgba(200,90,10,0.35)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 500, display: 'flex', justifyContent: 'center'}}>
        <OrangeText size={72} at={0} weight={700}>ade…</OrangeText>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 760, display: 'flex', justifyContent: 'center', ...e}}>
        <div style={{width: 400, height: 470, background: '#fff', borderRadius: 34, transform: 'rotate(-6deg)', boxShadow: '0 30px 60px rgba(120,50,0,0.35)', padding: 36, fontFamily: SANS}}>
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}><TaraLogo size={44} /><span style={{fontSize: 22, color: '#8A8F9C', fontWeight: 600}}>FEE</span></div>
          <div style={{marginTop: 40, fontSize: 30, color: '#7A8090', fontWeight: 600}}>Term 2 · Class 8-B</div>
          <div style={{marginTop: 8, fontSize: 78, fontWeight: 900, letterSpacing: '-0.05em'}}>{inr(18500)}</div>
          <div style={{marginTop: 28, height: 14, borderRadius: 7, background: '#EEF0F4'}}><div style={{width: '64%', height: '100%', borderRadius: 7, background: C.taraGreen}} /></div>
          <div style={{marginTop: 18, display: 'flex', justifyContent: 'space-between', fontSize: 24, fontWeight: 700}}><span style={{color: C.taraGreen}}>Paid 64%</span><span style={{color: C.orangeBot}}>Due {inr(6660)}</span></div>
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1360, display: 'flex', justifyContent: 'center'}}>
        <OrangeText size={210} weight={900} at={3} gold>Fees</OrangeText>
      </div>
    </AbsoluteFill>
  );
};

/** Speaker shrinks into a tilted black & white card on black (ref 26.17–27.67). */
const BW: React.FC<{b: Beat; srcFrom: number}> = ({b, srcFrom}) => {
  const f = useCurrentFrame();
  const p = prog(f, 0, 7);
  const sc = interpolate(p, [0, 1], [1, 0.8]);
  const rot = interpolate(p, [0, 1], [0, -3.2]);
  const sat = interpolate(p, [0, 1], [1, 0]);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <div style={{position: 'absolute', inset: 0, transform: `scale(${sc}) rotate(${rot}deg)`, borderRadius: 40 * p, overflow: 'hidden', filter: `grayscale(${1 - sat}) contrast(1.15) brightness(0.95)`, boxShadow: '0 40px 90px rgba(0,0,0,0.6)'}}>
        <OffthreadVideo src={staticFile('raw/speaker.mp4')} startFrom={srcFrom} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(1.12)', transformOrigin: '510px 880px'}} />
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg,rgba(0,0,0,0) 50%,rgba(0,0,0,0.75) 100%)'}} />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1240, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: 'rotate(-3.2deg)'}}>
        <div style={{...focusIn(f, 3, {blur: 14}), fontFamily: SERIF, fontStyle: 'italic', fontSize: 96, color: '#fff', textShadow: '0 4px 20px rgba(0,0,0,0.7)'}}>{b.line}</div>
        <div style={{...focusIn(f, 10, {blur: 24, scale: 1.2}), fontFamily: SANS, fontWeight: 900, fontSize: 190, letterSpacing: '-0.06em', color: '#fff', lineHeight: 0.9, textShadow: '0 10px 30px rgba(0,0,0,0.7)'}}>{b.big}</div>
      </div>
    </AbsoluteFill>
  );
};

const KpiBeat: React.FC<{b: Beat; which: 'collected' | 'pending'}> = ({b, which}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkCard>
      <AppFrame title="Fees Dashboard">
        <div style={{display: 'flex', flexDirection: 'column', gap: 24}}>
          {which === 'collected' ? (
            <>
              <Kpi big label="Collected · This Month" value={1248500} color={C.taraGreen} icon="₹" start={3} />
              <Kpi label="Receipts today" value={86} money={false} color={C.taraBlue} icon="#" start={8} />
            </>
          ) : (
            <>
              <Kpi big label="Pending · This Month" value={326000} color={C.orange} icon="!" start={3} />
              <Kpi label="Students with dues" value={148} money={false} color={C.red} icon="●" start={8} />
            </>
          )}
        </div>
      </AppFrame>
    </DarkCard>
    <DarkStack serif={b.serif} big={b.big} at={5} y={1040} />
  </AbsoluteFill>
);

const DuesBeat: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkCard>
      <AppFrame title="Due List" tab="Overdue first">
        <DuesList start={2} />
      </AppFrame>
    </DarkCard>
    <DarkStack serif={b.serif} big={b.big} at={4} y={1080} />
  </AbsoluteFill>
);

const ClassBeat: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkCard>
      <AppFrame title="Class-wise Pending">
        <ClassBars start={2} />
      </AppFrame>
    </DarkCard>
    <DarkStack serif={b.serif} big={b.big} sub={b.sub} at={5} y={1010} />
  </AbsoluteFill>
);

const ChatBeat: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkCard>
      <ChatAsk start={2} />
    </DarkCard>
    <DarkStack serif={b.serif} big={b.big} sub={b.sub} at={22} y={1060} />
  </AbsoluteFill>
);

const LogoBeat: React.FC = () => {
  const f = useCurrentFrame();
  const e = focusIn(f, 6, {dur: 10, blur: 30, y: 0, scale: 1.25});
  const ring = prog(f, 4, 20);
  return (
    <AbsoluteFill>
      <WarmStage seed={3} tone="tan" />
      <div style={{position: 'absolute', left: 0, right: 0, top: 620, display: 'flex', justifyContent: 'center'}}>
        <OrangeText size={96} at={0}>anduke</OrangeText>
      </div>
      <div style={{position: 'absolute', left: 140, top: 760, width: 800, height: 420, borderRadius: 48, background: 'rgba(255,255,255,0.92)', boxShadow: `0 30px 80px rgba(90,40,0,0.3), 0 0 0 ${10 * (1 - ring)}px rgba(255,255,255,${0.5 * (1 - ring)})`,
        display: 'grid', placeItems: 'center', ...e}}>
        <TaraLogo size={200} />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1240, display: 'flex', justifyContent: 'center'}}>
        <OrangeText size={110} weight={900} at={14}>Tara lo</OrangeText>
      </div>
    </AbsoluteFill>
  );
};

const DashboardBeat: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const e = focusIn(f, 0, {dur: 9, blur: 24, y: 0, scale: 0.84});
  return (
    <AbsoluteFill>
      <WarmStage seed={5} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 250, display: 'flex', justifyContent: 'center'}}>
        <OrangeText size={84} at={3}>clear picture</OrangeText>
      </div>
      <div style={{opacity: e.opacity, filter: e.filter, transform: e.transform, position: 'absolute', inset: 0}}>
        <Card w={940} h={1010} y={370} radius={34}>
          <AppFrame title="Fees Overview">
            <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 26}}>
              <Kpi label="Collected" value={1248500} color={C.taraGreen} icon="₹" start={3} />
              <Kpi label="Pending" value={326000} color={C.orange} icon="!" start={6} />
            </div>
            <ClassBars start={8} />
          </AppFrame>
        </Card>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1410, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <OrangeText size={78} at={10}>{b.above}</OrangeText>
        <OrangeText size={128} weight={900} at={14}>{b.below}</OrangeText>
      </div>
    </AbsoluteFill>
  );
};

const MoneyStand: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <DarkStage />
    <DarkCard>
      <AppFrame title="Live Collection" tab="Today · Live">
        <Kpi big label="Total Fee Value" value={1574500} color={C.taraBlue} icon="₹" start={2} />
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginTop: 22}}>
          <Kpi label="In bank" value={1248500} color={C.taraGreen} icon="✓" start={6} />
          <Kpi label="Still out" value={326000} color={C.orange} icon="…" start={9} />
        </div>
      </AppFrame>
    </DarkCard>
    <DarkStack serif={b.serif} big={b.big} sub={b.sub} at={5} y={1070} />
  </AbsoluteFill>
);

const NextVideo: React.FC = () => {
  const f = useCurrentFrame();
  const e = focusIn(f, 4, {dur: 9, blur: 22, y: 0, scale: 0.85});
  return (
    <AbsoluteFill>
      <PeachStage />
      <div style={{position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', justifyContent: 'center'}}>
        <OrangeText size={76} at={0} weight={700}>next video lo</OrangeText>
      </div>
      <div style={{position: 'absolute', left: 540 - 320, top: 560, width: 640, height: 640, borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #FFB25E 0%, #F57C1F 55%, #E0620E 100%)', ...focusIn(f, 0, {dur: 8, blur: 10, y: 0, scale: 0.6})}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 660, display: 'flex', justifyContent: 'center', ...e}}>
        <div style={{width: 380, height: 460, background: '#fff', borderRadius: 30, transform: 'rotate(5deg)', padding: 34, boxShadow: '0 30px 60px rgba(120,50,0,0.35)', fontFamily: SANS}}>
          <div style={{fontWeight: 800, fontSize: 36}}>Exam Results</div>
          <div style={{fontSize: 22, color: '#8A8F9C', fontWeight: 600, marginTop: 4}}>Class 10 · Term 2</div>
          {[['Maths', 92], ['Science', 88], ['English', 95], ['Social', 81]].map(([s, m], i) => (
            <div key={s as string} style={{display: 'flex', justifyContent: 'space-between', marginTop: 22, fontSize: 28, fontWeight: 600, ...focusIn(f, 8 + i * 3, {x: 30, y: 0, blur: 8, scale: 1})}}>
              <span>{s}</span><span style={{fontWeight: 800, color: C.taraBlue}}>{m}</span>
            </div>
          ))}
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1300, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <OrangeText size={112} weight={900} at={8}>exams tarvata</OrangeText>
        <OrangeText size={70} at={14} weight={700}>vache headache</OrangeText>
      </div>
    </AbsoluteFill>
  );
};

export const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <WarmStage seed={7} />
      <div style={{position: 'absolute', left: 140, top: 700, width: 800, height: 380, borderRadius: 48, background: 'rgba(255,255,255,0.94)', display: 'grid', placeItems: 'center', boxShadow: '0 30px 80px rgba(90,40,0,0.3)', ...focusIn(f, 0, {dur: 10, blur: 28, y: 0, scale: 1.2})}}>
        <TaraLogo size={190} />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1150, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <OrangeText size={64} at={8} weight={700}>fees · dues · reports</OrangeText>
        <OrangeText size={104} at={13} weight={900}>taraerp.com</OrangeText>
      </div>
    </AbsoluteFill>
  );
};

export const Scene: React.FC<{b: Beat; srcFrom: number}> = ({b, srcFrom}) => {
  switch (b.kind) {
    case 'warmScreen': return <WarmScreen b={b} />;
    case 'feesReveal': return <FeesReveal />;
    case 'bw': return <BW b={b} srcFrom={srcFrom} />;
    case 'kpiCollected': return <KpiBeat b={b} which="collected" />;
    case 'kpiPending': return <KpiBeat b={b} which="pending" />;
    case 'dues': return <DuesBeat b={b} />;
    case 'classBars': return <ClassBeat b={b} />;
    case 'chat': return <ChatBeat b={b} />;
    case 'logo': return <LogoBeat />;
    case 'dashboard': return <DashboardBeat b={b} />;
    case 'moneyStand': return <MoneyStand b={b} />;
    case 'nextVideo': return <NextVideo />;
    default: return null;
  }
};
