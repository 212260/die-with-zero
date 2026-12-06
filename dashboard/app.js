// Dashboard UI for the NT$ Die-with-Zero model. For education and research only; not investment advice.
(function () {
  "use strict";
  const D = DWZ_DATA, A0 = D.ages[0];
  const avg = (arr, lo, hi) => { let s = 0, c = 0; D.ages.forEach((a, i) => { if (a >= lo && a <= hi) { s += arr[i]; c++; } }); return s / c; };
  const dispWork = avg(D.profile.disp_income, 30, 64), ratioNA = D.income_mean / dispWork;
  const medWorkData = Math.round(avg(D.profile.medical, 25, 64) / 100) * 100;
  const med65Data = Math.round(D.profile.medical[D.profile.medical.length - 1] / 100) * 100;

  // ---------- parameters ----------
  const DEF = {
    incomeWork: Math.round(D.income_mean), incomeRet: Math.round(D.ret_income), flat: 0,
    start: 25, retire: 65, w0: Math.round(0.3 * D.income_mean), sex: "total", shift: 0,
    cmin: Math.round(D.cmin_q1),
    medWork: medWorkData, med65: med65Data, medMult: 1, medK: 3, medSigma: 0.5,
    gamma: 1.5, beta: 0.98, b: 30, memory: 0.3, hmid: 70, hfloor: 0.3,
    muE: 2, sdE: 17, muB: 1, sdB: 5, corr: 0,
    house: 0, houseAge: 75,
    taxWork: 0, taxPension: 0, taxGain: 0, pensionInfl: 0,
    ruleSave: 15, ruleWd: 4, ruleEq: 60,
  };
  const CTL = [
    ["所得與年齡", [
      ["incomeWork", "工作期平均年所得（元）", 200000, 3000000, 10000, "n", "含薪資、經營所得、移轉、自用住宅設算租金，不含財產所得；預設＝全國 30–64 歲每位成人等值"],
      ["incomeRet", "退休後年收入（元）", 0, 2000000, 5000, "n", "預設＝65 歲以上全國平均（含年金、子女給付、設算租金）。只領勞保平均約 231,744（19,312×12）"],
      ["flat", "工作期所得曲線", null, null, null, "sel:0=依全國年齡曲線,1=整段持平", ""],
      ["start", "起始年齡", 25, 50, 1, "n", "資料與起始資產都從這一歲開始"],
      ["retire", "退休年齡", 50, 75, 1, "n", "退休前領工作所得，之後領退休後年收入"],
      ["w0", "起始資產（元）", 0, 10000000, 50000, "n", ""],
      ["sex", "死亡率表", null, null, null, "sel:total=全體,male=男性,female=女性", "內政部 113 年簡易生命表，85 歲以上以 Gompertz 外推"],
      ["shift", "多活幾年（壓力測試）", -5, 10, 1, "n", "把死亡風險整體下調，等於比預期多活"],
    ]],
    ["必要消費與醫療", [
      ["cmin", "最低生活消費（元／年）", 100000, 600000, 5000, "n", "預設＝最低所得 20% 家庭的食衣住行通訊支出（每位成人等值）；現金不足時由安全網補到此水位"],
      ["medWork", "工作期自付醫療（元／年）", 0, 300000, 1000, "n", "114 年調查：每位成人等值平均"],
      ["med65", "65 歲以上自付醫療（元／年）", 0, 500000, 1000, "n", "65 歲以上存活者平均；之後依成長率逐年增加"],
      ["medMult", "醫療倍率", 0.5, 4, 0.1, "x", "以上兩項同乘。國民醫療保健支出口徑較高，可試 2–3 倍"],
      ["medK", "65 歲後醫療年增率（%）", 0, 8, 0.5, "n", "假設值，非官方"],
      ["medSigma", "醫療單年波動（對數標準差）", 0, 1.2, 0.1, "x", "平均不變、只放大離散度"],
    ]],
    ["偏好（可由消費回推）", [
      ["gamma", "風險趨避 γ", 0.5, 5, 0.1, "x", "越大越想把消費抹平"],
      ["beta", "時間偏好 β", 0.9, 1.0, 0.005, "x", ""],
      ["b", "遺產／留存動機 b", 0, 40, 1, "x", "預設 30 是由消費資料回推（ntd_calibrate.py，落在搜尋範圍上緣）；0＝死時剩零，越大越想留錢"],
      ["memory", "記憶紅利", 0, 1, 0.05, "x", "年輕時花在體驗上的價值加成"],
      ["hmid", "享受能力下滑中點（歲）", 60, 90, 1, "n", ""],
    ]],
    ["市場報酬（實質）", [
      ["muE", "股票報酬 %", -2, 10, 0.5, "n", "預設 2% 是配適消費資料的值；核心模型基準為 5%"],
      ["sdE", "股票波動 %", 5, 35, 1, "n", ""],
      ["muB", "債券報酬 %", -2, 5, 0.25, "n", ""],
      ["sdB", "債券波動 %", 0, 15, 0.5, "n", ""],
      ["corr", "股債相關", -0.5, 0.9, 0.1, "x", ""],
    ]],
    ["房產", [
      ["house", "可變現房產淨值（元）", 0, 20000000, 100000, "n", "在下一欄的年齡一次轉成現金（縮屋或以房養老）"],
      ["houseAge", "變現年齡", 60, 90, 1, "n", ""],
    ]],
    ["稅與通膨", [
      ["taxWork", "工作期稅負 %", 0, 30, 1, "n", "假設的有效稅率"],
      ["taxPension", "退休後稅負 %", 0, 30, 1, "n", ""],
      ["taxGain", "投資利得稅 %", 0, 30, 1, "n", "只對正報酬課，虧損不抵"],
      ["pensionInfl", "退休收入被通膨侵蝕 %／年", 0, 4, 0.25, "n", "0＝完全隨物價調整；>0＝名目固定給付"],
    ]],
    ["對照組：傳統法則", [
      ["ruleSave", "工作期儲蓄率 %", 0, 50, 1, "n", "其餘全花"],
      ["ruleWd", "退休後提領率 %", 1, 10, 0.5, "n", "按退休時資產固定提領，加上退休收入"],
      ["ruleEq", "股票比重 %", 0, 100, 10, "n", ""],
    ]],
  ];
  let S = Object.assign({}, DEF);
  const q = k => D.quintile[k];
  const QK = Object.keys(D.quintile);
  const quintilePreset = i => { const inc = Math.round(q(QK[i]).disp * ratioNA); return { incomeWork: inc, incomeRet: Math.round(inc * D.ret_income / D.income_mean), w0: Math.round(0.3 * inc) }; };
  const PRESETS = [
    ["全國平均（基準）", {}],
    ["低所得 20%", quintilePreset(0)], ["中間 20%", quintilePreset(2)], ["高所得 20%", quintilePreset(4)],
    ["只領勞保年金", { incomeRet: 231744 }], ["55 歲退休", { retire: 55 }], ["70 歲退休", { retire: 70 }],
    ["很怕風險 γ=3", { gamma: 3 }], ["死時剩零 b=0", { b: 0 }], ["股票 4%（較樂觀）", { muE: 4 }], ["醫療 ×2.5", { medMult: 2.5 }],
    ["低報酬 股0.5%", { muE: 0.5, muB: 0 }], ["多活 5 年", { shift: 5 }], ["名目年金 2%通膨", { pensionInfl: 2 }], ["加稅 10%", { taxWork: 10, taxPension: 5, taxGain: 15 }],
  ];

  // ---------- build engine params ----------
  function buildP(s) {
    const U = s.incomeWork, start = s.start, end = 100, n = end - start;
    const qx = D.qx[s.sex], qfull = a => qx[a - A0];
    const inc = [], qxs = [];
    for (let i = 0; i < n; i++) {
      const a = start + i; qxs.push(qfull(a));
      inc.push(a < s.retire ? (s.flat ? 1 : D.profile.income_shape[Math.min(a, 64) - A0]) : s.incomeRet / U);
    }
    // medical level at 65 such that the survivor-weighted 65+ average equals med65*mult
    let lx = 1, num = 0, den = 0; const k = s.medK / 100;
    for (let a = 65; a < end; a++) { num += lx * Math.exp(k * (a - 65)); den += lx; lx *= 1 - qfull(a); }
    const m0 = (s.med65 * s.medMult / U) / (num / den);
    return {
      start, end, retire: s.retire, medAge: 65, w0: s.w0 / U, inc, qx: qxs, shift: s.shift, cmin: s.cmin / U,
      medWork: s.medWork * s.medMult / U, medScale: m0, medK: k, medSigma: s.medSigma,
      gamma: s.gamma, beta: s.beta, A: 2, b: s.b, memory: s.memory, hmid: s.hmid, hscale: 8, hfloor: s.hfloor,
      muE: s.muE / 100, sdE: s.sdE / 100, muB: s.muB / 100, sdB: s.sdB / 100, corr: s.corr,
      houseH: s.house / U, houseAge: s.houseAge, taxWork: s.taxWork / 100, taxPension: s.taxPension / 100, taxGain: s.taxGain / 100, pensionInfl: s.pensionInfl / 100,
      nW: 110, nC: 40, nS: 80, wmax: 60,
    };
  }

  // ---------- helpers ----------
  const $ = id => document.getElementById(id);
  const fmt = x => Number.isFinite(x) ? Math.round(x).toLocaleString("en-US") : "—";
  const wan = x => Number.isFinite(x) ? (x / 1e4).toLocaleString("en-US", { maximumFractionDigits: 0 }) : "—";
  const pctf = x => (x * 100).toFixed(1) + "%";
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  function hexA(h, a) { h = h.replace("#", ""); const n = parseInt(h, 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; }

  // ---------- chart ----------
  function niceTicks(lo, hi, m) {
    const span = hi - lo || 1, raw = span / m, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p;
    const st = (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * p, t = [];
    for (let v = Math.ceil(lo / st) * st; v <= hi + 1e-9; v += st) t.push(Math.round(v / st) * st);
    return t;
  }
  const charts = {};
  function drawChart(id, cfg, hover) {
    const cv = $(id); charts[id] = cfg;
    const dpr = window.devicePixelRatio || 1, W = cv.clientWidth, H = +cv.getAttribute("height");
    cv.width = W * dpr; cv.height = H * dpr;
    const g = cv.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    const L = 58, R = 14, T = 14, B = 28, pw = W - L - R, ph = H - T - B;
    let lo = Infinity, hi = -Infinity;
    cfg.series.forEach(s => { (s.lo || s.y).forEach(v => { if (Number.isFinite(v)) lo = Math.min(lo, v); }); (s.hi || s.y).forEach(v => { if (Number.isFinite(v)) hi = Math.max(hi, v); }); });
    (cfg.points || []).forEach(p => { lo = Math.min(lo, p.y); hi = Math.max(hi, p.y); });
    if (cfg.zero) { lo = Math.min(lo, 0); }
    if (cfg.ymin !== undefined) lo = cfg.ymin;
    if (cfg.clipHi !== undefined) hi = Math.min(hi, cfg.clipHi);
    const pad = (hi - lo) * 0.05 || 1; if (cfg.ymin === undefined) lo -= pad; hi += pad;
    const x0 = cfg.x0, x1 = cfg.x1, X = v => L + (v - x0) / (x1 - x0) * pw, Y = v => T + ph - (Math.min(Math.max(v, lo), hi) - lo) / (hi - lo) * ph;
    g.font = "11.5px sans-serif"; g.textBaseline = "middle";
    (cfg.stages || []).forEach((st, i) => { g.fillStyle = hexA(css("--c4"), i % 2 ? 0.07 : 0.14); g.fillRect(X(st.a), T, X(st.b) - X(st.a), ph); g.fillStyle = css("--ink2"); g.textAlign = "center"; g.textBaseline = "top"; g.fillText(st.label, (X(st.a) + X(st.b)) / 2, T + 2); });
    g.textBaseline = "middle";
    niceTicks(lo, hi, 5).forEach(v => { const y = Y(v); g.strokeStyle = css("--grid"); g.lineWidth = 1; g.beginPath(); g.moveTo(L, y); g.lineTo(W - R, y); g.stroke(); g.fillStyle = css("--ink2"); g.textAlign = "right"; g.fillText(cfg.yfmt(v), L - 6, y); });
    g.textAlign = "center"; g.textBaseline = "top";
    for (let a = Math.ceil(x0 / 5) * 5; a <= x1; a += 5) { g.fillStyle = css("--ink2"); g.fillText(a, X(a), H - B + 8); }
    if (cfg.zero) { g.strokeStyle = css("--ink2"); g.lineWidth = 1; g.beginPath(); g.moveTo(L, Y(0)); g.lineTo(W - R, Y(0)); g.stroke(); }
    (cfg.vlines || []).forEach(v => { g.setLineDash([3, 3]); g.strokeStyle = css("--c4"); g.beginPath(); g.moveTo(X(v), T); g.lineTo(X(v), T + ph); g.stroke(); g.setLineDash([]); });
    cfg.series.forEach(s => {
      if (s.lo) { g.fillStyle = hexA(s.color, s.alpha || 0.15); g.beginPath(); s.x.forEach((a, i) => { const f = i ? g.lineTo : g.moveTo; f.call(g, X(a), Y(s.hi[i])); }); for (let i = s.x.length - 1; i >= 0; i--) g.lineTo(X(s.x[i]), Y(s.lo[i])); g.closePath(); g.fill(); }
      else { g.strokeStyle = s.color; g.lineWidth = s.w || 2; g.setLineDash(s.dash || []); g.beginPath(); let st = false; s.x.forEach((a, i) => { if (!Number.isFinite(s.y[i])) { st = false; return; } if (!st) { g.moveTo(X(a), Y(s.y[i])); st = true; } else g.lineTo(X(a), Y(s.y[i])); }); g.stroke(); g.setLineDash([]); }
    });
    (cfg.points || []).forEach(p => { g.fillStyle = css("--ink"); g.strokeStyle = css("--panel"); g.lineWidth = 2; g.beginPath(); const x = X(p.x), y = Y(p.y); g.moveTo(x, y - 6); g.lineTo(x + 6, y); g.lineTo(x, y + 6); g.lineTo(x - 6, y); g.closePath(); g.stroke(); g.fill(); });
    if (hover !== undefined && hover !== null) {
      const x = X(cfg.series[0].x[hover]); g.strokeStyle = css("--ink2"); g.lineWidth = 1; g.beginPath(); g.moveTo(x, T); g.lineTo(x, T + ph); g.stroke();
      cfg.series.filter(s => !s.lo && Number.isFinite(s.y[hover])).forEach(s => { g.fillStyle = s.color; g.strokeStyle = css("--panel"); g.lineWidth = 2; g.beginPath(); g.arc(x, Y(s.y[hover]), 4, 0, 6.3); g.stroke(); g.fill(); });
    }
    cfg._geom = { L, R, pw, x0, x1 };
  }
  function bindHover(id) {
    const cv = $(id), tip = $("tip");
    cv.addEventListener("mousemove", ev => {
      const cfg = charts[id]; if (!cfg || !cfg._geom) return;
      const r = cv.getBoundingClientRect(), gm = cfg._geom, a = gm.x0 + (ev.clientX - r.left - gm.L) / gm.pw * (gm.x1 - gm.x0);
      const xs = cfg.series[0].x; let i = Math.round(a - xs[0]); if (i < 0 || i >= xs.length) { tip.style.display = "none"; return; }
      drawChart(id, cfg, i);
      const rows = cfg.series.filter(s => s.name).map(s => `<div><span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:${s.color};margin-right:6px"></span>${s.name}：<b>${s.lo ? cfg.yfmt(s.lo[i]) + " – " + cfg.yfmt(s.hi[i]) : cfg.yfmt(s.y[i])}</b></div>`).join("");
      tip.innerHTML = `<div><b>${xs[i]} 歲</b></div>${rows}`; tip.style.display = "block";
      tip.style.left = Math.min(ev.clientX + 14, window.innerWidth - 260) + "px"; tip.style.top = (ev.clientY + 14) + "px";
    });
    cv.addEventListener("mouseleave", () => { tip.style.display = "none"; if (charts[id]) drawChart(id, charts[id]); });
  }

  // ---------- run + render ----------
  let last = null, snap = null, timer = null, runSeq = 0;
  function convert(out, U) { // units of U -> NT$ arrays
    const sc = b => b.map(r => r.map(v => v * U));
    return { ages: out.ages, W: sc(out.W), T: sc(out.T), S: sc(out.S), inc: out.inc.map(v => v * U), med: out.med.map(v => v * U), out };
  }
  function schedule() { clearTimeout(timer); timer = setTimeout(run, 180); $("busy").style.display = "block"; }
  function run() {
    setTimeout(() => {
      const P = buildP(S), U = S.incomeWork, t0 = performance.now();
      const out = DWZ.run(P, 3000, 7, { saveRate: S.ruleSave / 100, wd: S.ruleWd / 100, equity: S.ruleEq / 100 });
      last = { P, U, out, c: convert(out, U), rule: convert(out.rule, U), ms: performance.now() - t0 };
      render(); $("busy").style.display = "none";
    }, 5);
  }
  const idx = (c, a) => a - c.ages[0];
  function render() {
    const { P, U, out, c, rule } = last, ages = c.ages, a0 = ages[0];
    const peakNT = out.peakW * U, retNT = out.retW * U;
    const at = (arr, a) => arr[2][a - a0];
    const kp = [
      ["退休時資產（中位）", wan(retNT) + " 萬", `${P.retire} 歲，約為年所得 ${(out.retW).toFixed(1)} 倍`],
      ["資產高峰（中位）", wan(peakNT) + " 萬", `${out.peakAge} 歲`],
      ["65 歲每月消費（中位）", fmt(at(c.T, 65) / 12), "含自付醫療"],
      ["80 歲每月消費（中位）", out.ages.includes(80) ? fmt(at(c.T, 80) / 12) : "—", `傳統法則 ${fmt(at(rule.T, 80) / 12)}`],
      ["退休後資產見底機率", pctf(out.exhaustRate), `傳統法則 ${pctf(out.rule.exhaustRate)}`],
      ["資產見底中位年齡", out.floorAge ? out.floorAge + " 歲" : "未見底", "中位數資產 < 0.05 倍年所得"],
      ["遺產（中位）", wan(out.bqMedian * U) + " 萬", `傳統法則 ${wan(out.rule.bqMedian * U)} 萬`],
      ["終身消費期望", wan(out.lifeCons * U) + " 萬", `傳統法則 ${wan(out.rule.lifeCons * U)} 萬`],
    ];
    $("kpis").innerHTML = kp.map(k => `<div class="kpi"><div class="l">${k[0]}</div><div class="v">${k[1]}</div><div class="d">${k[2]}</div></div>`).join("");
    const x = ages, c1 = css("--c1"), c2 = css("--c2"), c3 = css("--c3"), c4 = css("--c4");
    const flip = out.flipAge, floorA = out.floorAge;
    const st = [];
    const s0 = P.start, endA = 99;
    const b1 = flip && flip < P.retire ? flip : P.retire, b2 = floorA && floorA > P.retire ? floorA : endA;
    st.push({ a: s0, b: b1, label: "累積期" });
    if (b1 < P.retire) st.push({ a: b1, b: P.retire, label: "高原期" });
    st.push({ a: P.retire, b: b2, label: "提領期" });
    if (b2 < endA) st.push({ a: b2, b: endA, label: "尾段" });
    const snapS = key => snap && snap.ages[0] === a0 ? [{ x: snap.ages, y: snap[key], color: c4, dash: [6, 4], w: 2, name: "對照（中位）" }] : [];
    const band = (b, col) => [{ x, lo: b[0], hi: b[4], color: col, alpha: 0.12 }, { x, lo: b[1], hi: b[3], color: col, alpha: 0.25 }];
    drawChart("c1", { x0: a0, x1: endA, yfmt: v => wan(v), zero: true, vlines: [P.retire], stages: st, ymin: 0,
      series: [...band(c.W, c1), ...snapS("Wm"), { x, y: c.W[2], color: c1, w: 2.4, name: "資產中位數（萬）" }, { x, lo: c.W[1], hi: c.W[3], color: c1, name: "P25–P75（萬）" }, { x, lo: c.W[0], hi: c.W[4], color: c1, name: "P10–P90（萬）" }].filter(s => true) });
    const mo = v => v / 12;
    const pts = Object.entries(D.groups).map(([g, v]) => ({ x: v.age >= 65 ? 72 : v.age, y: v.cons / 12, name: g })).filter(p => p.x >= a0);
    drawChart("c2", { x0: a0, x1: endA, yfmt: v => fmt(v), zero: true, vlines: [P.retire], points: pts, ymin: 0,
      series: [...band(c.T.map(r => r.map(mo)), c1), ...snapS("Tm"),
        { x, y: c.T[2].map(mo), color: c1, w: 2.4, name: "你的模型（中位）" },
        { x, y: rule.T[2].map(mo), color: c2, w: 2, dash: [5, 3], name: "傳統法則（中位）" },
        { x, y: c.inc.map(mo), color: c3, w: 1.6, dash: [2, 3], name: "稅後收入" },
        { x, y: c.med.map(mo), color: c4, w: 1.2, name: "自付醫療" }] });
    $("lg2").innerHTML = `<span><i style="background:${c1}"></i>模型消費中位數（帶：P25–P75／P10–P90）</span><span><i style="background:${c2}"></i>傳統法則</span><span><i style="background:${c3}"></i>稅後收入</span><span><i style="background:${c4}"></i>自付醫療／對照</span><span>◆ 主計總處同年齡層每位成人等值平均消費（65 歲以上為單一組，畫在 72 歲）</span>`;
    drawChart("c3", { x0: a0, x1: endA, yfmt: v => wan(v), zero: true, vlines: [P.retire],
      series: [...band(c.S, c1), ...snapS("Sm"), { x, y: c.S[2], color: c1, w: 2.4, name: "年投資中位數（萬）" }, { x, lo: c.S[1], hi: c.S[3], color: c1, name: "P25–P75（萬）" }] });
    // stages
    const mean = (arr, lo, hi) => { let s = 0, n = 0; for (let a = lo; a < hi; a++) { const v = arr[a - a0]; if (Number.isFinite(v)) { s += v; n++; } } return n ? s / n : NaN; };
    const sdesc = (a, b, name, col) => `<div style="background:${hexA(col, 0.1)}"><b>${name}　${a}–${b} 歲</b>月消費均 ${fmt(mean(c.T[2], a, b) / 12)} 元<br>年投資均 ${wan(mean(c.S[2], a, b))} 萬／年<br>期末資產 ${wan(c.W[2][Math.min(b, endA) - a0])} 萬</div>`;
    $("stages").innerHTML = st.map((s, i) => sdesc(s.a, s.b, s.label, [c1, c2, c3, c4][i % 4])).join("");
    // table
    const rows = []; for (let a = Math.ceil(a0 / 5) * 5; a <= 95; a += 5) {
      const i = a - a0, grp = Object.entries(D.groups).find(([g, v]) => (a < 30 ? v.age === 27 : a < 35 ? v.age === 32 : a < 40 ? v.age === 37 : a < 45 ? v.age === 42 : a < 55 ? v.age === 49.5 : a < 65 ? v.age === 59.5 : v.age === 72));
      rows.push(`<tr><td>${a}</td><td>${wan(c.W[2][i])}</td><td>${fmt(c.inc[i] / 12)}</td><td>${fmt(c.T[0][i] / 12)}</td><td><b>${fmt(c.T[2][i] / 12)}</b></td><td>${fmt(c.T[4][i] / 12)}</td><td>${wan(c.S[2][i])}</td><td>${wan(c.med[i])}</td><td>${fmt(rule.T[2][i] / 12)}</td><td>${grp ? fmt(grp[1].cons / 12) : "—"}</td></tr>`);
    }
    $("tbl").innerHTML = `<tr><th>年齡</th><th>資產中位（萬）</th><th>月收入（稅後）</th><th>月消費 P10</th><th>月消費 中位</th><th>月消費 P90</th><th>年投資中位（萬）</th><th>自付醫療（萬／年）</th><th>傳統法則月消費</th><th>主計總處同齡月消費</th></tr>` + rows.join("");
    window._lastSnap = { ages: x, Wm: c.W[2], Tm: c.T[2].map(mo), Sm: c.S[2] };
  }

  // ---------- controls ----------
  function buildControls() {
    const root = $("controls"); root.innerHTML = "";
    CTL.forEach(([title, items], gi) => {
      const d = document.createElement("details"); if (gi < 3) d.open = true;
      d.innerHTML = `<summary>${title}</summary>`;
      items.forEach(([k, label, mn, mx, step, type, help]) => {
        const w = document.createElement("div"); w.className = "ctl";
        if (type.startsWith("sel:")) {
          const opts = type.slice(4).split(",").map(o => o.split("="));
          w.innerHTML = `<label>${label}</label><select data-k="${k}">${opts.map(o => `<option value="${o[0]}">${o[1]}</option>`).join("")}</select>` + (help ? `<p class="hint">${help}</p>` : "");
        } else {
          w.innerHTML = `<label><span>${label}</span></label><div class="row"><input type="range" min="${mn}" max="${mx}" step="${step}" data-k="${k}"><input type="number" min="${mn}" max="${mx}" step="${step}" data-k="${k}"></div>` + (help ? `<p class="hint">${help}</p>` : "");
        }
        d.appendChild(w);
      });
      root.appendChild(d);
    });
    root.querySelectorAll("[data-k]").forEach(el => el.addEventListener("input", () => {
      const k = el.dataset.k; let v = el.tagName === "SELECT" ? (isNaN(+el.value) ? el.value : +el.value) : +el.value;
      if (el.type === "number" && el.value === "") return;
      S[k] = v; syncControls(); schedule();
    }));
    syncControls();
  }
  function syncControls() {
    document.querySelectorAll("[data-k]").forEach(el => { const v = S[el.dataset.k]; if (document.activeElement !== el || el.type === "range") el.value = v; });
  }
  function buildPresets() {
    $("presets").innerHTML = "";
    PRESETS.forEach(([name, o]) => { const b = document.createElement("button"); b.textContent = name; b.onclick = () => { S = Object.assign({}, DEF, o); syncControls(); schedule(); }; $("presets").appendChild(b); });
  }

  // ---------- sweep ----------
  const SWEEP = [
    ["retire", "退休年齡", 55, 70], ["gamma", "風險趨避 γ", 1, 4], ["b", "遺產動機 b", 0, 40], ["beta", "時間偏好 β", 0.94, 1], ["memory", "記憶紅利", 0, 1],
    ["incomeRet", "退休後年收入（元）", 150000, 600000], ["incomeWork", "工作期年所得（元）", 400000, 1600000], ["w0", "起始資產（元）", 0, 3000000],
    ["muE", "股票報酬 %", 0, 6], ["sdE", "股票波動 %", 10, 30], ["medMult", "醫療倍率", 0.5, 3], ["shift", "多活幾年", -3, 8], ["taxWork", "工作期稅負 %", 0, 25], ["cmin", "最低生活消費（元）", 120000, 400000], ["house", "房產變現（元）", 0, 12000000],
  ];
  const METRICS = [
    ["retW", "退休時資產（萬）", (o, U, P) => o.retW * U / 1e4, v => v.toFixed(0)],
    ["peak", "資產高峰年齡", (o) => o.peakAge, v => v.toFixed(0)],
    ["c65", "65 歲月消費（元）", (o, U) => o.T[2][65 - o.ages[0]] * U / 12, v => fmt(v)],
    ["c80", "80 歲月消費（元）", (o, U) => o.T[2][80 - o.ages[0]] * U / 12, v => fmt(v)],
    ["exh", "退休後資產見底機率", o => o.exhaustRate * 100, v => v.toFixed(1) + "%"],
    ["floor", "資產見底中位年齡", o => o.floorAge || NaN, v => Number.isFinite(v) ? v.toFixed(0) : "未見底"],
    ["bq", "遺產中位數（萬）", (o, U) => o.bqMedian * U / 1e4, v => v.toFixed(0)],
    ["life", "終身消費期望（萬）", (o, U) => o.lifeCons * U / 1e4, v => v.toFixed(0)],
    ["gap", "靠安全網補足的平均年數", o => o.gapYears, v => v.toFixed(1)],
  ];
  let swRes = null;
  function buildSweepUI() {
    $("swVar").innerHTML = SWEEP.map((s, i) => `<option value="${i}">${s[1]}</option>`).join("");
    $("swMetric").innerHTML = METRICS.map((m, i) => `<option value="${i}">${m[1]}</option>`).join("");
    const setr = () => { const s = SWEEP[+$("swVar").value]; $("swFrom").value = s[2]; $("swTo").value = s[3]; };
    $("swVar").onchange = setr; setr();
    $("swMetric").onchange = () => swRes && drawSweep();
    $("btnSweep").onclick = runSweep;
  }
  function runSweep() {
    const s = SWEEP[+$("swVar").value], from = +$("swFrom").value, to = +$("swTo").value, n = Math.max(3, Math.min(11, +$("swN").value || 7));
    const vals = Array.from({ length: n }, (_, i) => from + (to - from) * i / (n - 1));
    const res = []; $("btnSweep").disabled = true;
    const step = i => {
      if (i >= vals.length) { swRes = { key: s[0], label: s[1], vals, res }; $("btnSweep").disabled = false; $("swMsg").textContent = "完成"; drawSweep(); return; }
      $("swMsg").textContent = `計算中 ${i + 1}/${vals.length}…`;
      setTimeout(() => {
        const S2 = Object.assign({}, S, { [s[0]]: ["retire", "shift", "house"].includes(s[0]) || vals[i] > 100 ? Math.round(vals[i]) : +vals[i].toFixed(3) });
        const P = buildP(S2), out = DWZ.run(P, 1500, 7, null);
        res.push({ v: S2[s[0]], o: out, U: S2.incomeWork }); step(i + 1);
      }, 10);
    };
    step(0);
  }
  function drawSweep() {
    const m = METRICS[+$("swMetric").value], x = swRes.res.map(r => r.v);
    const y = swRes.res.map(r => m[2](r.o, r.U));
    const cfgx = x.map((_, i) => i);
    // chart over index; tick labels are drawn below the canvas through the table instead
    const cv = $("c4"), dpr = window.devicePixelRatio || 1, W = cv.clientWidth, H = +cv.getAttribute("height");
    cv.width = W * dpr; cv.height = H * dpr; const g = cv.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    const L = 62, R = 20, T = 14, B = 34, pw = W - L - R, ph = H - T - B;
    const fin = y.filter(Number.isFinite); let lo = Math.min(...fin), hi = Math.max(...fin); if (lo === hi) { lo -= 1; hi += 1; } const pad = (hi - lo) * .12; lo -= pad; hi += pad;
    const X = i => L + (x.length === 1 ? pw / 2 : i / (x.length - 1) * pw), Y = v => T + ph - (v - lo) / (hi - lo) * ph;
    g.font = "11.5px sans-serif"; g.textBaseline = "middle";
    niceTicks(lo, hi, 4).forEach(v => { g.strokeStyle = css("--grid"); g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(W - R, Y(v)); g.stroke(); g.fillStyle = css("--ink2"); g.textAlign = "right"; g.fillText(m[3](v), L - 6, Y(v)); });
    g.textAlign = "center"; g.textBaseline = "top"; x.forEach((v, i) => { g.fillStyle = css("--ink2"); g.fillText(Math.abs(v) >= 1000 ? fmt(v) : String(+(+v).toFixed(2)), X(i), H - B + 8); });
    g.strokeStyle = css("--c1"); g.lineWidth = 2.4; g.beginPath(); let st = false; y.forEach((v, i) => { if (!Number.isFinite(v)) { st = false; return; } if (!st) { g.moveTo(X(i), Y(v)); st = true; } else g.lineTo(X(i), Y(v)); }); g.stroke();
    y.forEach((v, i) => { if (!Number.isFinite(v)) return; g.fillStyle = css("--c1"); g.strokeStyle = css("--panel"); g.lineWidth = 2; g.beginPath(); g.arc(X(i), Y(v), 4.5, 0, 6.3); g.stroke(); g.fill(); g.fillStyle = css("--ink"); g.textAlign = "center"; g.textBaseline = "bottom"; g.fillText(m[3](v), X(i), Y(v) - 8); });
    const head = `<tr><th>${swRes.label}</th>${METRICS.map(mm => `<th>${mm[1]}</th>`).join("")}</tr>`;
    $("swTbl").innerHTML = head + swRes.res.map(r => `<tr><td>${Math.abs(r.v) >= 1000 ? fmt(r.v) : r.v}</td>${METRICS.map(mm => `<td>${mm[3](mm[2](r.o, r.U))}</td>`).join("")}</tr>`).join("");
  }

  // ---------- init ----------
  $("about").innerHTML = `<p><b>資料：</b>主計總處 114 年家庭收支調查（附表 3 依戶長年齡、統計表 6 依所得五分位）、內政部 113 年簡易生命表。戶的數字以 人數<sup>0.5</sup> 換算成「每位成人等值」。</p>
  <p><b>模型：</b>與 die_with_zero_model.py 相同的動態規劃（狀態＝財富，決策＝消費與股票比重），差別是所得依全國年齡曲線、必要消費與醫療用新台幣資料、輸出以新台幣顯示。為了在瀏覽器即時計算，格點與情境數較少（約 110×40×80），結果與 Python 版略有差異（見 REPRODUCE／報告第 3.24 節）。</p>
  <p><b>限制：</b>家庭調查是橫斷面，戶長年齡只是個人年齡的代理；沒有財富資料，起始資產與報酬為假設；65 歲以上只有單一組；不含長照失能、配偶子女、借貸與所得波動；付不出來的醫療由安全網免費吸收。所有金額是實質（今天的新台幣）。教育與研究用途，非投資建議。</p>`;
  buildControls(); buildPresets(); buildSweepUI(); ["c1", "c2", "c3"].forEach(bindHover);
  $("btnSnap").onclick = () => { if (window._lastSnap) { snap = window._lastSnap; render(); } };
  $("btnClear").onclick = () => { snap = null; render(); };
  $("btnReset").onclick = () => { S = Object.assign({}, DEF); snap = null; syncControls(); schedule(); };
  window.addEventListener("resize", () => { if (last) { render(); if (swRes) drawSweep(); } });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { if (last) { render(); if (swRes) drawSweep(); } });
  window.DWZ_APP = { get S() { return S; }, set S(v) { S = v; }, buildP, run, get last() { return last; } };
  run();
})();
