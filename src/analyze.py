"""d=6 渗流阈值分析：双估计量交叉法 + bootstrap 不确定度。

估计量 A：P_any(eta, L) = 至少一个方向绕环的概率
估计量 B：P_dim(eta, L) = 平均每方向绕环概率 = sum(counts)/(d*n)

两者各自：对每条 L 拟合 logistic -> 相邻 L 交叉点 -> eta_*(L_eff)=eta_c+a*L_eff^(-2) 外推
d=6 是上临界维度，nu=1/2。要求两估计量在 3 合并 sigma 内一致。

输出 results/analysis.json 与 figs/d6_wrapping.png, figs/d6_extrapolation.png
可在数据未跑完时运行（会打印覆盖情况）。
"""
import glob
import json
import os
import re

import numpy as np
from scipy.optimize import curve_fit, brentq

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "results", "raw")
FIG = os.path.join(ROOT, "figs")
os.makedirs(FIG, exist_ok=True)
D = 6


def load_chunks():
    """返回 {(L, round(eta,8)): {'any':x,'n':n,'dim':x}}。"""
    data = {}
    pat = re.compile(r"chunk_L(\d+)_e(\d+)_c(\d+)\.npz$")
    for p in sorted(glob.glob(os.path.join(RAW, "*.npz"))):
        m = pat.search(os.path.basename(p))
        if not m:
            continue
        L = int(m.group(1))
        d = np.load(p)
        eta = round(float(d["eta"]), 8)
        rec = data.setdefault((L, eta), {"any": 0, "n": 0, "dim": 0.0})
        rec["any"] += int(d["any_count"])
        rec["n"] += int(d["n_samples"])
        rec["dim"] += float(np.sum(d["counts"])) / D
    return data


def prob(rec, estimator):
    if estimator == "any":
        return rec["any"] / rec["n"]
    return rec["dim"] / rec["n"]


def sigmoid(eta, eta0, w, pmax):
    return pmax / (1.0 + np.exp(-(eta - eta0) / w))


def fit_curves(data, estimator):
    """对每条 L 拟合 logistic，返回 popt 与原始数据。"""
    by_L = {}
    for (L, eta), rec in data.items():
        by_L.setdefault(L, []).append((eta, prob(rec, estimator), rec["n"]))
    fits = {}
    for L, pts in sorted(by_L.items()):
        pts.sort()
        eta = np.array([p[0] for p in pts])
        p = np.array([p[1] for p in pts])
        n = np.array([p[2] for p in pts])
        p0 = [eta[np.argmin(np.abs(p - 0.5))], 5e-4, 1.0]
        try:
            popt, _ = curve_fit(
                sigmoid, eta, p, p0=p0,
                bounds=([0, 1e-7, 0.5], [1, 1e-1, 1.0]),
                sigma=1.0 / np.sqrt(np.maximum(n, 1)),
                maxfev=40000)
            fits[L] = {"popt": popt.tolist(), "eta": eta.tolist(),
                       "p": p.tolist(), "n": n.tolist()}
        except Exception as e:
            print(f"  [{estimator}] L={L} 拟合失败: {e}")
    return fits


def crossing(fit_a, fit_b):
    """两条 logistic 曲线的交叉点。只在两条曲线都处于转变区
    (0.1 < P < 0.9) 的区间内找根, 避开尾部因 pmax 差异产生的假交叉。"""
    a = np.array(fit_a["popt"])
    b = np.array(fit_b["popt"])
    lo = min(a[0], b[0]) - 6 * max(a[1], b[1])
    hi = max(a[0], b[0]) + 6 * max(a[1], b[1])
    grid = np.linspace(lo, hi, 40001)
    pa = sigmoid(grid, *a)
    pb = sigmoid(grid, *b)
    diff = pa - pb
    # 收集所有符号变化区间, 用 brentq 精确求根
    roots = []
    for i in range(len(grid) - 1):
        if diff[i] == 0:
            roots.append(grid[i])
        elif diff[i] * diff[i + 1] < 0:
            pm = 0.5 * (pa[i] + pb[i] + pa[i + 1] + pb[i + 1])
            if 0.08 < pm / max(a[2], b[2]) < 0.92:
                try:
                    roots.append(brentq(lambda e: sigmoid(e, *a) - sigmoid(e, *b),
                                        grid[i], grid[i + 1]))
                except Exception:
                    pass
    if roots:
        return float(roots[0])
    # 若柜限内无符号变化(曲线几乎重合), 用两条曲线半高点的均值作为交叉估计
    return float(0.5 * (a[0] + b[0]))


