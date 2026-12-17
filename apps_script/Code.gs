/**
 * Hobbywerkstatt am Rhein – Online-Buchung → Google Kalender
 * Web-App: doGet (Verfügbarkeit, Storno) und doPost (Buchung).
 * Einmalig: setup() ausführen (erzeugt den geheimen Schlüssel), danach als Web-App bereitstellen:
 *   Ausführen als: Ich · Zugriff: Jeder
 */
var CFG = {
  CAL_ID: 'primary',            // Kalender, in den gebucht wird (und aus dem belegte Zeiten gelesen werden)
  OPEN: 9, CLOSE: 18, CLOSE_SAT: 19,           // Mo–Fr 9–18, Sa 9–19 Uhr
  LIFTS_WEEK: [1, 2, 3],        // Mo–Fr vermietbar (+ Bühne 7 separat)
  LIFTS_SAT: [1, 2, 3, 5],      // Samstag
  BIG: [7],                     // Bühne 7 bis 6 t
  FLOOR_CAP: 7,                 // Plätze ohne Bühne
  MAX_DAYS: 60,
  HOLIDAYS: ['2026-12-25', '2026-12-26', '2027-01-01', '2027-03-26', '2027-03-29', '2027-05-01', '2027-05-06', '2027-05-17', '2027-05-27', '2027-10-03', '2027-12-25', '2027-12-26'],
  CLOSED: [['2026-12-23', '2027-01-10']],
  NOTIFY: ''                    // leer = E-Mail an das Konto, unter dem das Skript läuft
};
var TZ = 'Europe/Berlin';
var RELEVANT = /hebeb|b[üu]hne|buehne|platz ohne|\[HW\]/i;

function setup() {
  var p = PropertiesService.getScriptProperties();
  if (!p.getProperty('SECRET')) p.setProperty('SECRET', Utilities.getUuid() + Utilities.getUuid());
  var c = CalendarApp.getDefaultCalendar();
  MailApp.getRemainingDailyQuota();
  return 'ok ' + c.getName();
}

function cal_() { return CFG.CAL_ID === 'primary' ? CalendarApp.getDefaultCalendar() : CalendarApp.getCalendarById(CFG.CAL_ID); }
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function pad_(n) { return (n < 10 ? '0' : '') + n; }
function parseDay_(s) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ''); if (!m) return null; return new Date(+m[1], +m[2] - 1, +m[3]); }
function isoDay_(d) { return Utilities.formatDate(d, TZ, 'yyyy-MM-dd'); }
function closed_(d) {
  var s = isoDay_(d); if (d.getDay() === 0) return true;
  if (CFG.HOLIDAYS.indexOf(s) >= 0) return true;
  for (var i = 0; i < CFG.CLOSED.length; i++) if (s >= CFG.CLOSED[i][0] && s <= CFG.CLOSED[i][1]) return true;
  return false;
}
function at_(d, h) { return new Date(d.getFullYear(), d.getMonth(), d.getDate(), h, 0, 0); }

/** Belegung eines Tages: {lifts:{n:[hours]}, any:{h:n}, floor:{h:n}} */
function occupancy_(d) {
  var evs = cal_().getEvents(at_(d, 0), at_(d, 24));
  var o = { lifts: {}, any: {}, floor: {} };
  evs.forEach(function (ev) {
    var t = ev.getTitle() || '', desc = ev.getDescription() || '';
    if (!RELEVANT.test(t + ' ' + desc)) return;
    if (ev.isAllDayEvent()) return;
    var s = ev.getStartTime(), e = ev.getEndTime();
    var h0 = Math.max(CFG.OPEN, s.getHours()), h1 = Math.min(CFG.CLOSE_SAT, e.getHours() + (e.getMinutes() > 0 ? 1 : 0));
    var tag = /\[HW\]\s*lift=(\d)/.exec(desc), isFloor = /\[HW\]\s*floor|platz ohne/i.test(t + ' ' + desc);
    var lift = tag ? +tag[1] : null;
    if (!lift) { var m = /(?:hebeb[üu]hne|b[üu]hne|buehne|lift)\s*(?:nr\.?\s*)?([1-7])\b/i.exec(t + ' ' + desc) || /\bnr\.?\s*([1-7])\b/i.exec(t + ' ' + desc); if (m) lift = +m[1]; }
    for (var h = h0; h < h1; h++) {
      if (isFloor) o.floor[h] = (o.floor[h] || 0) + 1;
      else if (lift) { (o.lifts[lift] = o.lifts[lift] || []).push(h); }
      else o.any[h] = (o.any[h] || 0) + 1;
    }
  });
  return o;
}

function doGet(e) {
  var p = (e && e.parameter) || {};
  if (p.a === 'avail') {
    var d = parseDay_(p.d); if (!d) return json_({ ok: false, err: 'date' });
    if (closed_(d)) return json_({ ok: true, closed: true, lifts: {}, any: {}, floor: {} });
    var o = occupancy_(d); o.ok = true; return json_(o);
  }
  if (p.a === 'cancel') return cancel_(p.id, p.k);
  if (p.a === 'yes') return yes_(p.id, p.k);
  return json_({ ok: true, service: 'Hobbywerkstatt Buchung' });
}

function token_(id) {
  var secret = PropertiesService.getScriptProperties().getProperty('SECRET') || 'x';
  return Utilities.base64EncodeWebSafe(Utilities.computeHmacSha256Signature(id, secret)).slice(0, 22);
}

function cancel_(id, k) {
  var out = function (msg) { return HtmlService.createHtmlOutput('<meta name="viewport" content="width=device-width,initial-scale=1"><div style="font:18px system-ui;max-width:520px;margin:60px auto;padding:20px;text-align:center"><h2>Hobbywerkstatt am Rhein</h2><p>' + msg + '</p><p><a href="https://hobbywerkstatt-oestrich-winkel.de/">hobbywerkstatt-oestrich-winkel.de</a></p></div>').setTitle('Hobbywerkstatt am Rhein'); };
  if (!id || !k || k !== token_(id)) return out('Link ungültig. Bitte per WhatsApp absagen: +49 1575 078 2128');
  try {
    var ev = cal_().getEventById(id);
    if (!ev) return out('Diese Buchung ist bereits storniert. ✔');
    var title = ev.getTitle(), when = Utilities.formatDate(ev.getStartTime(), TZ, 'dd.MM.yyyy HH:mm');
    ev.deleteEvent();
    stat_('cancel');
    try { waitCheck_(); } catch (x) {}
    notify_('Storniert: ' + title + ' – ' + when, 'Die Buchung wurde vom Kunden über den Storno-Link storniert.\n\n' + title + '\n' + when);
    return out('Ihre Buchung am ' + when + ' wurde storniert. ✔<br>Booking cancelled · Бронь скасовано · Бронь отменена · Rezerwacja anulowana');
  } catch (err) { return out('Fehler. Bitte per WhatsApp absagen: +49 1575 078 2128'); }
}

function notify_(subject, body) {
  try { MailApp.sendEmail(CFG.NOTIFY || Session.getEffectiveUser().getEmail(), subject, body); } catch (e) {}
}

