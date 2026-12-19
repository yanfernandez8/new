// Deterministic checks of every feature. Run: node t1d-autopilot/test/unit.test.js
const assert = require('assert');
const { makeEnv } = require('./harness');

const D = (y, m, d, h = 8) => new Date(y, m - 1, d, h).getTime();
let pass = 0, fail = 0;
function test(name, fn) {
  try { fn(); pass++; console.log('  ok  ', name); }
  catch (e) { fail++; console.log('  FAIL', name, '\n       ', e.message); }
}

function fresh(start = D(2027, 1, 1)) {
  const env = makeEnv(start);
  env.ctx.setupAutopilot();
  env.setSetup(env.label('emails'), 'me@example.test, mom@example.test');
  env.setSetup(env.label('name'), 'Sam');
  env.tab('Supplies').clearContents();
  env.tab('Supplies').getRange(1, 1, 1, 12).setValues([env.ctx.AP_SUPPLY_HEAD]);
  return env;
}
function addSupply(env, row) {
  const sh = env.tab('Supplies');
  sh.getRange(sh.getLastRow() + 1, 1, 1, 9).setValues([row.concat(Array(9 - row.length).fill(''))]);
}
function runDays(env, n) {
  const mails = [];
  for (let i = 0; i < n; i++) {
    const before = env.outbox.length;
    env.ctx.dailyCheck();
    if (env.outbox.length > before) mails.push(...env.outbox.slice(before));
    env.setNow(env.now + 86400000);
  }
  return mails;
}

console.log('T1D Autopilot — feature tests');

test('build creates all 9 tabs and does not wipe data when run again', () => {
  const env = fresh();
  ['Start Here', 'Setup', 'Supplies', 'Reminders', 'Care Calendar', 'Savings Finder', 'Letters', 'Travel', 'Emergency Card']
    .forEach(t => assert(env.tab(t), 'missing ' + t));
  addSupply(env, ['CGM sensors', 'Home', 3, 10, new Date(2027, 0, 1)]);
  env.ctx.setupAutopilot();
  assert.strictEqual(env.tab('Supplies').cell(2, 1), 'CGM sensors');
});

test('timed by delivery: heads-up once, ORDER TODAY daily, then OUT daily', () => {
  const env = fresh();
  addSupply(env, ['CGM sensors', 'Home', 2, 10, new Date(2027, 0, 1)]); // runs out Jan 21, delivery 5 (default), extra 7
  const mails = runDays(env, 24);
  const days = mails.map(m => m.at.getDate());
  assert.deepStrictEqual(days, [9, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24], 'alert days were ' + days);
  assert(mails[0].body.includes('Reorder this week') && mails[1].body.includes('ORDER TODAY') && mails[8].body.includes('OUT'));
});

test('marking "Ordered on" stops the nags, then asks if it arrived', () => {
  const env = fresh();
  addSupply(env, ['CGM sensors', 'Home', 2, 10, new Date(2027, 0, 1), '', 'CVS', 4]);
  runDays(env, 14); // Jan 1-14
  env.tab('Supplies').set(2, 9, new Date(2027, 0, 14));
  const mails = runDays(env, 10); // Jan 15-24
  assert(!mails.some(m => m.body.includes('ORDER TODAY')), 'no more nags');
  const arrive = mails.filter(m => m.body.includes('Did your'));
  assert.deepStrictEqual(arrive.map(m => m.at.getDate()), [20, 23]);
  assert(String(env.tab('Supplies').cell(2, 12)).startsWith('Ordered'));
});

test('sends to every email listed (caregiver mode)', () => {
  const env = fresh();
  addSupply(env, ['Pods', 'Home', 1, 3, new Date(2027, 0, 1)]);
  const mails = runDays(env, 1);
  assert.strictEqual(mails[0].to, 'me@example.test,mom@example.test');
});

test('no email on days with nothing to say', () => {
  const env = fresh();
  addSupply(env, ['Insulin vials', 'Home', 4, 30, new Date(2027, 0, 1)]); // 120 days
  assert.strictEqual(runDays(env, 60).length, 0);
});

