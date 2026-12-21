# Batched (many bananas at once) version of sim.py in PyTorch. Same model, same protocols, same step.
# Every banana in a batch has its own material parameters, heterogeneity and hand jitter. Simulation only.
import numpy as np, torch, copy, json, sys, time
import sim
M, NC, K = sim.M, sim.NC, sim.K
T_OPEN, T_END, DT = sim.T_OPEN, sim.T_END, sim.DT
KEYS = ['k_rad', 'k_plong', 'k_pring', 'f_tear', 'k_seam', 'f_seam_body', 'f_seam_tip', 'f_seam_top', 'k_adh', 'f_adh', 'k_neck', 'f_neck', 'k_cap', 'f_cap', 'k_stembend', 'f_frac']
TID = sim.TID


def topology():
    """static arrays + the log2 sensitivity of every spring's k and strength to each swept parameter"""
    base = copy.deepcopy(sim.PAR)
    def raw(par):
        for k in base: sim.PAR[k] = par[k]
        rs = np.random.RandomState(0); B = sim.build(rs)
        return B
    # strengths contain random heterogeneity in build(); divide it out by building twice with the same seed
    B0 = raw(base); f0 = B0['fmax'].copy(); k0 = B0['k'].copy()
    rs = np.random.RandomState(0); g = np.exp(rs.normal(0, 0.10, len(sim.TYPES))); het = g[B0['ty']] * np.exp(rs.normal(0, 0.12, len(f0)))
    fbase = f0 / het
    Sk = np.zeros((len(KEYS), len(k0)), np.float32); Sf = np.zeros((len(KEYS), len(k0)), np.float32)
    for a, key in enumerate(KEYS):
        p2 = dict(base); p2[key] = base[key] * 2.0; B2 = raw(p2)
        Sk[a] = np.log2(B2['k'] / k0); Sf[a] = np.log2(np.maximum(B2['fmax'], 1e-30) / np.maximum(f0, 1e-30))
    for k in base: sim.PAR[k] = base[k]
    return B0, k0.astype(np.float32), fbase.astype(np.float32), Sk, Sf


def smooth(u): u = u.clamp(0, 1); return u * u * (3 - 2 * u)


def make_batch(Bn, seed, dev, sweep=True, mult=None, het=None, jit=None, spd=None, depth=None):
    B0, k0, fbase, Sk, Sf = topology(); g = torch.Generator(device='cpu'); g.manual_seed(seed)
    S = len(k0); T = lambda a, dt=torch.float32: torch.as_tensor(a, dtype=dt, device=dev)
    if mult is None:
        logm = (torch.rand((Bn, len(KEYS)), generator=g) * 2 - 1) if sweep else torch.zeros((Bn, len(KEYS)))
    else: logm = torch.log2(torch.as_tensor(mult, dtype=torch.float32))
    logm = logm.to(dev)
    k = T(k0)[None] * torch.pow(2.0, logm @ T(Sk))
    if het is None:
        gt = torch.exp(torch.randn((Bn, len(sim.TYPES)), generator=g) * 0.10).to(dev); het_ = gt[:, T(B0['ty'], torch.long)] * torch.exp(torch.randn((Bn, S), generator=g) * 0.12).to(dev)
    else: het_ = T(het)
    fdet = T(fbase)[None] * torch.pow(2.0, logm @ T(Sf))
    # seams in the last four rows blend tip and body strength additively: compute them exactly
    row_of = {int(n): i for i in range(M) for n in B0['P'][i]}; base = sim.PAR
    si = [a_ for a_ in range(S) if B0['ty'][a_] == TID['seam'] and row_of[int(B0['I'][a_])] >= M - 4]
    fr_ = T([(M - 1 - row_of[int(B0['I'][a_])]) / 4.0 for a_ in si])
    tip = base['f_seam_tip'] * torch.pow(2.0, logm[:, KEYS.index('f_seam_tip')]); body = base['f_seam_body'] * torch.pow(2.0, logm[:, KEYS.index('f_seam_body')])
    fdet[:, T(si, torch.long)] = tip[:, None] + (body - tip)[:, None] * fr_[None]
    fmax = fdet * het_
    jit = (torch.randn(Bn, generator=g) * np.deg2rad(8)).to(dev) if jit is None else T(jit)
    spd = torch.exp(torch.randn(Bn, generator=g) * 0.08).to(dev) if spd is None else T(spd)
    depth = (torch.randn(Bn, generator=g) * 0.6 + 1.0).clamp(0, 2.5).to(dev) if depth is None else T(depth)
    return dict(B0=B0, k=k, fmax=fmax, jit=jit, spd=spd, depth=depth, logm=logm, dev=dev, Bn=Bn)


