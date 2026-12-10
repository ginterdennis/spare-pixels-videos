import React from 'react';
import {Composition} from 'remotion';
import {SleepMath} from './Video';
import {END, FPS} from './lib';

export const Root: React.FC = () => (
  <Composition id="SleepMath" component={SleepMath} durationInFrames={Math.round(END * FPS)} fps={FPS} width={1080} height={1920} />
);
