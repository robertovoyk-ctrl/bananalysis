// Bananalysis Engine 1.0, headless. The same mass-spring model and the same four protocols as the study.
"use strict";
let A, MT, M, NC, K = 4, Lb, N, NSP, TY = {}, isFruit, radIdx = [], adhIdx = [], tearIdx = [], KEYS;
const DT = 1e-4, T_OPEN = 1.2, T_END = 3.2;
const smooth = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
function gauss() { let u = 0; while (!u) u = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.283185307179586 * Math.random()); }
const P = (i, c) => A.nP[i * NC + c];
function setup() {
  M = MT.M; NC = MT.NC; Lb = MT.Lb; N = A.mass.length; NSP = A.sk.length; KEYS = MT.keys; MT.types.forEach((t, i) => TY[t] = i);
  isFruit = new Uint8Array(NSP);
  for (let s = 0; s < NSP; s++) { const t = A.sty[s]; isFruit[s] = (t === TY.core || t === TY.flong || t === TY.fdiag) ? 1 : 0; if (t === TY.rad) radIdx.push(s); if (t === TY.adh) adhIdx.push(s); if (t === TY.plong || t === TY.pring) tearIdx.push(s); }
}
function makeBanana(sweep) {
  const nk = KEYS.length, logm = new Float32Array(nk); if (sweep) for (let a = 0; a < nk; a++) logm[a] = Math.random() * 2 - 1;
  const k = new Float32Array(NSP), fmax = new Float32Array(NSP), g = []; for (let i = 0; i < MT.types.length; i++) g.push(Math.exp(gauss() * 0.10));
  const tip = MT.tip * Math.pow(2, logm[KEYS.indexOf('f_seam_tip')]), body = MT.body * Math.pow(2, logm[KEYS.indexOf('f_seam_body')]);
  for (let s = 0; s < NSP; s++) {
    let ek = 0, ef = 0; for (let a = 0; a < nk; a++) { ek += logm[a] * A.Sk[a * NSP + s]; ef += logm[a] * A.Sf[a * NSP + s]; }
    k[s] = A.sk[s] * Math.pow(2, ek);
    const det = A.seamFrac[s] >= 0 ? tip + (body - tip) * A.seamFrac[s] : A.sf[s] * Math.pow(2, ef);
    fmax[s] = det * g[A.sty[s]] * Math.exp(gauss() * 0.12);
  }
  return {k, fmax, jit: gauss() * 8 * Math.PI / 180, spd: Math.exp(gauss() * 0.08), depth: Math.min(2.5, Math.max(0, 1 + gauss() * 0.6))};
}
function run(method, B) {
  const pos0 = A.pos0, pos = new Float32Array(pos0), vel = new Float32Array(N * 3), Fn = new Float32Array(N * 3), alive = new Uint8Array(NSP).fill(1), kinOn = new Uint8Array(N), kt = new Float32Array(N * 3);
  const {k, fmax, jit, spd, depth} = B, sI = A.sI, sJ = A.sJ, sL0 = A.sL0, sty = A.sty, mass = A.mass, twist = method === 'twist', H = [];
  const setT = (n, x, y, z) => { kinOn[n] = 1; kt[3 * n] = x; kt[3 * n + 1] = y; kt[3 * n + 2] = z; }, fixN = n => setT(n, pos0[3 * n], pos0[3 * n + 1], pos0[3 * n + 2]), freeN = n => { kinOn[n] = 0; };
  const grip = (kind, r0, r1, t0, t1) => { const ns = []; for (let i = r0; i < r1; i++) { if (kind === 'C') ns.push(A.nC[i]); else for (let c = 0; c < NC; c++) ns.push(P(i, c)); } H.push({t0, t1, fn: () => ns.forEach(fixN), off: () => ns.forEach(freeN)}); };
  const strip = (j, row, zto) => { const ns = [P(row, 2 * j), P(row, 2 * j + 1)], a = (j * 90 + 45) * Math.PI / 180 + jit * 0.3, rx = Math.cos(a), ry = Math.sin(a);
    H.push({t0: T_OPEN, t1: 1e9, fn: t => { const u = smooth((t - T_OPEN) / (T_END - T_OPEN) * spd), r = 30 * Math.sin(Math.PI * Math.min(1, u * 2.2) / 2); for (const n of ns) setT(n, pos0[3 * n] + rx * r, pos0[3 * n + 1] + ry * r, pos0[3 * n + 2] + (zto - pos0[3 * n + 2]) * u); }}); };
  if (method === 'stem') {
    grip('C', 8, M, 0, 1e9); grip('P', 10, M, 0, T_OPEN); grip('P', M - 3, M, T_OPEN, 1e9);
    const n = A.nS[2], dx = Math.cos(jit), dy = Math.sin(jit);
    H.push({t0: 0, t1: 1e9, nodes: [n], open: true, fn: t => { const u = smooth(t / 0.8 * spd), a = 150 * Math.PI / 180 * u; let x = 28 * dx * Math.sin(a), y = 28 * dy * Math.sin(a), z = -4 - 28 * Math.cos(a);
      if (t > 0.8) { const w = smooth((t - 0.8) / (T_END - 0.8) * spd); x += dx * 16 * w; y += dy * 16 * w; z += (1.7 * Lb - z) * w; } setT(n, x, y, z); }});
    for (let j = 1; j < K; j++) strip(j, 0, 1.7 * Lb);
  } else if (method === 'bottom') {
    grip('C', 0, M - 8, 0, 1e9); grip('P', 0, M - 10, 0, T_OPEN); grip('P', 0, 3, T_OPEN, 1e9);
    for (const [cols, sgn] of [[[0, 7], -1], [[3, 4], 1]]) { const ns = [P(M - 1, cols[0]), P(M - 1, cols[1]), P(M - 2, cols[0]), P(M - 2, cols[1])];
      H.push({t0: 0, t1: T_OPEN, nodes: ns, open: true, fn: t => { const u = smooth(t / 0.6 * spd) - smooth((t - 0.75) / 0.4); for (const n of ns) setT(n, pos0[3 * n] + sgn * 0.8 * Math.abs(pos0[3 * n]) * u, pos0[3 * n + 1], pos0[3 * n + 2]); }, off: () => ns.forEach(freeN)}); }
    for (let j = 0; j < K; j++) strip(j, M - 1, -0.7 * Lb);
  } else if (method === 'twist') {
    const mid = M >> 1; grip('P', 1, mid - 1, 0, T_OPEN); grip('C', 0, 3, T_OPEN, 1e9); grip('C', M - 3, M, T_OPEN, 1e9);
    const ns = []; for (let i = mid + 1; i < M - 1; i++) for (let c = 0; c < NC; c++) ns.push(P(i, c));
    H.push({t0: 0, t1: T_OPEN, nodes: ns, open: true, torque: true, fn: t => { const a = 110 * Math.PI / 180 * smooth(t / 0.9 * spd), ca = Math.cos(a), sa = Math.sin(a), dz = 14 * smooth((t - 0.6) / 0.6);
      for (const n of ns) { const x = pos0[3 * n], y = pos0[3 * n + 1]; setT(n, x * ca - y * sa, x * sa + y * ca, pos0[3 * n + 2] + dz); } }, off: () => ns.forEach(freeN)});
    for (let j = 0; j < K; j++) { strip(j, mid - 1, -0.38 * Lb); strip(j, mid, 1.38 * Lb); }
  } else {
    grip('C', 0, M, 0, 2.4);
    for (let i = 1; i < M - 1; i++) { const ti = (0.1 + 0.95 * (i - 1) / (M - 3)) / spd, a = P(i, 7), b = P(i, 0);
      H.push({t0: ti - 0.12, t1: ti + 0.12, nodes: [a, b], open: true, fn: t => { const q = smooth(1 - Math.abs(t - ti) / 0.12); setT(a, pos0[3 * a] - depth * q, pos0[3 * a + 1] - 2.5 * q, pos0[3 * a + 2]); setT(b, pos0[3 * b] - depth * q, pos0[3 * b + 1] + 2.5 * q, pos0[3 * b + 2]); }, off: () => { freeN(a); freeN(b); }}); }
    for (const [col, sgn] of [[0, 1], [7, -1]]) { const ns = []; for (let i = 2; i < M - 2; i++) ns.push(P(i, col));
      H.push({t0: T_OPEN, t1: 1e9, fn: t => { const u = smooth((t - T_OPEN) / 1.2 * spd); for (const n of ns) setT(n, pos0[3 * n] + 14 * u, pos0[3 * n + 1] + sgn * 42 * u, pos0[3 * n + 2]); }}); }
    const cs = Array.from(A.nC); H.push({t0: 2.4, t1: 1e9, fn: t => { const l = 45 * smooth((t - 2.4) / 0.8); for (const n of cs) setT(n, pos0[3 * n] + l, pos0[3 * n + 1], pos0[3 * n + 2]); }});
  }
  const steps = Math.round(T_END / DT), nOpen = Math.round(T_OPEN / DT), ring = new Float32Array(50), damp = 1 - 55 * DT; let fOpen = 0, ringSum = 0, maxComp = 0;
  for (let st = 0; st < steps; st++) {
    const t = st * DT;
    for (const h of H) if (h.active && !(t >= h.t0 && t < h.t1)) { h.active = false; if (h.off) h.off(); }
    for (const h of H) if (t >= h.t0 && t < h.t1) { h.active = true; h.fn(t); }
    Fn.fill(0); const sample = st % 5 === 0;
    for (let s = 0; s < NSP; s++) {
      if (!alive[s]) continue;
      const a = 3 * sI[s], b = 3 * sJ[s], dx = pos[b] - pos[a], dy = pos[b + 1] - pos[a + 1], dz = pos[b + 2] - pos[a + 2];
      const L = Math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9, ux = dx / L, uy = dy / L, uz = dz / L, kk = k[s], ext = L - sL0[s];
      const f = kk * ext + 0.004 * ((vel[b] - vel[a]) * ux + (vel[b + 1] - vel[a + 1]) * uy + (vel[b + 2] - vel[a + 2]) * uz) * 1e-3 * kk;
      if (f > fmax[s] && (twist || !isFruit[s])) { alive[s] = 0; continue; }
      if (sample && sty[s] === TY.rad && -ext > maxComp) maxComp = -ext;
      Fn[a] += ux * f; Fn[a + 1] += uy * f; Fn[a + 2] += uz * f; Fn[b] -= ux * f; Fn[b + 1] -= uy * f; Fn[b + 2] -= uz * f;
    }
    if (st < nOpen) {
      let fo = 0;
      for (const h of H) if (h.active && h.open) {
        if (h.torque) { let tq = 0, rr = 0; for (const n of h.nodes) { tq += pos[3 * n] * (-Fn[3 * n + 1]) - pos[3 * n + 1] * (-Fn[3 * n]); rr += Math.hypot(pos[3 * n], pos[3 * n + 1]) + 1e-6; } fo += Math.abs(tq) / (rr / h.nodes.length); }
        else { let x = 0, y = 0, z = 0; for (const n of h.nodes) { x -= Fn[3 * n]; y -= Fn[3 * n + 1]; z -= Fn[3 * n + 2]; } fo += Math.sqrt(x * x + y * y + z * z); }
      }
      const q = st % 50; ringSum += fo - ring[q]; ring[q] = fo; if (st >= 49 && ringSum / 50 > fOpen) fOpen = ringSum / 50;
    }
    for (let n = 0; n < N; n++) {
      const i = 3 * n;
      if (kinOn[n]) { pos[i] = kt[i]; pos[i + 1] = kt[i + 1]; pos[i + 2] = kt[i + 2]; vel[i] = vel[i + 1] = vel[i + 2] = 0; continue; }
      const im = DT * 1e3 / mass[n]; let vx = (vel[i] + Fn[i] * im) * damp, vy = (vel[i + 1] + Fn[i + 1] * im) * damp, vz = (vel[i + 2] + Fn[i + 2] * im) * damp;
      const sp = Math.sqrt(vx * vx + vy * vy + vz * vz); if (sp > 2500) { const q = 2500 / sp; vx *= q; vy *= q; vz *= q; }
      vel[i] = vx; vel[i + 1] = vy; vel[i + 2] = vz; pos[i] += vx * DT; pos[i + 1] += vy * DT; pos[i + 2] += vz * DT;
    }
  }
  let rel = 0, tears = 0; for (const s of adhIdx) if (!alive[s]) rel++; for (const s of tearIdx) if (!alive[s]) tears++;
  return {open_force_N: fOpen, pulp_indent_mm: maxComp, peel_tears: tears, clean_release_pct: 100 * rel / adhIdx.length};
}
onmessage = e => {
  const m = e.data;
  if (m.init) { A = m.A; MT = m.meta; setup(); return; }
  for (let b = 0; b < m.count; b++) { const B = makeBanana(m.sweep !== false), r = {}; for (const meth of ['stem', 'bottom', 'twist', 'knife']) r[meth] = run(meth, B); postMessage({res: r}); }
  postMessage({done: true});
};
