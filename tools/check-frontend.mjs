import {readdirSync} from 'node:fs';import {join} from 'node:path';import {execFileSync} from 'node:child_process';
function walk(p){for(const e of readdirSync(p,{withFileTypes:true})){const f=join(p,e.name);if(e.isDirectory())walk(f);else if(f.endsWith('.js'))execFileSync(process.execPath,['--check',f],{stdio:'inherit'});}}walk('static/src');console.log('React source syntax checks passed.');
