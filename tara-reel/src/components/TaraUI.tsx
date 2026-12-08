import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {clamp, easeOut, focusIn, prog} from '../anim';
import {SANS} from '../fonts';
import {C} from '../theme';

export const inr = (n: number) => '₹' + Math.round(n).toLocaleString('en-IN');

export const TaraLogo: React.FC<{size?: number; dark?: boolean}> = ({size = 120, dark}) => (
  <div style={{display: 'flex', alignItems: 'flex-end', fontFamily: SANS, lineHeight: 1}}>
    <span style={{fontWeight: 800, fontSize: size, letterSpacing: '-0.06em', color: C.taraGreen}}>ta</span>
    <span style={{fontWeight: 800, fontSize: size, letterSpacing: '-0.06em', color: C.taraBlue}}>ra</span>
    <span style={{fontWeight: 800, fontSize: size * 0.34, marginLeft: size * 0.06, marginBottom: size * 0.1, color: dark ? '#fff' : '#111'}}>ERP</span>
  </div>
);

const Pill: React.FC<{color: string; children: React.ReactNode}> = ({color, children}) => (
  <span style={{padding: '6px 14px', borderRadius: 999, background: color + '22', color, fontWeight: 700, fontSize: 22}}>{children}</span>
);

/** App chrome used inside cards. */
export const AppFrame: React.FC<{title: string; children: React.ReactNode; tab?: string}> = ({title, children, tab = 'This Month'}) => (
  <div style={{position: 'absolute', inset: 0, background: '#F6F7FB', fontFamily: SANS, color: '#16181D'}}>
    <div style={{height: 104, background: '#fff', display: 'flex', alignItems: 'center', padding: '0 34px', justifyContent: 'space-between', borderBottom: '1px solid #E8EAF0'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
        <TaraLogo size={50} />
        <span style={{width: 2, height: 34, background: '#E1E4EA'}} />
        <span style={{fontWeight: 700, fontSize: 30}}>{title}</span>
      </div>
      <span style={{padding: '10px 18px', borderRadius: 12, background: '#EEF6FF', color: C.taraBlue, fontWeight: 700, fontSize: 22}}>{tab}</span>
    </div>
    <div style={{position: 'absolute', top: 104, left: 0, right: 0, bottom: 0, padding: 30}}>{children}</div>
  </div>
);

export const Kpi: React.FC<{label: string; value: number; color: string; start: number; icon: string; money?: boolean; big?: boolean}> = ({
  label, value, color, start, icon, money = true, big,
}) => {
  const f = useCurrentFrame();
  const p = prog(f, start + 3, 26);
  const v = value * p;
  return (
    <div style={{...focusIn(f, start, {y: 30, blur: 10}), background: '#fff', borderRadius: 26, padding: big ? '34px 36px' : '26px 30px', boxShadow: '0 10px 30px rgba(20,30,60,0.08)', border: '1px solid #EEF0F4'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
        <span style={{width: 50, height: 50, borderRadius: 14, background: color + '1F', color, display: 'grid', placeItems: 'center', fontSize: 28, fontWeight: 800}}>{icon}</span>
        <span style={{fontSize: 26, fontWeight: 600, color: '#5B6170'}}>{label}</span>
      </div>
      <div style={{marginTop: 14, fontSize: big ? 86 : 62, fontWeight: 800, letterSpacing: '-0.04em', color: '#111', fontVariantNumeric: 'tabular-nums'}}>
        {money ? inr(v) : Math.round(v).toLocaleString('en-IN')}
      </div>
      <div style={{marginTop: 14, height: 10, borderRadius: 10, background: '#EEF0F4', overflow: 'hidden'}}>
        <div style={{height: '100%', width: `${p * 100}%`, background: color, borderRadius: 10}} />
      </div>
    </div>
  );
};

const STUDENTS: [string, string, number, 'Due' | 'Overdue'][] = [
  ['Aarav Reddy', 'Class 8-B', 12500, 'Overdue'],
  ['Sai Charan', 'Class 6-A', 8400, 'Due'],
  ['Harika P', 'Class 10-C', 15750, 'Overdue'],
  ['Meghana K', 'Class 9-A', 6200, 'Due'],
  ['Rohit Varma', 'Class 7-B', 9800, 'Due'],
];
const hues = ['#F59E0B', '#0098DB', '#76C04D', '#E5487D', '#7C5CFF'];

export const DuesList: React.FC<{start: number; rows?: number}> = ({start, rows = 5}) => {
  const f = useCurrentFrame();
  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: 16}}>
      {STUDENTS.slice(0, rows).map(([n, c, amt, st], i) => (
        <div key={n} style={{...focusIn(f, start + i * 4, {x: 60, y: 0, blur: 10, scale: 1}), display: 'flex', alignItems: 'center', gap: 20, background: '#fff', borderRadius: 22, padding: '20px 24px', boxShadow: '0 6px 18px rgba(20,30,60,0.06)'}}>
          <span style={{width: 62, height: 62, borderRadius: 31, background: hues[i] + '26', color: hues[i], display: 'grid', placeItems: 'center', fontWeight: 800, fontSize: 26}}>
            {n.split(' ').map((x) => x[0]).join('')}
          </span>
          <div style={{flex: 1}}>
            <div style={{fontWeight: 700, fontSize: 30}}>{n}</div>
            <div style={{fontWeight: 500, fontSize: 22, color: '#7A8090'}}>{c}</div>
          </div>
          <div style={{textAlign: 'right'}}>
            <div style={{fontWeight: 800, fontSize: 30, fontVariantNumeric: 'tabular-nums'}}>{inr(amt)}</div>
            <Pill color={st === 'Overdue' ? C.red : '#E08A00'}>{st}</Pill>
          </div>
        </div>
      ))}
    </div>
  );
};

const CLASSES: [string, number][] = [
  ['Class 6', 42000], ['Class 7', 58000], ['Class 8', 96500], ['Class 9', 61000], ['Class 10', 73500],
];

export const ClassBars: React.FC<{start: number}> = ({start}) => {
  const f = useCurrentFrame();
  const max = 96500;
  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: 26}}>
      {CLASSES.map(([c, v], i) => {
        const p = prog(f, start + 4 + i * 3, 22);
        const top = v === max;
        return (
          <div key={c} style={{...focusIn(f, start + i * 3, {y: 14, blur: 8, scale: 1})}}>
            <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 28, fontWeight: 700, marginBottom: 10, color: top ? C.orangeBot : '#2A2E36'}}>
              <span>{c}{top ? '  ▲ highest' : ''}</span>
              <span style={{fontVariantNumeric: 'tabular-nums'}}>{inr(v * p)}</span>
            </div>
            <div style={{height: 34, borderRadius: 12, background: '#ECEEF3', overflow: 'hidden'}}>
              <div style={{height: '100%', width: `${(v / max) * 100 * p}%`, borderRadius: 12, background: top ? `linear-gradient(90deg, ${C.orangeTop}, ${C.orangeBot})` : `linear-gradient(90deg, #7CC8F0, ${C.taraBlue})`}} />
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** Chat with the accounts team — the "ask every single time" pain. */
export const ChatAsk: React.FC<{start: number}> = ({start}) => {
  const f = useCurrentFrame();
  const msgs: [boolean, string, string][] = [
    [true, 'Ee month entha collect ayyindi?', '10:02'],
    [false, 'Checking sir… 10 mins', '10:09'],
    [true, 'Pending list pampandi', '11:40'],
    [false, 'Excel update chestunna…', '12:15'],
    [true, 'Class 8 dues entha?', '4:31'],
  ];
  return (
    <div style={{position: 'absolute', inset: 0, background: '#ECE5DD', fontFamily: SANS}}>
      <div style={{height: 120, background: '#1F2C34', display: 'flex', alignItems: 'center', gap: 20, padding: '0 30px', color: '#fff'}}>
        <span style={{width: 66, height: 66, borderRadius: 33, background: '#8696A0', display: 'grid', placeItems: 'center', fontWeight: 800, fontSize: 28}}>AT</span>
        <div>
          <div style={{fontWeight: 700, fontSize: 32}}>Accounts Team</div>
          <div style={{fontSize: 22, color: '#AEBAC1'}}>typing…</div>
        </div>
      </div>
      <div style={{padding: '30px 28px', display: 'flex', flexDirection: 'column', gap: 18}}>
        {msgs.map(([me, txt, tm], i) => {
          const s = start + i * 7;
          if (f < s) return null;
          const sc = interpolate(f, [s, s + 8], [0.6, 1], {...clamp, easing: easeOut});
          return (
            <div key={i} style={{alignSelf: me ? 'flex-end' : 'flex-start', maxWidth: '78%', transform: `scale(${sc})`, transformOrigin: me ? 'right bottom' : 'left bottom', opacity: interpolate(f, [s, s + 4], [0, 1], clamp),
              background: me ? '#D9FDD3' : '#fff', borderRadius: 22, padding: '18px 24px', fontSize: 32, fontWeight: 500, color: '#111', boxShadow: '0 2px 2px rgba(0,0,0,0.08)'}}>
              {txt}
              <span style={{fontSize: 20, color: '#667781', marginLeft: 16}}>{tm}{me ? ' ✓✓' : ''}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
