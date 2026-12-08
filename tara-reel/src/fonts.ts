import {continueRender, delayRender} from 'remotion';
import {FONT_CSS} from './fontCss';

let started = false;
export const loadFonts = () => {
  if (started || typeof document === 'undefined') return;
  started = true;
  const style = document.createElement('style');
  style.textContent = FONT_CSS;
  document.head.appendChild(style);
  const handle = delayRender('fonts', {timeoutInMilliseconds: 60000});
  let done = false;
  const finish = () => {
    if (!done) {
      done = true;
      continueRender(handle);
    }
  };
  const fams = ['900 40px Inter', '800 40px Inter', '700 40px Inter', '600 40px Inter', '500 40px Inter', '40px "Instrument Serif"', 'italic 40px "Instrument Serif"'];
  Promise.all(fams.map((f) => document.fonts.load(f))).then(finish, finish);
  setTimeout(finish, 4000); // data-URI fonts decode in ms; never block a frame on them
};

export const SANS = 'Inter, sans-serif';
export const SERIF = '"Instrument Serif", serif';
