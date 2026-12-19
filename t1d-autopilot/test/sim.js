// Monte Carlo: fake T1D users live 180 days with Autopilot vs without it.
// Real life is messier than the sheet: sensors fail early, shipping is slow, people ignore alerts.
// Run: node t1d-autopilot/test/sim.js [usersPerGroup]
const { makeEnv } = require('./harness');

const N = +process.argv[2] || 200;
const DAYS = 180;
let seed = 42;
const rnd = () => { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; };
const randint = (a, b) => a + Math.floor(rnd() * (b - a + 1));

// What people actually use (lasts = days one unit lasts; fail = chance a unit dies early)
const KITS = {
  pumpCgm: [
    { item: 'CGM sensors', lasts: 10, fail: 0.08, qty: 3, ship: [3, 7] },
    { item: 'Pump pods', lasts: 3, fail: 0.05, qty: 10, ship: [3, 7] },
    { item: 'Insulin vials', lasts: 30, fail: 0.02, qty: 3, ship: [1, 2] },
  ],
  pensCgm: [
    { item: 'CGM sensors', lasts: 14, fail: 0.06, qty: 2, ship: [2, 5] },
    { item: 'Insulin pens (box)', lasts: 25, fail: 0.02, qty: 3, ship: [1, 2] },
    { item: 'Pen needles (box)', lasts: 25, fail: 0, qty: 3, ship: [1, 2] },
  ],
};

// How people behave. react = which alert makes them reorder.
// act = chance they act on an alert of that level; notice = chance/day they notice on their own (no Autopilot)
const PEOPLE = {
  'On-it':                    { act: { SOON: 0.9, URGENT: 0.95, OUT: 1, ARRIVE: 0.95 }, notice: 0.9, noticeAt: 'last',  updates: 0.95, marksOrdered: 0.9, recountOnFail: 0.6 },
  'Procrastinator':           { act: { SOON: 0.1, URGENT: 0.6,  OUT: 0.95, ARRIVE: 0.6 }, notice: 0.5, noticeAt: 'lastDays', updates: 0.8, marksOrdered: 0.6, recountOnFail: 0.3 },
  'Forgetful (like owner)':   { act: { SOON: 0.3, URGENT: 0.35, OUT: 0.8, ARRIVE: 0.35 }, notice: 0.8, noticeAt: 'out', updates: 0.6, marksOrdered: 0.4, recountOnFail: 0.1 },
};