var TOOLS = {"p_brems": ["Paket Bremsen", 20, "use"], "p_fahrw": ["Paket Fahrwerk", 12, "use"], "p_fahrwp": ["Paket Fahrwerk Premium", 25, "use"], "p_zr": ["Paket Zahnriemen", 15, "use"], "p_kupp": ["Paket Kupplung & Getriebe", 12, "use"], "p_motor": ["Paket Motorausbau", 20, "use"], "motorbr": ["Motorbrücke", 10, "use"], "motorkran": ["Motorkran", 10, "use"], "getrh": ["Getriebeheber", 5, "use"], "wagenh": ["Rangierwagenheber", 5, "use"], "federsp": ["Federspanner", 10, "use"], "federspp": ["Federspanner Premium", 25, "use"], "lagerab": ["Lagerabzieher", 10, "use"], "abzkl": ["Abzieher klein", 5, "use"], "entl": ["Bremsen-Entlüftungsgerät", 10, "use"], "entlfl": ["Entlüftungsgerät inkl. bis 1 l Bremsflüssigkeit", 18.5, "use"], "boerdel": ["Bördelgerät für Bremsleitungen", 10, "use"], "kolben": ["Bremskolben-Rücksteller", 5, "use"], "bohr": ["Bohrmaschine", 5, "use"], "flex": ["Flex mit Scheibe", 5, "use"], "booster": ["Starthilfe-Booster", 5, "use"], "lampe": ["Handlampe", 1, "use"], "handsch": ["Arbeitshandschuhe", 1.5, "once"], "diag": ["Diagnose-Tablet zum Selbstauslesen", 15, "use"], "reifenm": ["Reifenmontier- und Wuchtmaschine", 20, "h"], "posit": ["Fahrzeug auf der Hebebühne positionieren", 10, "once"], "berat": ["Kurze Beratung (bis 15 Min.)", 25, "once"], "altoel": ["Altöl bis 10 l (jeder weitere Liter 0,50 €)", 5, "once"], "oelf": ["Ölfilter", 1, "once"], "bremsfl": ["Bremsflüssigkeit", 5, "once"], "kuehl": ["Kühlmittel", 5, "once"], "reifen": ["Altreifen", 5, "wheel"], "rest": ["Restmüll (5–10 €)", 0, "once"], "metall": ["Metall und Karton", 0, "once"], "park_out": ["Stellplatz draußen", 5, "day"], "park_in": ["Stellplatz in der Halle", 10, "day"]};

function doPost(e) {
  var b; try { b = JSON.parse(e.postData.contents); } catch (x) { return json_({ ok: false, err: 'json' }); }
  if (b.website) return json_({ ok: false, err: 'spam' });
  if (b.a === 'wait') return wait_(b);
  if (b.a === 'voucher') return voucher_(b);
  var name = String(b.name || '').slice(0, 80).trim(), phone = String(b.phone || '').slice(0, 40).trim(), car = String(b.car || '').slice(0, 80).trim(), job = String(b.job || '').slice(0, 200).trim();
  var email = String(b.email || '').trim().slice(0, 120); if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) email = ''; var rv = !!b.rv && !!email;
  var t = ['lift', 'big', 'floor'].indexOf(b.t) >= 0 ? b.t : null, s = parseInt(b.s, 10), h = parseInt(b.h, 10), d = parseDay_(b.d), cart = !!b.cart, lang = String(b.lang || 'de').slice(0, 2);
  if (!name || !phone || !car || !t || !d || isNaN(s) || isNaN(h) || h < 1 || h > 10) return json_({ ok: false, err: 'invalid' });
  if (closed_(d) || s < CFG.OPEN || s + h > (d.getDay() === 6 ? CFG.CLOSE_SAT : CFG.CLOSE)) return json_({ ok: false, err: 'closed' });
  var now = new Date(); if (at_(d, s) < now) return json_({ ok: false, err: 'past' });
  if ((at_(d, 0) - now) / 864e5 > CFG.MAX_DAYS) return json_({ ok: false, err: 'far' });
  var cache = CacheService.getScriptCache(), rk = 'r:' + phone.replace(/\D/g, ''), cnt = +(cache.get(rk) || 0);
  if (cnt >= 4) return json_({ ok: false, err: 'rate' });
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var o = occupancy_(d), lift = null, hr;
    if (t === 'floor') {
      for (hr = s; hr < s + h; hr++) if ((o.floor[hr] || 0) >= CFG.FLOOR_CAP) return json_({ ok: false, err: 'taken' });
    } else {
      var cand = t === 'big' ? CFG.BIG : (d.getDay() === 6 ? CFG.LIFTS_SAT : CFG.LIFTS_WEEK);
      for (hr = s; hr < s + h; hr++) {
        var freeCount = cand.filter(function (n) { return (o.lifts[n] || []).indexOf(hr) < 0; }).length - (t === 'big' ? 0 : (o.any[hr] || 0));
        if (freeCount <= 0) return json_({ ok: false, err: 'taken' });
      }
      for (var i = 0; i < cand.length && !lift; i++) {
        var busy = o.lifts[cand[i]] || [], okk = true;
        for (hr = s; hr < s + h; hr++) if (busy.indexOf(hr) >= 0) { okk = false; break; }
        if (okk) lift = cand[i];
      }
      if (!lift) return json_({ ok: false, err: 'taken' });
    }
    var code = Utilities.formatDate(now, TZ, 'ddHHmm') + Math.floor(Math.random() * 90 + 10);
    var title = (t === 'floor' ? '🔧 Platz ohne Bühne' : '🔧 Bühne ' + lift) + (cart ? ' + Werkzeugwagen' : '') + ' · ' + name;
    var rate = t === 'floor' ? (cart ? 13 : 10) : (cart ? 17.5 : 14.5);
    var place = (t !== 'floor' && cart && h >= 8) ? 125 + (h - 8) * 17.5 : rate * h;
    var xs = [], xsum = 0, xin = Array.isArray(b.x) ? b.x.slice(0, 40) : [];
    xin.forEach(function (id) { var tl = TOOLS[id]; if (!tl) return; var q = tl[2] === 'wheel' ? 4 : (tl[2] === 'h' ? h : 1); xsum += tl[1] * q; xs.push((q > 1 ? q + '× ' : '') + tl[0] + (tl[1] ? ' (' + (tl[1] * q).toFixed(2).replace('.', ',') + ' €)' : '')); });
    var price = place + xsum;
    if (xs.length) title += ' · +' + xs.length + ' Extras';
    var desc = '[HW] ' + (t === 'floor' ? 'floor' : 'lift=' + lift) + '\n' +
      'Name: ' + name + '\nTelefon/WhatsApp: ' + phone + '\nAuto: ' + car + (job ? '\nArbeit: ' + job : '') + (email ? '\nE-Mail: ' + email : '') +
      '\nWerkzeugwagen: ' + (cart ? 'ja' : 'nein') + (xs.length ? '\nExtras bereitlegen:\n  • ' + xs.join('\n  • ') : '') + '\nVoraussichtlich: ' + price.toFixed(2).replace('.', ',') + ' €' +
      '\nSprache: ' + lang + '\nBuchungsnr.: ' + code + '\nOnline gebucht über hobbywerkstatt-oestrich-winkel.de' +
      '\nWhatsApp: https://wa.me/' + phone.replace(/\D/g, '').replace(/^0/, '49');
    var ev = cal_().createEvent(title, at_(d, s), at_(d, s + h), { description: desc, location: 'Rheingaustraße 19, 65375 Oestrich-Winkel' });
    try { ev.setColor(t === 'big' ? CalendarApp.EventColor.ORANGE : (t === 'floor' ? CalendarApp.EventColor.GRAY : CalendarApp.EventColor.CYAN)); } catch (x) {}
    cache.put(rk, String(cnt + 1), 600);
    var id = ev.getId(), cancelUrl = ScriptApp.getService().getUrl() + '?a=cancel&id=' + encodeURIComponent(id) + '&k=' + token_(id);
    try { ev.setTag('hw', '1'); ev.setTag('lang', lang); ev.setTag('code', code); if (email) { ev.setTag('mail', email); ev.setTag('rv', rv ? '1' : '0'); ev.setTag('cancel', cancelUrl); } } catch (x) {}
    if (email) { try { custMail_('confirm', email, lang, { when: Utilities.formatDate(at_(d, s), TZ, 'dd.MM.yyyy HH:mm') + '–' + pad_(s + h) + ':00', place: t === 'floor' ? null : lift, code: code, price: price, xs: xs, cancel: cancelUrl, name: name, start: at_(d, s), end: at_(d, s + h) }); } catch (x) {} }
    kommo_({ title: 'Online-Buchung: ' + title.replace('🔧 ', '') + ' – ' + Utilities.formatDate(at_(d, s), TZ, 'dd.MM. HH:mm'), price: price, name: name, phone: phone, email: email, tag: 'Online-Buchung', text: desc });
    notify_('Neue Buchung: ' + title + ' – ' + Utilities.formatDate(at_(d, s), TZ, 'EEE dd.MM. HH:mm') + '–' + pad_(s + h) + ':00', desc + '\n\nStorno-Link: ' + cancelUrl);
    return json_({ ok: true, lift: lift, code: code, cancel: cancelUrl });
  } finally { lock.releaseLock(); }
}


