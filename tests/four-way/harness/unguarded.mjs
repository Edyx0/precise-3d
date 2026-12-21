// Motion Ground's estimator WITHOUT its follow-through guard (the guard refused both takes). For comparison only.
import {readFile, writeFile} from 'node:fs/promises';
import {parseFile, writeRepairs} from './node_modules/motion-ground/files.mjs';
import {doctor} from './node_modules/motion-ground/doctor.mjs';
const [, , input, output] = process.argv;
const bytes = new Uint8Array(await readFile(input));
const source = await parseFile(bytes);
const {report, take} = await doctor(source.scene, source.animations[0], {looped: false});
const slides = c => (c?.contacts ?? []).map(x => x.slideMm);
const median = a => a.slice().sort((x, y) => x - y)[Math.floor(a.length / 2)];
console.log(JSON.stringify({status: report.status, reasons: report.reasons, stances: slides(report.before).length,
  beforeMedianMm: median(slides(report.before)), afterMedianMm: median(slides(report.after)), afterPeakMm: report.after?.peakSlideMm,
  peakPoseEditDeg: report.after?.peakPoseEditDeg, peakPelvisEditMm: report.after?.peakPelvisEditMm}));
if (report.status === 'repaired') await writeFile(output, await writeRepairs(bytes, new Map([[0, take]])));
