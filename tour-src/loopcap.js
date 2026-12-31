// Extra screens for the silent website loop (loop.py). Run after tourcap.js, with the app served on port 8765.
const { chromium } = require('playwright');
const OUT = __dirname + '/tour/'; const BASE = 'http://127.0.0.1:8765/';
(async () => {
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 }); p.setDefaultTimeout(5000);
const errs = []; p.on('pageerror', e => errs.push(e.message));
const shot = async (nm) => { await p.evaluate(() => document.querySelectorAll('.demo-note,.toast').forEach(x => x.style.display = 'none')); await p.waitForTimeout(450); await p.screenshot({ path: OUT + nm + '.png' }); };
const step = async (nm, fn) => { try { await fn(); } catch (e) { errs.push(nm + ': ' + e.message.split('\n')[0]); } };
const ev = async () => { await p.goto(BASE + '?demo'); await p.waitForTimeout(700); await p.click('[data-a="nav"][data-v="events"]'); await p.click('text=Annual Tent Revival'); await p.waitForTimeout(300); };
await p.goto(BASE + '?demo'); await p.evaluate(() => localStorage.clear());
await step('declare', async () => { await ev(); await p.click('.areabar [data-v="prayer"]'); await p.click('[data-k="area_prayer"][data-v="declare"]'); await shot('s23-declarations'); await p.click('[data-k="area_prayer"][data-v="verse"]'); await shot('s24-scripture'); });
await step('email', async () => { await ev(); await p.click('[data-a="ev-tab"][data-id="sharepage"]'); await p.click('[data-a="mail-new"]'); await p.waitForTimeout(500); await shot('s25-email'); await p.evaluate(() => { const s = document.querySelector('#layer .sheet'); if (s) s.scrollTop = 520; }); await shot('s26-email2'); });
console.log(errs.join('\n') || 'ok'); await b.close(); })();