def protocol(method, BT):
    """list of handles: (node index tensor, fn(t) -> (targets (B,n,3), active (B,) bool), phase)"""
    B0, dev, Bn = BT['B0'], BT['dev'], BT['Bn']; P, C, S = B0['P'], B0['C'], B0['S']; Lb = float(B0['Lb'])
    pos0 = torch.as_tensor(B0['pos'], dtype=torch.float32, device=dev); jit, spd, depth = BT['jit'], BT['spd'], BT['depth']
    H = []; ones = torch.ones(Bn, dtype=torch.bool, device=dev); zeros = ~ones
    L = lambda a: torch.as_tensor(np.array(a).ravel(), dtype=torch.long, device=dev)
    def fix(nodes, t0=0.0, t1=T_END):
        n = L(nodes); q = pos0[n][None].expand(Bn, -1, -1)
        H.append((n, lambda t, q=q: (q, ones if t0 <= t < t1 else zeros), 'grip'))
    def strip_pull(j, row, zto, t0=T_OPEN, t1=T_END, rout=30.0):
        n = L([P[row][2 * j], P[row][2 * j + 1]]); a = np.deg2rad(j * 90 + 45) + jit * 0.3
        rad = torch.stack([torch.cos(a), torch.sin(a), torch.zeros_like(a)], 1)                     # (B,3)
        def fn(t, n=n, rad=rad):
            if t < t0: return None, zeros
            u = smooth((t - t0) / (t1 - t0) * spd); q = pos0[n][None].repeat(Bn, 1, 1)
            q = q + rad[:, None, :] * (rout * torch.sin(np.pi * (u * 2.2).clamp(max=1.0) / 2))[:, None, None]
            q[:, :, 2] = q[:, :, 2] + (zto - pos0[n][:, 2])[None] * u[:, None]
            return q, ones
        H.append((n, fn, 'peel'))
    if method == 'stem':
        fix(C[8:]); fix(P[10:], 0, T_OPEN); fix(P[M - 3:], T_OPEN)
        n = L([S[2]]); piv = torch.tensor([0, 0, -4.0], device=dev); dirx = torch.stack([torch.cos(jit), torch.sin(jit), torch.zeros_like(jit)], 1); ez = torch.tensor([0, 0, 1.0], device=dev)
        def fn(t):
            u = smooth(t / 0.8 * spd); a = np.deg2rad(150) * u
            q = piv[None] + 28.0 * (dirx * torch.sin(a)[:, None] - ez[None] * torch.cos(a)[:, None])
            if t > 0.8:
                w = smooth((t - 0.8) / (T_END - 0.8) * spd); q = q + dirx * 16 * w[:, None] + ez[None] * ((1.7 * Lb - q[:, 2]) * w)[:, None]
            return q[:, None, :], ones
        H.append((n, fn, 'open'))
        for j in range(1, K): strip_pull(j, 0, 1.7 * Lb)
    elif method == 'bottom':
        fix(C[:M - 8]); fix(P[:M - 10], 0, T_OPEN); fix(P[:3], T_OPEN)
        for cols, sgn in (((0, 7), -1.0), ((3, 4), 1.0)):
            n = L([P[M - 1][c] for c in cols] + [P[M - 2][c] for c in cols])
            def fn(t, n=n, sgn=sgn):
                if t >= T_OPEN: return None, zeros
                u = smooth(t / 0.6 * spd) - smooth(torch.full_like(spd, (t - 0.75) / 0.4)); q = pos0[n][None].repeat(Bn, 1, 1)
                q[:, :, 0] = q[:, :, 0] + sgn * 0.8 * pos0[n][:, 0].abs()[None] * u[:, None]; return q, ones
            H.append((n, fn, 'open'))
        for j in range(K): strip_pull(j, M - 1, -0.7 * Lb)
    elif method == 'twist':
        mid = M // 2
        fix(P[1:mid - 1], 0, T_OPEN); fix(C[:3], T_OPEN); fix(C[M - 3:], T_OPEN)
        n = L(P[mid + 1:M - 1])
        def fn(t, n=n):
            if t >= T_OPEN: return None, zeros
            a = np.deg2rad(110) * smooth(t / 0.9 * spd); x = pos0[n][:, 0][None]; y = pos0[n][:, 1][None]; ca, sa = torch.cos(a)[:, None], torch.sin(a)[:, None]
            zz = pos0[n][:, 2][None] + 14.0 * float(smooth(torch.tensor((t - 0.6) / 0.6)))
            return torch.stack([x * ca - y * sa, x * sa + y * ca, zz.expand(Bn, -1)], 2), ones
        H.append((n, fn, 'torque'))
        for j in range(K): strip_pull(j, mid - 1, -0.38 * Lb); strip_pull(j, mid, 1.38 * Lb)
    elif method == 'knife':
        fix(C, 0, 2.4)
        rows = list(range(1, M - 1)); tr = np.linspace(0.1, 1.05, len(rows))
        for i, t_i in zip(rows, tr):
            n = L([P[i][7], P[i][0]])
            def fn(t, n=n, t_i=t_i):
                b = 1.0 - (t - t_i / spd).abs() / 0.12; act = b > 0
                if not bool(act.any()): return None, zeros
                b = smooth(b); q = pos0[n][None].repeat(Bn, 1, 1)
                q[:, 0, 1] = q[:, 0, 1] - 2.5 * b; q[:, 1, 1] = q[:, 1, 1] + 2.5 * b; q[:, :, 0] = q[:, :, 0] - (depth * b)[:, None]; return q, act
            H.append((n, fn, 'open'))
        for col, sgn in ((0, 1.0), (7, -1.0)):
            n = L([P[i][col] for i in range(2, M - 2)])
            def fn(t, n=n, sgn=sgn):
                if t < T_OPEN: return None, zeros
                u = smooth((t - T_OPEN) / 1.2 * spd); q = pos0[n][None].repeat(Bn, 1, 1); q[:, :, 0] = q[:, :, 0] + 14.0 * u[:, None]; q[:, :, 1] = q[:, :, 1] + sgn * 42.0 * u[:, None]; return q, ones
            H.append((n, fn, 'peel'))
        nC = L(C)
        def lift(t, n=nC):
            if t < 2.4: return None, zeros
            q = pos0[n][None].repeat(Bn, 1, 1); q[:, :, 0] = q[:, :, 0] + 45.0 * float(smooth(torch.tensor((t - 2.4) / 0.8))); return q, ones
        H.append((nC, lift, 'peel'))
    return H


