/**
 * T1D Autopilot v1.0
 * Organization tool only — NOT medical advice. It never suggests doses, carb ratios,
 * corrections or treatment. It only tracks supplies, dates and reminders YOU enter.
 * Everything stays inside your own Google account.
 *
 * Install: Extensions > Apps Script > paste this file > Save > reload the sheet >
 * menu "T1D Autopilot" > "1. Build my Autopilot" > fill tabs > "2. Turn on alerts".
 */

var AP_TABS = {
  start: 'Start Here', setup: 'Setup', supplies: 'Supplies', reminders: 'Reminders',
  care: 'Care Calendar', savings: 'Savings Finder', letters: 'Letters',
  travel: 'Travel', card: 'Emergency Card'
};

var AP_SETUP = [
  ['name', 'Your name', ''],
  ['emails', 'Send alerts to (emails, comma between — add a parent/partner too)', ''],
  ['thresholds', 'Extra warning days (on top of delivery time)', '7'],
  ['hour', 'Daily check hour (0-23)', '8'],
  ['newly', 'Newly diagnosed? (Yes/No)', 'No'],
  ['insurance', 'Insurance type (Commercial / Medicare / Medicaid / None)', ''],
  ['maker', 'Insulin maker (Lilly / Novo Nordisk / Sanofi / Not sure)', ''],
  ['insName', 'Insurance company', ''],
  ['memberId', 'Member ID', ''],
  ['dob', 'Date of birth', ''],
  ['doctor', 'Doctor / clinic', ''],
  ['doctorPhone', 'Doctor phone', ''],
  ['pharmacy', 'Pharmacy / supply company', ''],
  ['ec1', 'Emergency contact 1 (name + phone)', ''],
  ['ec2', 'Emergency contact 2 (name + phone)', ''],
  ['tripDays', 'Next trip length in days (for the Travel tab)', ''],
  ['tripExtra', 'Travel extra % (ADA suggests packing twice what you need = 100)', '100'],
  ['lastRun', 'Last automatic check (filled in by Autopilot)', '']
];

var AP_SUPPLY_HEAD = ['Item', 'Where', 'Unopened on hand (NOT the one you are using)', '1 lasts (days)', 'Counted on',
  'Expires', 'Reorder from', 'Delivery takes (days)', 'Ordered on', 'Days left', 'Runs out', 'Status'];
var AP_SC = { count: 3, counted: 5, ordered: 9, out: 10, ncol: 12 };
var AP_DEFAULT_LEAD = 5;
var AP_REMINDER_HEAD = ['What', 'Time', 'Repeat', 'Starts', 'Status', 'Calendar ID (auto)'];
var AP_CARE_HEAD = ['Check-up', 'Every (months)', 'Last done', 'Next due', 'Status'];
var AP_EXPIRY_TH = [30, 7, 0];
var AP_CARE_TH = [14, 0];
var AP_MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
var AP_DAYS = { sun: 0, mon: 1, tue: 2, wed: 3, thu: 4, fri: 5, sat: 6 };
var AP_INFO_DATE = '2026';

/* ======================= Pure logic (no Google calls) ======================= */

function apIsDate(v) { return Object.prototype.toString.call(v) === '[object Date]' && !isNaN(v.getTime()); }
function apDay(d) { d = new Date(d.getTime()); return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
function apAddDays(d, n) { var x = apDay(d); x.setDate(x.getDate() + n); return x; }
function apDaysBetween(a, b) { return Math.round((apDay(b).getTime() - apDay(a).getTime()) / 86400000); }
function apIso(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
function apFmt(d) { return AP_MONTHS[d.getMonth()] + ' ' + d.getDate(); }

function apAddMonths(d, n) {
  var y = d.getFullYear(), m = d.getMonth() + n;
  var last = new Date(y, m + 1, 0).getDate();
  return new Date(y, m, Math.min(d.getDate(), last));
}

function apNum(v) {
  if (v === null || v === undefined) return null;
  if (typeof v === 'number') return isFinite(v) ? v : null;
  var s = String(v).trim().replace(/[, ]/g, '');
  if (!/^-?\d*\.?\d+$/.test(s)) return null;
  return Number(s);
}

function apDate(v) {
  if (apIsDate(v)) return apDay(v);
  if (v === null || v === undefined || v === '') return null;
  var s = String(v).trim(), m;
  if ((m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/))) return new Date(+m[1], +m[2] - 1, +m[3]);
  if ((m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})$/))) {
    var y = +m[3]; if (y < 100) y += 2000;
    return new Date(y, +m[1] - 1, +m[2]);
  }
  return null;
}

