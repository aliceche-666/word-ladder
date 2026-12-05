#!/usr/bin/env python3
"""把数据注入模板，生成单文件 HTML（数据内联，无需联网即可双击打开）。

用法：
    python3 build.py
产物：
    index.html（单文件页面，Cloudflare Pages / 任意静态托管根路径直接可访问）
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent  # 产物写到 web/ 根目录


def clean(s: str) -> str:
    """压掉多余空白（例句里曾出现多个连续空格）。"""
    return re.sub(r"\s{2,}", " ", s or "").strip()


def main() -> None:
    data = json.loads((ROOT / "words_final.json").read_text(encoding="utf-8"))

    # 词条压缩成数组，减小体积：[词形, 英音, 美音, 词性, 中文, 英文释义, 例句, 例句中文, 搭配[], 册索引, 年级]
    rows = [
        [
            w["w"], w["uk"], w["us"], w["pos"],
            clean(w["cn"]), clean(w["en"]), clean(w["ex"]), clean(w["exc"]),
            [clean(x) for x in w["p"]], w["b"], w["r"],
        ]
        for w in data["words"]
    ]
    books = [
        {"stage": b["stage"], "grade": b["grade"], "book": b["book"]}
        for b in data["books"]
    ]

    payload = json.dumps(
        {"books": books, "words": rows},
        ensure_ascii=False,
        separators=(",", ":"),
    )

    template = (ROOT / "app.html").read_text(encoding="utf-8")
    if "__DATA__" not in template:
        raise SystemExit("模板里找不到 __DATA__ 占位符")

    out = template.replace("__DATA__", payload)
    (OUT / "index.html").write_text(out, encoding="utf-8")
    print(f"built index.html: {len(rows)} words, {len(out)/1024:.0f} KB")


if __name__ == "__main__":
    main()