function simulateUser(kit, who, mode) {
  // mode: 'none' (no Autopilot) | 'autopilot' | 'autopilot-countInUse' (user counts the open one too)
  const start = new Date(2027, 0, 1, 8).getTime();
  const env = mode === 'none' ? null : makeEnv(start);
  const items = KITS[kit].map(k => Object.assign({}, k, {
    unopened: randint(0, k.qty), cur: randint(1, k.lasts), orderArrives: null, outDays: 0, outEvents: 0, wasOut: false,
  }));
  if (env) {
    env.ctx.setupAutopilot();
    env.setSetup(env.label('emails'), 'user@example.test');
    const sh = env.tab('Supplies'); sh.clearContents();
    sh.getRange(1, 1, 1, 12).setValues([env.ctx.AP_SUPPLY_HEAD]);
    items.forEach((it, i) => sh.getRange(i + 2, 1, 1, 8).setValues([[it.item, 'Home',
      it.unopened + (mode === 'autopilot-countInUse' ? 1 : 0), it.lasts, new Date(start), '', '', it.ship[1]]]));
  }
  let emails = 0;
  const writeCount = (i, it) => {
    const sh = env.tab('Supplies');
    sh.set(i + 2, 3, it.unopened + (mode === 'autopilot-countInUse' && it.cur > 0 ? 1 : 0));
    env.ctx.onEdit({ range: sh.getRange(i + 2, 3) });
  };

  for (let d = 0; d < DAYS; d++) {
    const now = start + d * 86400000;
    // 1. deliveries
    items.forEach((it, i) => {
      if (it.orderArrives === d) {
        it.unopened += it.qty; it.orderArrives = null;
        if (env) { env.setNow(now); if (rnd() < who.updates) writeCount(i, it); else it.delivered = true; }
      }
    });
    // 2. morning check
    if (env) {
      env.setNow(now);
      const before = env.outbox.length;
      env.ctx.dailyCheck();
      const fresh = env.outbox.slice(before);
      emails += fresh.length;
      const body = fresh.map(m => m.body).join('\n');
      items.forEach((it, i) => {
        const line = body.split('\n').find(l => l.includes(it.item));
        if (!line) return;
        const lvl = line.includes('Did your') ? 'ARRIVE' : line.includes('OUT:') ? 'OUT' : line.includes('ORDER TODAY') ? 'URGENT' : 'SOON';
        if (rnd() >= who.act[lvl]) return; // forgot / ignored this one
        if (lvl === 'ARRIVE' || (it.orderArrives === null && it.delivered)) { writeCount(i, it); it.delivered = false; return; }
        if (it.orderArrives === null) {
          it.orderArrives = d + randint(it.ship[0], it.ship[1]);
          if (rnd() < who.marksOrdered) env.tab('Supplies').set(i + 2, 9, new Date(now));
        }
      });
    } else {
      // Without Autopilot: you notice when you open your LAST unit (if you're on-it) or when you're out.
      items.forEach(it => {
        if (it.orderArrives !== null) return;
        const onLast = it.unopened === 0;
        const trigger = who.noticeAt === 'last' ? onLast : who.noticeAt === 'lastDays' ? onLast && it.cur <= 2 : it.wasOut;
        if (trigger && rnd() < who.notice) it.orderArrives = d + randint(it.ship[0], it.ship[1]);
      });
    }
    // 3. live the day
    items.forEach((it, i) => {
      let need = 1, failed = false;
      while (need > 1e-9) {
        if (it.cur <= 1e-9) {
          if (it.unopened > 0) {
            it.unopened--;
            if (rnd() < it.fail) { it.cur = it.lasts * (0.2 + rnd() * 0.6); failed = true; } else it.cur = it.lasts;
          } else break;
        }
        const use = Math.min(it.cur, need); it.cur -= use; need -= use;
      }
      const out = need > 1e-9;
      if (out) { it.outDays++; if (!it.wasOut) it.outEvents++; }
      it.wasOut = out;
      if (failed && env && rnd() < who.recountOnFail) writeCount(i, it);
    });
  }
  return { outDays: items.reduce((a, b) => a + b.outDays, 0), outEvents: items.reduce((a, b) => a + b.outEvents, 0), emails };
}

function group(kit, whoName, mode) {
  const rs = [];
  for (let i = 0; i < N; i++) rs.push(simulateUser(kit, PEOPLE[whoName], mode));
  const avg = k => rs.reduce((a, r) => a + r[k], 0) / N;
  return { outDays: avg('outDays'), anyOut: rs.filter(r => r.outEvents > 0).length / N, emails: avg('emails') / 6 };
}

console.log(`Simulating ${N} users per group x 180 days...\n`);
const rows = [];
for (const kit of Object.keys(KITS)) {
  for (const who of Object.keys(PEOPLE)) {
    const none = group(kit, who, 'none');
    const ap = group(kit, who, 'autopilot');
    const bad = group(kit, who, 'autopilot-countInUse');
    rows.push({ kit, who, none, ap, bad });
  }
}
const f = x => x.toFixed(1).padStart(5);
const pc = x => (Math.round(x * 100) + '%').padStart(4);
console.log('Days WITHOUT supplies per user in 6 months  (% of users who ran out at least once)\n');
console.log('Kit      Person                                   No Autopilot     Autopilot   Emails/mo  | if user counts open unit');
for (const r of rows) {
  console.log(`${r.kit.padEnd(8)} ${r.who.padEnd(40)} ${f(r.none.outDays)} (${pc(r.none.anyOut)})  ${f(r.ap.outDays)} (${pc(r.ap.anyOut)})   ${f(r.ap.emails)}    | ${f(r.bad.outDays)} (${pc(r.bad.anyOut)})`);
}
const tot = k => rows.reduce((a, r) => a + r[k].outDays, 0) / rows.length;
console.log(`\nAverage days without supplies: no Autopilot ${tot('none').toFixed(1)} → Autopilot ${tot('ap').toFixed(1)}  (${Math.round((1 - tot('ap') / tot('none')) * 100)}% fewer)`);