function apThresholds(v) {
  var n = apNum(String(v === undefined || v === '' ? '7' : v).split(/[,\s]+/)[0]);
  return n === null || n < 0 ? 7 : n;
}

function apSupply(r, today, extra) {
  var s = {
    item: String(r[0] || '').trim(), where: String(r[1] || '').trim() || 'Home',
    onHand: apNum(r[2]), lasts: apNum(r[3]), counted: apDate(r[4]),
    expires: apDate(r[5]), source: String(r[6] || '').trim(),
    lead: apNum(r[7]), ordered: apDate(r[8])
  };
  if (!s.item) return null;
  if (s.lead === null || s.lead < 0) s.lead = AP_DEFAULT_LEAD;
  if (s.onHand === null || s.onHand < 0 || s.lasts === null || s.lasts <= 0 || !s.counted) {
    s.valid = false;
    s.status = 'CHECK: fill Unopened on hand, 1 lasts (days), Counted on';
    return s;
  }
  s.valid = true;
  s.runOut = apAddDays(s.counted, Math.floor(s.onHand * s.lasts));
  s.daysLeft = apDaysBetween(today, s.runOut);
  s.soonAt = s.lead + (extra === undefined ? 7 : extra);
  s.urgentAt = s.lead + 2;
  if (s.expires) s.expiresIn = apDaysBetween(today, s.expires);
  if (s.expires && s.expiresIn < 0) s.status = 'EXPIRED — replace';
  else if (s.ordered) s.status = 'Ordered ' + apFmt(s.ordered) + ' — update the count when it arrives';
  else if (s.daysLeft <= 0) s.status = 'OUT — reorder now';
  else if (s.daysLeft <= s.urgentAt) s.status = 'ORDER TODAY — ' + s.daysLeft + ' days left, delivery ~' + s.lead;
  else if (s.daysLeft <= s.soonAt) s.status = 'Reorder this week';
  else s.status = 'OK';
  return s;
}

function apCare(r, today) {
  var c = { name: String(r[0] || '').trim(), every: apNum(r[1]), last: apDate(r[2]) };
  if (!c.name) return null;
  if (c.every === null || c.every <= 0 || !c.last) {
    c.valid = false; c.status = 'CHECK: fill Every (months) and Last done'; return c;
  }
  c.valid = true;
  c.due = apAddMonths(c.last, Math.round(c.every));
  c.daysUntil = apDaysBetween(today, c.due);
  c.status = c.daysUntil < 0 ? 'OVERDUE' : c.daysUntil === 0 ? 'DUE TODAY' :
    c.daysUntil <= 14 ? 'Due in ' + c.daysUntil + ' days — book it' : 'OK';
  return c;
}

/** Smallest threshold the value has crossed, or null. th sorted high→low. */
function apHit(value, th) {
  var hit = null;
  for (var i = 0; i < th.length; i++) if (value <= th[i]) hit = th[i];
  return hit;
}

/**
 * Decide which alerts to send today. Each threshold fires once per supply cycle;
 * "OUT" repeats daily so it can't be missed. Returns {alerts, state}.
 */