def extrapolate(crossings):
    """crossings: [(L_eff, eta_cross)] -> eta_c + a*L_eff^(-2)。"""
    if len(crossings) < 2:
        return None
    x = np.array([c[0] for c in crossings])
    y = np.array([c[1] for c in crossings])
    inv2 = x ** (-2)
    A = np.vstack([np.ones_like(inv2), inv2]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ coef
    return {"eta_c": float(coef[0]), "a": float(coef[1]),
            "resid": resid.tolist(),
            "rms": float(np.sqrt(np.mean(resid ** 2)))}


def estimate(data, estimator):
    fits = fit_curves(data, estimator)
    crossings = []
    Ls = sorted(fits)
    for La, Lb in zip(Ls, Ls[1:]):
        x = crossing(fits[La], fits[Lb])
        if x is None:
            continue
        L_eff = 2.0 / (1.0 / La + 1.0 / Lb)
        crossings.append([L_eff, x])
    extrap = extrapolate(crossings)
    return {"fits": fits, "crossings": crossings, "extrap": extrap}


def bootstrap(data, estimator, B=200, seed=0):
    """参数化 bootstrap：p ~ Beta(k+1, n-k+1) 重采样，重跑整套流程。"""
    rng = np.random.default_rng(seed)
    keys = list(data.keys())
    vals = []
    for _ in range(B):
        d2 = {}
        for k in keys:
            rec = data[k]
            p = prob(rec, estimator)
            r = dict(rec)
            if estimator == "any":
                p_b = rng.beta(rec["any"] + 1, rec["n"] - rec["any"] + 1)
                r["any"] = int(round(p_b * rec["n"]))
            else:
                # P_dim 用二项比例重采样: 有效成功数 = sum(counts) 的均值
                k_dim = int(round(rec["dim"]))
                p_b = rng.beta(k_dim + 1, rec["n"] - k_dim + 1) \
                    if k_dim < rec["n"] else 0.999
                r["dim"] = p_b * rec["n"]
            d2[k] = r
        e = estimate(d2, estimator)
        if e["extrap"]:
            vals.append(e["extrap"]["eta_c"])
    if not vals:
        return None
    return {"mean": float(np.mean(vals)), "std": float(np.std(vals, ddof=1)),
            "n": len(vals), "samples": [float(v) for v in vals]}


def main():
    data = load_chunks()
    Ls = sorted({k[0] for k in data})
    etas = sorted({k[1] for k in data})
    print(f"读取到 {len(data)} 个 (L,eta) 单元, L={Ls}, eta 点数={len(etas)}")
    for L in Ls:
        n_tot = sum(v["n"] for (ll, _), v in data.items() if ll == L)
        print(f"  L={L}: 总样本 {n_tot:,}")
    if len(Ls) < 2:
        print("尺寸不足, 无法交叉分析, 退出。")
        return

    result = {"L_list": Ls, "n_eta": len(etas), "eta_min": etas[0],
              "eta_max": etas[-1], "D": D, "estimators": {}}

    for est in ("any", "dim"):
        print(f"\n=== 估计量 {est} ===")
        e = estimate(data, est)
        print("  交叉点:")
        for L_eff, x in e["crossings"]:
            print(f"    L_eff={L_eff:.3f}  eta_*={x:.6f}")
        if e["extrap"]:
            ex = e["extrap"]
            print(f"  外推 eta_c={ex['eta_c']:.6f}, a={ex['a']:.3f}, "
                  f"rms={ex['rms']:.2e}")
        bs = bootstrap(data, est, B=200, seed=42)
        if bs:
            print(f"  bootstrap: eta_c={bs['mean']:.6f} +/- {bs['std']:.2e} "
                  f"(B={bs['n']})")
        result["estimators"][est] = {
            "fits": e["fits"], "crossings": e["crossings"],
            "extrap": e["extrap"], "bootstrap": bs}

    # 两估计量一致性
    ea = result["estimators"]["any"].get("extrap")
    eb = result["estimators"]["dim"].get("extrap")
    ba = result["estimators"]["any"].get("bootstrap")
    bb = result["estimators"]["dim"].get("bootstrap")
    consistency = None
    if ea and eb and ba and bb:
        diff = abs(ea["eta_c"] - eb["eta_c"])
        sig = np.sqrt(ba["std"] ** 2 + bb["std"] ** 2)
        consistency = {"diff": float(diff), "combined_sigma": float(sig),
                       "n_sigma": float(diff / sig) if sig > 0 else None,
                       "pass_3sigma": bool(diff <= 3 * sig)}
        print(f"\n两估计量一致性: 差 {diff:.2e}, 合并 sigma {sig:.2e}, "
              f"{consistency['n_sigma']:.2f} sigma, "
              f"3sigma 通过={consistency['pass_3sigma']}")
    result["consistency"] = consistency
    result["reference_TJ2012"] = {"eta_c": 0.02339, "sigma": 5e-4}
    result["reference_D3"] = {"eta_c": 0.341889, "sigma": 3e-6}

    with open(os.path.join(ROOT, "results", "analysis.json"), "w",
              encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("\n结果写入 results/analysis.json")

    # 图 1: 绕概率曲线
    plt.figure(figsize=(7, 5))
    fits_any = result["estimators"]["any"]["fits"]
    colors = plt.cm.viridis(np.linspace(0, 0.85, max(len(fits_any), 1)))
    for (L, col) in zip(sorted(fits_any), colors):
        ft = fits_any[L]
        eta = np.array(ft["eta"])
        grid = np.linspace(eta.min(), eta.max(), 300)
        plt.scatter(eta, np.array(ft["p"]), color=col, s=10, zorder=3)
        plt.plot(grid, sigmoid(grid, *ft["popt"]), color=col, lw=1.4,
                 label=f"L={L}")
    plt.axvline(0.02339, color="gray", ls="--", lw=1, label="TJ2012 0.02339")
    plt.xlabel(r"$\eta$")
    plt.ylabel(r"$P_{\rm any}$")
    plt.title("d=6 wrapping probability (any direction)")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, "d6_wrapping.png"), dpi=180)
    plt.close()

    # 图 2: 外推
    plt.figure(figsize=(6, 5))
    for est, marker in (("any", "o"), ("dim", "s")):
        cr = result["estimators"][est]["crossings"]
        if not cr:
            continue
        x = np.array([c[0] for c in cr]) ** (-2)
        y = np.array([c[1] for c in cr])
        plt.scatter(x, y, marker=marker, s=40, label=f"{est} crossings")
        ex = result["estimators"][est]["extrap"]
        if ex:
            xs = np.linspace(0, x.max() * 1.15, 100)
            plt.plot(xs, ex["eta_c"] + ex["a"] * xs, lw=1.3,
                     label=f"{est}: eta_c={ex['eta_c']:.5f}")
    plt.axhline(0.02339, color="gray", ls="--", lw=1)
    plt.xlabel(r"$L_{\rm eff}^{-2}$")
    plt.ylabel(r"$\eta_*$ (crossing)")
    plt.title("d=6 finite-size extrapolation")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, "d6_extrapolation.png"), dpi=180)
    plt.close()
    print("图件: figs/d6_wrapping.png, figs/d6_extrapolation.png")


if __name__ == "__main__":
    main()
