# Mass-spring peeling model of one banana (straightened frame, mm / N / s).
# Everything this file produces is SIMULATION output with assumed material parameters.
import numpy as np, json, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, 'geom.json')))
M, NC, K = 22, 8, 4                       # rows along the fruit, columns around, strips
PEEL_T = 3.0                              # peel thickness, mm (assumed)
T_OPEN, T_END, DT, FPS = 1.2, 3.2, 1.0e-4, 30

# assumed material parameters (stiffness N/mm, strength N)
PAR = dict(k_core=6.0, k_rad=1.2, k_fring=1.0, k_flong=1.5, k_fdiag=0.8, f_frac=6.0,
           k_plong=6.0, k_pring=6.0, k_pdiag=3.0, f_tear=18.0,
           k_seam=4.0, f_seam_body=5.0, f_seam_tip=1.5, f_seam_top=4.0,
           k_adh=2.0, f_adh=1.2, k_neck=5.0, f_neck=14.0, k_stem=40.0, k_stembend=0.5,
           k_cap=4.0, f_cap=2.5)
TYPES = ['core', 'rad', 'fring', 'flong', 'fdiag', 'plong', 'pring', 'pdiag', 'seam', 'adh', 'neck', 'stem', 'cap']
TID = {n: i for i, n in enumerate(TYPES)}


def profile():
    s = np.array(G['s']) * G['scale']; r = np.array(G['rad']) * G['scale']
    z0, z1 = G['s_b0'] * G['scale'], G['s_b1'] * G['scale']
    zr = np.linspace(z0, z1, M)
    return zr - z0, np.interp(zr, s, r), z1 - z0


