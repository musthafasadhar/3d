import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
import tl from './timeline.json';
import {FPS, H, W} from './theme';

export const RemotionRoot: React.FC = () => (
  <Composition id="TaraReel" component={Main} durationInFrames={Math.round(tl.duration * FPS)} fps={FPS} width={W} height={H} />
);