function apPlan(supplies, care, today, th, state) {
  state = state || {};
  var alerts = [], next = {}, todayKey = apIso(today);

  function once(key, value, levels, makeMsg) {
    var hit = apHit(value, levels), prev = state[key];
    if (hit !== null && (prev === undefined || hit < prev)) { alerts.push(makeMsg(hit)); next[key] = hit; }
    else if (prev !== undefined) next[key] = prev;
  }

  (supplies || []).forEach(function (s) {
    if (!s || !s.valid) return;
    var where = s.where && s.where !== 'Home' ? ' (' + s.where + ')' : '';
    var from = s.source ? ' Reorder from: ' + s.source + '.' : '';
    var key = 'S|' + s.item + '|' + s.where + '|' + apIso(s.runOut);
    function daily(k, msg) {
      if (state[k] !== todayKey) alerts.push(msg);
      next[k] = todayKey;
    }
    if (s.ordered) {
      var since = apDaysBetween(s.ordered, today), checkAt = s.lead + 2;
      if (since >= checkAt && (since - checkAt) % 3 === 0) {
        daily(key + '|arrive', { level: 'ARRIVE', priority: s.daysLeft <= 0 ? 0 : 2, text: 'Did your ' + s.item + where +
          ' order arrive? You ordered ' + apFmt(s.ordered) + '. If yes, update "Unopened on hand". If not, call your supplier.' + from });
      }
      if (s.daysLeft <= 0) daily(key + '|out', { level: 'OUT', priority: 0, text: 'OUT: ' + s.item + where +
        ' ran out by Autopilot\'s count and your order isn\'t marked as arrived. Update the count, or call your supplier.' + from });
    } else if (s.daysLeft <= 0) {
      daily(key + '|out', { level: 'OUT', priority: 0, text: 'OUT: ' + s.item + where + ' ran out by Autopilot\'s count. Reorder now, or update the count if you have more.' + from });
    } else if (s.daysLeft <= s.urgentAt) {
      daily(key + '|urgent', { level: 'URGENT', priority: 1, text: 'ORDER TODAY: ' + s.item + where + ' — about ' + s.daysLeft +
        ' day' + (s.daysLeft === 1 ? '' : 's') + ' left and delivery takes ~' + s.lead + '. After you order, type today\'s date in "Ordered on" to stop these.' + from });
    } else if (s.daysLeft <= s.soonAt) {
      if (state[key + '|soon'] === undefined) alerts.push({ level: 'SOON', priority: 2, text: 'Reorder this week: ' + s.item + where +
        ' — about ' + s.daysLeft + ' days left (runs out ' + apFmt(s.runOut) + '), delivery takes ~' + s.lead + ' days.' + from });
      next[key + '|soon'] = 1;
    }
    if (s.expires) {
      once('E|' + s.item + '|' + s.where + '|' + apIso(s.expires), s.expiresIn, AP_EXPIRY_TH, function (hit) {
        return {
          level: 'EXPIRY', priority: hit === 0 ? 1 : 3,
          text: s.expiresIn < 0 ? 'EXPIRED: ' + s.item + where + ' expired ' + apFmt(s.expires) + '. Replace it.' :
            'Expiring: ' + s.item + where + ' expires ' + apFmt(s.expires) + ' (' + s.expiresIn + ' days).'
        };
      });
    }
  });

  (care || []).forEach(function (c) {
    if (!c || !c.valid) return;
    var key = 'C|' + c.name + '|' + apIso(c.due);
    if (c.daysUntil < 0) {
      var wk = Math.floor(-c.daysUntil / 7), k2 = key + '|overdue', prevW = state[k2];
      var neverWarned = state[key] === undefined && prevW === undefined;
      if (neverWarned || (wk >= 1 && (prevW === undefined || prevW < wk))) {
        alerts.push({ level: 'CARE', priority: 2, text: 'Overdue: ' + c.name + ' was due ' + apFmt(c.due) + '. Book it, then update "Last done".' });
        next[k2] = wk;
      } else if (prevW !== undefined) next[k2] = prevW;
      next[key] = 0;
    } else {
      once(key, c.daysUntil, AP_CARE_TH, function (hit) {
        return { level: 'CARE', priority: 3, text: (hit === 0 ? 'Due today: ' : 'Coming up: ') + c.name + ' — due ' + apFmt(c.due) + '. Book it now.' };
      });
    }
  });

  alerts.sort(function (a, b) { return a.priority - b.priority; });
  return { alerts: alerts, state: next };
}

function apEmail(alerts, name) {
  var n = alerts.length;
  var subject = 'T1D Autopilot: ' + (alerts.some(function (a) { return a.priority <= 1; }) ? 'URGENT — ' : '') +
    n + ' thing' + (n === 1 ? '' : 's') + ' need' + (n === 1 ? 's' : '') + ' you';
  var body = 'Hey' + (name ? ' ' + name : '') + ',\n\n' +
    alerts.map(function (a) { return '• ' + a.text; }).join('\n') +
    '\n\nOpen your T1D Autopilot sheet to update counts or dates.\n' +
    '— T1D Autopilot (organization tool, not medical advice)';
  return { subject: subject, body: body };
}

function apTravel(supplies, tripDays, extraPct) {
  var days = apNum(tripDays), extra = apNum(extraPct);
  if (days === null || days <= 0) return [];
  if (extra === null || extra < 0) extra = 0;
  var byItem = {}, order = [];
  (supplies || []).forEach(function (s) {
    if (!s || !s.valid) return;
    if (!byItem[s.item]) { byItem[s.item] = { item: s.item, lasts: s.lasts, have: 0 }; order.push(s.item); }
    byItem[s.item].have += s.onHand;
  });
  return order.map(function (k) {
    var b = byItem[k], need = Math.ceil(days / b.lasts), pack = Math.ceil(need * (1 + extra / 100));
    return { item: b.item, need: need, pack: pack, have: b.have, short: Math.max(0, pack - b.have) };
  });
}