/* ===================== Automatik: Kunden-E-Mails, Erinnerung, Bewertung, Tagesplan ===================== */
var SITE = 'https://www.hobbywerkstatt-oestrich-winkel.de/';
var REVIEW = 'https://www.google.com/maps/search/?api=1&query=Hobbywerkstatt+am+Rhein+Oestrich-Winkel';
var WA = 'https://wa.me/4915750782128';
var MT = {
  de: { hi: 'Hallo', c_s: '✅ Gebucht! Ihre Hebebühne in der Hobbywerkstatt am Rhein', c_p: 'schön, dass Sie bei uns schrauben! 🔧 Ihre Hebebühne ist fest für Sie reserviert – wir freuen uns auf Sie:', r_s: '🚗 Morgen ist es so weit – Hobbywerkstatt am Rhein', r_p: 'morgen geht es los! Hier noch einmal alles auf einen Blick:', v_s: 'Wie war es in der Hobbywerkstatt am Rhein?', v_p: 'danke, dass Sie bei uns geschraubt haben! Wenn alles gepasst hat, freuen wir uns sehr über eine kurze Bewertung bei Google – das hilft anderen Schraubern, uns zu finden.', v_b: 'Jetzt bewerten', when: 'Termin', lift: 'Hebebühne', floor: 'Platz ohne Bühne', code: 'Buchungsnr.', price: 'Voraussichtlich', x: 'Wir legen bereit', bring: 'Bitte mitbringen: Ersatzteile, 30 € Kaution. Bezahlung bar oder per Überweisung. Altöl & Altteile entsorgen wir vor Ort.', cancel: 'Termin stornieren', route: 'Route planen', q: 'Fragen? Schreiben Sie uns auf WhatsApp:', bye: 'Wir freuen uns auf Sie – bis bald in der Halle! 👋\nIhr Team der Hobbywerkstatt am Rhein', tip: 'Tipp: Planen Sie die letzten 15 Minuten fürs Aufräumen ein – dann bleibt mehr Zeit zum Schrauben.', cal: 'In meinen Kalender', yes: 'Ja, ich komme ✔', ask: 'Kommen Sie wie geplant? Ein Klick genügt – oder stornieren Sie, damit jemand von der Warteliste den Platz bekommt:' },
  en: { hi: 'Hello', c_s: '✅ Booked! Your lift at Hobbywerkstatt am Rhein', c_p: 'great to have you with us! 🔧 Your lift is reserved just for you – we look forward to seeing you:', r_s: '🚗 Tomorrow is the day – Hobbywerkstatt am Rhein', r_p: 'tomorrow is the day! Here is everything at a glance:', v_s: 'How was your visit to Hobbywerkstatt am Rhein?', v_p: 'thanks for working on your car with us! If everything was fine, a short Google review would mean a lot – it helps other DIYers find us.', v_b: 'Leave a review', when: 'Date', lift: 'Lift', floor: 'Bay without lift', code: 'Booking no.', price: 'Estimated', x: 'We will have ready', bring: 'Please bring: your parts and a €30 deposit. Payment in cash or by bank transfer. We dispose of used oil and old parts on site.', cancel: 'Cancel booking', route: 'Directions', q: 'Questions? Message us on WhatsApp:', bye: 'We look forward to seeing you! 👋\nYour Hobbywerkstatt am Rhein team', tip: 'Tip: plan the last 15 minutes for tidying up – that leaves more time for the fun part.', cal: 'Add to my calendar', yes: "Yes, I'm coming ✔", ask: 'Are you coming as planned? One click is enough – or cancel so someone on the waiting list gets the slot:' },
  uk: { hi: 'Вітаємо', c_s: '✅ Заброньовано! Ваш підйомник у Hobbywerkstatt am Rhein', c_p: 'раді, що ремонтуєте авто саме в нас! 🔧 Підйомник надійно заброньовано для вас – чекаємо на вас:', r_s: '🚗 Завтра вже ремонт – Hobbywerkstatt am Rhein', r_p: 'завтра все за планом! Ось усе найважливіше:', v_s: 'Як вам у Hobbywerkstatt am Rhein?', v_p: 'дякуємо, що ремонтували авто в нас! Якщо все сподобалося, будемо дуже вдячні за короткий відгук у Google – це допомагає іншим знайти нас.', v_b: 'Залишити відгук', when: 'Час', lift: 'Підйомник', floor: 'Місце без підйомника', code: 'Номер бронювання', price: 'Орієнтовно', x: 'Підготуємо', bring: 'Візьміть із собою: запчастини та 30 € застави. Оплата готівкою або переказом. Відпрацьоване масло й старі деталі утилізуємо на місці.', cancel: 'Скасувати бронювання', route: 'Прокласти маршрут', q: 'Питання? Пишіть у WhatsApp:', bye: 'Чекаємо на вас – до зустрічі в майстерні! 👋\nКоманда Hobbywerkstatt am Rhein', tip: 'Порада: заплануйте останні 15 хвилин на прибирання – тоді більше часу залишиться на ремонт.', cal: 'Додати в мій календар', yes: 'Так, приїду ✔', ask: 'Ви приїдете, як заплановано? Достатньо одного кліку – або скасуйте, щоб місце отримав хтось зі списку очікування:' },
  ru: { hi: 'Здравствуйте', c_s: '✅ Забронировано! Ваш подъёмник в Hobbywerkstatt am Rhein', c_p: 'рады, что ремонтируете машину именно у нас! 🔧 Подъёмник надёжно забронирован для вас – ждём вас:', r_s: '🚗 Завтра уже ремонт – Hobbywerkstatt am Rhein', r_p: 'завтра всё по плану! Вот всё самое важное:', v_s: 'Как вам в Hobbywerkstatt am Rhein?', v_p: 'спасибо, что ремонтировали авто у нас! Если всё понравилось, будем очень благодарны за короткий отзыв в Google – это помогает другим найти нас.', v_b: 'Оставить отзыв', when: 'Время', lift: 'Подъёмник', floor: 'Место без подъёмника', code: 'Номер брони', price: 'Ориентировочно', x: 'Подготовим', bring: 'Возьмите с собой: запчасти и 30 € залога. Оплата наличными или переводом. Отработанное масло и старые детали утилизируем на месте.', cancel: 'Отменить бронь', route: 'Маршрут', q: 'Вопросы? Пишите в WhatsApp:', bye: 'Ждём вас – до встречи в мастерской! 👋\nКоманда Hobbywerkstatt am Rhein', tip: 'Совет: запланируйте последние 15 минут на уборку – тогда больше времени останется на ремонт.', cal: 'Добавить в мой календарь', yes: 'Да, приеду ✔', ask: 'Вы приедете, как запланировано? Достаточно одного клика – или отмените, чтобы место получил кто-то из листа ожидания:' },
  pl: { hi: 'Dzień dobry', c_s: '✅ Zarezerwowane! Twój podnośnik w Hobbywerkstatt am Rhein', c_p: 'cieszymy się, że naprawiasz auto u nas! 🔧 Podnośnik jest zarezerwowany specjalnie dla Ciebie – czekamy na Ciebie:', r_s: '🚗 Jutro wielki dzień – Hobbywerkstatt am Rhein', r_p: 'jutro wszystko według planu! Oto najważniejsze informacje:', v_s: 'Jak było w Hobbywerkstatt am Rhein?', v_p: 'dziękujemy za wizytę! Jeśli wszystko było w porządku, będziemy wdzięczni za krótką opinię w Google – pomaga to innym nas znaleźć.', v_b: 'Wystaw opinię', when: 'Termin', lift: 'Podnośnik', floor: 'Stanowisko bez podnośnika', code: 'Nr rezerwacji', price: 'Szacunkowo', x: 'Przygotujemy', bring: 'Zabierz: części i 30 € kaucji. Płatność gotówką lub przelewem. Zużyty olej i stare części utylizujemy na miejscu.', cancel: 'Anuluj rezerwację', route: 'Trasa', q: 'Pytania? Napisz na WhatsApp:', bye: 'Czekamy na Ciebie – do zobaczenia w warsztacie! 👋\nZespół Hobbywerkstatt am Rhein', tip: 'Wskazówka: zaplanuj ostatnie 15 minut na sprzątanie – zostanie więcej czasu na naprawę.', cal: 'Dodaj do kalendarza', yes: 'Tak, przyjadę ✔', ask: 'Przyjedziesz zgodnie z planem? Wystarczy jedno kliknięcie – albo anuluj, aby miejsce dostał ktoś z listy oczekujących:' }
};
var MAPS = 'https://www.google.com/maps/dir/?api=1&destination=Rheingaustra%C3%9Fe+19,+65375+Oestrich-Winkel';
function esc_(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
function btn_(href, txt, main) { return '<a href="' + href + '" style="display:inline-block;margin:6px 8px 6px 0;padding:12px 18px;border-radius:10px;text-decoration:none;font-weight:600;' + (main ? 'background:#f8b703;color:#1b2546' : 'background:#eef2f8;color:#232f55') + '">' + esc_(txt) + '</a>'; }
function wrap_(inner) { return '<div style="font:16px/1.5 Arial,sans-serif;color:#1b2546;max-width:560px;margin:auto"><div style="background:#232f55;color:#fff;padding:16px 20px;border-radius:12px 12px 0 0;font-weight:700;letter-spacing:.04em">HOBBYWERKSTATT <span style="color:#f8b703">AM RHEIN</span></div><div style="border:1px solid #e3e8f0;border-top:0;border-radius:0 0 12px 12px;padding:20px">' + inner + '<p style="color:#6b7590;font-size:13px;margin-top:22px">Hobbywerkstatt am Rhein · Rheingaustraße 19 · 65375 Oestrich-Winkel · <a href="' + SITE + '">' + SITE.replace('https://', '').replace(/\/$/, '') + '</a></p></div></div>'; }
function rows_(L, o) {
  var r = [[L.when, o.when], [o.place ? L.lift : L.floor, o.place ? String(o.place) : ''], [L.code, o.code]];
  if (o.price) r.push([L.price, Number(o.price).toFixed(2).replace('.', ',') + ' €']);
  if (o.xs && o.xs.length) r.push([L.x, o.xs.join('<br>')]);
  return '<table style="border-collapse:collapse;margin:10px 0">' + r.map(function (x) { return '<tr><td style="padding:4px 14px 4px 0;color:#6b7590;vertical-align:top">' + esc_(x[0]) + '</td><td style="padding:4px 0;font-weight:600">' + (x[0] === L.x ? x[1] : esc_(x[1])) + '</td></tr>'; }).join('') + '</table>';
}
function gcal_(o) {
  var f = function (d) { return Utilities.formatDate(d, TZ, "yyyyMMdd'T'HHmmss"); };
  return 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent('🔧 Hobbywerkstatt am Rhein' + (o.place ? ' · Bühne ' + o.place : '')) + '&dates=' + f(o.start) + '/' + f(o.end) + '&ctz=Europe%2FBerlin&location=' + encodeURIComponent('Rheingaustraße 19, 65375 Oestrich-Winkel') + '&details=' + encodeURIComponent((o.code ? '#' + o.code + '\n' : '') + SITE);
}
function custMail_(kind, to, lang, o) {
  var L = MT[lang] || MT.de, subj, html;
  var hi = '<p>' + esc_(L.hi) + (o.name ? ' ' + esc_(o.name) : '') + ',</p>';
  if (kind === 'review') {
    subj = L.v_s; html = hi + '<p>' + esc_(L.v_p) + '</p>' + btn_(REVIEW, L.v_b + ' ★★★★★', true) + (kind === 'confirm' || kind === 'remind' ? '<p style="color:#4b5675">💡 ' + esc_(L.tip) + '</p>' : '') + '<p>' + esc_(L.bye).replace(/\n/g, '<br>') + '</p>';
  } else {
    subj = kind === 'confirm' ? L.c_s : L.r_s;
    html = hi + '<p>' + esc_(kind === 'confirm' ? L.c_p : L.r_p) + '</p>' + rows_(L, o) + '<p style="background:#fff8e1;border-radius:10px;padding:10px 12px">' + esc_(L.bring) + '</p>' +
      (o.yes ? '<p style="font-weight:600;margin-top:16px">' + esc_(L.ask) + '</p>' + btn_(o.yes, L.yes, true) + (o.cancel ? btn_(o.cancel, L.cancel, false) : '') + '<br>' + btn_(MAPS, L.route, false) : btn_(MAPS, L.route, true) + (o.start ? btn_(gcal_(o), L.cal, false) : '') + (o.cancel ? btn_(o.cancel, L.cancel, false) : '')) + '<p>' + esc_(L.q) + ' <a href="' + WA + '">+49 1575 078 2128</a></p><p style="color:#4b5675">💡 ' + esc_(L.tip) + '</p><p>' + esc_(L.bye).replace(/\n/g, '<br>') + '</p>';
  }
  MailApp.sendEmail({ to: to, subject: subj, htmlBody: wrap_(html), name: 'Hobbywerkstatt am Rhein', replyTo: 'service@werkstatt-am-rhein.de' });
}
function evInfo_(ev) {
  var d = ev.getDescription() || '', xs = [], m = /Extras bereitlegen:\n([\s\S]*?)\n(?:Voraussichtlich|$)/.exec(d);
  if (m) xs = m[1].split('\n').map(function (x) { return x.replace(/^\s*•\s*/, ''); }).filter(String);
  var lift = /\[HW\]\s*lift=(\d)/.exec(d), name = /Name: (.*)/.exec(d), price = /Voraussichtlich: ([\d,]+)/.exec(d);
  return { xs: xs, place: lift ? +lift[1] : null, name: name ? name[1] : '', price: price ? Number(price[1].replace(',', '.')) : 0 };
}
/** stündlich: Erinnerung ~24 h vorher, Bewertungsanfrage ~2–5 h nach Ende (nur mit Einwilligung) */
function autoHourly() {
  try { waitCheck_(); } catch (x) {}
  var now = new Date(), c = cal_();
  c.getEvents(new Date(now.getTime() + 18 * 36e5), new Date(now.getTime() + 27 * 36e5)).forEach(function (ev) {
    var to = ev.getTag('mail'); if (!to || ev.getTag('rem')) return;
    var i = evInfo_(ev), s = ev.getStartTime(), e = ev.getEndTime();
    try { custMail_('remind', to, ev.getTag('lang') || 'de', { when: Utilities.formatDate(s, TZ, 'dd.MM.yyyy HH:mm') + '–' + Utilities.formatDate(e, TZ, 'HH:mm'), place: i.place, code: ev.getTag('code'), price: i.price, xs: i.xs, cancel: ev.getTag('cancel'), name: i.name, start: s, end: e }); ev.setTag('rem', '1'); } catch (x) {}
  });
  c.getEvents(new Date(now.getTime() - 6 * 36e5), new Date(now.getTime() - 1 * 36e5)).forEach(function (ev) {
    if (ev.getEndTime() > new Date(now.getTime() - 2 * 36e5)) return;
    var to = ev.getTag('mail'); if (!to || ev.getTag('rv') !== '1' || ev.getTag('rvd')) return;
    var h = Number(Utilities.formatDate(now, TZ, 'H')); if (h < 9 || h > 20) return;
    try { custMail_('review', to, ev.getTag('lang') || 'de', { name: evInfo_(ev).name }); ev.setTag('rvd', '1'); } catch (x) {}
  });
}
/** täglich morgens: Tagesplan an das Werkstatt-Postfach */
function autoMorning() {
  var t = new Date(), d = new Date(t.getFullYear(), t.getMonth(), t.getDate());
  if (closed_(d)) return;
  var evs = cal_().getEvents(at_(d, 0), at_(d, 24)).filter(function (ev) { return RELEVANT.test((ev.getTitle() || '') + ' ' + (ev.getDescription() || '')) && !ev.isAllDayEvent(); });
  evs.sort(function (a, b) { return a.getStartTime() - b.getStartTime(); });
  var rows = evs.map(function (ev) { var i = evInfo_(ev); return '<tr><td style="padding:6px 12px 6px 0;white-space:nowrap;font-weight:700">' + Utilities.formatDate(ev.getStartTime(), TZ, 'HH:mm') + '–' + Utilities.formatDate(ev.getEndTime(), TZ, 'HH:mm') + '</td><td style="padding:6px 12px 6px 0">' + esc_(ev.getTitle()) + '</td><td style="padding:6px 0;color:#b45309">' + esc_(i.xs.join(', ')) + '</td></tr>'; }).join('');
  var tom = new Date(d.getTime() + 864e5), nt = closed_(tom) ? 0 : cal_().getEvents(at_(tom, 0), at_(tom, 24)).filter(function (ev) { return /\[HW\]/.test(ev.getDescription() || ''); }).length;
  var html = '<h2 style="margin:0 0 8px">Tagesplan ' + Utilities.formatDate(d, TZ, 'EEEE, dd.MM.yyyy') + '</h2>' + (evs.length ? '<table style="border-collapse:collapse">' + '<tr style="color:#6b7590;font-size:13px"><td>Zeit</td><td>Buchung</td><td>Bereitlegen</td></tr>' + rows + '</table>' : '<p>Heute keine Buchungen der Hobbywerkstatt.</p>') + '<p style="color:#6b7590">Morgen: ' + nt + ' Online-Buchung(en).</p>';
  MailApp.sendEmail({ to: CFG.NOTIFY || Session.getEffectiveUser().getEmail(), subject: 'Hobbywerkstatt – Tagesplan ' + Utilities.formatDate(d, TZ, 'dd.MM.') + ' (' + evs.length + ')', htmlBody: wrap_(html), name: 'Hobbywerkstatt Online-Buchung' });
}
/** einmal ausführen: richtet die automatischen Auslöser ein */
function setupTriggers() {
  ScriptApp.getProjectTriggers().forEach(function (tr) { if (['autoHourly', 'autoMorning', 'autoEvening', 'autoWeekly'].indexOf(tr.getHandlerFunction()) >= 0) ScriptApp.deleteTrigger(tr); });
  ScriptApp.newTrigger('autoHourly').timeBased().everyHours(1).create();
  ScriptApp.newTrigger('autoMorning').timeBased().atHour(7).nearMinute(15).everyDays(1).inTimezone(TZ).create();
  ScriptApp.newTrigger('autoWeekly').timeBased().onWeekDay(ScriptApp.WeekDay.MONDAY).atHour(7).nearMinute(30).inTimezone(TZ).create();
  return 'ok ' + ScriptApp.getProjectTriggers().length + ' Auslöser';
}


/* ===================== Warteliste ===================== */
var WLT = {
  de: { s: 'Hobbywerkstatt am Rhein – Warteliste', p: 'Sie stehen auf unserer Warteliste für', p2: 'Sobald dort etwas frei wird, melden wir uns per E-Mail. Wer zuerst bucht, bekommt den Platz.', fs: 'Es ist etwas frei geworden!', fp: 'Gute Nachricht: Am gewünschten Tag ist wieder eine Hebebühne frei:', fb: 'Jetzt buchen', fn: 'Wer zuerst bucht, bekommt den Platz.' },
  en: { s: 'Hobbywerkstatt am Rhein – waiting list', p: 'You are on our waiting list for', p2: 'As soon as something becomes free, we will email you. First to book gets the slot.', fs: 'A slot has become free!', fp: 'Good news: a lift is free again on your requested day:', fb: 'Book now', fn: 'First to book gets the slot.' },
  uk: { s: 'Hobbywerkstatt am Rhein – список очікування', p: 'Ви в нашому списку очікування на', p2: 'Щойно щось звільниться, ми напишемо вам на e-mail. Місце отримає той, хто першим забронює.', fs: 'Звільнилося місце!', fp: 'Гарна новина: у бажаний день знову є вільний підйомник:', fb: 'Забронювати', fn: 'Місце отримає той, хто першим забронює.' },
  ru: { s: 'Hobbywerkstatt am Rhein – лист ожидания', p: 'Вы в нашем листе ожидания на', p2: 'Как только что-то освободится, мы напишем вам на e-mail. Место получит тот, кто первым забронирует.', fs: 'Освободилось место!', fp: 'Хорошая новость: в нужный день снова есть свободный подъёмник:', fb: 'Забронировать', fn: 'Место получит тот, кто первым забронирует.' },
  pl: { s: 'Hobbywerkstatt am Rhein – lista oczekujących', p: 'Jesteś na naszej liście oczekujących na', p2: 'Gdy tylko coś się zwolni, napiszemy e-mailem. Miejsce dostaje ten, kto pierwszy zarezerwuje.', fs: 'Zwolniło się miejsce!', fp: 'Dobra wiadomość: w wybranym dniu znów jest wolny podnośnik:', fb: 'Zarezerwuj teraz', fn: 'Miejsce dostaje ten, kto pierwszy zarezerwuje.' }
};
function wlGet_() { try { return JSON.parse(PropertiesService.getScriptProperties().getProperty('WL') || '[]'); } catch (x) { return []; } }
function wlSet_(a) { PropertiesService.getScriptProperties().setProperty('WL', JSON.stringify(a.slice(-150))); }
function langPath_(lang) { return lang && lang !== 'de' ? lang + '/' : ''; }
function wait_(b) {
  var name = String(b.name || '').slice(0, 80).trim(), phone = String(b.phone || '').slice(0, 40).trim(), d = parseDay_(b.d), lang = String(b.lang || 'de').slice(0, 2);
  var t = ['lift', 'big', 'floor'].indexOf(b.t) >= 0 ? b.t : 'lift', h = Math.max(1, Math.min(8, parseInt(b.h, 10) || 2));
  var email = String(b.email || '').trim().slice(0, 120); if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) email = '';
  if (!name || !phone || !d || closed_(d)) return json_({ ok: false, err: 'invalid' });
  var cache = CacheService.getScriptCache(), rk = 'w:' + phone.replace(/\D/g, ''), cnt = +(cache.get(rk) || 0); if (cnt >= 5) return json_({ ok: false, err: 'rate' });
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var a = wlGet_(), ds = isoDay_(d);
    a.push({ d: ds, t: t, h: h, name: name, phone: phone, email: email, lang: lang, ts: Date.now(), sent: 0 }); wlSet_(a);
  } finally { lock.releaseLock(); }
  cache.put(rk, String(cnt + 1), 3600);
  var what = (t === 'big' ? 'Bühne 7 bis 6 t' : (t === 'floor' ? 'Platz ohne Bühne' : 'Hebebühne')) + ', ' + h + ' Std.';
  kommo_({ title: 'Warteliste ' + Utilities.formatDate(d, TZ, 'dd.MM.') + ' – ' + name, price: 0, name: name, phone: phone, email: email, tag: 'Warteliste', text: 'Wunsch: ' + what + ', ' + Utilities.formatDate(d, TZ, 'dd.MM.yyyy') });
  notify_('Warteliste: ' + Utilities.formatDate(d, TZ, 'EEE dd.MM.') + ' · ' + name, 'Neuer Eintrag auf der Warteliste\n\nTag: ' + Utilities.formatDate(d, TZ, 'EEEE, dd.MM.yyyy') + '\nWunsch: ' + what + '\nName: ' + name + '\nTelefon: ' + phone + (email ? '\nE-Mail: ' + email : '') + '\nSprache: ' + lang + '\nWhatsApp: https://wa.me/' + phone.replace(/\D/g, '').replace(/^0/, '49') + '\n\nWird etwas frei, bekommt der Kunde automatisch eine E-Mail (falls angegeben) und Sie eine Benachrichtigung.');
  if (email) { try { var L = WLT[lang] || WLT.de; MailApp.sendEmail({ to: email, subject: L.s, htmlBody: wrap_('<p>' + esc_(L.p) + ' <b>' + Utilities.formatDate(d, TZ, 'dd.MM.yyyy') + '</b> (' + h + ' h).</p><p>' + esc_(L.p2) + '</p>'), name: 'Hobbywerkstatt am Rhein', replyTo: 'service@werkstatt-am-rhein.de' }); } catch (x) {} }
  return json_({ ok: true });
}
function freeWindow_(d, t, h) {
  var o = occupancy_(d), close = d.getDay() === 6 ? CFG.CLOSE_SAT : CFG.CLOSE, now = new Date(), run = 0, cand = t === 'big' ? CFG.BIG : (d.getDay() === 6 ? CFG.LIFTS_SAT : CFG.LIFTS_WEEK);
  for (var hr = CFG.OPEN; hr < close; hr++) {
    var free = t === 'floor' ? CFG.FLOOR_CAP - (o.floor[hr] || 0) : cand.filter(function (n) { return (o.lifts[n] || []).indexOf(hr) < 0; }).length - (t === 'big' ? 0 : (o.any[hr] || 0));
    if (free > 0 && at_(d, hr) > now) { run++; if (run >= h) return hr - h + 1; } else run = 0;
  }
  return -1;
}
function waitCheck_() {
  var a = wlGet_(); if (!a.length) return;
  var today = isoDay_(new Date()), changed = false, keep = [];
  a.forEach(function (w) {
    if (w.d < today) { changed = true; return; }
    if (!w.sent) {
      var d = parseDay_(w.d), st = freeWindow_(d, w.t, w.h);
      if (st >= 0) {
        var link = SITE + langPath_(w.lang) + 'buchen.html#t=' + w.t + '&h=' + w.h, when = Utilities.formatDate(d, TZ, 'EEE dd.MM.yyyy') + ' ab ' + pad_(st) + ':00';
        if (w.email) { try { var L = WLT[w.lang] || WLT.de; MailApp.sendEmail({ to: w.email, subject: L.fs + ' ' + Utilities.formatDate(d, TZ, 'dd.MM.'), htmlBody: wrap_('<p>' + esc_(L.fp) + ' <b>' + Utilities.formatDate(d, TZ, 'dd.MM.yyyy') + ', ' + pad_(st) + ':00</b></p>' + btn_(link, L.fb, true) + '<p>' + esc_(L.fn) + '</p>'), name: 'Hobbywerkstatt am Rhein', replyTo: 'service@werkstatt-am-rhein.de' }); } catch (x) {} }
        notify_('Warteliste: Platz frei für ' + w.name + ' – ' + when, 'Für diesen Wartelisten-Kunden ist jetzt etwas frei:\n\n' + w.name + ' · ' + w.phone + '\nTag: ' + when + ' (' + w.h + ' Std. gewünscht)\n' + (w.email ? 'Der Kunde hat automatisch eine E-Mail bekommen.\n' : 'Keine E-Mail angegeben – bitte per WhatsApp melden:\n') + 'https://wa.me/' + w.phone.replace(/\D/g, '').replace(/^0/, '49') + '\nBuchungslink: ' + link);
        w.sent = 1; changed = true;
      }
    }
    keep.push(w);
  });
  if (changed) wlSet_(keep);
}

