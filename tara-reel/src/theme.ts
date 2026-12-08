// Palette lifted from the reference reel (sampled at 12 fps) + Taara ERP brand colours (taaraerp.com).
export const C = {
  orange: '#F3780C', // caption keyword (sampled 243,117,7)
  orangeDeep: '#E2560A',
  gold: '#F6C21C',
  cream: '#F6E6D8', // warm b-roll paper
  brown: '#8A4E1C', // vignette / arcs
  peach: '#FBE3D2',
  ink: '#121016',
  white: '#FFFFFF',
  // taaraerp.com
  tGreen: '#234A36', // site dark green (CTA band, buttons)
  tGreenDeep: '#0E4B38', // favicon green
  tGreenSoft: '#5E7F4C', // italic "connected ERP."
  tGold: '#F2D27A', // "Better connected." / pricing button
  tCream: '#FBFBF6', // site background
  tInk: '#14241E', // site text
};

/**
 * Text gradients — ALL horizontal (left -> right), orange melting into white, as requested.
 * `ow`  orange -> white  (on video / dark backgrounds)
 * `og`  deep orange -> light orange (on cream / peach paper, where white would vanish)
 * `gold` gold -> pale cream
 * `wo`  white -> orange (dark cards, mirrors the reference's white->teal "mandi" / "pedda")
 */
export const GRAD = {
  ow: 'linear-gradient(90deg, #F05A06 0%, #FF7E1F 34%, #FFB46B 66%, #FFF1E2 100%)',
  og: 'linear-gradient(90deg, #D9480A 0%, #F06A10 45%, #FF9A3D 80%, #FFB867 100%)',
  gold: 'linear-gradient(90deg, #F5A200 0%, #FFC21F 40%, #FFE27A 75%, #FFF7D6 100%)',
  wo: 'linear-gradient(90deg, #FFFFFF 0%, #FFF3E8 32%, #FFB46B 64%, #F36A0A 100%)',
};

// the reference's hard, slightly-offset dark shadow under every keyword
export const KEY_SHADOW = 'drop-shadow(0 6px 3px rgba(70,25,0,0.55)) drop-shadow(0 2px 10px rgba(0,0,0,0.25))';

export const W = 1080;
export const H = 1920;
export const FPS = 30;
