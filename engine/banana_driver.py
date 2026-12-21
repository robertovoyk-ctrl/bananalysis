
# Study #001: banana opening methods. Batched robustness sweep on GPU. Simulation only.
import base64, os, json, time, glob, numpy as np, torch
os.makedirs('/content/banana', exist_ok=True); os.chdir('/content/banana')
import shutil
for n_ in ('sim.py','simb.py','geom.json'):
    if os.path.exists('/content/'+n_): shutil.copy('/content/'+n_, n_)
import sys; sys.path.insert(0, '/content/banana')
import importlib, sim, simb; importlib.reload(sim); importlib.reload(simb)
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
gname = torch.cuda.get_device_name(0) if dev == 'cuda' else 'cpu'; gmem = torch.cuda.get_device_properties(0).total_memory / 2**30 if dev == 'cuda' else 0
TOTAL = 100000; BS = 10000 if gmem >= 14 else 5000; NB = TOTAL // BS; M4 = ['stem', 'bottom', 'twist', 'knife']; K3 = ['open_force_N', 'pulp_indent_mm', 'peel_tears']
def flag(name):
    for f in glob.glob('/content/P_*'): os.remove(f)
    open('/content/P_' + name, 'w').write('x')
flag('start_%s_%dGB_BS%d' % (gname.replace(' ', ''), int(gmem), BS)); print(dev, gname, gmem, 'BS', BS, flush=True)
def ranks(v):   # v: (4, n) -> average ranks, 1 = best (lowest)
    lt = (v[None, :, :] < v[:, None, :]).sum(1); eq = (v[None, :, :] == v[:, None, :]).sum(1)
    return 1 + lt + 0.5 * (eq - 1)
def summarise():
    R = {m: {k: [] for k in K3 + ['clean_release_pct', 'pulp_fractures']} for m in M4}
    for f in sorted(glob.glob('batch_*.npz')):
        z = np.load(f)
        for m in M4:
            for k in R[m]: R[m][k].append(z[m + '__' + k])
    n = sum(len(x) for x in R['stem'][K3[0]])
    A = {m: {k: np.concatenate(R[m][k]) for k in R[m]} for m in M4}
    tot = np.zeros((4, n)); mw = {}
    for k in K3:
        rk = ranks(np.stack([A[m][k] for m in M4])); tot += rk
        best = rk == rk.min(0, keepdims=True); mw[k] = {m: float((best[i] / best.sum(0)).sum()) for i, m in enumerate(M4)}
    b = tot == tot.min(0, keepdims=True); w = tot == tot.max(0, keepdims=True)
    return dict(n=int(n), wins={m: float((b[i] / b.sum(0)).sum()) for i, m in enumerate(M4)}, last={m: float((w[i] / w.sum(0)).sum()) for i, m in enumerate(M4)},
                mean_rank={m: float(tot[i].mean()) for i, m in enumerate(M4)}, metric_wins=mw,
                median={m: {k: float(np.median(A[m][k])) for k in A[m]} for m in M4}, p10={m: {k: float(np.percentile(A[m][k], 10)) for k in K3} for m in M4}, p90={m: {k: float(np.percentile(A[m][k], 90)) for k in K3} for m in M4},
                gpu=gname, batch=BS, model_steps=int(sim.T_END / sim.DT))
t0 = time.time(); done = 0; S = None
for b in range(NB):
    if os.path.exists('batch_%03d.npz' % b): done += 4; continue
    BT = simb.make_batch(BS, 10000 + b, dev); out = {}
    for m in M4:
        o = simb.run(m, BT)
        for k, v in o.items(): out[m + '__' + k] = v
        done += 1; el = time.time() - t0; eta = el / max(1, done) * (NB * 4 - done) / 60
        w = S['wins'] if S else {x: 0 for x in M4}; nn = S['n'] if S else 0
        flag('run%dof%d_eta%dmin_n%d_stem%d_bottom%d_twist%d_knife%d' % (done, NB * 4, eta, nn, w['stem'], w['bottom'], w['twist'], w['knife']))
        print('batch', b, m, 'done', done, '/', NB * 4, 'elapsed %.0f min' % (el / 60), 'eta %.0f min' % eta, flush=True)
    np.savez_compressed('batch_%03d.npz' % b, logm=BT['logm'].cpu().numpy(), **out)
    S = summarise(); json.dump(S, open('summary.json', 'w'), indent=1); print(json.dumps(S['wins']), S['n'], flush=True)
S = summarise(); json.dump(S, open('summary.json', 'w'), indent=1); print(json.dumps(S, indent=1))
w = S['wins']; flag('DONE_n%d_stem%d_bottom%d_twist%d_knife%d_min%d' % (S['n'], w['stem'], w['bottom'], w['twist'], w['knife'], (time.time() - t0) / 60))
from google.colab import files; files.download('summary.json')
