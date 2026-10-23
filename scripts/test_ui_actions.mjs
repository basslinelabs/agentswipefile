import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

// Exercise the production clipboard handler without changing browser permissions.
const source = readFileSync(new URL('../assets/site.js', import.meta.url), 'utf8');
const helper = source.slice(source.indexOf('  const copyTimers ='), source.indexOf("  document.addEventListener('click'"));
let denied = false, copied = '', fallback = null, message = '';
const events = [], timers = new Map();
const label = {textContent: 'Copy agent brief'};
const parent = {querySelector: () => fallback, append: element => { fallback = element; }};
const button = {dataset: {copyTarget:'prompt-mobbin'}, parentElement:parent, querySelector: () => label};
const context = {
  navigator: {clipboard: {writeText: async text => { if (denied) throw Error('Denied'); copied = text; }}},
  track: (...args) => events.push(args), notify: text => { message = text; },
  inspector: null, location: {pathname:'/resources/mobbin/'},
  setTimeout: fn => { const id = Symbol(); timers.set(id,fn); return id; },
  clearTimeout: id => timers.delete(id),
  document: {createElement: () => ({
    setAttribute(){}, focus(){this.focused=true;}, select(){this.selected=true;},
    remove(){fallback=null;}
  })}
};
const copy = vm.runInNewContext(`${helper}\ncopyBrief;`, context);
const target = {textContent:'  Source-qualified brief with a real source URL.  '};
await copy(target,button);
assert.equal(copied,target.textContent.trim());
assert.equal(label.textContent,'Copied');
assert.equal(events.length,1);
assert.equal(events[0][1].resource_id,'mobbin');
assert.match(message,/Add your brand and goal/);
await copy(target,button);
assert.equal(timers.size,1,'Repeated copies replace the feedback timer');
denied=true;
await copy(target,button);
assert.equal(events.length,2,'Failed clipboard writes do not report success');
assert.equal(label.textContent,'Copy agent brief');
assert.equal(fallback.value,target.textContent.trim());
assert.ok(fallback.focused && fallback.selected);
assert.match(message,/Copy it with your keyboard/);
denied=false;
await copy(target,button);
assert.equal(fallback,null,'Successful retry removes the fallback');
assert.equal(label.textContent,'Copied');
for(const fn of timers.values())fn();
assert.equal(label.textContent,'Copy agent brief');
console.log('Clipboard success, repeated clicks, permission fallback and retry passed.');
