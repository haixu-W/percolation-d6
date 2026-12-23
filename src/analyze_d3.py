"""d=3 复现的严格统计分析：logistic 拟合 + 交叉点 + bootstrap 不确定度。

数据来自 results/d3_scan.json（verify_d3.py 生成，每点 N_SAMPLES=200）。
d=3 不是上临界维度，此处只做代码验证：给出交叉点及其统计误差，
与公认值 0.341889(3) 比较，不声称高精度外推。

输出 results/d3_analysis.json。
"""
import json
import os

import numpy as np
from scipy.optimize import curve_fit, brentq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N_SAMPLES = 200
REF_ETA = 0.341889


def load():
    rows = json.load(open(os.path.join(ROOT, "results", "d3_scan.json"),
                          encoding="utf-8"))
    by_L = {}
    for r in rows:
        by_L.setdefault(r["L"], []).append((r["eta"], r["wrap_any"]))
    for L in by_L:
        by_L[L].sort()
    return by_L


def sigmoid(eta, eta0, w, pmax):
    return pmax / (1.0 + np.exp(-(eta - eta0) / w))


def fit(pts):
    eta = np.array([p[0] for p in pts])
    p = np.array([p[1] for p in pts])
    p0 = [eta[np.argmin(np.abs(p - 0.5))], 0.005, 1.0]
    popt, _ = curve_fit(sigmoid, eta, p, p0=p0,
                        bounds=([0, 1e-6, 0.5], [1, 0.2, 1.0]),
                        sigma=1.0 / np.sqrt(np.full_like(eta, N_SAMPLES)),
                        maxfev=40000)
    return popt


def cross(pa, pb):
    grid = np.linspace(0.31, 0.37, 20001)
    diff = sigmoid(grid, *pa) - sigmoid(grid, *pb)
    roots = []
    for i in range(len(grid) - 1):
        if diff[i] * diff[i + 1] < 0:
            pm = 0.5 * (sigmoid(grid[i], *pa) + sigmoid(grid[i + 1], *pa))
            if 0.1 < pm < 0.95:
                try:
                    roots.append(brentq(
                        lambda e: sigmoid(e, *pa) - sigmoid(e, *pb),
                        grid[i], grid[i + 1]))
                except Exception:
                    pass
    return float(roots[0]) if roots else None


def crossing_stats(by_L):
    Ls = sorted(by_L)
    fits = {L: fit(by_L[L]) for L in Ls}
    crossings = []
    for La, Lb in zip(Ls, Ls[1:]):
        c = cross(fits[La], fits[Lb])
        if c is not None:
            crossings.append({"L_pair": [La, Lb], "eta_star": c})
    return Ls, fits, crossings


def bootstrap(by_L, B=500, seed=7):
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(B):
        resampled = {}
        for L, pts in by_L.items():
            etas = np.array([p[0] for p in pts])
            ps = np.array([p[1] for p in pts])
            k = np.rint(ps * N_SAMPLES).astype(int)
            p_b = rng.beta(k + 1, N_SAMPLES - k + 1)
            resampled[L] = list(zip(etas.tolist(), p_b.tolist()))
        try:
            _, _, cr = crossing_stats(resampled)
            if cr:
                vals.append(float(np.mean([c["eta_star"] for c in cr])))
        except Exception:
            continue
    return np.array(vals)


def main():
    by_L = load()
    Ls, fits, crossings = crossing_stats(by_L)
    print("d=3 logistic 拟合:")
    for L in Ls:
        print(f"  L={L}: eta0={fits[L][0]:.6f}, w={fits[L][1]:.5f}, "
              f"pmax={fits[L][2]:.4f}")
    print("交叉点:")
    for c in crossings:
        print(f"  L={c['L_pair'][0]} vs {c['L_pair'][1]}: "
              f"eta_*={c['eta_star']:.6f}")
    point = float(np.mean([c["eta_star"] for c in crossings])) if crossings else None
    bs = bootstrap(by_L)
    if point is not None and len(bs):
        sigma = float(np.std(bs, ddof=1))
        dev = abs(point - REF_ETA)
        print(f"交叉点均值 eta_c={point:.6f} +/- {sigma:.6f} (bootstrap B={len(bs)})")
        print(f"与公认值 {REF_ETA} 偏差 {dev:.6f} = {dev / sigma:.2f} sigma")
        out = {
            "D": 3, "reference_eta_c": REF_ETA, "n_samples_per_point": N_SAMPLES,
            "fits": {str(L): fits[L].tolist() for L in Ls}, "crossings": crossings,
            "eta_c_crossing_mean": point, "bootstrap_sigma": sigma,
            "bootstrap_B": len(bs), "deviation": dev,
            "deviation_sigma": dev / sigma,
            "reproduced_within_2sigma": bool(dev <= 2 * sigma),
            "note": "d=3 serves as code validation only; no high-precision "
                    "extrapolation is claimed.",
        }
    else:
        out = {"D": 3, "error": "crossing or bootstrap failed",
               "crossings": crossings}
        print("警告: 交叉点或 bootstrap 失败")
    with open(os.path.join(ROOT, "results", "d3_analysis.json"), "w",
              encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print("结果写入 results/d3_analysis.json")


if __name__ == "__main__":
    main()
