// Die with Zero life-cycle engine in NT$ (JavaScript port of die_with_zero_model.py, med mode, b>=0).
// For education and research only; not investment advice.
// All internal amounts are multiples of the unit U (NT$/year); the UI multiplies by U for display.
// Speed-up vs. the Python solver: for each age and equity share e, the expected next-period value F_e(S) = E[V(S*R_e)] is computed once on the wealth grid
// and then interpolated for every (wealth, consumption) pair, so the cost is O(nW*nS*nE + nW*nC*nE) per age instead of O(nW*nC*nE*nS).
(function (root) {
  "use strict";
  function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function gauss(rng) { let u = 0, v = 0; while (u === 0) u = rng(); v = rng(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }

  const GH_Z = [-2.856970013872805, -1.355626179974266, 0, 1.355626179974266, 2.856970013872805];
  const GH_W = [0.011257411327720, 0.222075922003115, 0.533333333333333, 0.222075922003115, 0.011257411327720];

  function lognormFactor(mu, sd, z) { const s2 = Math.log(1 + (sd / (1 + mu)) ** 2); return Math.exp(Math.log(1 + mu) - s2 / 2 + Math.sqrt(s2) * z); }
  function afterTax(R, tg) { return (tg > 0 && R > 1) ? 1 + (R - 1) * (1 - tg) : R; }

  // P: parameters (units of U). P.inc[i] = income at age start+i (already combines work profile, pension, tax is applied here)
  function makeModel(P) {
    const n = P.end - P.start;
    const M = { P, n };
    M.wmax = P.wmax || 60; M.nW = P.nW || 110; M.nC = P.nC || 40;
    M.Wg = new Float64Array(M.nW);
    for (let i = 0; i < M.nW; i++) M.Wg[i] = M.wmax * Math.pow(i / (M.nW - 1), 2.5);
    M.egrid = P.egrid || [0, 0.25, 0.5, 0.75, 1];
    // survival probability per age (hazard scaled for longevity shift, as in the Python model)
    M.surv = new Float64Array(n);
    for (let i = 0; i < n; i++) { const q = Math.min(Math.max(P.qx[i], 0), 1); M.surv[i] = Math.pow(1 - q, Math.exp(-(P.shift || 0) / 9.5)); }
    M.surv[n - 1] = 0;
    M.enj = new Float64Array(n); M.inc = new Float64Array(n); M.med = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const a = P.start + i;
      const health = P.hfloor + (1 - P.hfloor) / (1 + Math.exp((a - P.hmid) / P.hscale));
      M.enj[i] = health * (1 + P.memory * (1 - i / (P.end - P.start)));
      const base = P.inc[i];
      M.inc[i] = a < P.retire ? base * (1 - P.taxWork) : base * (1 - P.taxPension) / Math.pow(1 + P.pensionInfl, a - P.retire);
      M.med[i] = a < P.medAge ? P.medWork : P.medScale * Math.exp(P.medK * (a - P.medAge));
    }
    return M;
  }

  function interpIdx(M, x) { // returns [i, t] on the power grid
    if (x <= 0) return [0, 0];
    if (x >= M.wmax) return [M.nW - 2, 1];
    let f = Math.pow(x / M.wmax, 0.4) * (M.nW - 1); let i = Math.floor(f);
    // correct for rounding at the boundaries
    if (i >= M.nW - 1) i = M.nW - 2;
    while (i > 0 && x < M.Wg[i]) i--;
    while (i < M.nW - 2 && x > M.Wg[i + 1]) i++;
    return [i, (x - M.Wg[i]) / (M.Wg[i + 1] - M.Wg[i])];
  }
  function interp(M, arr, x) { const k = interpIdx(M, x); return arr[k[0]] * (1 - k[1]) + arr[k[0] + 1] * k[1]; }

  function solve(M) {
    const P = M.P, n = M.n, nW = M.nW, nC = M.nC, Wg = M.Wg, E = M.egrid;
    const rng = mulberry32(12345);
    const nS = P.nS || 80;
    const Re = new Float64Array(nS), Rb = new Float64Array(nS);
    for (let s = 0; s < nS; s++) {
      const z1 = gauss(rng), z2 = P.corr * z1 + Math.sqrt(1 - P.corr * P.corr) * gauss(rng);
      Re[s] = lognormFactor(P.muE, P.sdE, z1); Rb[s] = lognormFactor(P.muB, P.sdB, z2);
    }
    // moment-match the sample so that common random numbers do not bias the mean
    let me = 0, mb = 0; for (let s = 0; s < nS; s++) { me += Re[s]; mb += Rb[s]; } me /= nS; mb /= nS;
    for (let s = 0; s < nS; s++) { Re[s] *= (1 + P.muE) / me; Rb[s] *= (1 + P.muB) / mb; }
    const Rm = E.map(e => { const r = new Float64Array(nS); for (let s = 0; s < nS; s++) r[s] = afterTax(e * Re[s] + (1 - e) * Rb[s], P.taxGain); return r; });
    const useB = P.b > 0;
    const cpol = [], epol = [];
    let V = new Float64Array(nW); // value at the end age: bequest utility
    const Bg = new Float64Array(nW); for (let i = 0; i < nW; i++) Bg[i] = P.b * Math.log1p(Wg[i]);
    if (useB) for (let i = 0; i < nW; i++) V[i] = Bg[i];
    const fr = new Float64Array(nC); for (let j = 0; j < nC; j++) fr[j] = j / (nC - 1);
    const util = c => Math.abs(P.gamma - 1) < 1e-9 ? Math.log(c) + P.A : (Math.pow(c, 1 - P.gamma) - 1) / (1 - P.gamma) + P.A;
    const FE = E.map(() => new Float64Array(nW)), BE = E.map(() => new Float64Array(nW));
    const Vc = new Float64Array(nW);
    for (let ia = n - 1; ia >= 0; ia--) {
      const a = P.start + ia, s = M.surv[ia], enj = M.enj[ia];
      // F_e(S) = E[V(S*R)] and B_e(S) = E[b*log1p(S*R)] on the grid
      for (let ke = 0; ke < E.length; ke++) {
        for (let i = 0; i < nW; i++) {
          let f = 0, bq = 0; const S = Wg[i];
          for (let q = 0; q < nS; q++) { const w = Math.min(S * Rm[ke][q], M.wmax); f += interp(M, V, w); if (useB) bq += P.b * Math.log1p(w); }
          FE[ke][i] = f / nS; BE[ke][i] = bq / nS;
        }
      }
      const cp = new Float64Array(nW), ep = new Float64Array(nW);
      for (let i = 0; i < nW; i++) {
        const X = Wg[i], avail = Math.max(X - P.cmin, 0);
        let best = -Infinity, bc = P.cmin, be = 0;
        for (let j = 0; j < nC; j++) {
          const c = P.cmin + fr[j] * avail, S = Math.max(X - c, 0), flow = enj * util(c);
          const k = interpIdx(M, S);
          for (let ke = 0; ke < E.length; ke++) {
            const F = FE[ke][k[0]] * (1 - k[1]) + FE[ke][k[0] + 1] * k[1];
            const B = useB ? BE[ke][k[0]] * (1 - k[1]) + BE[ke][k[0] + 1] * k[1] : 0;
            const q = flow + P.beta * (s * F + (1 - s) * B);
            if (q > best) { best = q; bc = c; be = E[ke]; }
          }
        }
        Vc[i] = best; cp[i] = bc; ep[i] = be;
      }
      cpol[ia] = cp; epol[ia] = ep;
      // medical shock: map cash-on-hand value back to beginning-of-period wealth
      const Vn = new Float64Array(nW);
      const nodes = P.medSigma > 0 ? GH_Z.length : 1;
      for (let i = 0; i < nW; i++) {
        let v = 0, wsum = 0;
        for (let k = 0; k < nodes; k++) {
          const mult = P.medSigma > 0 ? Math.exp(P.medSigma * GH_Z[k] - P.medSigma * P.medSigma / 2) : 1;
          const w = P.medSigma > 0 ? GH_W[k] : 1;
          const Xn = Math.max(Wg[i] + M.inc[ia] - M.med[ia] * mult, 0);
          v += w * interp(M, Vc, Xn); wsum += w;
        }
        Vn[i] = v / wsum;
      }
      if (P.houseH > 0 && a === P.houseAge) { const V2 = new Float64Array(nW); for (let i = 0; i < nW; i++) V2[i] = interp(M, Vn, Wg[i] + P.houseH); V = V2; }
      else V = Vn;
    }
    M.cpol = cpol; M.epol = epol;
    return M;
  }

  // Monte-Carlo simulation. Returns per-age arrays [age][path] (NaN when dead).
  function simulate(M, N, seed, opts) {
    opts = opts || {};
    const P = M.P, n = M.n, rng = mulberry32(seed || 7);
    const mk = () => { const a = []; for (let i = 0; i < n; i++) { const r = new Float32Array(N); r.fill(NaN); a.push(r); } return a; };
    const W = mk(), C = mk(), MED = mk(), INC = mk();
    let wcur = new Float64Array(N).fill(P.w0), alive = new Uint8Array(N).fill(1);
    const bq = new Float64Array(N), dage = new Float64Array(N).fill(P.end), exhausted = new Uint8Array(N), gapY = new Float64Array(N);
    const rule = opts.rule; let w65 = null;
    for (let i = 0; i < n; i++) {
      const a = P.start + i;
      for (let k = 0; k < N; k++) {
        const z1 = gauss(rng), z2 = P.corr * z1 + Math.sqrt(1 - P.corr * P.corr) * gauss(rng), zm = gauss(rng), ud = rng();
        if (!alive[k]) continue;
        if (P.houseH > 0 && a === P.houseAge) wcur[k] += P.houseH;
        const m = M.med[i] * (P.medSigma > 0 ? Math.exp(P.medSigma * zm - P.medSigma * P.medSigma / 2) : 1);
        const raw = wcur[k] + M.inc[i] - m;
        if (raw < P.cmin) gapY[k] += 1;
        const X = Math.max(raw, 0);
        let c, e;
        if (rule) {
          if (a < P.retire) c = (1 - rule.saveRate) * M.inc[i]; else { if (w65 === null) w65 = new Float64Array(N).fill(NaN); if (isNaN(w65[k])) w65[k] = wcur[k]; c = M.inc[i] + rule.wd * w65[k]; }
          // c is total consumption incl. medical here; subtract medical to keep C = discretionary
          c = Math.max(c - m, P.cmin); e = rule.equity;
        } else { c = interp(M, M.cpol[i], X); e = interp(M, M.epol[i], X); }
        c = Math.min(Math.max(c, P.cmin), Math.max(X, P.cmin));
        const S = Math.max(X - c, 0);
        const R = afterTax(e * lognormFactor(P.muE, P.sdE, z1) + (1 - e) * lognormFactor(P.muB, P.sdB, z2), P.taxGain);
        const Wn = S * R;
        W[i][k] = wcur[k]; C[i][k] = c; MED[i][k] = m; INC[i][k] = M.inc[i];
        if (a >= P.retire && wcur[k] < 0.05) exhausted[k] = 1;
        if (ud > M.surv[i] || i === n - 1) { alive[k] = 0; bq[k] = Wn; dage[k] = a; wcur[k] = 0; } else wcur[k] = Wn;
      }
    }
    return { W, C, MED, INC, bq, dage, exhausted, gapY, N, n };
  }

  function pcts(arr, qs) { // one sort for all quantiles; typed-array sort is numeric
    let m = 0; for (let i = 0; i < arr.length; i++) if (!isNaN(arr[i])) m++;
    if (!m) return qs.map(() => NaN);
    const v = new Float32Array(m); let j = 0; for (let i = 0; i < arr.length; i++) if (!isNaN(arr[i])) v[j++] = arr[i];
    v.sort();
    return qs.map(q => { const x = q / 100 * (m - 1), lo = Math.floor(x), hi = Math.ceil(x); return v[lo] + (v[hi] - v[lo]) * (x - lo); });
  }
  function pct(arr, q) { // arr: Float32Array possibly with NaN
    const v = []; for (let i = 0; i < arr.length; i++) if (!isNaN(arr[i])) v.push(arr[i]);
    if (!v.length) return NaN; v.sort((a, b) => a - b);
    const x = q / 100 * (v.length - 1), lo = Math.floor(x), hi = Math.ceil(x); return v[lo] + (v[hi] - v[lo]) * (x - lo);
  }
  function mean(arr) { let s = 0, c = 0; for (let i = 0; i < arr.length; i++) if (!isNaN(arr[i])) { s += arr[i]; c++; } return c ? s / c : NaN; }

  // Summaries (units of U); caller multiplies by U
  function summarize(M, sim) {
    const P = M.P, n = M.n, QS = [10, 25, 50, 75, 90];
    const band = arrs => { const out = QS.map(() => []); arrs.forEach(a => { const ps = pcts(a, QS); ps.forEach((v, j) => out[j].push(v)); }); return out; };
    const W = band(sim.W);
    const tot = sim.C.map((c, i) => { const t = new Float32Array(sim.N); for (let k = 0; k < sim.N; k++) t[k] = c[k] + sim.MED[i][k]; return t; });
    const T = band(tot);
    const SV = sim.C.map((c, i) => { const t = new Float32Array(sim.N); for (let k = 0; k < sim.N; k++) t[k] = sim.INC[i][k] - c[k] - sim.MED[i][k]; return t; });
    const S = band(SV);
    const inc = Array.from(M.inc);
    const med = Array.from(M.med);
    const ages = Array.from({ length: n }, (_, i) => P.start + i);
    const w50 = W[2];
    let peakI = 0; for (let i = 0; i < n; i++) if (w50[i] > w50[peakI]) peakI = i;
    let flipI = -1; for (let i = 0; i < n; i++) if (S[2][i] < 0) { flipI = i; break; }
    let floorI = -1; for (let i = Math.max(P.retire - P.start, 0); i < n; i++) if (w50[i] < 0.05) { floorI = i; break; }
    let exh = 0, cnt = 0, gap = 0, lc = 0, bqs = [];
    for (let k = 0; k < sim.N; k++) {
      cnt++; exh += sim.exhausted[k]; gap += sim.gapY[k]; bqs.push(sim.bq[k]);
      for (let i = 0; i < n; i++) { const t = tot[i][k]; if (!isNaN(t)) lc += t; }
    }
    bqs.sort((a, b) => a - b);
    return {
      ages, W, T, S, inc, med, QS,
      peakAge: ages[peakI], peakW: w50[peakI], flipAge: flipI >= 0 ? ages[flipI] : null, floorAge: floorI >= 0 ? ages[floorI] : null,
      retW: P.retire - P.start >= 0 && P.retire - P.start < n ? w50[P.retire - P.start] : NaN,
      exhaustRate: exh / cnt, gapYears: gap / cnt, bqMedian: bqs[Math.floor(bqs.length / 2)], bqMean: bqs.reduce((s, x) => s + x, 0) / bqs.length,
      bqOver10: bqs.filter(x => x > 10).length / bqs.length, lifeCons: lc / cnt,
      deathAge: mean(Float32Array.from(sim.dage)),
    };
  }

  function run(P, N, seed, withRule) {
    const M = solve(makeModel(P));
    const sim = simulate(M, N || 3000, seed || 7);
    const out = summarize(M, sim);
    if (withRule) { const sr = simulate(M, N || 3000, seed || 7, { rule: withRule }); out.rule = summarize(M, sr); }
    return out;
  }

  root.DWZ = { run, makeModel, solve, simulate, summarize, mulberry32 };
})(typeof window !== "undefined" ? window : globalThis);