test('a missed day (Google hiccup) still alerts the next day', () => {
  const env = fresh();
  addSupply(env, ['CGM sensors', 'Home', 2, 10, new Date(2027, 0, 1)]);
  env.setNow(D(2027, 1, 10)); // skipped Jan 9 (the heads-up day)
  const mails = runDays(env, 1);
  assert.strictEqual(mails.length, 1);
});

test('starting setup with only 2 days left sends ONE urgent alert, not three', () => {
  const env = fresh();
  addSupply(env, ['Pods', 'Home', 1, 2, new Date(2027, 1 - 1, 1)]);
  const mails = runDays(env, 1);
  assert.strictEqual(mails.length, 1);
  assert(mails[0].body.match(/•/g).length === 1 && mails[0].subject.includes('URGENT'));
});

test('restocking (editing the count) stamps today and restarts the warnings', () => {
  const env = fresh();
  addSupply(env, ['CGM sensors', 'Home', 2, 10, new Date(2027, 0, 1)]);
  runDays(env, 12); // got the 10-day alert on Jan 11
  const sh = env.tab('Supplies');
  sh.set(2, 3, 6); // box arrives Jan 13: 6 unopened
  env.ctx.onEdit({ range: sh.getRange(2, 3) });
  assert.strictEqual(sh.cell(2, 5).getDate(), 13, 'counted-on date stamped');
  assert.strictEqual(sh.cell(2, 12), 'OK');
  const mails = runDays(env, 60);
  assert(mails.length >= 3, 'new cycle alerts fire again');
});

test('junk input never crashes and is flagged', () => {
  const env = fresh();
  addSupply(env, ['Sensors', 'Home', 'a few', 10, new Date(2027, 0, 1)]);
  addSupply(env, ['Pods', '', 5, 0, 'yesterday']);
  addSupply(env, ['', '', '', '', '']);
  addSupply(env, ['Strips', 'Bag', '1,200', '0.25', '1/1/27']);
  runDays(env, 1);
  const sh = env.tab('Supplies');
  assert(String(sh.cell(2, 12)).startsWith('CHECK'));
  assert(String(sh.cell(3, 12)).startsWith('CHECK'));
  assert.strictEqual(sh.cell(4, 10), 300); // blank rows are skipped; 1200 strips * 0.25 = 300 days from Jan 1, checked Jan 1
});

test('expiration alerts at 30 days, 7 days, and expiry day', () => {
  const env = fresh();
  addSupply(env, ['Glucagon', 'School', 1, 365, new Date(2027, 0, 1), new Date(2027, 1, 10)]);
  const mails = runDays(env, 45);
  const exp = mails.filter(m => /Expir/i.test(m.body));
  assert.deepStrictEqual(exp.map(m => m.at.getDate() + '/' + (m.at.getMonth() + 1)), ['11/1', '3/2', '10/2']);
  assert(exp[0].body.includes('(School)'));
});

test('care calendar: heads-up 14 days before, on the day, then weekly if overdue', () => {
  const env = fresh();
  const sh = env.tab('Care Calendar');
  sh.set(2, 3, new Date(2026, 10, 1)); // endo every 3 months → due Feb 1, 2027
  const mails = runDays(env, 50).filter(m => m.body.includes('Endocrinologist'));
  assert.deepStrictEqual(mails.map(m => (m.at.getMonth() + 1) + '/' + m.at.getDate()), ['1/18', '2/1', '2/8', '2/15']);
});

