"""等径超球连续渗流：泊松布尔模型的绕概率判定。

用 scipy.spatial.cKDTree 的 boxsize=L 实现 d 维环面周期边界，
用带权并查集跟踪簇在每个维度上的展开跨度，
当某维度跨度 >= L 时判定该簇在该维度绕环（wrapping）。

约化密度 eta = N * V_ball(r=1/2) / L^d，V_ball(r) = pi^(d/2)/Gamma(d/2+1) * r^d。
两个球重叠当且仅当中心距 < 1（直径）。
"""
from math import gamma, pi

import numpy as np
from scipy.spatial import cKDTree


def ball_volume_unit_radius(d):
    """单位半径 d 维球体积。"""
    return pi ** (d / 2.0) / gamma(d / 2.0 + 1.0)


def eta_to_N(eta, L, d):
    """给定约化密度 eta 与环面边长 L（以直径为单位），返回粒子数。"""
    v_half = ball_volume_unit_radius(d) * (0.5 ** d)
    return int(round(eta * (L ** d) / v_half))


def N_to_eta(N, L, d):
    v_half = ball_volume_unit_radius(d) * (0.5 ** d)
    return N * v_half / (L ** d)


class DSU:
    """带展开坐标跨度的并查集，用于检测环面绕环。

    offset[i] = x_i - x_parent[i]（展开坐标差，可超出环面）。
    find(i) 返回 (root, x_i - x_root)。
    """

    def __init__(self, points, L):
        self.n = len(points)
        self.L = L
        self.d = points.shape[1]
        self.parent = np.arange(self.n)
        self.rank = np.zeros(self.n, dtype=np.int32)
        self.offset = np.zeros((self.n, self.d))
        self.minu = points.copy()
        self.maxu = points.copy()

    def find(self, i):
        # offset[i] = x_i - x_parent[i]
        # 递归向上：x_i - x_root = offset[i] + (x_parent - x_root)
        if self.parent[i] == i:
            return i, np.zeros(self.d)
        root, dparent = self.find(int(self.parent[i]))
        acc = self.offset[i] + dparent
        self.offset[i] = acc
        self.parent[i] = root
        return root, acc

    def union(self, i, j, delta):
        """delta = x_j - x_i 的最小镜像位移（已落在 [-L/2, L/2)^d）。

        返回每个维度上是否因这条键形成了非平凡绕环回路。
        """
        ri, oi = self.find(i)
        rj, oj = self.find(j)
        if ri == rj:
            # 已连通：现有展开位置差 x_j - x_i = oj - oi
            # 若与 delta 相差 L 的整数倍，则形成绕环回路
            loop = (oj - oi) - delta
            windings = np.rint(loop / self.L).astype(int)
            residual = loop - windings * self.L
            return (np.abs(residual) < 1e-8) & (np.abs(windings) > 0)
        # x_i = x_ri + oi ; x_j = x_rj + oj ; x_j = x_i + delta
        # => x_ri - x_rj = oj - oi - delta = w
        w = oj - oi - delta
        if self.rank[ri] < self.rank[rj]:
            self.parent[ri] = rj
            self.offset[ri] = w
            self.minu[rj] = np.minimum(self.minu[rj], self.minu[ri] + w)
            self.maxu[rj] = np.maximum(self.maxu[rj], self.maxu[ri] + w)
        else:
            self.parent[rj] = ri
            self.offset[rj] = -w
            self.minu[ri] = np.minimum(self.minu[ri], self.minu[rj] - w)
            self.maxu[ri] = np.maximum(self.maxu[ri], self.maxu[rj] - w)
            if self.rank[ri] == self.rank[rj]:
                self.rank[ri] += 1
        return np.zeros(self.d, dtype=bool)

    def wraps(self):
        """不再用跨度判定，绕环由 union 的返回值累积。"""
        raise NotImplementedError("使用 sample_once 中累积的 wrap_flags")


def sample_once(eta, L, d, seed):
    """单次采样，返回每个维度是否出现绕环簇。"""
    rng = np.random.default_rng(seed)
    N = eta_to_N(eta, L, d)
    points = rng.random((N, d)) * L
    tree = cKDTree(points, boxsize=L)
    pairs = tree.query_pairs(r=1.0, output_type="ndarray")
    dsu = DSU(points, L)
    wrap_flags = np.zeros(d, dtype=bool)
    if len(pairs):
        pi_ = points[pairs[:, 0]]
        pj_ = points[pairs[:, 1]]
        delta = pj_ - pi_
        delta -= L * np.round(delta / L)
        for k in range(len(pairs)):
            flags = dsu.union(int(pairs[k, 0]), int(pairs[k, 1]), delta[k])
            wrap_flags |= flags
    return wrap_flags, N


def wrapping_probability(eta, L, d, n_samples, seed0=0):
    """估计绕概率：返回 (每个维度独立绕环概率, 任一维度绕环概率)。"""
    counts = np.zeros(d, dtype=np.int64)
    any_count = 0
    for s in range(n_samples):
        per_dim, _ = sample_once(eta, L, d, seed0 + s)
        counts += per_dim.astype(np.int64)
        any_count += int(np.any(per_dim))
    per_dim_prob = counts / n_samples
    any_prob = any_count / n_samples
    return per_dim_prob, any_prob