function apSavings(insurance, maker) {
  var ins = String(insurance || '').toLowerCase(), mk = String(maker || '').toLowerCase();
  var out = [];
  var lilly = mk.indexOf('lilly') >= 0, novo = mk.indexOf('novo') >= 0, sanofi = mk.indexOf('sanofi') >= 0;
  var any = !(lilly || novo || sanofi);
  if (ins.indexOf('medicare') >= 0) {
    out.push(['Medicare $35 insulin cap', 'Medicare covers insulin at no more than $35 per month\'s supply (federal law since 2023).',
      'If you are charged more, call your Part D plan or 1-800-MEDICARE.']);
  } else if (ins.indexOf('medicaid') >= 0) {
    out.push(['Your state Medicaid plan', 'Insulin copays on Medicaid are usually very low or $0.',
      'Call the number on your Medicaid card and ask what your insulin copay should be.']);
  } else {
    if (lilly || any) out.push(['Lilly Insulin Value Program', 'Lilly has offered its insulins for $35/month for people with commercial insurance or no insurance.', 'Search "Lilly Insulin Value Program".']);
    if (novo || any) out.push(['NovoCare (MyInsulinRx / Patient Assistance)', 'Novo Nordisk has offered $35 insulin with commercial insurance, and free insulin for some uninsured people with low income.', 'Search "NovoCare insulin".']);
    if (sanofi || any) out.push(['Sanofi Insulins Valyou / Copay Program', 'Sanofi has offered $35/month insulin for uninsured people and copay help for commercial insurance.', 'Search "Sanofi Insulins Valyou".']);
  }
  out.push(['GetInsulin.org (Beyond Type 1)', 'Free tool that matches you to the cheapest way to get your insulin based on your situation.', 'Go to getinsulin.org.']);
  out.push(['Your state\'s copay cap', 'Many states cap insulin copays for state-regulated insurance plans.', 'Search "[your state] insulin copay cap".']);
  return out;
}

function apFill(text, data) {
  return String(text || '').replace(/\{\{(\w+)\}\}/g, function (m, k) {
    return data[k] !== undefined && data[k] !== '' ? String(data[k]) : '[' + k + ']';
  });
}

function apParseTime(v) {
  if (apIsDate(v)) return { h: v.getHours(), m: v.getMinutes() };
  var m = String(v || '').trim().toLowerCase().match(/^(\d{1,2})(?::(\d{2}))?\s*(am|pm|a|p)?$/);
  if (!m) return null;
  var h = +m[1], min = m[2] ? +m[2] : 0, ap = m[3];
  if (ap) { if (h < 1 || h > 12) return null; if (ap[0] === 'p' && h < 12) h += 12; if (ap[0] === 'a' && h === 12) h = 0; }
  if (h > 23 || min > 59) return null;
  return { h: h, m: min };
}

function apParseRepeat(v) {
  var s = String(v || '').trim().toLowerCase();
  if (s === '' || s === 'daily' || s === 'every day') return { type: 'daily', interval: 1 };
  var m = s.match(/^every\s+(\d+)\s+days?$/);
  if (m && +m[1] >= 1) return { type: 'daily', interval: +m[1] };
  m = s.match(/^weekly\s*:?\s*(.+)$/);
  if (m) {
    var days = m[1].split(/[,\s]+/).map(function (d) { return AP_DAYS[d.slice(0, 3)]; })
      .filter(function (d) { return d !== undefined; });
    if (days.length) return { type: 'weekly', days: days };
  }
  return null;
}

/* ======================= Sheet adapters (Google calls) ======================= */

function apSS() { return SpreadsheetApp.getActiveSpreadsheet(); }

function apTab(name) {
  var ss = apSS();
  return ss.getSheetByName(name) || ss.insertSheet(name);
}

function apRows(sh, cols) {
  var n = sh.getLastRow() - 1;
  return n < 1 ? [] : sh.getRange(2, 1, n, cols).getValues();
}

function apReadSetup() {
  var sh = apTab(AP_TABS.setup), rows = apRows(sh, 2), byLabel = {}, out = {};
  rows.forEach(function (r) { byLabel[String(r[0]).trim()] = r[1]; });
  AP_SETUP.forEach(function (f) { out[f[0]] = byLabel[f[1]] !== undefined ? byLabel[f[1]] : f[2]; });
  return out;
}

