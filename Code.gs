/************************************************************
 * SWM মাস্টার সমীক্ষা — Google Apps Script Web App
 * SWM Master Survey — Hariharpara Development Block, Murshidabad
 *
 * SETUP / চালু করার ধাপ:
 *  1. যে Google Sheet-এ তথ্য জমা হবে সেটি খুলুন
 *  2. Extensions → Apps Script → এই কোড Code.gs-এ পেস্ট করুন
 *  3. File → New → HTML file → নাম দিন  Index  (হুবহু এই নাম) → Index.html-এর কোড পেস্ট করুন
 *  4. উপরের ফাংশন তালিকা থেকে  setupSurveyors  এবং  setupVillages  একবার করে Run করুন
 *     → "Surveyors" শীটে সার্ভেয়ারের কোড, নাম ও GP বসান
 *     → "Villages" শীটে GP অনুযায়ী গ্রামের নাম বসান (এক গ্রাম = এক সারি)
 *  5. Deploy → New deployment → Web app
 *       Execute as     : Me
 *       Who has access : Anyone
 *     → Deploy → অনুমতি দিন → Web app URL কপি করে সার্ভেয়ারদের পাঠান
 ************************************************************/

var SHEET_NAME    = 'Responses';
var SUMMARY_NAME  = 'Summary';
var SURVEYOR_NAME = 'Surveyors';
var VILLAGE_NAME  = 'Villages';

var HEADERS = [
  'Serial', 'Timestamp', 'Entry ID', 'Surveyor Code', 'Surveyor', 'Survey Date',
  'Gram Panchayat', 'Ward No', 'Mouza/Para',
  'Generator Category', 'Household/Institution Name', 'Head/Owner Name', 'Mobile', 'Family Members',
  'Wet (kg/day)', 'Dry (kg/day)', 'Sanitary (kg/day)', 'Special Care (kg/day)', 'Total (kg/day)',
  'Segregation Practice', 'Bins at Home', 'Present Disposal Method',
  'Willing to Pay User Fee', 'Amount Willing (Rs/month)', 'GVP Nearby', 'Remarks',
  'Latitude', 'Longitude'
];
// কলাম নম্বর / column numbers
var C = { code:4, surveyor:5, date:6, gp:7, cat:10, name:11, wet:15, dry:16, san:17, spc:18, total:19, seg:20, pay:23 };

var GP_LIST = [
  'বেহেড়িয়া (Beharia)', 'চোঁয়া (Choa)', 'ধরমপুর (Dharampur)', 'হরিহরপাড়া (Hariharpara)',
  'হুমাইপুর (Humaipur)', 'খিদিরপুর (Khidirpur)', 'মালোপাড়া (Malopara)', 'রায়পুর (Raipur)',
  'রুকুনপুর (Rukunpur)', 'স্বরূপপুর (Swaruppur)'
];

/* ─────────────────────────── Web App ─────────────────────────── */

function doGet() {
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('SWM সমীক্ষা — হরিহরপাড়া')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, maximum-scale=1')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

/* ─────────────────────────── Sheets ─────────────────────────── */

function getSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) {
    sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS])
      .setFontWeight('bold').setBackground('#1F4E79').setFontColor('#FFFFFF')
      .setVerticalAlignment('middle').setWrap(true);
    sh.setFrozenRows(1);
    sh.setRowHeight(1, 42);
  }
  return sh;
}