/* ===================== Gutscheine (Bestellung, Bezahlung vor Ort) ===================== */
var GST = {
  de: { s: 'Ihre Gutschein-Bestellung – Hobbywerkstatt am Rhein', p: 'vielen Dank für Ihre Bestellung! Wir legen sie bereit. Bitte holen Sie sie in der Werkstatt ab und bezahlen Sie dort (bar oder per Überweisung).', h: 'Öffnungszeiten: Mo–Fr 9–18, Sa 9–19 Uhr · Betriebsurlaub 23.12.2026–10.01.2027' },
  en: { s: 'Your voucher order – Hobbywerkstatt am Rhein', p: 'thank you for your order! We will prepare it. Please collect it at the workshop and pay there (cash or bank transfer).', h: 'Opening hours: Mon–Fri 9–18, Sat 9–19 · Closed 23 Dec 2026 – 10 Jan 2027' },
  uk: { s: 'Ваше замовлення сертифіката – Hobbywerkstatt am Rhein', p: 'дякуємо за замовлення! Ми його підготуємо. Заберіть, будь ласка, у майстерні й оплатіть на місці (готівкою або переказом).', h: 'Графік: Пн–Пт 9–18, Сб 9–19 · Відпустка 23.12.2026–10.01.2027' },
  ru: { s: 'Ваш заказ сертификата – Hobbywerkstatt am Rhein', p: 'спасибо за заказ! Мы его подготовим. Заберите, пожалуйста, в мастерской и оплатите на месте (наличными или переводом).', h: 'Время работы: Пн–Пт 9–18, Сб 9–19 · Отпуск 23.12.2026–10.01.2027' },
  pl: { s: 'Twoje zamówienie bonu – Hobbywerkstatt am Rhein', p: 'dziękujemy za zamówienie! Przygotujemy je. Odbierz je w warsztacie i zapłać na miejscu (gotówką lub przelewem).', h: 'Godziny: pn–pt 9–18, sob 9–19 · Przerwa 23.12.2026–10.01.2027' }
};
function voucher_(b) {
  var KIND = { v25: ['Wertgutschein 25 €', 25], v50: ['Wertgutschein 50 €', 50], v100: ['Wertgutschein 100 €', 100], day: ['Tagespaket-Gutschein (8 Std. Hebebühne mit Werkzeugwagen)', 125], '10h': ['10-Stunden-Karte', 155], own: ['Wertgutschein', 0] };
  var k = KIND[b.kind] ? b.kind : null, name = String(b.name || '').slice(0, 80).trim(), phone = String(b.phone || '').slice(0, 40).trim(), lang = String(b.lang || 'de').slice(0, 2);
  var email = String(b.email || '').trim().slice(0, 120); if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) email = '';
  if (!k || !name || !phone) return json_({ ok: false, err: 'invalid' });
  var cache = CacheService.getScriptCache(), rk = 'g:' + phone.replace(/\D/g, ''), cnt = +(cache.get(rk) || 0); if (cnt >= 5) return json_({ ok: false, err: 'rate' });
  cache.put(rk, String(cnt + 1), 3600);
  var amount = k === 'own' ? Math.max(10, Math.min(1000, Math.round(+b.amount || 0))) : KIND[k][1], qty = Math.max(1, Math.min(5, parseInt(b.qty, 10) || 1));
  var title = KIND[k][0] + (k === 'own' ? ' ' + amount + ' €' : ''), total = amount * qty;
  var code = 'G' + Utilities.formatDate(new Date(), TZ, 'ddHHmm') + Math.floor(Math.random() * 90 + 10);
  var lines = [qty + '× ' + title, 'Summe: ' + total.toFixed(2).replace('.', ',') + ' € (Bezahlung vor Ort)', 'Für: ' + (String(b.forname || '').slice(0, 80) || '–'), 'Abholung: ' + (String(b.pick || '').slice(0, 60) || '–'), 'Nachricht: ' + (String(b.note || '').slice(0, 300) || '–'), '', 'Besteller: ' + name, 'Telefon: ' + phone, email ? 'E-Mail: ' + email : '', 'Sprache: ' + lang, 'Bestellnr.: ' + code, 'WhatsApp: https://wa.me/' + phone.replace(/\D/g, '').replace(/^0/, '49')].filter(String);
  kommo_({ title: 'Gutschein ' + code + ': ' + qty + '× ' + title, price: total, name: name, phone: phone, email: email, tag: 'Gutschein', text: lines.join('\n') });
  notify_('🎁 Gutschein-Bestellung ' + code + ': ' + qty + '× ' + title + ' – ' + name, 'Neue Gutschein-Bestellung über die Website (Bezahlung bei Abholung):\n\n' + lines.join('\n') + '\n\nBitte Gutschein vorbereiten (Nummer ' + code + ') und den Kunden bei Fragen per WhatsApp kontaktieren.');
  if (email) { try { var L = GST[lang] || GST.de, M = MT[lang] || MT.de; MailApp.sendEmail({ to: email, subject: L.s, htmlBody: wrap_('<p>' + esc_(M.hi) + ' ' + esc_(name) + ',</p><p>' + esc_(L.p) + '</p><table style="border-collapse:collapse;margin:10px 0"><tr><td style="padding:4px 14px 4px 0;color:#6b7590">#</td><td style="font-weight:600">' + code + '</td></tr><tr><td style="padding:4px 14px 4px 0;color:#6b7590">✓</td><td style="font-weight:600">' + qty + '× ' + esc_(title) + '</td></tr><tr><td style="padding:4px 14px 4px 0;color:#6b7590">€</td><td style="font-weight:600">' + total.toFixed(2).replace('.', ',') + ' €</td></tr></table><p>' + esc_(isoDay_(new Date()) > '2027-01-10' ? L.h.split(' · ')[0] : L.h) + '</p>' + btn_(MAPS, M.route, true) + '<p>' + esc_(M.q) + ' <a href="' + WA + '">+49 1575 078 2128</a></p>'), name: 'Hobbywerkstatt am Rhein', replyTo: 'service@werkstatt-am-rhein.de' }); } catch (x) {} }
  stat_('voucher');
  return json_({ ok: true, code: code });
}