function apWriteSetupValue(key, value) {
  var sh = apTab(AP_TABS.setup), rows = apRows(sh, 1);
  var label = AP_SETUP.filter(function (f) { return f[0] === key; })[0][1];
  for (var i = 0; i < rows.length; i++) if (String(rows[i][0]).trim() === label) { sh.getRange(i + 2, 2).setValue(value); return; }
}

function onOpen() {
  SpreadsheetApp.getUi().createMenu('T1D Autopilot')
    .addItem('1. Build my Autopilot', 'setupAutopilot')
    .addItem('2. Turn on alerts + reminders', 'turnOnAlerts')
    .addSeparator()
    .addItem('Refresh everything now', 'refreshAll')
    .addItem('Sync reminders to my phone', 'syncReminders')
    .addItem('Send me today\'s alerts now', 'dailyCheck')
    .addItem('Make an insurance letter', 'makeLetter')
    .addSeparator()
    .addItem('Turn everything off', 'turnOff')
    .addToUi();
}

/** When you change "Unopened on hand", stamp today's date and refresh. */
function onEdit(e) {
  if (!e || !e.range) return;
  var sh = e.range.getSheet();
  if (sh.getName() !== AP_TABS.supplies || e.range.getRow() < 2) return;
  if (e.range.getColumn() === AP_SC.count) {
    sh.getRange(e.range.getRow(), AP_SC.counted).setValue(apDay(new Date()));
    sh.getRange(e.range.getRow(), AP_SC.ordered).setValue('');
  }
  if (e.range.getColumn() <= AP_SC.ordered) apRefreshSupplies(apDay(new Date()), apThresholds(apReadSetup().thresholds));
}

function setupAutopilot() {
  var ss = apSS();
  var start = apTab(AP_TABS.start);
  if (start.getLastRow() === 0) {
    start.getRange(1, 1, 1, 2).setValues([['Done?', 'Start here — 10 minutes, then it runs itself']]);
    var steps = [
      'Setup tab: add your name and the emails that should get alerts (add a parent/partner if you want).',
      'Supplies tab: one row per thing you use. "Unopened on hand" = units NOT yet opened — never count the one you are wearing/using (our tests showed counting it makes you run out). "Delivery takes" = how many days your pharmacy/supplier usually takes. "1 lasts (days)": Dexcom G7 = 10, Libre 3 = 14, Omnipod = 3, infusion set = 2-3, strips at 4/day = 0.25.',
      'Same item in two places (home + school + bag)? Give each its own row with a different "Where".',
      'Reminders tab: type YOUR times (e.g. 9:00 PM) and how often. We never suggest doses or times.',
      'Care Calendar tab: fill "Last done" dates. Change "Every (months)" to what your doctor says.',
      'Menu T1D Autopilot > 2. Turn on alerts + reminders. Google will warn "unverified app" — click Advanced > Go to T1D Autopilot. That just means the script is yours, not Google\'s.',
      'When you order: type the date in "Ordered on" (stops the ORDER TODAY nags). When it arrives: change "Unopened on hand" — the dates update themselves.',
      'Newly diagnosed? Check the Savings Finder tab on day one, and ask your care team about CGMs and pumps.',
      'Find your people: Beyond Type 1 and Breakthrough T1D have free communities and guides.'
    ];
    start.getRange(2, 1, steps.length, 2).setValues(steps.map(function (s) { return [false, s]; }));
    start.getRange(2, 1, steps.length, 1).insertCheckboxes();
    start.getRange(steps.length + 3, 2).setValue('T1D Autopilot is an organization tool, not medical advice. Always follow your care team.');
  }

  var setup = apTab(AP_TABS.setup);
  if (setup.getLastRow() === 0) {
    setup.getRange(1, 1, 1, 2).setValues([['Setting', 'Your answer']]);
    setup.getRange(2, 1, AP_SETUP.length, 2).setValues(AP_SETUP.map(function (f) { return [f[1], f[2]]; }));
  }

  var sup = apTab(AP_TABS.supplies);
  if (sup.getLastRow() === 0) {
    sup.getRange(1, 1, 1, AP_SUPPLY_HEAD.length).setValues([AP_SUPPLY_HEAD]);
    var ex = [['CGM sensors', 'Home', '', 10, '', '', '', 5], ['Pump pods / infusion sets', 'Home', '', 3, '', '', '', 5],
      ['Insulin (vials or pen boxes)', 'Home', '', '', '', '', '', 2], ['Test strips', 'Home', '', 0.25, '', '', '', 2],
      ['Glucagon', 'Bag', '', '', '', '', '', 2]];
    sup.getRange(2, 1, ex.length, 8).setValues(ex);
    sup.getRange(2, 5, 200, 2).setNumberFormat('mmm d, yyyy');
    sup.getRange(2, 9, 200, 1).setNumberFormat('mmm d, yyyy');
    sup.getRange(2, 11, 200, 1).setNumberFormat('mmm d, yyyy');
  }

  var rem = apTab(AP_TABS.reminders);
  if (rem.getLastRow() === 0) {
    rem.getRange(1, 1, 1, AP_REMINDER_HEAD.length).setValues([AP_REMINDER_HEAD]);
    rem.getRange(2, 1, 3, 3).setValues([['Take insulin', '', 'Daily'], ['Change CGM sensor', '', 'Every 10 days'], ['Change pod / site', '', 'Every 3 days']]);
  }

  var care = apTab(AP_TABS.care);
  if (care.getLastRow() === 0) {
    care.getRange(1, 1, 1, AP_CARE_HEAD.length).setValues([AP_CARE_HEAD]);
    care.getRange(2, 1, 6, 2).setValues([['Endocrinologist visit / A1C', 3], ['Eye exam (dilated)', 12], ['Foot exam', 12],
      ['Dental cleaning', 6], ['Kidney labs', 12], ['Renew prescriptions', 12]]);
    care.getRange(9, 1).setValue('Common schedule only — change "Every (months)" to what your doctor says.');
  }

  var letters = apTab(AP_TABS.letters);
  if (letters.getLastRow() === 0) {
    letters.getRange(1, 1, 1, 2).setValues([['Letter', 'Text (edit freely — {{Name}} and friends fill in automatically)']]);
    letters.getRange(2, 1, 4, 2).setValues(apLetterTemplates());
  }

  refreshAll();
  SpreadsheetApp.getUi && apToast('Built! Fill in Setup + Supplies, then menu > 2. Turn on alerts.');
}

