// Die with Zero life-cycle engine in NT$ (JavaScript port of die_with_zero_model.py, med mode, b>=0).
// For education and research only; not investment advice.
// All internal amounts are multiples of the unit U (NT$/year); the UI multiplies by U for display.
// Speed-up vs. the Python solver: for each age and equity share e, the expected next-period value F_e(S) = E[V(S*R_e)] is computed once on the wealth grid
// and then interpolated for every (wealth, consumption) pair, so the cost is O(nW*nS*nE + nW*nC*nE) per age instead of O(nW*nC*nE*nS).
function dwzEngineInit(root) { // self-contained: its source text is also run inside a Web Worker (pool.js)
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
    const useB = P.b > 0, netPen = P.netPen || 0;
    const cpol = [], epol = [];
    let V = new Float64Array(nW); // value at the end age: bequest utility
    const Bg = new Float64Array(nW); for (let i = 0; i < nW; i++) Bg[i] = P.b * Math.log1p(Wg[i]);
    if (useB) for (let i = 0; i < nW; i++) V[i] = Bg[i];
    const fr = new Float64Array(nC); for (let j = 0; j < nC; j++) fr[j] = Math.pow(j / (nC - 1), P.cpow || 1); // cpow>1: denser options at low consumption fractions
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
          const rawN = Wg[i] + M.inc[ia] - M.med[ia] * mult, Xn = Math.max(rawN, 0);
          v += w * (interp(M, Vc, Xn) - (rawN < P.cmin ? netPen : 0)); wsum += w; // netPen: utility cost of needing the safety net this year (0 = free insurance, the default)
        }
        Vn[i] = v / wsum;
      }
      if (P.houseH > 0 && a === P.houseAge) { const V2 = new Float64Array(nW); for (let i = 0; i < nW; i++) V2[i] = interp(M, Vn, Wg[i] + P.houseH); V = V2; }
      else V = Vn;
    }
    M.cpol = cpol; M.epol = epol;
    return M;
  }

  // ---------------- long-term care (LTC) extension: separate solver/simulator, used only when P.ltc is truthy ----------------
  // State = (wealth, care state). Care is absorbing (no recovery). A healthy person who survives a year starts needing care with probability p(a) = min(h0*exp(k*(a-65)), 0.95);
  // while in care: annual cost P.ltcCost (units of U, real), mortality hazard multiplied (survival = surv^P.ltcMort). h0 is solved by bisection so that the lifetime probability of ever
  // needing care, among people alive at max(start,65), equals P.ltcTarget (given the base life table). Care cost enters like a medical shock: cash on hand = W + inc - med - cost.
  function ltcOnset(M) {
    const P = M.P, n = M.n, k = P.ltcK == null ? 0.08 : P.ltcK, i0 = Math.max(65 - P.start, 0), tgt = P.ltcTarget;
    const hz = h0 => Float64Array.from({ length: n }, (_, i) => i < i0 ? 0 : Math.min(h0 * Math.exp(k * (P.start + i - 65)), 0.95));
    const ever = p => { let h = 1, e = 0; for (let i = i0; i < n; i++) { const s = M.surv[i]; e += h * s * p[i]; h *= s * (1 - p[i]); } return e; };
    let lo = 0, hi = 1; for (let it = 0; it < 60; it++) { const mid = (lo + hi) / 2; if (ever(hz(mid)) < tgt) lo = mid; else hi = mid; }
    const p = hz((lo + hi) / 2); M.ltcOnsetP = p; M.ltcEver = ever(p); return p;
  }

  function solveLTC(M) {
    const P = M.P, n = M.n, nW = M.nW, nC = M.nC, Wg = M.Wg, E = M.egrid, L = P.ltcCost, mort = P.ltcMort == null ? 2 : P.ltcMort;
    const onset = ltcOnset(M);
    const rng = mulberry32(12345), nS = P.nS || 80;
    const Re = new Float64Array(nS), Rb = new Float64Array(nS);
    for (let s = 0; s < nS; s++) {
      const z1 = gauss(rng), z2 = P.corr * z1 + Math.sqrt(1 - P.corr * P.corr) * gauss(rng);
      Re[s] = lognormFactor(P.muE, P.sdE, z1); Rb[s] = lognormFactor(P.muB, P.sdB, z2);
    }
    let me = 0, mb = 0; for (let s = 0; s < nS; s++) { me += Re[s]; mb += Rb[s]; } me /= nS; mb /= nS;
    for (let s = 0; s < nS; s++) { Re[s] *= (1 + P.muE) / me; Rb[s] *= (1 + P.muB) / mb; }
    const Rm = E.map(e => { const r = new Float64Array(nS); for (let s = 0; s < nS; s++) r[s] = afterTax(e * Re[s] + (1 - e) * Rb[s], P.taxGain); return r; });
    const useB = P.b > 0, netPen = P.netPen || 0;
    const cpol = [[], []], epol = [[], []];
    let V = [new Float64Array(nW), new Float64Array(nW)];
    if (useB) for (let i = 0; i < nW; i++) { V[0][i] = P.b * Math.log1p(Wg[i]); V[1][i] = V[0][i]; }
    const fr = new Float64Array(nC); for (let j = 0; j < nC; j++) fr[j] = Math.pow(j / (nC - 1), P.cpow || 1); // cpow>1: denser options at low consumption fractions
    const util = c => Math.abs(P.gamma - 1) < 1e-9 ? Math.log(c) + P.A : (Math.pow(c, 1 - P.gamma) - 1) / (1 - P.gamma) + P.A;
    const F0 = E.map(() => new Float64Array(nW)), F1 = E.map(() => new Float64Array(nW)), BE = E.map(() => new Float64Array(nW));
    const Vc = [new Float64Array(nW), new Float64Array(nW)];
    for (let ia = n - 1; ia >= 0; ia--) {
      const a = P.start + ia, s0 = M.surv[ia], s1 = Math.pow(s0, mort), enj = M.enj[ia], p = onset[ia];
      for (let ke = 0; ke < E.length; ke++) for (let i = 0; i < nW; i++) {
        let f0 = 0, f1 = 0, bq = 0; const S = Wg[i];
        for (let q = 0; q < nS; q++) { const w = Math.min(S * Rm[ke][q], M.wmax), k = interpIdx(M, w); f0 += V[0][k[0]] * (1 - k[1]) + V[0][k[0] + 1] * k[1]; f1 += V[1][k[0]] * (1 - k[1]) + V[1][k[0] + 1] * k[1]; if (useB) bq += P.b * Math.log1p(w); }
        F0[ke][i] = f0 / nS; F1[ke][i] = f1 / nS; BE[ke][i] = bq / nS;
      }
      for (let st = 0; st < 2; st++) {
        const cp = new Float64Array(nW), ep = new Float64Array(nW), sv = st ? s1 : s0;
        for (let i = 0; i < nW; i++) {
          const X = Wg[i], avail = Math.max(X - P.cmin, 0);
          let best = -Infinity, bc = P.cmin, be = 0;
          for (let j = 0; j < nC; j++) {
            const c = P.cmin + fr[j] * avail, S = Math.max(X - c, 0), flow = enj * util(c), k = interpIdx(M, S);
            for (let ke = 0; ke < E.length; ke++) {
              const f0 = F0[ke][k[0]] * (1 - k[1]) + F0[ke][k[0] + 1] * k[1], f1 = F1[ke][k[0]] * (1 - k[1]) + F1[ke][k[0] + 1] * k[1];
              const B = useB ? BE[ke][k[0]] * (1 - k[1]) + BE[ke][k[0] + 1] * k[1] : 0;
              const F = st ? f1 : (1 - p) * f0 + p * f1;
              const q = flow + P.beta * (sv * F + (1 - sv) * B);
              if (q > best) { best = q; bc = c; be = E[ke]; }
            }
          }
          Vc[st][i] = best; cp[i] = bc; ep[i] = be;
        }
        cpol[st][ia] = cp; epol[st][ia] = ep;
      }
      const Vn = [new Float64Array(nW), new Float64Array(nW)], nodes = P.medSigma > 0 ? GH_Z.length : 1;
      for (let st = 0; st < 2; st++) for (let i = 0; i < nW; i++) {
        let v = 0, wsum = 0;
        for (let k = 0; k < nodes; k++) {
          const mult = P.medSigma > 0 ? Math.exp(P.medSigma * GH_Z[k] - P.medSigma * P.medSigma / 2) : 1, w = P.medSigma > 0 ? GH_W[k] : 1;
          const rawN = Wg[i] + M.inc[ia] - M.med[ia] * mult - (st ? L : 0);
          v += w * (interp(M, Vc[st], Math.max(rawN, 0)) - (rawN < P.cmin ? netPen : 0)); wsum += w;
        }
        Vn[st][i] = v / wsum;
      }
      if (P.houseH > 0 && a === P.houseAge) V = Vn.map(Vs => { const V2 = new Float64Array(nW); for (let i = 0; i < nW; i++) V2[i] = interp(M, Vs, Wg[i] + P.houseH); return V2; });
      else V = Vn;
    }
    M.cpolL = cpol; M.epolL = epol;
    return M;
  }

  function simulateLTC(M, N, seed, stress) {
    const P = M.P, n = M.n, rng = mulberry32(seed || 7), L = P.ltcCost, mort = P.ltcMort == null ? 2 : P.ltcMort, onset = M.ltcOnsetP;
    const mk = () => { const a = []; for (let i = 0; i < n; i++) { const r = new Float32Array(N); r.fill(NaN); a.push(r); } return a; };
    const W = mk(), C = mk(), MED = mk(), INC = mk(), LTC = mk(), CARE = mk();
    let wcur = new Float64Array(N).fill(P.w0), alive = new Uint8Array(N).fill(1), care = new Uint8Array(N);
    const bq = new Float64Array(N), dage = new Float64Array(N).fill(P.end), exhausted = new Uint8Array(N), gapY = new Float64Array(N), ever = new Uint8Array(N);
    for (let i = 0; i < n; i++) {
      const a = P.start + i;
      for (let k = 0; k < N; k++) {
        const z1 = gauss(rng), z2 = P.corr * z1 + Math.sqrt(1 - P.corr * P.corr) * gauss(rng), zm = gauss(rng), ud = rng(), uo = rng();
        if (!alive[k]) continue;
        if (P.houseH > 0 && a === P.houseAge) wcur[k] += P.houseH;
        const st = care[k], m = M.med[i] * (P.medSigma > 0 ? Math.exp(P.medSigma * zm - P.medSigma * P.medSigma / 2) : 1), cost = st ? L : 0;
        const raw = wcur[k] + M.inc[i] - m - cost;
        if (raw < P.cmin) gapY[k] += 1;
        const X = Math.max(raw, 0);
        let c = interp(M, M.cpolL[st][i], X); const e = interp(M, M.epolL[st][i], X);
        c = Math.min(Math.max(c, P.cmin), Math.max(X, P.cmin));
        const S = Math.max(X - c, 0);
        const R = afterTax(e * eqFactor(stress, P, a, z1) + (1 - e) * lognormFactor(P.muB, P.sdB, z2), P.taxGain);
        const Wn = S * R;
        W[i][k] = wcur[k]; C[i][k] = c; MED[i][k] = m; INC[i][k] = M.inc[i]; LTC[i][k] = cost; CARE[i][k] = st;
        if (a >= P.retire && wcur[k] < 0.05) exhausted[k] = 1;
        const sv = st ? Math.pow(M.surv[i], mort) : M.surv[i];
        if (ud > sv || i === n - 1) { alive[k] = 0; bq[k] = Wn; dage[k] = a; wcur[k] = 0; }
        else { wcur[k] = Wn; if (!st && uo < onset[i]) { care[k] = 1; ever[k] = 1; } }
      }
    }
    return { W, C, MED, INC, LTC, CARE, bq, dage, exhausted, gapY, ever, N, n };
  }

  // Stress test: in the first `years` years after retirement the equity gross return is forced to 1+ret (same random numbers are still drawn, so the other paths stay comparable). Policies are NOT re-solved: it is the same decision rule meeting an unexpected bad sequence.
  function eqFactor(stress, P, a, z1) { return stress && a >= P.retire && a < P.retire + stress.years ? 1 + stress.ret : lognormFactor(P.muE, P.sdE, z1); }

  // Monte-Carlo simulation. Returns per-age arrays [age][path] (NaN when dead).
  function simulate(M, N, seed, opts) {
    opts = opts || {}; const stress = opts.stress;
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
        const R = afterTax(e * eqFactor(stress, P, a, z1) + (1 - e) * lognormFactor(P.muB, P.sdB, z2), P.taxGain);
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
    const SV = sim.C.map((c, i) => { const t = new Float32Array(sim.N); for (let k = 0; k < sim.N; k++) t[k] = sim.INC[i][k] - c[k] - sim.MED[i][k] - (sim.LTC ? sim.LTC[i][k] : 0); return t; });
    const S = band(SV);
    const inc = Array.from(M.inc);
    const alive = sim.W.map(r => { let c = 0; for (let k = 0; k < r.length; k++) if (!isNaN(r[k])) c++; return c; }); // paths still alive at each age (medians/bands of the late ages rest on few paths)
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
    let ltcX = null;
    if (sim.LTC) { // LTC extras: share in care by age, lifetime care cost, ever-in-care share
      const share = sim.CARE.map(r => mean(r)), cost = new Float64Array(sim.N), i65 = Math.max(65 - P.start, 0); let ev = 0, ev65 = 0, al = 0; // everCare = share of those alive at max(start,65) who ever need care (what ltcTarget refers to)
      for (let k = 0; k < sim.N; k++) { for (let i = 0; i < n; i++) { const x = sim.LTC[i][k]; if (!isNaN(x)) cost[k] += x; } ev += sim.ever[k]; if (!isNaN(sim.W[i65][k])) { al++; ev65 += sim.ever[k]; } }
      const costEver = Array.from(cost).filter((x, k) => sim.ever[k]).sort((x, y) => x - y);
      ltcX = { share, band: band(sim.LTC), everCare: al ? ev65 / al : 0, costMean: cost.reduce((x, y) => x + y, 0) / sim.N, costEverMedian: costEver.length ? costEver[Math.floor(costEver.length / 2)] : 0, targetEver: M.ltcEver };
    }
    return {
      ltc: ltcX, alive,
      ages, W, T, S, inc, med, QS,
      peakAge: ages[peakI], peakW: w50[peakI], flipAge: flipI >= 0 ? ages[flipI] : null, floorAge: floorI >= 0 ? ages[floorI] : null,
      retW: P.retire - P.start >= 0 && P.retire - P.start < n ? w50[P.retire - P.start] : NaN,
      exhaustRate: exh / cnt, gapYears: gap / cnt, bqMedian: bqs[Math.floor(bqs.length / 2)], bqMean: bqs.reduce((s, x) => s + x, 0) / bqs.length,
      bqOver10: bqs.filter(x => x > 10).length / bqs.length, lifeCons: lc / cnt,
      deathAge: mean(Float32Array.from(sim.dage)),
    };
  }

  // Entry guard: refuse parameters the solver cannot give a meaningful answer for (non-finite numbers, non-positive income unit, negative assets ...). Throws an Error whose message starts with "INVALID_PARAM:<field>".
  function validateP(P) {
    const bad = f => { throw new Error("INVALID_PARAM:" + f); };
    const fin = (f, lo, hi) => { const v = P[f]; if (typeof v !== "number" || !Number.isFinite(v) || (lo !== undefined && v < lo) || (hi !== undefined && v > hi)) bad(f); };
    ["start", "end", "retire", "houseAge", "medAge"].forEach(f => fin(f));
    fin("w0", 0); fin("cmin", 0); fin("medWork", 0); fin("medScale", 0); fin("medK"); fin("medSigma", 0); fin("houseH", 0);
    fin("netPen", 0); fin("gamma", 1e-6); fin("beta", 1e-6, 1.0000001); fin("b", 0); fin("memory"); fin("hmid"); fin("hscale", 1e-6); fin("hfloor");
    fin("muE", -0.99); fin("muB", -0.99); fin("sdE", 0); fin("sdB", 0); fin("corr", -1, 1);
    fin("taxWork", 0, 1); fin("taxPension", 0, 1); fin("taxGain", 0, 1); fin("pensionInfl", -0.5);
    if (!(P.start < P.end)) bad("start");
    if (!Array.isArray(P.inc) || P.inc.length !== P.end - P.start || P.inc.some(v => !Number.isFinite(v) || v < 0)) bad("inc");
    if (!Array.isArray(P.qx) || P.qx.length !== P.end - P.start || P.qx.some(v => !Number.isFinite(v) || v < 0 || v > 1)) bad("qx");
    if (P.ltc) { fin("ltcCost", 0); fin("ltcTarget", 1e-6, 0.99); fin("ltcMort", 1); fin("ltcK"); }
  }

  function run(P, N, seed, withRule, stress) {
    validateP(P);
    const M = P.ltc ? solveLTC(makeModel(P)) : solve(makeModel(P));
    const sim = P.ltc ? simulateLTC(M, N || 3000, seed || 7) : simulate(M, N || 3000, seed || 7);
    const out = summarize(M, sim);
    if (stress) { const ss = P.ltc ? simulateLTC(M, N || 3000, seed || 7, stress) : simulate(M, N || 3000, seed || 7, { stress }); out.stress = summarize(M, ss); out.stressSpec = stress; }
    if (withRule) { const sr = simulate(M, N || 3000, seed || 7, { rule: withRule }); out.rule = summarize(M, sr); }
    return out;
  }

  root.DWZ = { run, validateP, makeModel, solve, simulate, summarize, mulberry32 };
}
dwzEngineInit(typeof window !== "undefined" ? window : globalThis);
