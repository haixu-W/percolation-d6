"""把真实仓库 URL 填入 manuscript/main.md 的两处占位符。

用法：python src/set_repo_url.py https://github.com/<owner>/<repo>
仅替换 [[PLACEHOLDER: ... repository URL ...]] 形态的占位符，不动任何数字或结果。
若 URL 为空或格式不对，报错退出，不写文件。
"""
import re
import sys

ROOT = __file__.rsplit("\\", 2)[0] if "\\" in __file__ else __file__.rsplit("/", 2)[0]
MANU = ROOT + "/manuscript/main.md"

PATTERNS = [
    r"\[\[PLACEHOLDER: add repository URL before submission\.\]\]",
    r"\[\[PLACEHOLDER: repository URL\]\]",
]


def main():
    if len(sys.argv) != 2 or not re.match(r"^https?://\S+$", sys.argv[1]):
        raise SystemExit("用法: python src/set_repo_url.py https://github.com/<owner>/<repo>")
    url = sys.argv[1].rstrip(".")
    text = open(MANU, encoding="utf-8").read()
    n = 0
    for pat in PATTERNS:
        text, k = re.subn(pat, url, text)
        n += k
    if n == 0:
        raise SystemExit("未找到仓库 URL 占位符（可能已填过）")
    open(MANU, "w", encoding="utf-8").write(text)
    print("已填入仓库 URL: %s" % url)
    print("替换占位符 %d 处" % n)
    print("稿件剩余占位符 %d 处" % text.count("[[PLACEHOLDER"))


if __name__ == "__main__":
    main()