function apLetterTemplates() {
  var sig = '\n\nThank you,\n{{Name}}\nDate of birth: {{DOB}}\nMember ID: {{MemberID}}';
  return [
    ['Early refill override (to insurance or pharmacy)',
      '{{Today}}\n\nTo: {{Insurance}}\nRe: Early refill request for {{Item}}\n\nHello,\n\nI am asking for an early refill override for {{Item}}. I have type 1 diabetes and this supply is necessary for my daily care. My supply will run out on {{RunOut}} and I need the refill before then. Reason: [travel / lost or damaged supply / my doctor changed how much I use].\n\nPlease approve the override or tell me exactly what you need from me or my doctor ({{Doctor}}, {{DoctorPhone}}).' + sig],
    ['Ask my doctor\'s office to file a prior authorization',
      '{{Today}}\n\nTo: {{Doctor}}\nRe: Prior authorization needed for {{Item}}\n\nHello,\n\nMy insurance ({{Insurance}}, member ID {{MemberID}}) says {{Item}} needs a prior authorization. Could your office please submit it? My pharmacy/supplier is {{Pharmacy}}. My current supply runs out around {{RunOut}}.\n\nPlease let me know if you need anything from me.' + sig],
    ['Appeal a denied claim',
      '{{Today}}\n\nTo: {{Insurance}} — Appeals\nRe: Appeal of denial for {{Item}}\n\nHello,\n\nI am appealing the denial of coverage for {{Item}}. I have type 1 diabetes, and my doctor ({{Doctor}}) has prescribed this as medically necessary for my care. Please review this appeal and send me your decision in writing, along with the specific policy used to make it. A letter of medical necessity from my doctor is [attached / being sent separately].\n\nClaim / reference number: [number from your denial letter]' + sig],
    ['Formulary exception (my brand isn\'t covered)',
      '{{Today}}\n\nTo: {{Insurance}}\nRe: Formulary exception request for {{Item}}\n\nHello,\n\nI am requesting a formulary exception so that {{Item}} is covered. My doctor ({{Doctor}}, {{DoctorPhone}}) can confirm why this specific product is needed for my care. Please tell me what forms my doctor needs to complete and the timeline for a decision.' + sig]
  ];
}