test('reminders become repeating phone alerts (daily, weekly, every N days)', () => {
  const env = fresh();
  const sh = env.tab('Reminders');
  sh.set(2, 2, '9:00 PM'); sh.set(3, 2, '7am'); sh.set(4, 2, '18:30');
  sh.set(5, 1, 'Refill pill organizer'); sh.set(5, 2, '10:15 am'); sh.set(5, 3, 'Weekly: Mon, Thu');
  sh.set(6, 1, 'Bad one'); sh.set(6, 2, '25 oclock');
  assert.strictEqual(env.ctx.syncReminders(), 4);
  const s = Object.values(env.calendar.series);
  assert.strictEqual(s[0].start.getHours(), 21);
  assert.strictEqual(s[1].rec.rules[0].every, 10);
  assert.deepStrictEqual(Array.from(s[3].rec.rules[0].days), ['MO', 'TH']);
  assert.deepStrictEqual(s[0].popups, [0]);
  assert(String(sh.cell(6, 5)).startsWith('CHECK'));
  env.ctx.syncReminders(); // re-sync must replace, not duplicate
  assert.strictEqual(Object.values(env.calendar.series).filter(x => !x.deleted).length, 4);
});

test('turn on is safe to click twice; turn off removes everything', () => {
  const env = fresh();
  env.tab('Reminders').set(2, 2, '9 pm');
  env.ctx.turnOnAlerts(); env.ctx.turnOnAlerts();
  assert.strictEqual(env.triggers.length, 1);
  assert.strictEqual(env.triggers[0].hour, 8);
  env.ctx.turnOff();
  assert.strictEqual(env.triggers.length, 0);
  assert.strictEqual(Object.values(env.calendar.series).filter(x => !x.deleted).length, 0);
});

test('travel: 10-day trip with 100% extra', () => {
  const env = fresh();
  addSupply(env, ['CGM sensors', 'Home', 2, 10, new Date(2027, 0, 1)]);
  addSupply(env, ['CGM sensors', 'Bag', 1, 10, new Date(2027, 0, 1)]);
  addSupply(env, ['Pods', 'Home', 3, 3, new Date(2027, 0, 1)]);
  env.setSetup(env.label('tripDays'), 10);
  env.ctx.refreshAll();
  const t = env.tab('Travel');
  assert.deepStrictEqual(t.data[1].slice(0, 5), ['CGM sensors', 1, 2, 3, '']);
  assert.deepStrictEqual(t.data[2].slice(0, 5), ['Pods', 4, 8, 3, 5]);
});

test('savings finder matches insurance type', () => {
  const env = fresh();
  const med = env.ctx.apSavings('Medicare', 'Lilly').map(r => r[0]);
  assert(med[0].includes('Medicare') && !med.some(n => n.includes('Lilly')));
  const com = env.ctx.apSavings('Commercial', 'Novo Nordisk').map(r => r[0]);
  assert(com[0].includes('Novo') && com.length === 3);
  const none = env.ctx.apSavings('None', 'Not sure').map(r => r[0]);
  assert(none.length === 5);
});

test('insurance letter fills in name, member ID, item and run-out date', () => {
  const env = fresh();
  env.setSetup(env.label('memberId'), 'ABC123');
  env.setSetup(env.label('insName'), 'Acme Health');
  addSupply(env, ['CGM sensors', 'Home', 2, 10, new Date(2027, 0, 1)]);
  const r = env.ctx.makeLetter(1, 'cgm sensors');
  assert(r.text.includes('Sam') && r.text.includes('ABC123') && r.text.includes('Acme Health') && r.text.includes('Jan 21'));
  assert(r.text.includes('[Doctor]'), 'blank fields become [brackets] to fill');
});

test('emergency card is filled from Setup and never mentions doses', () => {
  const env = fresh();
  env.setSetup(env.label('ec1'), 'Mom 555-0100');
  env.ctx.refreshAll();
  const flat = env.tab('Emergency Card').data.flat().join(' ');
  assert(flat.includes('Mom 555-0100') && flat.includes('TYPE 1'));
  assert(!/\bunits?\b|dose|carb ratio/i.test(flat));
});

test('guardrail: no dosing/carb-ratio language anywhere in the product', () => {
  const env = fresh();
  env.ctx.refreshAll();
  const all = Object.values(env.sheets).map(s => s.data.flat().join(' ')).join(' ');
  assert(!/carb ratio|correction factor|take \d+ units|dose of \d/i.test(all));
});

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
