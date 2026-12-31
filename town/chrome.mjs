#!/usr/bin/env node
// Drive a headless Chrome or Chromium over the DevTools protocol. Node 22 or later, no packages.
// scripts/dev/browser/run.py uses it; webkit.swift takes the same kind of job for Safari's engine.
//
//   node chrome.mjs job.json        prints one JSON object: the named results, and "logs"
//
// job   = { chrome: "/path/to/chrome", width, height, dark, js, reducedMotion, clipboard, steps: [...] }
// steps = {goto: url}  {wait: ms}
//         {eval: "the body of a function: it may await, and returns the result", as: "name"}
//         {set: {width, height, dark}}
//         {fit: true}                                  make the window as tall as the page
//         {shot: "file.png", selector: "css"}          or rect: [x, y, width, height], or neither for the window
//         {print: "file.pdf", paper: [612, 792]}       in points; the page's own print styles apply
//         {press: "Tab", times: 3, eval: "...", as: "name"}   press a key, running eval after each press
//
// The browser gets a profile folder of its own, deleted afterwards. It never touches yours.
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const job = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const profile = mkdtempSync(join(tmpdir(), 'site-check-'));
const child = spawn(job.chrome, [
  '--headless', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check',
  '--hide-scrollbars', '--mute-audio', '--force-color-profile=srgb', '--disable-background-timer-throttling',
  '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', 'about:blank',
], { stdio: ['ignore', 'ignore', 'pipe'] });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const events = [];
let ws;
let failed = false;

try {
  const address = await new Promise((resolve, reject) => {
    let seen = '';
    const timer = setTimeout(() => reject(new Error('the browser did not start: ' + seen.slice(-400))), 30000);
    child.stderr.on('data', d => {
      seen += d;
      const m = seen.match(/DevTools listening on (ws:\/\/\S+)/);
      if (m) { clearTimeout(timer); resolve(m[1]); }
    });
    child.on('exit', code => reject(new Error(`the browser stopped (${code}): ${seen.slice(-400)}`)));
  });

  ws = new WebSocket(address);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
  const waiting = new Map();
  let next = 1;
  ws.onmessage = ev => {
    const msg = JSON.parse(ev.data);
    if (msg.id && waiting.has(msg.id)) {
      const { resolve, reject } = waiting.get(msg.id);
      waiting.delete(msg.id);
      msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result);
    } else if (msg.method) events.push(msg);
  };
  const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
    waiting.set(next, { resolve, reject });
    ws.send(JSON.stringify({ id: next++, method, params, ...(sessionId ? { sessionId } : {}) }));
  });

  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const page = (method, params) => send(method, params, sessionId);
  if (job.clipboard) await send('Browser.grantPermissions', { permissions: ['clipboardReadWrite', 'clipboardSanitizedWrite'] });
  await page('Page.enable');
  await page('Runtime.enable');
  await page('Log.enable');
  if (job.js === false) await page('Emulation.setScriptExecutionDisabled', { value: true });

  const state = { width: job.width || 1280, height: job.height || 900, dark: Boolean(job.dark) };
  const apply = async () => {
    await page('Emulation.setDeviceMetricsOverride', { width: state.width, height: state.height, deviceScaleFactor: job.scale || 1, mobile: false });
    await page('Emulation.setEmulatedMedia', { features: [
      { name: 'prefers-color-scheme', value: state.dark ? 'dark' : 'light' },
      { name: 'prefers-reduced-motion', value: job.reducedMotion ? 'reduce' : 'no-preference' },
    ] });
  };
  await apply();

  const evaluate = async body => {
    const r = await page('Runtime.evaluate', { expression: `(async () => {${body}\n})()`, awaitPromise: true, returnByValue: true, userGesture: true });
    if (r.exceptionDetails) throw new Error('the page threw: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
    return r.result.value;
  };

  const out = {};
  for (const step of job.steps || []) {
    if (step.goto) {
      const from = events.length;
      await page('Page.navigate', { url: step.goto });
      for (let t = 0; t < 600 && !events.slice(from).some(e => e.method === 'Page.loadEventFired'); t++) await sleep(50);
    } else if (step.wait) {
      await sleep(step.wait);
    } else if (step.press) {
      const code = { Tab: 9, Enter: 13, Escape: 27 }[step.press];
      const each = [];
      for (let i = 0; i < (step.times || 1); i++) {
        for (const type of ['rawKeyDown', 'keyUp']) {
          await page('Input.dispatchKeyEvent', { type, key: step.press, code: step.press, windowsVirtualKeyCode: code, nativeVirtualKeyCode: code });
        }
        await sleep(40);
        if (step.eval) each.push(await evaluate(step.eval));
      }
      if (step.as) out[step.as] = each;
    } else if (step.eval) {
      const value = await evaluate(step.eval);
      if (step.as) out[step.as] = value ?? null;
    } else if (step.set) {
      Object.assign(state, step.set);
      await apply();
      await sleep(250);
    } else if (step.fit) {
      for (let i = 0; i < 2; i++) {
        state.height = Math.min(await evaluate('return document.documentElement.scrollHeight'), 30000);
        await apply();
        await sleep(300);
      }
      out.fit = state.height;
    } else if (step.shot) {
      let rect = step.rect;
      if (step.selector) {
        rect = await evaluate(`const r = document.querySelector(${JSON.stringify(step.selector)}).getBoundingClientRect(); return [r.x + scrollX, r.y + scrollY, r.width, r.height]`);
      }
      const params = { format: 'png', captureBeyondViewport: true };
      if (rect) params.clip = { x: rect[0], y: rect[1], width: rect[2], height: rect[3], scale: 1 };
      const { data } = await page('Page.captureScreenshot', params);
      writeFileSync(step.shot, Buffer.from(data, 'base64'));
      (out.shots ||= []).push(step.shot);
    } else if (step.print) {
      const [w, h] = step.paper || [612, 792];
      const { data } = await page('Page.printToPDF', { preferCSSPageSize: true, printBackground: false, paperWidth: w / 72, paperHeight: h / 72 });
      writeFileSync(step.print, Buffer.from(data, 'base64'));
      out[step.as || 'print'] = true;
    }
  }

  out.logs = events.flatMap(e => {
    if (e.method === 'Log.entryAdded') return [`${e.params.entry.level}: ${e.params.entry.text} ${e.params.entry.url || ''}`];
    if (e.method === 'Runtime.exceptionThrown') return [`exception: ${e.params.exceptionDetails.exception?.description || e.params.exceptionDetails.text}`];
    if (e.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(e.params.type)) {
      return [`console.${e.params.type}: ${e.params.args.map(a => a.value ?? a.description).join(' ')}`];
    }
    return [];
  });
  console.log(JSON.stringify(out));
} catch (e) {
  console.error(e.message);
  failed = true;
} finally {
  try { ws && ws.close(); } catch {}
  child.kill('SIGKILL');
  await sleep(150);
  try { rmSync(profile, { recursive: true, force: true }); } catch {}
}
process.exit(failed ? 1 : 0);
