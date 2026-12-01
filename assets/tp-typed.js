/* Typed-answer marking engine (no AI, offline). Exposes TPTyped.mark(input, item). */
(function (root) {
  var AR_DIAC = /[\u064B-\u065F\u0670\u0640]/g;
  function normAr(s) {
    return s.replace(AR_DIAC, '')
      .replace(/[\u0622\u0623\u0625\u0671]/g, '\u0627')
      .replace(/\u0649/g, '\u064A')
      .replace(/\u0629/g, '\u0647')
      .replace(/[\u0660-\u0669]/g, function (d) { return String(d.charCodeAt(0) - 0x660); });
  }
  function norm(s, o) {
    o = o || {};
    s = String(s == null ? '' : s).normalize('NFKC');
    s = normAr(s);
    s = s.replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D]/g, '"');
    if (!o.keepCase) s = s.toLowerCase();
    if (!o.keepPunct) s = s.replace(/[.,;:!?\u061F\u060C\u061B"()\[\]{}]/g, ' ');
    s = s.replace(/-/g, o.keepHyphen ? '-' : ' ');
    return s.replace(/\s+/g, ' ').trim();
  }
  function lev(a, b) {
    var m = a.length, n = b.length, i, j, d = [];
    for (i = 0; i <= m; i++) { d[i] = [i]; }
    for (j = 1; j <= n; j++) d[0][j] = j;
    for (i = 1; i <= m; i++) for (j = 1; j <= n; j++) {
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
    }
    return d[m][n];
  }
  /* item: {answers:[...], numberWords?:bool, typo?:bool(default true)}; returns {status:'correct'|'close'|'wrong'|'empty', model, note} */
  function mark(input, item) {
    var model = item.answers[0];
    var x = norm(input);
    if (!x) return { status: 'empty', model: model, note: 'Type an answer first / اكتب إجابة أولاً' };
    var accepted = item.answers.map(function (a) { return norm(a); });
    if (accepted.indexOf(x) >= 0) return { status: 'correct', model: model };
    if (item.typo !== false) {
      for (var i = 0; i < accepted.length; i++) {
        var a = accepted[i];
        if (a.length >= 5 && a.indexOf(' ') < 0 && x.indexOf(' ') < 0) {
          if (lev(x, a) <= 1) return { status: 'close', model: model, note: 'Almost: check the spelling / قريب جداً: راجع الإملاء' };
        } else if (a.length >= 12) {
          if (lev(x, a) <= 2) return { status: 'close', model: model, note: 'Almost: check the spelling / قريب جداً: راجع الإملاء' };
        }
      }
    }
    return { status: 'wrong', model: model };
  }
  var api = { mark: mark, norm: norm, lev: lev };
  if (typeof module !== 'undefined') module.exports = api; else root.TPTyped = api;
})(this);
