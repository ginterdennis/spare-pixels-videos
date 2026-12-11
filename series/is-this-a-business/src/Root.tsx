import React from 'react';
import {Composition} from 'remotion';
import {Part1} from './Part1';
import {Part2} from './Part2';
import {Part3} from './Part3';
import {Part4} from './Part4';
import {Part5} from './Part5';
import {Case2P1} from './Case2P1';
import {Case3P1} from './Case3P1';
import {Case4P1} from './Case4P1';
import {Case5P1} from './Case5P1';
import {Case6P1} from './Case6P1';
import {Case5US} from './Case5US';
import {Case7P1} from './Case7P1';
import {Case8P1} from './Case8P1';
import {Case9P1} from './Case9P1';
import {Case10P1} from './Case10P1';
import {Case11P1} from './Case11P1';
import {Case12P1} from './Case12P1';
import {Case13P1} from './Case13P1';
import {Case14P1} from './Case14P1';
import {Case15P1} from './Case15P1';
import {Worth1} from './Worth1';
import {Worth2} from './Worth2';
import T1 from './part1.json';
import T2 from './part2.json';
import T3 from './part3.json';
import T4 from './part4.json';
import T5 from './part5.json';
import TC2 from './c2p1.json';
import TC3 from './c3p1.json';
import TC4 from './c4p1.json';
import TC5 from './c5p1.json';
import TC6 from './c6p1.json';
import TC5US from './c5us.json';
import TC7 from './c7p1.json';
import TC8 from './c8p1.json';
import TC9 from './c9p1.json';
import TC10 from './c10p1.json';
import TC11 from './c11p1.json';
import TC12 from './c12p1.json';
import TC13 from './c13p1.json';
import TC14 from './c14p1.json';
import TC15 from './c15p1.json';
import TW1 from './w1.json';
import TW2 from './w2.json';

export const Root: React.FC = () => (
  <>
    <Composition id="Part1" component={Part1} durationInFrames={Math.round(T1.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Part1UI" component={Part1} defaultProps={{uiOnly: true}} durationInFrames={Math.round(T1.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Part2" component={Part2} durationInFrames={Math.round(T2.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Part3" component={Part3} durationInFrames={Math.round(T3.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Part4" component={Part4} durationInFrames={Math.round(T4.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Part5" component={Part5} durationInFrames={Math.round(T5.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case2Part1" component={Case2P1} durationInFrames={Math.round(TC2.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case5" component={Case5P1} durationInFrames={Math.round(TC5.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case4" component={Case4P1} durationInFrames={Math.round(TC4.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case6" component={Case6P1} durationInFrames={Math.round(TC6.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case5US" component={Case5US} durationInFrames={Math.round(TC5US.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case7" component={Case7P1} durationInFrames={Math.round(TC7.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case8" component={Case8P1} durationInFrames={Math.round(TC8.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case10" component={Case10P1} durationInFrames={Math.round(TC10.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case11" component={Case11P1} durationInFrames={Math.round(TC11.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case12" component={Case12P1} durationInFrames={Math.round(TC12.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case13" component={Case13P1} durationInFrames={Math.round(TC13.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case14" component={Case14P1} durationInFrames={Math.round(TC14.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case15" component={Case15P1} durationInFrames={Math.round(TC15.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Worth1" component={Worth1} durationInFrames={Math.round(TW1.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Worth2" component={Worth2} durationInFrames={Math.round(TW2.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case9" component={Case9P1} durationInFrames={Math.round(TC9.end * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Case3" component={Case3P1} durationInFrames={Math.round(TC3.end * 30)} fps={30} width={1080} height={1920} />
  </>
);
