import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const browserExecutable = process.env.CHROME;
const comp = await selectComposition({serveUrl, id: 'RsaRumor', browserExecutable});
for (const f of [0, 15, 30, 45]) {
  await renderStill({composition: comp, serveUrl, frame: f, output: `stills/m${f}.png`, imageFormat: 'png', browserExecutable});
}
console.log('ok');
