"""d=6 可行性探测：小 L 下扫描 eta，确认绕概率曲线与 0.02339 一致。"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from percolation import wrapping_probability

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
os.makedirs(RESULTS, exist_ok=True)

D = 6
LS = [5, 6, 7]
ETAS = np.linspace(0.020, 0.028, 5)
N_SAMPLES = 60

rows = []
t0 = time.time()
for L in LS:
    for eta in ETAS:
        per, anyp = wrapping_probability(eta, L, D, N_SAMPLES, seed0=2000 + L)
        rows.append({"L": L, "eta": float(eta), "wrap_any": float(anyp)})
        print(f"L={L} eta={eta:.4f} P={anyp:.3f}  elapsed={time.time()-t0:.0f}s", flush=True)

with open(os.path.join(RESULTS, "d6_probe.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=2)
print("总耗时", time.time() - t0, "秒")