def build(rng):
    z, r, Lb = profile()
    rf = np.maximum(r - PEEL_T, 2.5); rp = rf + PEEL_T * 0.5
    th = np.array([np.deg2rad((c // 2) * 90 + 22.5 + 45 * (c % 2)) for c in range(NC)])
    pos = []; mass = []
    def add(p, m): pos.append(p); mass.append(m); return len(pos) - 1
    C = [add((0, 0, z[i]), 3e-3) for i in range(M)]
    F = [[add((rf[i] * np.cos(t), rf[i] * np.sin(t), z[i]), 1e-3) for t in th] for i in range(M)]
    P = [[add((rp[i] * np.cos(t), rp[i] * np.sin(t), z[i]), 0.8e-3) for t in th] for i in range(M)]
    S = [add((0, 0, zz), 1.5e-3) for zz in (-4.0, -18.0, -32.0)]
    T = add((0, 0, Lb + 6.0), 1e-3)
    pos = np.array(pos, float); mass = np.array(mass)
    sp = []                                     # (i, j, k, strength, type)
    def spr(a, b, k, f, t): sp.append((a, b, k, f, TID[t]))
    p = PAR; INF = 1e9
    for i in range(M):
        if i < M - 1: spr(C[i], C[i + 1], p['k_core'], p['f_frac'] * 3, 'core')
        fs = p['f_seam_body']
        if i >= M - 4: fs = p['f_seam_tip'] + (p['f_seam_body'] - p['f_seam_tip']) * (M - 1 - i) / 4.0
        if i <= 2: fs = p['f_seam_top']
        for c in range(NC):
            c2 = (c + 1) % NC
            spr(C[i], F[i][c], p['k_rad'], INF, 'rad')
            spr(F[i][c], F[i][c2], p['k_fring'], INF, 'fring')
            spr(P[i][c], F[i][c], p['k_adh'], p['f_adh'], 'adh')
            if c % 2 == 0: spr(P[i][c], P[i][c2], p['k_pring'], p['f_tear'], 'pring')
            else: spr(P[i][c], P[i][c2], p['k_seam'], fs, 'seam')
            if i < M - 1:
                spr(F[i][c], F[i + 1][c], p['k_flong'], p['f_frac'], 'flong')
                spr(F[i][c], F[i + 1][c2], p['k_fdiag'], p['f_frac'], 'fdiag')
                spr(F[i][c2], F[i + 1][c], p['k_fdiag'], p['f_frac'], 'fdiag')
                spr(P[i][c], P[i + 1][c], p['k_plong'], p['f_tear'], 'plong')
                if c % 2 == 0:
                    spr(P[i][c], P[i + 1][c2], p['k_pdiag'], p['f_tear'], 'pdiag')
                    spr(P[i][c2], P[i + 1][c], p['k_pdiag'], p['f_tear'], 'pdiag')
    for c in range(NC):
        spr(P[0][c], S[0], p['k_neck'], p['f_neck'], 'neck')
        spr(P[0][c], S[1], p['k_neck'] * 0.6, p['f_neck'], 'neck')      # strut: lets a bent stem load the neck ring
        spr(P[M - 1][c], T, p['k_cap'], p['f_cap'], 'cap')
    spr(S[0], S[1], p['k_stem'], INF, 'stem'); spr(S[1], S[2], p['k_stem'], INF, 'stem'); spr(S[0], S[2], p['k_stembend'], INF, 'stem')
    sp = np.array(sp, float)
    I = sp[:, 0].astype(int); J = sp[:, 1].astype(int); kk = sp[:, 2].copy(); fmax = sp[:, 3].copy(); ty = sp[:, 4].astype(int)
    g = np.exp(rng.normal(0, 0.10, len(TYPES)))            # run-to-run variation per property
    fmax *= g[ty] * np.exp(rng.normal(0, 0.12, len(fmax)))  # spring-to-spring heterogeneity
    L0 = np.linalg.norm(pos[I] - pos[J], axis=1)
    return dict(pos=pos, mass=mass, I=I, J=J, k=kk, fmax=fmax, ty=ty, L0=L0, C=np.array(C), F=np.array(F), P=np.array(P), S=np.array(S), T=T,
                z=z, rf=rf, rp=rp, th=th, Lb=Lb)


def smooth(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def protocol(method, B, rng):
    """returns list of handles: dict(nodes, fn(t)->targets or None when released, phase 'open'/'peel', group id)"""
    P, F, C, S, pos0 = B['P'], B['F'], B['C'], B['S'], B['pos'].copy()
    Lb, th = B['Lb'], B['th']; H = []; jit = np.deg2rad(rng.normal(0, 8)); spd = float(np.exp(rng.normal(0, 0.08)))
    def fix(nodes, t0=0.0, t1=T_END):
        nodes = np.array(nodes).ravel(); H.append(dict(nodes=nodes, fn=lambda t, n=nodes: pos0[n] if t0 <= t < t1 else None, phase='grip', gid=-1))
    def strip_pull(j, row, zto, gid, t0=T_OPEN, t1=T_END, rout=30.0, rows=None):
        nodes = np.array([P[row][2 * j], P[row][2 * j + 1]]) if rows is None else np.array([[P[r][2 * j], P[r][2 * j + 1]] for r in rows]).ravel()
        a = np.deg2rad(j * 90 + 45) + jit * 0.3; rad = np.array([np.cos(a), np.sin(a), 0.0])
        def fn(t, n=nodes):
            if t < t0: return None
            u = smooth((t - t0) / (t1 - t0) * spd); q = pos0[n].copy()
            q += rad * rout * np.sin(np.pi * min(1.0, u * 2.2) / 2)
            q[:, 2] += (zto - pos0[n][:, 2]) * u
            return q
        H.append(dict(nodes=nodes, fn=fn, phase='peel', gid=gid))
    if method == 'stem':
        fix(C[8:]); fix(P[10:], 0, T_OPEN); fix(P[M - 3:], T_OPEN)
        n = np.array([S[2]]); piv = np.array([0, 0, -4.0]); dirx = np.array([np.cos(jit), np.sin(jit), 0.0])
        def fn(t):
            u = smooth(t / 0.8 * spd); a = np.deg2rad(150) * u
            q = piv + 28.0 * (dirx * np.sin(a) + np.array([0, 0, -1.0]) * np.cos(a))
            if t > 0.8:
                w = smooth((t - 0.8) / (T_END - 0.8) * spd); q = q + dirx * 16 * w + np.array([0, 0, 1.0]) * (1.7 * Lb - q[2]) * w
            return q[None]
        H.append(dict(nodes=n, fn=fn, phase='open', gid=0))
        for j in range(1, K): strip_pull(j, 0, 1.7 * Lb, j)          # strips not carried by the stem are taken at the top row
    elif method == 'bottom':
        fix(C[:M - 8]); fix(P[:M - 10], 0, T_OPEN); fix(P[:3], T_OPEN)
        for gid, cols, sgn in ((0, (0, 7), -1.0), (1, (3, 4), 1.0)):
            n = np.array([P[M - 1][c] for c in cols] + [P[M - 2][c] for c in cols])
            def fn(t, n=n, sgn=sgn):
                if t >= T_OPEN: return None
                u = smooth(t / 0.6 * spd) - smooth((t - 0.75) / 0.4); q = pos0[n].copy(); q[:, 0] += sgn * 0.8 * np.abs(pos0[n][:, 0]) * u; return q
            H.append(dict(nodes=n, fn=fn, phase='open', gid=gid))
        for j in range(K): strip_pull(j, M - 1, -0.7 * Lb, j)
    elif method == 'twist':
        mid = M // 2
        fix(P[1:mid - 1], 0, T_OPEN); fix(C[:3], T_OPEN); fix(C[M - 3:], T_OPEN)
        n = P[mid + 1:M - 1].ravel()
        def fn(t, n=n):
            if t >= T_OPEN: return None
            a = np.deg2rad(110) * smooth(t / 0.9 * spd); q = pos0[n].copy(); x, y = q[:, 0].copy(), q[:, 1].copy()
            q[:, 0] = x * np.cos(a) - y * np.sin(a); q[:, 1] = x * np.sin(a) + y * np.cos(a); q[:, 2] += 14.0 * smooth((t - 0.6) / 0.6); return q
        H.append(dict(nodes=n, fn=fn, phase='open', gid=0, torque=True))
        for j in range(K): strip_pull(j, mid - 1, -0.38 * Lb, j); strip_pull(j, mid, 1.38 * Lb, K + j)
    elif method == 'knife':
        depth = float(np.clip(rng.normal(1.0, 0.6), 0.0, 2.5)); B['knife_depth'] = depth
        fix(C, 0, 2.4)
        rows = list(range(1, M - 1)); tr = np.linspace(0.1, 1.05, len(rows)) / spd
        for i, t_i in zip(rows, tr):
            n = np.array([P[i][7], P[i][0]])
            def fn(t, n=n, t_i=t_i):
                b = 1.0 - abs(t - t_i) / 0.12
                if b <= 0: return None
                q = pos0[n].copy(); b = smooth(b); q[0, 1] -= 2.5 * b; q[1, 1] += 2.5 * b; q[:, 0] -= depth * b; return q
            H.append(dict(nodes=n, fn=fn, phase='open', gid=0))
        for gid, col, sgn in ((0, 0, 1.0), (1, 7, -1.0)):
            n = np.array([P[i][col] for i in range(2, M - 2)])
            def fn(t, n=n, sgn=sgn):
                if t < T_OPEN: return None
                u = smooth((t - T_OPEN) / 1.2 * spd); q = pos0[n].copy(); q[:, 0] += 14.0 * u; q[:, 1] += sgn * 42.0 * u; return q
            H.append(dict(nodes=n, fn=fn, phase='peel', gid=gid))
        def lift(t, n=C):
            if t < 2.4: return None
            q = pos0[n].copy(); q[:, 0] += 45.0 * smooth((t - 2.4) / 0.8); return q
        H.append(dict(nodes=C, fn=lift, phase='peel', gid=2))
    return H


def run(method, seed, traj=False):
    rng = np.random.RandomState(seed); B = build(rng); H = protocol(method, B, rng)
    pos = B['pos'].copy(); N = len(pos); vel = np.zeros((N, 3)); inv_m = 1.0 / B['mass'][:, None]
    I, J, k, fmax, ty, L0 = B['I'], B['J'], B['k'], B['fmax'], B['ty'], B['L0']
    alive = np.ones(len(I), bool); breakable_fruit = method == 'twist'
    is_fruit = np.isin(ty, [TID['core'], TID['flong'], TID['fdiag']])
    rad_idx = np.where(ty == TID['rad'])[0]; max_comp = np.zeros(len(rad_idx)); fr_idx = np.where(is_fruit)[0]; max_fstrain = np.zeros(len(fr_idx))
    steps = int(T_END / DT); every = int(round(1.0 / FPS / DT)); frames = []; series = []; alive_fr = []; f_open = []; f_peel = []; cd = 0.004
    for st in range(steps):
        t = st * DT
        d = pos[J] - pos[I]; L = np.linalg.norm(d, axis=1) + 1e-9; u = d / L[:, None]
        ext = L - L0; f = k * ext + cd * ((vel[J] - vel[I]) * u).sum(1) * 1e-3 * k
        brk = alive & (f > fmax)
        if not breakable_fruit: brk &= ~is_fruit
        if brk.any(): alive[brk] = False
        f = np.where(alive, f, 0.0); fv = u * f[:, None]
        Fn = np.zeros((N, 3))
        for a in range(3):
            Fn[:, a] = np.bincount(I, fv[:, a], N) - np.bincount(J, fv[:, a], N)
        if st % 5 == 0:
            max_comp = np.maximum(max_comp, -ext[rad_idx]); max_fstrain = np.maximum(max_fstrain, np.abs(ext[fr_idx]) / L0[fr_idx] * alive[fr_idx])
        vel += Fn * inv_m * DT * 1e3                       # N/kg -> m/s^2 -> mm/s^2
        vel *= (1.0 - 55.0 * DT)
        sp_ = np.linalg.norm(vel, axis=1); big = sp_ > 2500.0
        if big.any(): vel[big] *= (2500.0 / sp_[big])[:, None]
        pos += vel * DT
        fo = 0.0; fp = {}
        for h in H:
            q = h['fn'](t)
            if q is None: continue
            n = h['nodes']
            if h['phase'] != 'grip':
                R = -Fn[n]
                if h.get('torque'):
                    rr = np.linalg.norm(pos[n][:, :2], axis=1) + 1e-6; tq = (pos[n][:, 0] * R[:, 1] - pos[n][:, 1] * R[:, 0]).sum(); mag = abs(tq) / rr.mean()
                else: mag = float(np.linalg.norm(R.sum(0)))
                if h['phase'] == 'open': fo += mag
                else: fp[h['gid']] = mag
            pos[n] = q; vel[n] = 0.0
        if t < T_OPEN: f_open.append(fo)
        elif fp: f_peel.append(np.mean(list(fp.values())))
        if traj and st % every == 0:
            frames.append(pos.astype(np.float32).copy())
            series.append((t, fo + (np.mean(list(fp.values())) if fp else 0.0), int((~alive[ty == TID['adh']]).sum()), int((~alive[(ty == TID['plong']) | (ty == TID['pring'])]).sum()), float(max_comp.max()), int((~alive[ty == TID['seam']]).sum())))
            alive_fr.append(alive[ty == TID['adh']].copy())
    sm = lambda a, w=50: np.convolve(a, np.ones(w) / w, 'same') if len(a) > w else np.array(a)
    cnt = lambda name: int((~alive[ty == TID[name]]).sum())
    out = dict(method=method, seed=seed,
               open_force_N=float(sm(f_open).max()),
               peel_force_N=float(np.percentile(sm(f_peel), 90)) if f_peel else 0.0,
               pulp_indent_mm=float(max_comp.max()),
               pulp_bruised_pct=float(100.0 * (max_comp > 1.0).mean()),
               pulp_fractures=cnt('core') + cnt('flong') + cnt('fdiag'),
               peel_tears=cnt('plong') + cnt('pring'),
               seams_split_pct=100.0 * cnt('seam') / max(1, (ty == TID['seam']).sum()),
               clean_release_pct=100.0 * cnt('adh') / (ty == TID['adh']).sum(),
               neck_broken=cnt('neck'), cap_broken=cnt('cap'))
    if traj:
        B['series'] = np.array(series); B['adh_alive'] = np.array(alive_fr); B['adh_I'] = I[ty == TID['adh']]
        return out, np.array(frames), B
    return out


if __name__ == '__main__':
    import time
    for m in (sys.argv[1:] or ['stem', 'bottom', 'twist', 'knife']):
        t = time.time(); o = run(m, 1); print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in o.items()}), '%.1fs' % (time.time() - t))
