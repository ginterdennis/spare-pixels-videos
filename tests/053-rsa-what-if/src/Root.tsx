import React from 'react';
import {Composition} from 'remotion';
import {Video} from './Video';
import {T} from './lib';

export const Root: React.FC = () => (
  <Composition id="RsaRumor" component={Video} durationInFrames={T.frames} fps={T.fps} width={1080} height={1920} />
);