@torch.no_grad()
def run(method, BT, progress=False):
    B0, dev, Bn = BT['B0'], BT['dev'], BT['Bn']; H = protocol(method, BT)
    pos = torch.as_tensor(B0['pos'], dtype=torch.float32, device=dev)[None].repeat(Bn, 1, 1); N = pos.shape[1]; vel = torch.zeros_like(pos)
    inv_m = torch.as_tensor(1.0 / B0['mass'], dtype=torch.float32, device=dev)[None, :, None]
    I = torch.as_tensor(B0['I'], dtype=torch.long, device=dev); J = torch.as_tensor(B0['J'], dtype=torch.long, device=dev)
    ty = torch.as_tensor(B0['ty'], dtype=torch.long, device=dev); L0 = torch.as_tensor(B0['L0'], dtype=torch.float32, device=dev)[None]
    k, fmax = BT['k'], BT['fmax']; alive = torch.ones_like(k, dtype=torch.bool)
    is_fruit = ((ty == TID['core']) | (ty == TID['flong']) | (ty == TID['fdiag']))[None]
    rad_idx = torch.where(ty == TID['rad'])[0]; max_comp = torch.zeros((Bn, len(rad_idx)), device=dev)
    steps = int(T_END / DT); cd = 0.004; ring = torch.zeros((Bn, 50), device=dev); f_open = torch.zeros(Bn, device=dev); n_open = int(T_OPEN / DT); t0 = time.time()
    for st in range(steps):
        t = st * DT
        d = pos[:, J] - pos[:, I]; Ln = d.norm(dim=2) + 1e-9; u = d / Ln[:, :, None]
        ext = Ln - L0; f = k * ext + cd * ((vel[:, J] - vel[:, I]) * u).sum(2) * 1e-3 * k
        brk = alive & (f > fmax)
        if method != 'twist': brk &= ~is_fruit
        alive &= ~brk
        fv = u * (f * alive)[:, :, None]
        Fn = torch.zeros_like(pos); Fn.index_add_(1, I, fv); Fn.index_add_(1, J, -fv)
        if st % 5 == 0: max_comp = torch.maximum(max_comp, -ext[:, rad_idx])
        vel += Fn * inv_m * (DT * 1e3); vel *= (1.0 - 55.0 * DT)
        sp_ = vel.norm(dim=2, keepdim=True); vel *= (2500.0 / sp_.clamp(min=2500.0))
        pos += vel * DT
        fo = torch.zeros(Bn, device=dev)
        for n, fn, phase in H:
            q, act = fn(t)
            if q is None: continue
            if phase in ('open', 'torque') and t < T_OPEN:
                R = -Fn[:, n]
                if phase == 'torque':
                    pn = pos[:, n]; rr = pn[:, :, :2].norm(dim=2) + 1e-6; mag = (pn[:, :, 0] * R[:, :, 1] - pn[:, :, 1] * R[:, :, 0]).sum(1).abs() / rr.mean(1)
                else: mag = R.sum(1).norm(dim=1)
                fo += mag * act
            a3 = act[:, None, None]
            pos[:, n] = torch.where(a3, q, pos[:, n]); vel[:, n] = torch.where(a3, torch.zeros_like(q), vel[:, n])
        if st < n_open:
            ring[:, st % 50] = fo
            if st >= 49: f_open = torch.maximum(f_open, ring.mean(1))
        if progress and st % 4000 == 0: print(method, 'step', st, '/', steps, '%.0fs' % (time.time() - t0), flush=True)
    cnt = lambda name: (~alive[:, ty == TID[name]]).sum(1).float()
    return dict(open_force_N=f_open.cpu().numpy(), pulp_indent_mm=max_comp.max(1).values.cpu().numpy(), peel_tears=(cnt('plong') + cnt('pring')).cpu().numpy(),
                clean_release_pct=(100.0 * cnt('adh') / float((ty == TID['adh']).sum())).cpu().numpy(), pulp_fractures=(cnt('core') + cnt('flong') + cnt('fdiag')).cpu().numpy())