/** একবার Run করুন — সার্ভেয়ার তালিকার শীট তৈরি করে / Run once to create the surveyor list */
function setupSurveyors() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SURVEYOR_NAME);
  if (sh) return SURVEYOR_NAME + ' শীট আগে থেকেই আছে';
  sh = ss.insertSheet(SURVEYOR_NAME);
  var head = ['Code', 'Name', 'Mobile', 'Assigned GP', 'PIN (optional)', 'Active',
              'Assigned Villages (optional)'];
  sh.getRange(1, 1, 1, head.length).setValues([head])
    .setFontWeight('bold').setBackground('#1F4E79').setFontColor('#FFFFFF');
  sh.setFrozenRows(1);
  var rows = GP_LIST.map(function (gp, i) {
    return ['SV' + ('0' + (i + 1)).slice(-2), '', '', gp, '', 'Yes', ''];
  });
  rows.push(['ADMIN', 'Block Office', '', 'ALL', '', 'Yes', '']);
  sh.getRange(2, 1, rows.length, head.length).setValues(rows);
  sh.getRange(2, 4, rows.length, 1).setWrap(true);
  sh.autoResizeColumns(1, head.length);
  sh.getRange(1, 9).setValue('একজন সার্ভেয়ারকে একাধিক GP দিতে হলে কমা দিয়ে লিখুন। সব GP-র জন্য ALL লিখুন। '
      + 'গ্রাম কলাম খালি রাখলে ওই GP-র সব গ্রাম পাবে। অ্যাপে ADMIN দিয়ে লগইন করেও এই তালিকা বদলানো যায়।')
    .setFontStyle('italic').setFontColor('#5b6b7c');
  return SURVEYOR_NAME + ' শীট তৈরি হয়েছে — কোড ও নাম বসান';
}

function surveyors_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SURVEYOR_NAME);
  if (!sh || sh.getLastRow() < 2) return [];
  var v = sh.getRange(2, 1, sh.getLastRow() - 1, 7).getValues();
  return v.map(function (r, i) {
    return {
      row: i + 2,
      code: String(r[0]).trim(), name: String(r[1]).trim(), mobile: String(r[2]).trim(),
      gpRaw: String(r[3]).trim(), pin: String(r[4]).trim(),
      active: String(r[5]).trim().toLowerCase(), vilRaw: String(r[6] || '').trim()
    };
  }).filter(function (s) { return s.code; });
}

/** লেখা GP-কে তালিকার সঙ্গে মেলায় / match a written GP against the master list */
function matchGp_(txt) {
  var t = String(txt).toLowerCase().replace(/[()]/g, ' ').replace(/\s+/g, ' ').trim();
  if (!t) return null;
  for (var i = 0; i < GP_LIST.length; i++) {
    var g = GP_LIST[i].toLowerCase().replace(/[()]/g, ' ').replace(/\s+/g, ' ').trim();
    if (g === t || g.indexOf(t) > -1) return GP_LIST[i];
  }
  return txt;
}

function gpsOf_(s) {
  if (!s.gpRaw || s.gpRaw.toUpperCase() === 'ALL') return GP_LIST.slice();
  return s.gpRaw.split(/[,;\n]+/).map(matchGp_).filter(function (g) { return g; });
}

/**
 * অ্যান্ড্রয়েড অ্যাপের জন্য API / JSON API used by the Android (Python) app.
 * ওয়েব অ্যাপ ও মোবাইল অ্যাপ — দুটোই এই একই ব্যাক-এন্ড ব্যবহার করে।
 */
function doPost(e) {
  var out;
  try {
    var d = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    switch (d.action) {
      case 'login':       out = login(d.code, d.pin); break;
      case 'getVillages': out = getVillages(d.code);  break;
      case 'getMyData':   out = getMyData(d.code);    break;
      case 'saveEntry':   out = saveEntry(d);         break;
      case 'adminList':   out = adminList(d.code);    break;
      case 'adminSave':   out = adminSave(d.code, d.surveyor); break;
      case 'adminSetActive': out = adminSetActive(d.code, d.target, d.active); break;
      default:            out = { ok: false, error: 'unknown action' };
    }
  } catch (err) {
    out = { ok: false, error: String(err) };
  }
  return ContentService.createTextOutput(JSON.stringify(out))
    .setMimeType(ContentService.MimeType.JSON);
}

/* ─────────────────────── Villages (GP wise) ─────────────────────── */