/* ===================== Bestätigung "Ich komme", Abendliste, Wochenbericht ===================== */
function page_(msg) { return HtmlService.createHtmlOutput('<meta name="viewport" content="width=device-width,initial-scale=1"><div style="font:18px system-ui;max-width:520px;margin:60px auto;padding:20px;text-align:center"><h2>Hobbywerkstatt am Rhein</h2><p>' + msg + '</p><p><a href="' + SITE + '">hobbywerkstatt-oestrich-winkel.de</a></p></div>').setTitle('Hobbywerkstatt am Rhein'); }
function yes_(id, k) {
  if (!id || !k || k !== token_(id)) return page_('Link ungültig. Bitte per WhatsApp: +49 1575 078 2128');
  var ev = cal_().getEventById(id); if (!ev) return page_('Diese Buchung gibt es nicht mehr.');
  try { ev.setTag('ok', '1'); var t = ev.getTitle(); if (t.indexOf('✅') !== 0) ev.setTitle('✅ ' + t); } catch (x) {}
  return page_('Danke! Wir freuen uns auf Sie. ✔<br>Thank you · Дякуємо · Спасибо · Dziękujemy');
}
function stat_(k) { try { var p = PropertiesService.getScriptProperties(), wk = Utilities.formatDate(new Date(), TZ, "YYYY-'W'ww"), key = 'S_' + k + '_' + wk; p.setProperty(key, String(+(p.getProperty(key) || 0) + 1)); } catch (x) {} }
var WAT = {
  de: function (n, w) { return 'Hallo ' + n + '! Kurze Erinnerung von der Hobbywerkstatt am Rhein: morgen ' + w + '. Kommen Sie wie geplant? Bitte kurz mit Ja oder Nein antworten 🙂'; },
  en: function (n, w) { return 'Hi ' + n + '! A quick reminder from Hobbywerkstatt am Rhein: tomorrow ' + w + '. Are you coming as planned? Just reply yes or no 🙂'; },
  uk: function (n, w) { return 'Вітаємо, ' + n + '! Нагадуємо від Hobbywerkstatt am Rhein: завтра ' + w + '. Ви приїдете, як заплановано? Напишіть, будь ласка, так чи ні 🙂'; },
  ru: function (n, w) { return 'Здравствуйте, ' + n + '! Напоминаем от Hobbywerkstatt am Rhein: завтра ' + w + '. Вы приедете, как запланировано? Напишите, пожалуйста, да или нет 🙂'; },
  pl: function (n, w) { return 'Dzień dobry, ' + n + '! Przypomnienie z Hobbywerkstatt am Rhein: jutro ' + w + '. Przyjedziesz zgodnie z planem? Odpisz proszę tak lub nie 🙂'; }
};
function hwEvents_(a, b) { return cal_().getEvents(a, b).filter(function (ev) { return RELEVANT.test((ev.getTitle() || '') + ' ' + (ev.getDescription() || '')) && !ev.isAllDayEvent(); }); }
function phoneOf_(ev) { var m = /Telefon\/WhatsApp: (.*)|Telefon: (.*)|(\+?\d[\d\s\/-]{7,})/.exec(ev.getDescription() || ''); return m ? (m[1] || m[2] || m[3]).trim() : ''; }
/** täglich 17:30: Liste für morgen mit Status und fertigen WhatsApp-Nachrichten */
function autoEvening() {
  var t = new Date(), d = new Date(t.getFullYear(), t.getMonth(), t.getDate() + 1);
  if (closed_(d)) return;
  var evs = hwEvents_(at_(d, 0), at_(d, 24)); evs.sort(function (a, b) { return a.getStartTime() - b.getStartTime(); });
  if (!evs.length) return;
  var rows = evs.map(function (ev) {
    var i = evInfo_(ev), ph = phoneOf_(ev), lang = ev.getTag('lang') || 'de', w = Utilities.formatDate(ev.getStartTime(), TZ, 'HH:mm') + (i.place ? ', Bühne ' + i.place : '');
    var st = ev.getTag('ok') === '1' ? '<b style="color:#15803d">✅ bestätigt</b>' : (ev.getTag('mail') ? '<span style="color:#b45309">❓ noch keine Antwort</span>' : '<span style="color:#b45309">📱 nur Telefon</span>');
    var num = ph.replace(/\D/g, '').replace(/^00/, '').replace(/^0/, '49');
    var wa = num ? btn_('https://wa.me/' + num + '?text=' + encodeURIComponent((WAT[lang] || WAT.de)(i.name || '', w)), 'WhatsApp senden', false) : '';
    return '<tr><td style="padding:8px 12px 8px 0;white-space:nowrap;font-weight:700;vertical-align:top">' + Utilities.formatDate(ev.getStartTime(), TZ, 'HH:mm') + '–' + Utilities.formatDate(ev.getEndTime(), TZ, 'HH:mm') + '</td><td style="padding:8px 12px 8px 0;vertical-align:top">' + esc_(ev.getTitle()) + '<br><small>' + esc_(ph) + ' · ' + lang + '</small><br>' + st + '</td><td style="vertical-align:top">' + (ev.getTag('ok') === '1' ? '' : wa) + '</td></tr>';
  }).join('');
  var open = evs.filter(function (ev) { return ev.getTag('ok') !== '1'; }).length;
  var html = '<h2 style="margin:0 0 8px">Morgen, ' + Utilities.formatDate(d, TZ, 'EEEE dd.MM.') + ': ' + evs.length + ' Buchungen</h2><p>' + (open ? open + ' noch nicht bestätigt – bitte kurz per WhatsApp nachfragen (Text ist schon fertig, nur auf „WhatsApp senden" tippen).' : 'Alle haben bestätigt. 👍') + '</p><table style="border-collapse:collapse">' + rows + '</table>';
  MailApp.sendEmail({ to: CFG.NOTIFY || Session.getEffectiveUser().getEmail(), subject: 'Hobbywerkstatt – morgen ' + evs.length + ' Buchungen' + (open ? ' (' + open + ' offen)' : ' ✅'), htmlBody: wrap_(html), name: 'Hobbywerkstatt Online-Buchung' });
}
/** montags 7:30: Wochenbericht der Vorwoche */
function autoWeekly() {
  var t = new Date(), mon = new Date(t.getFullYear(), t.getMonth(), t.getDate() - ((t.getDay() + 6) % 7) - 7), sun = new Date(mon.getFullYear(), mon.getMonth(), mon.getDate() + 7);
  var evs = hwEvents_(mon, sun), hrs = {}, rev = 0, online = 0, xs = {}, conf = 0, totalH = 0;
  evs.forEach(function (ev) {
    var i = evInfo_(ev), h = (ev.getEndTime() - ev.getStartTime()) / 36e5, l = i.place || (/b[üu]hne\s*(\d)/i.exec(ev.getTitle()) || [])[1] || 'ohne Bühne';
    hrs[l] = (hrs[l] || 0) + h; totalH += h; rev += i.price || 0; if (/\[HW\]/.test(ev.getDescription() || '')) online++; if (ev.getTag('ok') === '1') conf++;
    i.xs.forEach(function (x) { var k = x.replace(/^\d+×\s*/, '').replace(/\s*\(.*$/, ''); xs[k] = (xs[k] || 0) + 1; });
  });
  var cap = 0; for (var d = new Date(mon); d < sun; d.setDate(d.getDate() + 1)) { if (closed_(d)) continue; var sat = d.getDay() === 6; cap += (sat ? CFG.LIFTS_SAT.length + 1 : CFG.LIFTS_WEEK.length + 1) * ((sat ? CFG.CLOSE_SAT : CFG.CLOSE) - CFG.OPEN); }
  var wk = Utilities.formatDate(mon, TZ, "YYYY-'W'ww"), P = PropertiesService.getScriptProperties(), canc = +(P.getProperty('S_cancel_' + wk) || 0), gs = +(P.getProperty('S_voucher_' + wk) || 0);
  var wl = wlGet_().filter(function (w) { return w.ts >= mon.getTime() && w.ts < sun.getTime(); }).length;
  var next = {}, nmon = sun, nsun = new Date(sun.getFullYear(), sun.getMonth(), sun.getDate() + 7);
  hwEvents_(nmon, nsun).forEach(function (ev) { var k = Utilities.formatDate(ev.getStartTime(), TZ, 'EEE dd.MM.'); next[k] = (next[k] || 0) + 1; });
  var tr = function (a, b) { return '<tr><td style="padding:4px 16px 4px 0;color:#6b7590">' + a + '</td><td style="font-weight:700">' + b + '</td></tr>'; };
  var topx = Object.keys(xs).sort(function (a, b) { return xs[b] - xs[a]; }).slice(0, 5).map(function (k) { return esc_(k) + ' (' + xs[k] + ')'; }).join(', ') || '–';
  var html = '<h2 style="margin:0 0 8px">Wochenbericht ' + Utilities.formatDate(mon, TZ, 'dd.MM.') + '–' + Utilities.formatDate(new Date(sun - 864e5), TZ, 'dd.MM.yyyy') + '</h2><table style="border-collapse:collapse">' +
    tr('Buchungen', evs.length + ' (davon online: ' + online + ', bestätigt: ' + conf + ')') + tr('Gebuchte Stunden', totalH.toFixed(0) + ' Std.') + tr('Auslastung Mietbühnen', cap ? Math.round(totalH / cap * 100) + ' %' : '–') +
    tr('Umsatz laut Buchungen (geschätzt)', rev.toFixed(2).replace('.', ',') + ' €') + tr('Stornos online', canc) + tr('Warteliste', wl) + tr('Gutschein-Bestellungen', gs) +
    tr('Stunden je Bühne', Object.keys(hrs).sort().map(function (k) { return k + ': ' + hrs[k].toFixed(0) + ' h'; }).join(' · ') || '–') + tr('Beliebteste Extras', topx) +
    tr('Diese Woche gebucht', Object.keys(next).map(function (k) { return k + ': ' + next[k]; }).join(' · ') || 'noch keine') + '</table>';
  MailApp.sendEmail({ to: CFG.NOTIFY || Session.getEffectiveUser().getEmail(), subject: 'Hobbywerkstatt – Wochenbericht ' + Utilities.formatDate(mon, TZ, 'dd.MM.'), htmlBody: wrap_(html), name: 'Hobbywerkstatt Online-Buchung' });
}


/* ===================== Kommo (optional: Script-Eigenschaft KOMMO_TOKEN) ===================== */
var KOMMO = 'https://werkstattamrhein.kommo.com';
function kommo_(o) {
  var tok = PropertiesService.getScriptProperties().getProperty('KOMMO_TOKEN'); if (!tok) return;
  try {
    var cf = [{ field_code: 'PHONE', values: [{ value: o.phone, enum_code: 'MOB' }] }];
    if (o.email) cf.push({ field_code: 'EMAIL', values: [{ value: o.email, enum_code: 'WORK' }] });
    var body = [{ name: o.title, price: Math.round(o.price || 0), _embedded: { tags: [{ name: 'Hobbywerkstatt' }, { name: o.tag }], contacts: [{ first_name: o.name, custom_fields_values: cf }] } }];
    var r = UrlFetchApp.fetch(KOMMO + '/api/v4/leads/complex', { method: 'post', contentType: 'application/json', headers: { Authorization: 'Bearer ' + tok }, payload: JSON.stringify(body), muteHttpExceptions: true });
    var j = JSON.parse(r.getContentText() || '[]'), id = j && j[0] && j[0].id;
    if (id && o.text) UrlFetchApp.fetch(KOMMO + '/api/v4/leads/' + id + '/notes', { method: 'post', contentType: 'application/json', headers: { Authorization: 'Bearer ' + tok }, payload: JSON.stringify([{ note_type: 'common', params: { text: o.text } }]), muteHttpExceptions: true });
  } catch (x) {}
}
