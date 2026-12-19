// Fake Google Apps Script environment so Code.gs runs in Node with a controllable clock.
process.env.TZ = 'America/New_York';
const vm = require('vm');
const fs = require('fs');
const path = require('path');

const CODE = fs.readFileSync(path.join(__dirname, '..', 'Code.gs'), 'utf8');

function chain() {
  const fn = function () { return p; };
  const p = new Proxy(fn, { get: (t, k) => (k === 'then' ? undefined : p), apply: () => p });
  return p;
}

function withFallback(obj) {
  return new Proxy(obj, { get: (t, k) => (k in t ? t[k] : (k === 'then' ? undefined : chain())) });
}

class Sheet {
  constructor(name) { this.name = name; this.data = []; }
  getName() { return this.name; }
  getLastRow() {
    for (let i = this.data.length - 1; i >= 0; i--) {
      const r = this.data[i];
      if (r && r.some(v => v !== '' && v !== null && v !== undefined)) return i + 1;
    }
    return 0;
  }
  clearContents() { this.data = []; return this; }
  cell(r, c) { return (this.data[r - 1] || [])[c - 1]; }
  set(r, c, v) {
    while (this.data.length < r) this.data.push([]);
    const row = this.data[r - 1];
    while (row.length < c) row.push('');
    row[c - 1] = v;
  }
  getRange(r, c, nr = 1, nc = 1) {
    const sh = this;
    return withFallback({
      getSheet: () => sh, getRow: () => r, getColumn: () => c,
      getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => {
        const v = sh.cell(r + i, c + j); return v === undefined ? '' : v;
      })),
      getValue: () => { const v = sh.cell(r, c); return v === undefined ? '' : v; },
      setValues: (vals) => {
        if (vals.length !== nr || vals.some(x => x.length !== nc)) throw new Error(`setValues size mismatch on ${sh.name}: range ${nr}x${nc}, got ${vals.length}x${vals[0] && vals[0].length}`);
        vals.forEach((row, i) => row.forEach((v, j) => sh.set(r + i, c + j, v)));
        return this;
      },
      setValue: (v) => { sh.set(r, c, v); },
    });
  }
}

function makeEnv(startMs) {
  let NOW = startMs;
  class FakeDate extends Date {
    constructor(...a) { if (a.length === 0) super(NOW); else super(...a); }
    static now() { return NOW; }
  }
  const sheets = {};
  const outbox = [];
  const props = {};
  let triggers = [];
  const calendar = { series: {}, seq: 0 };
  const docs = [];

  const ss = withFallback({
    getSheetByName: (n) => sheets[n] || null,
    insertSheet: (n) => (sheets[n] = new Sheet(n)),
    toast: () => {},
  });

  const ctx = {
    Date: FakeDate, Math, JSON, String, Number, Object, Array, isNaN, isFinite, RegExp, Error, console,
    SpreadsheetApp: {
      getActiveSpreadsheet: () => ss,
      getUi: () => withFallback({ createMenu: () => chain(), alert: () => {} }),
    },
    PropertiesService: {
      getDocumentProperties: () => ({
        getProperty: (k) => (k in props ? props[k] : null),
        setProperty: (k, v) => { props[k] = String(v); },
      }),
    },
    MailApp: { sendEmail: (m) => outbox.push(Object.assign({ at: new Date(NOW) }, m)) },
    Session: { getEffectiveUser: () => ({ getEmail: () => 'owner@example.test' }) },
    ScriptApp: {
      getProjectTriggers: () => triggers.slice(),
      deleteTrigger: (t) => { triggers = triggers.filter(x => x !== t); },
      newTrigger: (fn) => {
        const t = { fn, getHandlerFunction: () => fn };
        const b = { timeBased: () => b, everyDays: (n) => { t.everyDays = n; return b; }, atHour: (h) => { t.hour = h; return b; }, create: () => { triggers.push(t); return t; } };
        return b;
      },
    },
    CalendarApp: {
      Weekday: { SUNDAY: 'SU', MONDAY: 'MO', TUESDAY: 'TU', WEDNESDAY: 'WE', THURSDAY: 'TH', FRIDAY: 'FR', SATURDAY: 'SA' },
      newRecurrence: () => {
        const rec = { rules: [] };
        rec.addDailyRule = () => { const r = { type: 'daily', interval: 1, interval_(n) {} }; r.interval = function (n) { r.every = n; return r; }; r.every = 1; rec.rules.push(r); return r; };
        rec.addWeeklyRule = () => { const r = { type: 'weekly' }; r.onlyOnWeekdays = (d) => { r.days = d; return r; }; rec.rules.push(r); return r; };
        return rec;
      },
      getDefaultCalendar: () => ({
        createEventSeries: (title, start, end, rec, opt) => {
          const id = 'ev' + (++calendar.seq);
          const s = { id, title, start: new Date(start.getTime()), end, rec, opt, popups: [], deleted: false,
            removeAllReminders() { s.popups = []; }, addPopupReminder(m) { s.popups.push(m); },
            getId: () => id, deleteEventSeries() { s.deleted = true; } };
          calendar.series[id] = s;
          return s;
        },
        getEventSeriesById: (id) => calendar.series[id] || null,
      }),
    },
    DocumentApp: {
      create: (name) => {
        const d = { name, text: '', getBody: () => ({ setText: (t) => { d.text = t; } }), saveAndClose: () => {}, getUrl: () => 'https://docs.example.test/' + docs.length };
        docs.push(d);
        return d;
      },
    },
  };
  vm.createContext(ctx);
  vm.runInContext(CODE, ctx, { filename: 'Code.gs' });

  return {
    ctx, sheets, outbox, props, calendar, docs,
    get triggers() { return triggers; },
    setNow: (ms) => { NOW = ms; },
    get now() { return NOW; },
    tab: (n) => sheets[n],
    setSetup: (label, value) => {
      const sh = sheets['Setup'];
      for (let r = 2; r <= sh.getLastRow(); r++) if (sh.cell(r, 1) === label) { sh.set(r, 2, value); return; }
      throw new Error('No setup label ' + label);
    },
    label: (key) => ctx.AP_SETUP.find(f => f[0] === key)[1],
  };
}

module.exports = { makeEnv, Sheet };