/** একবার Run করুন — গ্রাম তালিকার শীট তৈরি করে / Run once to create the village list sheet */
function setupVillages() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(VILLAGE_NAME);
  if (sh) return VILLAGE_NAME + ' শীট আগে থেকেই আছে';
  sh = ss.insertSheet(VILLAGE_NAME);
  var head = ['Gram Panchayat', 'Village / Mouza', 'Ward No (optional)'];
  sh.getRange(1, 1, 1, head.length).setValues([head])
    .setFontWeight('bold').setBackground('#1F4E79').setFontColor('#FFFFFF');
  sh.setFrozenRows(1);
  sh.setColumnWidth(1, 220); sh.setColumnWidth(2, 220); sh.setColumnWidth(3, 140);

  // A কলামে গ্রাম পঞ্চায়েতের ড্রপডাউন / dropdown of GP names in column A
  var rule = SpreadsheetApp.newDataValidation().requireValueInList(GP_LIST, true).setAllowInvalid(true).build();
  sh.getRange(2, 1, 1000, 1).setDataValidation(rule);

  sh.getRange(2, 1, 2, 3).setValues([
    [GP_LIST[3], 'উদাহরণ — এখানে গ্রামের নাম লিখুন', ''],
    [GP_LIST[3], 'Example — replace with real village', '']
  ]).setFontColor('#9a6b00');
  sh.getRange(1, 5).setValue(
    'এক গ্রাম = এক সারি। A কলামে GP বাছুন, B কলামে গ্রাম/মৌজার নাম লিখুন। ' +
    'C কলামে ওয়ার্ড নং দিলে অ্যাপে গ্রাম বাছলে ওয়ার্ড নিজে থেকেই বসবে। ' +
    'One village per row; ward is optional.')
    .setFontStyle('italic').setFontColor('#5b6b7c');
  return VILLAGE_NAME + ' শীট তৈরি হয়েছে — GP অনুযায়ী গ্রামের নাম বসান';
}

/** সার্ভেয়ারের GP অনুযায়ী গ্রামের তালিকা / village list for the surveyor's GPs */
function getVillages(code) {
  var auth = login(code);
  if (!auth.ok) return { ok: false, msg: auth.msg };
  var out = { ok: true, byGp: {} };
  auth.gps.forEach(function (g) { out.byGp[g] = []; });
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(VILLAGE_NAME);
  if (!sh || sh.getLastRow() < 2) return out;
  var v = sh.getRange(2, 1, sh.getLastRow() - 1, 3).getValues();
  var seen = {};
  for (var i = 0; i < v.length; i++) {
    var gp = matchGp_(v[i][0]);
    var name = String(v[i][1]).trim();
    if (!gp || !name || !out.byGp[gp]) continue;
    var key = gp + '|' + name;
    if (seen[key]) continue;
    seen[key] = true;
    out.byGp[gp].push({ v: name, w: String(v[i][2] || '').trim() });
  }
  // সার্ভেয়ারকে আলাদা করে গ্রাম দেওয়া থাকলে শুধু সেগুলোই / limit to assigned villages
  var only = null;
  if (auth.vil) {
    only = {};
    auth.vil.split(/[,;\n]+/).forEach(function (t) {
      t = String(t).trim().toLowerCase();
      if (t) only[t] = true;
    });
  }
  Object.keys(out.byGp).forEach(function (g) {
    if (only) {
      out.byGp[g] = out.byGp[g].filter(function (x) {
        return only[x.v.toLowerCase()];
      });
    }
    out.byGp[g].sort(function (a, b) { return a.v.localeCompare(b.v, 'bn'); });
  });
  return out;
}

/* ───────────────── Admin: সার্ভেয়ার ব্যবস্থাপনা ───────────────── */

function isAdmin_(code) {
  var a = login(code);
  return (a.ok && a.isAdmin) ? a : null;
}

