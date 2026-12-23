"""复现检验：d=3 等径超球渗流阈值 eta_c ~ 0.34189。

方法：在多个 L 上扫描 eta，用绕概率曲线交叉点定位 eta_c。
Lorenz-Ziff (2001) 与 Brzeski-Kondrat (2022) 的公认值约 0.34189。
若能复现到 1e-3 以内，代码可信。
"""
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

D = 3
ETAS = np.linspace(0.32, 0.36, 9)
LS = [8, 12, 16]
N_SAMPLES = 200

rows = []
t0 = time.time()
for L in LS:
    for eta in ETAS:
        per_dim, any_prob = wrapping_probability(eta, L, D, N_SAMPLES, seed0=1000 + L)
        rows.append({
            "L": L,
            "eta": float(eta),
            "wrap_x": float(per_dim[0]),
            "wrap_y": float(per_dim[1]),
            "wrap_z": float(per_dim[2]),
            "wrap_any": float(any_prob),
        })
        print(f"L={L:2d} eta={eta:.4f} P(any)={any_prob:.3f}")
print(f"耗时 {time.time()-t0:.1f} 秒")

with open(os.path.join(RESULTS, "d3_scan.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=2)

# 用P(any)曲线对每对L找交叉点，再粗略外推
def interp_cross(rows_a, rows_b, key="wrap_any"):
    ea = np.array([r["eta"] for r in rows_a])
    eb = np.array([r["eta"] for r in rows_b])
    pa = np.array([r[key] for r in rows_a])
    pb = np.array([r[key] for r in rows_b])
    diff = pa - pb
    crosses = []
    for i in range(len(diff) - 1):
        if diff[i] * diff[i + 1] < 0:
            # 线性插值
            m = diff[i] / (diff[i] - diff[i + 1])
            crosses.append(float(ea[i] + m * (ea[i + 1] - ea[i])))
    return crosses

by_L = {L: [r for r in rows if r["L"] == L] for L in LS}
crosses = []
for i in range(len(LS) - 1):
    c = interp_cross(by_L[LS[i]], by_L[LS[i + 1]])
    print(f"交叉 L={LS[i]} vs L={LS[i+1]}: {c}")
    crosses.extend(c)

if crosses:
    print(f"交叉点均值 {np.mean(crosses):.5f}")
    print("参考值 0.34189, 偏差", abs(np.mean(crosses) - 0.34189))
