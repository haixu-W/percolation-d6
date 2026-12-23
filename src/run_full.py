"""d=6 完整扫描：可断点续跑、多核并行、结果逐块落盘。

设计：
- 每个 (L, eta, chunk) 为独立任务，完成后写 results/raw/chunk_L{L}_e{E}_c{C}.npz
- 重启时自动跳过已存在 chunk，不会重复计算
- 用 multiprocessing 并行，进程数可由命令行指定
- stats.json 实时记录进度

用法：
    python src/run_full.py --workers 6
    python src/run_full.py --workers 6 --etas 13 --samples-per-point 1500
"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from percolation import sample_once

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "results", "raw")
os.makedirs(RAW, exist_ok=True)

D = 6
L_LIST = [6, 7, 8, 9]
ETA_LO, ETA_HI = 0.0215, 0.0255
CHUNK = 50


def chunk_path(L, ei, ci):
    return os.path.join(RAW, f"chunk_L{L}_e{ei:02d}_c{ci:03d}.npz")


def run_chunk(args):
    L, ei, ci, eta, n_samples, seed0 = args
    path = chunk_path(L, ei, ci)
    if os.path.exists(path):
        return (L, ei, ci, "skip", 0.0)
    t0 = time.time()
    counts = np.zeros(D, dtype=np.int32)
    any_count = 0
    for s in range(n_samples):
        per_dim, _ = sample_once(eta, L, D, seed0 + s)
        counts += per_dim.astype(np.int32)
        any_count += int(np.any(per_dim))
    np.savez_compressed(path, counts=counts, any_count=any_count,
                        n_samples=n_samples, eta=eta, L=L)
    return (L, ei, ci, "done", time.time() - t0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--etas", type=int, default=13)
    ap.add_argument("--samples-per-point", type=int, default=1500)
    args = ap.parse_args()

    etas = np.linspace(ETA_LO, ETA_HI, args.etas)
    tasks = []
    seed_base = 500000
    for L in L_LIST:
        for ei, eta in enumerate(etas):
            n_chunks = int(np.ceil(args.samples_per_point / CHUNK))
            for ci in range(n_chunks):
                n = min(CHUNK, args.samples_per_point - ci * CHUNK)
                tasks.append((L, ei, ci, float(eta), n,
                              seed_base + L * 100000 + ei * 10000 + ci * CHUNK))

    total = len(tasks)
    pending = [t for t in tasks if not os.path.exists(chunk_path(t[0], t[1], t[2]))]
    print(f"总任务 {total}，待算 {len(pending)}，已完成 {total-len(pending)}", flush=True)
    print(f"eta 网格: {np.round(etas,6).tolist()}", flush=True)
    print(f"每点样本数 {args.samples_per_point}，进程数 {args.workers}", flush=True)

    stats_path = os.path.join(ROOT, "results", "stats.json")
    t_start = time.time()
    done = 0
    with Pool(args.workers) as pool:
        for L, ei, ci, status, dt in pool.imap_unordered(run_chunk, pending):
            done += 1
            if status == "done":
                with open(stats_path, "w", encoding="utf-8") as f:
                    json.dump({
                        "done_chunks": total - len(pending) + done,
                        "total_chunks": total,
                        "elapsed_sec": round(time.time() - t_start, 1),
                        "last_L": L,
                        "last_eta_idx": ei,
                        "last_chunk_sec": round(dt, 2),
                    }, f, indent=2)
            if done % 10 == 0 or done == len(pending):
                print(f"进度 {done}/{len(pending)}  耗时 {time.time()-t_start:.0f}s", flush=True)
    print("全部完成，总耗时", round(time.time() - t_start, 1), "秒", flush=True)


if __name__ == "__main__":
    main()
