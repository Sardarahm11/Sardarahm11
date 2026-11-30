// node make_avatars.mjs [seed1 seed2 ...]  -> characters/avatars/<style>_<seed>.svg  (DiceBear: check each style's license before commercial use)
import { createAvatar } from '/home/claude/toolkit/node/node_modules/@dicebear/core/lib/index.js';
import * as col from '/home/claude/toolkit/node/node_modules/@dicebear/collection/lib/index.js';
import fs from 'fs';
const seeds = process.argv.slice(2).length ? process.argv.slice(2) : ['Ahmed', 'Sara', 'Zain', 'Ayesha'];
const styles = Object.keys(col).filter(k => typeof col[k] === 'object' && col[k].create);
let n = 0;
for (const st of styles) for (const s of seeds) { fs.writeFileSync(`/home/claude/toolkit/characters/avatars/${st}_${s}.svg`, createAvatar(col[st], { seed: s, size: 512 }).toString()); n++; }
console.log('styles', styles.length, styles.join(' '), '| files', n);
