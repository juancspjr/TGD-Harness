import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
const out = { at: new Date().toISOString() };
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const ctx = await browser.newContext({ viewport: { width: 1440, height: 1100 } });
await ctx.addInitScript(() => {
  localStorage.setItem('tgd.onboarded', '1');
  ['atlas','flow','intake','registry','audit','harness','session'].forEach((v) => localStorage.setItem(`tgd.guide.${v}`, '1'));
});
const page = await ctx.newPage();
await page.goto('http://127.0.0.1:7431/#/session', { waitUntil: 'domcontentloaded' });
await page.waitForSelector('#session-flow-map svg', { timeout: 30000 });
await page.waitForTimeout(2500);
out.session = await page.evaluate(() => ({
  clock: document.querySelector('#clock-agent')?.textContent || '',
  zone: Intl.DateTimeFormat().resolvedOptions().timeZone,
  board: [...document.querySelectorAll('.need-col')].map((c) => ({
    label: c.querySelector('.eyebrow')?.textContent || '',
    n: c.querySelectorAll('.sess-need').length,
  })),
  branches: document.querySelectorAll('#session-branches .branch').length,
  firstBranchDate: document.querySelector('#session-branches .branch .mono-s')?.textContent || '',
  flowDates: [...document.querySelectorAll('.flow-need .tiny')].slice(0, 2).map((x) => x.textContent.trim()),
}));
const snap = await (await fetch('http://127.0.0.1:7433/api/session?scope=parent&limit=600')).json();
out.snapshot = {
  board: (snap.needs_board || []).reduce((a, n) => (a[n.stage] = (a[n.stage] || 0) + 1, a), {}),
  branches: (snap.branches || []).length,
  lastEventTs: snap.last_event_ts,
  flowNeeds: (snap.flow?.needs || []).length,
};
const metrics = await (await fetch('http://127.0.0.1:7433/api/metrics')).json();
out.battery = (metrics.items || []).find((m) => m.id === 'battery')?.check || null;
await page.goto('http://127.0.0.1:7431/#/audit', { waitUntil: 'domcontentloaded' });
await page.waitForTimeout(1500);
out.audit = await page.evaluate(() => ({
  incidents: document.querySelectorAll('#incident-list .incident-item').length,
  batteryDisplay: [...document.querySelectorAll('[data-metric-id]')].map((m) => m.textContent).find((t) => /Bater/i.test(t))?.slice(0, 140) || '',
  beforeAfter: document.querySelector('#incident-detail')?.textContent?.slice(0, 180) || '',
}));
writeFileSync('C:/Users/juancarlos/TGD/estado/HQ_234/regresiones/ui_fix.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify(out));
await browser.close();
