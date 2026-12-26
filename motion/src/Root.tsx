import React from 'react';
import {Composition, continueRender, delayRender} from 'remotion';
import {fontsReady} from './kit/fonts';
import {V1Restaurant, V1_SEC} from './videos/V1Restaurant';
import {V2Cost, V2_SEC} from './videos/V2Cost';
import {V3Mistakes, V3_SEC} from './videos/V3Mistakes';

const h = delayRender('fonts');
fontsReady.then(() => continueRender(h));

const V = [
  {id: 'M01-restaurant-orders', c: V1Restaurant, sec: V1_SEC},
  {id: 'M02-website-cost', c: V2Cost, sec: V2_SEC},
  {id: 'M03-three-mistakes', c: V3Mistakes, sec: V3_SEC},
];
export const RemotionRoot: React.FC = () => (
  <>
    {V.map((v) => <Composition key={v.id} id={v.id} component={v.c} durationInFrames={v.sec * 30} fps={30} width={1080} height={1920} />)}
  </>
);