/** সব সার্ভেয়ার + GP ও গ্রামের তালিকা (শুধু ADMIN) */
function adminList(code) {
  if (!isAdmin_(code)) return { ok: false, msg: 'শুধু ADMIN পারবে · admin only' };
  var vills = {};
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(VILLAGE_NAME);
  if (sh && sh.getLastRow() > 1) {
    sh.getRange(2, 1, sh.getLastRow() - 1, 2).getValues().forEach(function (r) {
      var gp = matchGp_(r[0]), v = String(r[1]).trim();
      if (!gp || !v) return;
      if (!vills[gp]) vills[gp] = [];
      if (vills[gp].indexOf(v) === -1) vills[gp].push(v);
    });
  }
  var rows = surveyors_().map(function (s) {
    return {
      code: s.code, name: s.name, mobile: s.mobile, pin: s.pin,
      gpRaw: s.gpRaw, vilRaw: s.vilRaw,
      active: !(s.active && s.active !== 'yes' && s.active !== 'হ্যাঁ' && s.active !== 'true'),
      isAdmin: (s.gpRaw || '').toUpperCase() === 'ALL'
    };
  });
  return { ok: true, rows: rows, gpList: GP_LIST, villages: vills };
}

/** সার্ভেয়ার তৈরি বা সম্পাদনা (শুধু ADMIN) */
function adminSave(code, s) {
  if (!isAdmin_(code)) return { ok: false, msg: 'শুধু ADMIN পারবে · admin only' };
  var newCode = String((s && s.code) || '').trim().toUpperCase();
  if (!newCode) return { ok: false, msg: 'কোড দিন · code required' };
  if (!/^[A-Z0-9_-]{2,12}$/.test(newCode)) {
    return { ok: false, msg: 'কোডে শুধু ইংরেজি অক্ষর ও সংখ্যা, ২–১২টি · use A–Z and 0–9 only' };
  }

  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sh = ss.getSheetByName(SURVEYOR_NAME);
    if (!sh) { setupSurveyors(); sh = ss.getSheetByName(SURVEYOR_NAME); }
    if (!String(sh.getRange(1, 7).getValue()).trim()) {
      sh.getRange(1, 7).setValue('Assigned Villages (optional)')
        .setFontWeight('bold').setBackground('#1F4E79').setFontColor('#FFFFFF');
    }

    var old = String((s.oldCode || '')).trim().toUpperCase() || newCode;
    var list = surveyors_();
    var target = null, clash = null;
    list.forEach(function (x) {
      if (x.code.toUpperCase() === old) target = x;
      if (x.code.toUpperCase() === newCode && x.code.toUpperCase() !== old) clash = x;
    });
    if (clash) return { ok: false, msg: 'এই কোড আগে থেকেই আছে · code already exists' };

    var row = [newCode, String(s.name || '').trim(), String(s.mobile || '').trim(),
               String(s.gpRaw || '').trim(), String(s.pin || '').trim(),
               s.active === false ? 'No' : 'Yes', String(s.vilRaw || '').trim()];
    var r = target ? target.row : sh.getLastRow() + 1;
    sh.getRange(r, 1, 1, 7).setValues([row]);
    sh.getRange(r, 4, 1, 1).setWrap(true);
    sh.getRange(r, 7, 1, 1).setWrap(true);
    return { ok: true, created: !target, code: newCode };
  } catch (err) {
    return { ok: false, msg: String(err) };
  } finally {
    lock.releaseLock();
  }
}

/** সার্ভেয়ার বন্ধ / চালু করা — সারি মোছা হয় না, তাই পুরনো এন্ট্রি অক্ষত থাকে */
function adminSetActive(code, targetCode, active) {
  if (!isAdmin_(code)) return { ok: false, msg: 'শুধু ADMIN পারবে · admin only' };
  var t = String(targetCode || '').trim().toUpperCase();
  if (t === String(code).trim().toUpperCase()) {
    return { ok: false, msg: 'নিজের কোড বন্ধ করা যাবে না · cannot disable your own code' };
  }
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SURVEYOR_NAME);
  var found = null;
  surveyors_().forEach(function (x) { if (x.code.toUpperCase() === t) found = x; });
  if (!found) return { ok: false, msg: 'কোড মেলেনি · not found' };
  sh.getRange(found.row, 6).setValue(active ? 'Yes' : 'No');
  return { ok: true };
}

/* ─────────────────────────── Login ─────────────────────────── */

