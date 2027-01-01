/* 루미에르 언어 고르기 (1216-83~) · 한국어가 기본이고, 영어는 화면에 보일 때만 바꿔요
   - 게임 속 글·저장·서버로 가는 값은 한국어 그대로 (저장 모양 그대로)
   - 언어는 이 기기에만 'lumi_lang'으로 기억해요 */
(function(){
  var KEY = 'lumi_lang', HANG = /[\uAC00-\uD7A3]/;
  function pick(){
    try {
      var v = localStorage.getItem(KEY); if (v === 'ko' || v === 'en') return v;
      var old = false; for (var i = 0; i < localStorage.length; i++){ var k = localStorage.key(i); if (k && k.indexOf('lumi_') === 0 && k !== KEY){ old = true; break; } }
      var nav = (navigator.languages && navigator.languages[0]) || navigator.language || 'ko';
      v = old || /^ko/i.test(nav) ? 'ko' : 'en';   // 이미 이 기기에서 하던 분은 한국어 그대로
      localStorage.setItem(KEY, v); return v;
    } catch(e){ return 'ko'; }
  }
  var LANG = pick();
  window.LUMI_LANG = LANG;
  window.LUMI_setLang = function(l){ if (l !== 'ko' && l !== 'en') return; try { localStorage.setItem(KEY, l); } catch(e){}
    try { if (typeof window.save === 'function') window.save(); } catch(e){}
    setTimeout(function(){ location.reload(); }, 150); };
  window.LUMI_T = function(s){ return s; };
  // 마을·새벽나루 사람 이름이 화면 끝에서 잘리지 않게, 화면 안쪽으로 당겨 그려요 (영어·한국어 모두, 12/31 근님)
  window.addEventListener('load', function(){ try {
    if (typeof label !== 'function' || typeof NPCS === 'undefined') return;
    var L0 = label, MG = null, WC = {};
    function wOf(t, sz){ var k = t + '|' + sz; if (WC[k] != null) return WC[k]; MG = MG || document.createElement('canvas').getContext('2d'); MG.font = '400 ' + sz + 'px Galmuri11, Jua, sans-serif'; return (WC[k] = MG.measureText(t).width + 10); }
    label = function(txt, x, y, col, size, scl){
      try { if (typeof txt === 'string' && MAP && MAP.town && !scl){ for (var i = 0; i < NPCS.length; i++){ var n = NPCS[i];
        if (n.n !== txt && '[' + n.role + ']' !== txt) continue;
        var cx0 = n.c * TS; if (Math.abs(x - cx0) > 1) break;
        var w = Math.max(wOf(n.n, 20), wOf('[' + n.role + ']', 16)), lo = cam.x + 8 + w / 2, hi = cam.x + W - 8 - w / 2;
        if (lo <= hi) x = Math.min(hi, Math.max(lo, x)); break; } } } catch(e){}
      return L0.call(this, txt, x, y, col, size, scl); };
  } catch(e){} });
  if (LANG !== 'en') return;
  document.documentElement.lang = 'en';
  // 영어 글이 길어 둥근 기술 버튼 밖으로 잘리지 않게 (영어일 때만)
  try { var st = document.createElement('style'); st.textContent = 'html[lang=en] .sk small{font-size:1.6cqw;line-height:1.05;white-space:normal;text-align:center;max-width:84%;word-break:normal}html[lang=en] .moreG{grid-template-columns:repeat(3,minmax(0,1fr))}html[lang=en] .moreG button small{white-space:normal;text-align:center;line-height:1.1}html[lang=en] .ptc>details{display:none}';
    (document.head || document.documentElement).appendChild(st); } catch(e){}
  // 영어판은 지난 업데이트 소식을 숨겨요(위 .ptc>details) · 맨 위 최신 소식만 보여요 (12/31 근님)

  var D = window.LUMI_EN || { e:{}, p:[] }, E = D.e;
  // 숫자: 억·만은 영어 단위로 (1.5억 → 150M, 12만 → 120K)
  var NUM = /\d(?:[\d,]*\d)?(?:\.\d+)?(?:억|만(?!들|큼|약|원|족|나|남|점 ?만))?/g;
  function sig(v){ return (v >= 100 ? v.toFixed(0) : v >= 10 ? v.toFixed(1) : v.toFixed(2)).replace(/(\.\d*?)0+$/, '$1').replace(/\.$/, ''); }
  function num(t){
    var u = t.slice(-1); if (u !== '억' && u !== '만') return t;
    var n = parseFloat(t.slice(0, -1).replace(/,/g, '')) * (u === '억' ? 1e8 : 1e4);
    return n >= 1e12 ? sig(n / 1e12) + 'T' : n >= 1e9 ? sig(n / 1e9) + 'B' : n >= 1e6 ? sig(n / 1e6) + 'M' : sig(n / 1e3) + 'K';
  }
  function fill(v, args){ return v.replace(/⟨(\d+)⟩/g, function(m, i){ var a = args[+i - 1]; return a == null ? '' : a; }); }
  // 바꿀 틀(⟨1⟩ 자리) 준비
  var PAT = [];
  (D.p || []).forEach(function(r){ try {
    var parts = r[0].split(/⟨\d+⟩/), lit = parts.slice().sort(function(a, b){ return b.length - a.length; })[0] || '';
    var src = '^' + parts.map(function(s){ return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('(.+?)') + '$';
    var src2 = '^' + parts.map(function(s){ return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('([^\\uAC00-\\uD7A3]+?)') + '$';   // 먼저 한글 없는 자리(숫자)로 맞춰 보기
    PAT.push({ re:new RegExp(src), re2:new RegExp(src2), v:r[1], h:lit, ord:(r[0].match(/⟨\d+⟩/g) || []).map(function(m){ return +m.slice(1, -1); }) });
  } catch(e){} });
  // 글 속 낱말 바꾸기용 (첫 글자 → 긴 말부터)
  var SUB = null;
  function subIndex(){ SUB = {}; for (var k in E){ if (k.length < 2 && !/^[힘]$/.test(k)) continue; if (k.indexOf('⟨') >= 0 || !HANG.test(k.charAt(0))) continue; (SUB[k.charAt(0)] = SUB[k.charAt(0)] || []).push(k); }
    for (var c in SUB) SUB[c].sort(function(a, b){ return b.length - a.length; }); }
  var SEP = /( · | \/ |, | - | → | ~ | \| |…|\(|\)|\[|\]|「|」|『|』|: |\n)/;
  var PART = /([A-Za-z0-9%)\]』」+])\s?(?:이에요|예요|입니다|에게서|에게|에서|으로|로|은|는|이|가|을|를|의|에|와|과|도)(?=$|[^가-힣])/g;
  var CACHE = new Map(), MISS = window.LUMI_MISS = new Set(), depth = 0;
  function exact(s){
    var args = [], i = 0, k = s.replace(NUM, function(m){ args.push(num(m)); return '⟨' + (++i) + '⟩'; });
    var v = E[k]; if (v != null) return fill(v, args);
    if (i && E[s] != null) return E[s];
    return null;
  }
  var EDGE = /^([^\uAC00-\uD7A3A-Za-z0-9⟨「『(\[]+)?([\s\S]*?)([^\uAC00-\uD7A3A-Za-z0-9.!?%)\]」』]+)?$/;
  function ex2(s){   // 앞뒤 그림 글자(☀ 👤 등)를 떼고도 찾아봐요
    var r = exact(s); if (r != null) return r;
    var m = EDGE.exec(s); if (!m || (!m[1] && !m[3]) || !HANG.test(m[2])) return null;
    r = exact(m[2]); return r == null ? null : (m[1] || '') + r + (m[3] || '');
  }
  // 틀(⟨1⟩ 자리)로 바꾸기. 못 찾으면 null. 먼저 숫자 자리만, 다음에 한글 자리도(「 · 」나 「: 」가 든 자리는 빼고)
  function pat(s){
    for (var pass = 0; pass < 2; pass++) for (var j = 0; j < PAT.length; j++){ var p = PAT[j]; if (p.h && s.indexOf(p.h) < 0) continue; var m = (pass ? p.re : p.re2).exec(s); if (!m) continue;
      if (m.slice(1).some(function(x){ return / · /.test(x) || (pass && /: /.test(x) && HANG.test(x)); })) continue;
      var a = []; for (var q = 1; q < m.length; q++) a[p.ord[q - 1] - 1] = HANG.test(m[q]) ? tr(m[q].trim()) : m[q].replace(NUM, num);
      return fill(p.v, a); }
    return null;
  }
  // 「 · 」로 이은 글: 앞에서부터 가장 길게 사전·틀에 맞는 덩어리로 묶기
  function dots(s){ var b = s.split(' · '), out = [], i = 0;
    while (i < b.length){ var done = false;
      for (var k = b.length; k > i + 1; k--){ var c = b.slice(i, k).join(' · '); if (!HANG.test(c)) continue; var r = ex2(c.trim()); if (r == null) r = pat(c.trim()); if (r != null && !HANG.test(r)){ out.push(c.match(/^\s*/)[0] + r + c.match(/\s*$/)[0]); i = k; done = true; break; } }
      if (!done){ var x = b[i]; out.push(HANG.test(x) ? x.match(/^\s*/)[0] + tr(x.trim()) + x.match(/\s*$/)[0] : x); i++; } }
    return out.join(' · '); }
  function tr(s){
    var r = ex2(s); if (r != null) return r;
    if (depth > 6) return s;
    if (/^[\uAC00-\uD7A3]{1,8}$/.test(s)) return s;   // 짧은 한 낱말(닉네임일 수 있음)은 사전에 있을 때만 바꿔요
    depth++;
    try {
      var bits = s.split(SEP);
      if (bits.length > 1 && bits.every(function(b){ return !HANG.test(b) || ex2(b.trim()) != null; }))   // 나눈 조각이 모두 사전에 있으면 그대로
        return bits.map(function(b){ if (!HANG.test(b)) return b; var lead = b.match(/^\s*/)[0], tail = b.match(/\s*$/)[0]; return lead + ex2(b.trim()) + tail; }).join('');
      var pr = pat(s); if (pr != null) return pr;
      var m0 = EDGE.exec(s); if (m0 && (m0[1] || m0[3]) && HANG.test(m0[2]) && m0[2] !== s) return (m0[1] || '') + tr(m0[2]) + (m0[3] || '');
      var lc = /^([^:·]{1,24}): ([\s\S]+)$/.exec(s); if (lc && HANG.test(lc[2])) return tr(lc[1]) + ': ' + tr(lc[2]);   // 「다음 레벨: …」 앞 이름표 떼고 뒤는 한 덩어리로
      if (s.indexOf(' · ') > 0) return dots(s);
      if (bits.length > 1){ return bits.map(function(b){ if (!HANG.test(b)) return b; var lead = b.match(/^\s*/)[0], tail = b.match(/\s*$/)[0], c = b.trim(); return lead + tr(c) + tail; }).join(''); }
      return sub(s);
    } finally { depth--; }
  }
  function sub(s){
    if (!SUB) subIndex();
    var out = '', i = 0, hit = false;
    while (i < s.length){ var c = s.charAt(i), L = HANG.test(c) && SUB[c], done = false;
      if (L) for (var j = 0; j < L.length; j++){ var k = L[j]; if (s.substr(i, k.length) === k){ var v = E[k];
          var pre = out && /[A-Za-z0-9]$/.test(out) ? ' ' : ''; out += pre + v; i += k.length; hit = true; done = true;
          if (i < s.length && /[A-Za-z0-9]/.test(s.charAt(i))) out += ' '; break; } }
      if (!done){ out += c; i++; } }
    if (!hit) return s;
    out = out.replace(PART, '$1').replace(NUM, num);
    return out;
  }
  // 1st·2nd·3rd·4th: 숫자가 바뀌어도 맞는 끝말로
  var ONE = /\b(1) (item|slot|time|day|kill|piece|copy|egg)s\b/g;
  var ORD = /\b(\d+)(st|nd|rd|th)\b/g;
  function ordf(m, n){ var k = +n % 100, e = (k > 10 && k < 14) ? 'th' : ['th','st','nd','rd'][+n % 10] || 'th'; return n + e; }
  function T(s){
    if (!s || !HANG.test(s)) return s;
    var c = CACHE.get(s); if (c != null) return c;
    var lead = s.match(/^\s*/)[0], tail = s.match(/\s*$/)[0], core = s.trim().replace(/\u00a0/g, ' '), r = lead + tr(core).replace(NUM, num).replace(ORD, ordf).replace(ONE, "$1 $2") + tail;
    if (HANG.test(r) && MISS.size < 3000) MISS.add(core);
    if (CACHE.size > 20000) CACHE.clear(); CACHE.set(s, r); return r;
  }
  window.LUMI_T = T;

  // 화면에서 바꾸지 않는 곳: 채팅 글·이름, 입력칸, 지난 업데이트 소식
  function skip(n){
    var p = n.parentNode; if (!p || p.nodeType !== 1) return true;
    if (/^(SCRIPT|STYLE|TEXTAREA|INPUT|OPTION|CANVAS)$/.test(p.nodeName)) return true;
    for (var e = p; e && e.nodeType === 1; e = e.parentNode){
      if (e.hasAttribute('data-noi18n')) return true;
      if (e.nodeName === 'DETAILS' && e.parentNode && e.parentNode.classList && e.parentNode.classList.contains('ptc')) return true;
      var cl = e.classList, chatRow = cl && (cl.contains('cm') || (e.parentNode && e.parentNode.id === 'chatT' && !cl.contains('ch')));
      if (chatRow){ if (p.nodeName === 'B' || (p === e && e.querySelector(':scope > b'))) return true; }
    }
    return false;
  }
  var SET = new WeakMap();
  function pxWill(n, v){   // 게임이 이 글자를 그림 글자 앞뒤로 나눌 거면, 나뉜 조각을 바꿔요(사전이 조각으로 되어 있어서)
    try { return typeof UI_RX1 !== 'undefined' && typeof pxText === 'function' && UI_RX1.test(v) && !/^(SCRIPT|STYLE|TEXTAREA|INPUT|OPTION|TITLE|CANVAS)$/.test(n.parentNode.nodeName); } catch(e){ return false; } }
  function doText(n){ var v = n.nodeValue; if (!v || !HANG.test(v) || SET.get(n) === v || skip(n) || pxWill(n, v)) return; var r = T(v); if (r !== v) r = gap(n, v, r); SET.set(n, r); if (r !== v) n.nodeValue = r; }
  // 한국어는 「3개</b>나」처럼 붙여 쓰지만 영어는 띄어야 해서, 옆 글과 붙는 곳에 빈칸 넣기
  function gap(n, v, r){ try { var p = n.previousSibling, q = n.nextSibling;
    if (p && p.nodeType === 1 && /^[\uAC00-\uD7A3]/.test(v) && /^[A-Za-z(]/.test(r) && /[A-Za-z0-9%).]$/.test(p.textContent || '')) r = ' ' + r;
    if (q && q.nodeType === 1 && /[\uAC00-\uD7A3]$/.test(v) && /[A-Za-z0-9)]$/.test(r) && /^[A-Za-z0-9(]/.test(q.textContent || '')) r = r + ' ';
  } catch(e){} return r; }
  var ATTR = ['placeholder', 'title', 'aria-label'];
  function doAttr(el){ for (var i = 0; i < ATTR.length; i++){ var a = el.getAttribute(ATTR[i]); if (a && HANG.test(a)){ var r = T(a); if (r !== a) el.setAttribute(ATTR[i], r); } }
    if (el.nodeName === 'INPUT' && /^(button|submit)$/i.test(el.type) && HANG.test(el.value)) el.value = T(el.value); }
  function walk(root){
    if (root.nodeType === 3) return doText(root);
    if (root.nodeType !== 1 || /^(SCRIPT|STYLE)$/.test(root.nodeName)) return;
    doAttr(root);
    var tw = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT), n;
    while ((n = tw.nextNode())){ if (n.nodeType === 3) doText(n); else doAttr(n); }
  }
  try {
    new MutationObserver(function(ms){ for (var i = 0; i < ms.length; i++){ var m = ms[i];
      if (m.type === 'characterData') doText(m.target);
      else if (m.type === 'attributes') doAttr(m.target);
      else for (var j = 0; j < m.addedNodes.length; j++) walk(m.addedNodes[j]); } })
    .observe(document.documentElement, { childList:true, subtree:true, characterData:true, attributes:true, attributeFilter:ATTR });
  } catch(e){}
  document.addEventListener('DOMContentLoaded', function(){ walk(document.documentElement); });
  // 그림판(캔버스)에 쓰는 글
  try { var C = CanvasRenderingContext2D.prototype;
    ['fillText', 'strokeText', 'measureText'].forEach(function(f){ var o = C[f]; C[f] = function(t){ if (typeof t === 'string' && HANG.test(t)){ var a = Array.prototype.slice.call(arguments); a[0] = T(t); return o.apply(this, a); } return o.apply(this, arguments); }; });
  } catch(e){}
  ['alert', 'confirm', 'prompt'].forEach(function(f){ var o = window[f]; if (!o) return; window[f] = function(t){ var a = Array.prototype.slice.call(arguments); if (typeof t === 'string') a[0] = T(t); return o.apply(window, a); }; });
})();

// 시험용: 주소 끝에 ?i18nmiss=1 을 붙이면 아직 못 옮긴 글을 화면 아래에 보여 줘요
(function(){
  if (typeof location === 'undefined' || !/i18nmiss/.test(location.search)) return;
  setInterval(function(){
    var d = document.getElementById('i18nMiss');
    if (!d){ d = document.createElement('pre'); d.id = 'i18nMiss'; d.setAttribute('data-noi18n', '');
      d.style.cssText = 'position:fixed;left:0;right:0;bottom:0;max-height:30vh;overflow:auto;margin:0;z-index:99999;background:rgba(0,0,0,.85);color:#9f9;font:11px monospace;white-space:pre-wrap;pointer-events:none';
      document.body.appendChild(d); }
    var a = Array.from(window.LUMI_MISS || []); d.textContent = 'MISS ' + a.length + '\n' + a.join('\n');
  }, 2000);
})();