function apToast(msg) { try { apSS().toast(msg, 'T1D Autopilot', 8); } catch (e) { } }

function apRefreshSupplies(today, th) {
  var sh = apTab(AP_TABS.supplies), rows = apRows(sh, AP_SC.ncol);
  var list = rows.map(function (r) { return apSupply(r, today, th); });
  if (rows.length) {
    sh.getRange(2, AP_SC.out, rows.length, 3).setValues(list.map(function (s) {
      if (!s) return ['', '', ''];
      return s.valid ? [s.daysLeft, s.runOut, s.status] : ['', '', s.status];
    }));
  }
  return list;
}

function apRefreshCare(today) {
  var sh = apTab(AP_TABS.care), rows = apRows(sh, 5);
  var list = rows.map(function (r) { return String(r[0]).indexOf('Common schedule') === 0 ? null : apCare(r, today); });
  if (rows.length) {
    sh.getRange(2, 4, rows.length, 2).setValues(list.map(function (c) {
      if (!c) return ['', ''];
      return c.valid ? [c.due, c.status] : ['', c.status];
    }));
  }
  return list;
}

function apWriteTable(name, head, rows) {
  var sh = apTab(name);
  sh.clearContents();
  sh.getRange(1, 1, 1, head.length).setValues([head]);
  if (rows.length) sh.getRange(2, 1, rows.length, head.length).setValues(rows);
}

/** Recalculate every tab. Returns what dailyCheck needs. */
function refreshAll() {
  var today = apDay(new Date()), setup = apReadSetup(), th = apThresholds(setup.thresholds);
  var supplies = apRefreshSupplies(today, th), care = apRefreshCare(today);

  apWriteTable(AP_TABS.savings, ['Option', 'What it is', 'How to get it'],
    apSavings(setup.insurance, setup.maker).concat([['', '', ''],
      ['Note', 'Programs change. This list was written in ' + AP_INFO_DATE + ' — always confirm on the program\'s own site.', '']]));

  apWriteTable(AP_TABS.travel, ['Item', 'You need', 'Pack (with extra)', 'You have', 'Short by'],
    apTravel(supplies, setup.tripDays, setup.tripExtra).map(function (t) { return [t.item, t.need, t.pack, t.have, t.short || '']; }));

  apWriteTable(AP_TABS.card, ['EMERGENCY CARD — print, cut out, keep in your wallet', ''], [
    ['Name', setup.name], ['Medical', 'I have TYPE 1 DIABETES and use insulin.'],
    ['If I seem confused, drunk, or pass out', 'I may have LOW BLOOD SUGAR. Call 911.'],
    ['Emergency contact', setup.ec1], ['Emergency contact', setup.ec2],
    ['Doctor', [setup.doctor, setup.doctorPhone].filter(String).join(' — ')]
  ]);
  return { today: today, setup: setup, th: th, supplies: supplies, care: care };
}

function apLoadState() {
  var raw = PropertiesService.getDocumentProperties().getProperty('apState');
  try { return raw ? JSON.parse(raw) : {}; } catch (e) { return {}; }
}
function apSaveState(s) { PropertiesService.getDocumentProperties().setProperty('apState', JSON.stringify(s)); }

/** Runs every morning. Sends ONE email only if something needs you. */
function dailyCheck() {
  var r = refreshAll();
  var plan = apPlan(r.supplies, r.care, r.today, r.th, apLoadState());
  if (plan.alerts.length) {
    var to = String(r.setup.emails || '').split(/[,;\s]+/).filter(function (e) { return /@/.test(e); });
    if (!to.length) to = [Session.getEffectiveUser().getEmail()];
    var mail = apEmail(plan.alerts, r.setup.name);
    MailApp.sendEmail({ to: to.join(','), subject: mail.subject, body: mail.body });
  }
  apSaveState(plan.state);
  apWriteSetupValue('lastRun', new Date());
  return plan.alerts;
}

function apCalWeekday(d) {
  var W = CalendarApp.Weekday;
  return [W.SUNDAY, W.MONDAY, W.TUESDAY, W.WEDNESDAY, W.THURSDAY, W.FRIDAY, W.SATURDAY][d];
}