function login(code, pin) {
  code = String(code || '').trim();
  if (!code) return { ok: false, msg: 'কোড দিন / Enter your code' };
  var list = surveyors_();
  if (!list.length) return { ok: false, msg: 'Surveyors শীট তৈরি হয়নি / Surveyor list not set up' };
  var s = null;
  for (var i = 0; i < list.length; i++) {
    if (list[i].code.toLowerCase() === code.toLowerCase()) { s = list[i]; break; }
  }
  if (!s) return { ok: false, msg: 'কোড মেলেনি / Code not found' };
  if (s.active && s.active !== 'yes' && s.active !== 'হ্যাঁ' && s.active !== 'true') {
    return { ok: false, msg: 'এই কোড বন্ধ আছে / This code is inactive' };
  }
  if (s.pin && String(pin || '').trim() !== s.pin) {
    return { ok: false, msg: 'PIN ভুল / Wrong PIN', needPin: true };
  }
  return {
    ok: true, code: s.code, name: s.name || s.code, needPin: !!s.pin,
    gps: gpsOf_(s), vil: s.vilRaw, mobile: s.mobile,
    isAdmin: (s.gpRaw || '').toUpperCase() === 'ALL'
  };
}

/* ─────────────────────── Data for the surveyor ─────────────────────── */

/** লগইন করা সার্ভেয়ারের GP-র তথ্য / summary + recent entries for the logged-in surveyor's GPs */
function getMyData(code) {
  var auth = login(code);
  if (!auth.ok) return { ok: false, msg: auth.msg };
  var sh = getSheet_();
  var last = sh.getLastRow();
  var out = { ok: true, name: auth.name, gps: auth.gps, cards: [], recent: [], mine: 0, today: 0 };
  var byGp = {};
  auth.gps.forEach(function (g) { byGp[g] = { gp: g, count: 0, wet: 0, dry: 0, san: 0, spc: 0, total: 0, mine: 0 }; });

  if (last > 1) {
    var vals = sh.getRange(2, 1, last - 1, HEADERS.length).getValues();
    var tz = Session.getScriptTimeZone();
    var today = Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd');
    for (var i = vals.length - 1; i >= 0; i--) {
      var r = vals[i];
      var gp = String(r[C.gp - 1]);
      if (!byGp[gp]) continue;
      var isMine = String(r[C.code - 1]).toLowerCase() === String(auth.code).toLowerCase();
      var c = byGp[gp];
      c.count++;
      c.wet += n_(r[C.wet - 1]); c.dry += n_(r[C.dry - 1]);
      c.san += n_(r[C.san - 1]); c.spc += n_(r[C.spc - 1]); c.total += n_(r[C.total - 1]);
      if (isMine) {
        c.mine++; out.mine++;
        var d = r[C.date - 1];
        var ds = (d instanceof Date) ? Utilities.formatDate(d, tz, 'yyyy-MM-dd') : String(d);
        if (ds === today) out.today++;
      }
      if (out.recent.length < 15) {
        out.recent.push({
          name: String(r[C.name - 1] || r[C.cat - 1] || ''),
          gp: gp, category: String(r[C.cat - 1] || ''),
          total: n_(r[C.total - 1]), mine: isMine,
          date: (r[C.date - 1] instanceof Date) ? Utilities.formatDate(r[C.date - 1], tz, 'dd-MM-yyyy') : String(r[C.date - 1] || '')
        });
      }
    }
  }
  auth.gps.forEach(function (g) { out.cards.push(byGp[g]); });
  return out;
}

/* ─────────────────────────── Save ─────────────────────────── */

