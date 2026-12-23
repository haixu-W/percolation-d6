"""守护脚本：监控扫描跑满后自动执行分析链路。

- 轮询 results/raw 下 chunk 数，达到 1560 即触发。
- 依次：备份原稿 -> analyze.py -> fill_manuscript.py。
- 全部输出写入 results/finalize.log（含填稿核对清单）。
- 不做任何对外动作（不发邮件、不发布、不投稿）。
"""
import os
import shutil
import subprocess
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "results", "raw")
PY = r"D:\DL\miniconda3\python.exe"
TOTAL = 1560
LOG = os.path.join(ROOT, "results", "finalize.log")


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("[%s] %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))


def count():
    return len([f for f in os.listdir(RAW) if f.startswith("chunk_") and f.endswith(".npz")])


def run(script, env):
    path = os.path.join(ROOT, "src", script)
    p = subprocess.run(
        [PY, path], cwd=ROOT, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace",
    )
    log("%s 退出码=%d\n%s" % (script, p.returncode, p.stdout[-8000:]))
    return p.returncode


log("=== finalize 守护启动 ===")
n = count()
log("初始 chunk=%d/%d" % (n, TOTAL))
while n < TOTAL:
    time.sleep(60)
    new = count()
    if new != n:
        log("chunk=%d/%d" % (new, TOTAL))
        n = new

log("扫描已跑满，开始分析链路")

manu = os.path.join(ROOT, "manuscript", "main.md")
bak = manu + ".bak_before_fill"
if os.path.exists(manu) and not os.path.exists(bak):
    shutil.copy2(manu, bak)
    log("已备份 manuscript/main.md -> main.md.bak_before_fill")

env = dict(os.environ)
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    env[k] = "1"

run("analyze.py", env)
run("fill_manuscript.py", env)
log("=== finalize 守护完成 ===")