/** Turns each Reminders row into a repeating Google Calendar event with a phone pop-up. */
function syncReminders() {
  var sh = apTab(AP_TABS.reminders), rows = apRows(sh, 6), cal = CalendarApp.getDefaultCalendar(), made = 0;
  rows.forEach(function (r, i) {
    var old = String(r[5] || '');
    if (old) { try { var o = cal.getEventSeriesById(old); if (o) o.deleteEventSeries(); } catch (e) { } }
    var what = String(r[0] || '').trim(), t = apParseTime(r[1]), rep = apParseRepeat(r[2]), status = '', id = '';
    if (what) {
      if (!t) status = 'CHECK: add your time, like 9:00 PM';
      else if (!rep) status = 'CHECK: Repeat = Daily, Weekly: Mon, Thu, or Every 10 days';
      else {
        var start = apDate(r[3]) || apDay(new Date());
        start.setHours(t.h, t.m, 0, 0);
        var end = new Date(start.getTime() + 15 * 60000), rec = CalendarApp.newRecurrence();
        if (rep.type === 'weekly') rec.addWeeklyRule().onlyOnWeekdays(rep.days.map(apCalWeekday));
        else rec.addDailyRule().interval(rep.interval);
        var series = cal.createEventSeries('⏰ ' + what, start, end, rec,
          { description: 'From T1D Autopilot. Change it in the Reminders tab, then menu > Sync reminders.' });
        series.removeAllReminders();
        series.addPopupReminder(0);
        id = series.getId(); status = 'ON — phone alert ' + String(r[2] || 'Daily'); made++;
      }
    }
    sh.getRange(i + 2, 5, 1, 2).setValues([[status, id]]);
  });
  return made;
}

function turnOnAlerts() {
  ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() === 'dailyCheck') ScriptApp.deleteTrigger(t); });
  var hour = apNum(apReadSetup().hour); if (hour === null || hour < 0 || hour > 23) hour = 8;
  ScriptApp.newTrigger('dailyCheck').timeBased().everyDays(1).atHour(Math.floor(hour)).create();
  var made = syncReminders();
  var sent = dailyCheck();
  apToast('Autopilot ON. Daily check at ' + hour + ':00, ' + made + ' phone reminders, ' + sent.length + ' alerts sent now.');
}

function turnOff() {
  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  var sh = apTab(AP_TABS.reminders), rows = apRows(sh, 6), cal = CalendarApp.getDefaultCalendar();
  rows.forEach(function (r, i) {
    if (r[5]) { try { var o = cal.getEventSeriesById(String(r[5])); if (o) o.deleteEventSeries(); } catch (e) { } }
    if (r[0]) sh.getRange(i + 2, 5, 1, 2).setValues([['OFF', '']]);
  });
  apToast('Autopilot is off. Your data is still here.');
}

/** Builds a filled-in Google Doc letter. */
function makeLetter(letterRow, itemName) {
  var ui = null;
  if (letterRow === undefined) {
    ui = SpreadsheetApp.getUi();
    var a = ui.prompt('Which letter?', '1 = Early refill, 2 = Prior authorization, 3 = Appeal, 4 = Formulary exception', ui.ButtonSet.OK_CANCEL);
    if (a.getSelectedButton() !== ui.Button.OK) return null;
    letterRow = apNum(a.getResponseText());
    var b = ui.prompt('Which supply is it for?', 'Type it like it is in your Supplies tab (e.g. CGM sensors)', ui.ButtonSet.OK_CANCEL);
    if (b.getSelectedButton() !== ui.Button.OK) return null;
    itemName = b.getResponseText();
  }
  var rows = apRows(apTab(AP_TABS.letters), 2), tpl = rows[(letterRow || 1) - 1];
  if (!tpl) return null;
  var r = refreshAll(), s = r.setup;
  var sup = r.supplies.filter(function (x) { return x && x.valid && x.item.toLowerCase() === String(itemName || '').trim().toLowerCase(); })[0];
  var text = apFill(tpl[1], {
    Name: s.name, DOB: apIsDate(s.dob) ? apFmt(s.dob) + ', ' + s.dob.getFullYear() : s.dob,
    MemberID: s.memberId, Insurance: s.insName, Doctor: s.doctor, DoctorPhone: s.doctorPhone,
    Pharmacy: s.pharmacy, Item: itemName, Today: apFmt(r.today) + ', ' + r.today.getFullYear(),
    RunOut: sup ? apFmt(sup.runOut) : ''
  });
  var doc = DocumentApp.create(tpl[0] + ' — ' + (itemName || ''));
  doc.getBody().setText(text);
  doc.saveAndClose();
  if (ui) ui.alert('Your letter is ready (fill in anything in [brackets]):\n' + doc.getUrl());
  return { url: doc.getUrl(), text: text };
}
