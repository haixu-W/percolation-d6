"""查看 d=6 完整扫描的实时进度与剩余时间估计。

用法: python src/progress.py
"""
import glob
import json
import os
import re
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "results", "raw")
STATS = os.path.join(ROOT, "results", "stats.json")
TOTAL = 1560
ETA_PER_L = 13


def main():
    files = glob.glob(os.path.join(RAW, "*.npz"))
    by_L = {}
    for p in files:
        m = re.search(r"chunk_L(\d+)_e(\d+)_c(\d+)", os.path.basename(p))
        if m:
            by_L.setdefault(int(m.group(1)), set()).add(int(m.group(2)))

    done = len(files)
    pct = 100.0 * done / TOTAL
    print(f"进度: {done}/{TOTAL} chunk ({pct:.1f}%)")
    print("各尺寸 eta 覆盖:")
    for L in sorted(by_L):
        print(f"  L={L}: {len(by_L[L])}/{ETA_PER_L} eta 点")

    if os.path.exists(STATS):
        s = json.load(open(STATS, encoding="utf-8"))
        elapsed = s.get("elapsed_sec", 0)
        last_dt = s.get("last_chunk_sec", 0)
        # 各尺寸每 chunk 的实测耗时不同, 用已落盘文件的更新时间估速率
        avg = elapsed / done if done else 0
        remain = TOTAL - done
        eta_sec = remain * avg
        print(f"\n已耗时: {elapsed/3600:.2f} 小时")
        print(f"平均每 chunk: {avg:.1f} 秒")
        print(f"最近 chunk: {last_dt:.1f} 秒 (L={s.get('last_L')})")
        print(f"按当前速率剩余: {eta_sec/3600:.1f} 小时")
        print("注: 后段 L=8/9 单 chunk 更慢, 实际剩余时间可能更长。")

    # 判断是否可以做交叉分析
    ready = [L for L, es in by_L.items() if len(es) >= 2]
    if len(ready) >= 2:
        print(f"\n尺寸 {sorted(ready)} 已有 >=2 个 eta 点, 可尝试 python src/analyze.py")
    else:
        print("\n尚不足 2 个尺寸做交叉, 继续等待。")


if __name__ == "__main__":
    main()