if __name__ == '__main__':
    # validation against the numpy model: same bananas (same heterogeneity, jitter, speed, depth), baseline parameters
    seeds = [1, 2, 3, 4]; res_np = {}; hets = []; jits = []; spds = []; deps = []
    B0, k0, fbase, Sk, Sf = topology()
    for s in seeds:
        rng = np.random.RandomState(s); Bx = sim.build(rng); hets.append(Bx['fmax'] / fbase); jits.append(np.deg2rad(rng.normal(0, 8))); spds.append(float(np.exp(rng.normal(0, 0.08)))); deps.append(float(np.clip(rng.normal(1.0, 0.6), 0, 2.5)))
    BT = make_batch(len(seeds), 0, 'cpu', sweep=False, het=np.array(hets), jit=np.array(jits), spd=np.array(spds), depth=np.array(deps))
    for m in (sys.argv[1:] or ['stem', 'bottom', 'twist', 'knife']):
        t = time.time(); o = run(m, BT); print(m, 'torch %.0fs' % (time.time() - t))
        for a, s in enumerate(seeds):
            r = sim.run(m, s)
            print('  seed', s, ' | '.join('%s np %.2f / torch %.2f' % (kk[:10], r[kk], o[kk][a]) for kk in ('open_force_N', 'pulp_indent_mm', 'peel_tears', 'clean_release_pct')), flush=True)