function saveEntry(d) {
  var auth = login(d && d.code);
  if (!auth.ok) return { ok: false, error: auth.msg };
  if (auth.gps.indexOf(d.gp) === -1) {
    return { ok: false, error: 'এই GP আপনাকে দেওয়া হয়নি / GP not assigned to you' };
  }
  var lock = LockService.getScriptLock();
  lock.waitLock(25000);
  try {
    var sh = getSheet_();
    if (d.entryId) {
      var found = sh.createTextFinder(String(d.entryId)).matchEntireCell(true).findNext();
      if (found) return { ok: true, duplicate: true, serial: found.getRow() - 1 };
    }
    var wet = n_(d.wet), dry = n_(d.dry), san = n_(d.sanitary), spc = n_(d.special);
    var serial = sh.getLastRow();
    sh.appendRow([
      serial, new Date(), d.entryId || '', auth.code, auth.name, d.surveyDate || '',
      d.gp || '', d.ward || '', d.mouza || '',
      d.category || '', d.hhName || '', d.headName || '', d.mobile || '', n_(d.members),
      wet, dry, san, spc, wet + dry + san + spc,
      d.segregation || '', d.bins || '', d.disposal || '',
      d.willingPay || '', n_(d.amount), d.gvp || '', d.remarks || '', d.lat || '', d.lng || ''
    ]);
    return { ok: true, serial: serial, total: wet + dry + san + spc };
  } catch (err) {
    return { ok: false, error: String(err) };
  } finally {
    lock.releaseLock();
  }
}

/* ─────────────────────────── Summary sheet ─────────────────────────── */

function setupSummary() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SUMMARY_NAME) || ss.insertSheet(SUMMARY_NAME);
  sh.clear();
  var head = ['গ্রাম পঞ্চায়েত / Gram Panchayat', 'মোট এন্ট্রি / Entries', 'ভিজে / Wet (kg)', 'শুকনো / Dry (kg)',
              'স্যানিটারি / Sanitary (kg)', 'বিশেষ যত্ন / Special (kg)', 'মোট / Total (kg)',
              'পৃথকীকরণ করে / Segregating', 'মাশুল দিতে রাজি / Willing to pay'];
  sh.getRange(1, 1, 1, head.length).setValues([head])
    .setFontWeight('bold').setBackground('#1F4E79').setFontColor('#FFFFFF').setWrap(true);
  sh.setFrozenRows(1);
  var L = function (n) { return String.fromCharCode(64 + n); };   // কলাম অক্ষর
  var rows = GP_LIST.map(function (gp, i) {
    var r = i + 2, gpc = SHEET_NAME + '!$' + L(C.gp) + ':$' + L(C.gp);
    var sumif = function (col) { return '=SUMIF(' + gpc + ',$A' + r + ',' + SHEET_NAME + '!$' + L(col) + ':$' + L(col) + ')'; };
    return [gp, '=COUNTIF(' + gpc + ',$A' + r + ')',
            sumif(C.wet), sumif(C.dry), sumif(C.san), sumif(C.spc), '=SUM(C' + r + ':F' + r + ')',
            '=COUNTIFS(' + gpc + ',$A' + r + ',' + SHEET_NAME + '!$' + L(C.seg) + ':$' + L(C.seg) + ',"হ্যাঁ*")',
            '=COUNTIFS(' + gpc + ',$A' + r + ',' + SHEET_NAME + '!$' + L(C.pay) + ':$' + L(C.pay) + ',"হ্যাঁ*")'];
  });
  sh.getRange(2, 1, rows.length, head.length).setValues(rows);
  var t = rows.length + 2;
  sh.getRange(t, 1).setValue('ব্লক মোট / Block total').setFontWeight('bold');
  var tot = [];
  for (var c = 2; c <= head.length; c++) tot.push('=SUM(' + L(c) + '2:' + L(c) + (t - 1) + ')');
  sh.getRange(t, 2, 1, tot.length).setFormulas([tot]).setFontWeight('bold').setBackground('#E2EFDA');
  sh.autoResizeColumns(1, head.length);
  return 'Summary তৈরি হয়েছে';
}

function onOpen() {
  SpreadsheetApp.getUi().createMenu('SWM সমীক্ষা')
    .addItem('Surveyors শীট তৈরি করুন', 'setupSurveyors')
    .addItem('Villages শীট তৈরি করুন', 'setupVillages')
    .addItem('Summary শীট তৈরি / রিফ্রেশ', 'setupSummary')
    .addToUi();
}

function n_(v) { var n = parseFloat(v); return isNaN(n) ? 0 : n; }
