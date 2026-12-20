#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
后摇专栏交付前校验器。

用法：
    python scripts/verify_doc.py <文档.html>
    python scripts/verify_doc.py <文档.html> --strict   # 把 WARN 也当失败

检查项：
    1. HTML 标签闭合
    2. 模板占位符是否残留
    3. id 重复
    4. 目录链接与正文锚点一一对应（含孤立锚点）
    5. 目录标注的数量是否与正文实际一致（仅乐队专项）
    6. 每条专辑是否都有「听点 / 必听 / 结论」（仅乐队专项）
    7. 篇幅是否薄于该类型的下限

文档类型从目录标注自动识别：
    「14 节 · 10 张唱片」  → monograph（乐队专项，全套检查）
    「6 卷 · 34 支乐队」   → history（流派通史，跳过专辑检查）
    「8 章 · 22 支乐队」   → survey（盘点榜单，跳过专辑检查）
    识别不出时只做结构性检查，不误报内容问题。

退出码：0 全部通过；1 有 FAIL（--strict 下 WARN 也算）。
仅依赖标准库。
"""

import re
import sys
from html.parser import HTMLParser

VOID = {"br", "img", "meta", "link", "hr", "input", "source", "col",
        "area", "base", "embed", "param", "track", "wbr"}

ALLOW_UNLINKED_IDS = {"toc", "toc-list"}      # 导航自身的 id
ALLOW_UNLINKED_PREFIXES = ("lp-", "b-", "sec-")  # 单条目的索引锚点

MIN_CJK = {"monograph": 8000, "history": 6500, "survey": 4500}


class TagBalance(HTMLParser):
    """检测标签是否成对闭合。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            self.errors.append(
                "第 %d 行 </%s> 没有匹配的开标签（此时栈顶：%s）"
                % (self.getpos()[0], tag, self.stack[-1][0] if self.stack else "空")
            )


def detect_type(meta_text):
    if not meta_text:
        return "unknown"
    if "卷" in meta_text:
        return "history"
    if "支乐队" in meta_text:
        return "survey"
    if "节" in meta_text and ("张专辑" in meta_text or "张唱片" in meta_text):
        return "monograph"
    return "unknown"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    strict = "--strict" in sys.argv
    if not args:
        print("用法: python verify_doc.py <文档.html> [--strict]")
        return 2

    path = args[0]
    try:
        with open(path, encoding="utf-8") as f:
            html = f.read()
    except OSError as e:
        print("[FAIL] 无法读取文件：%s" % e)
        return 1

    fails, warns, oks = [], [], []

    meta = re.search(r'<span class="toc-btn-meta">([^<]+)</span>', html)
    meta_text = meta.group(1).strip() if meta else ""
    doc_type = detect_type(meta_text)
    label = {"monograph": "乐队专项", "history": "流派通史",
             "survey": "盘点榜单", "unknown": "未识别类型"}[doc_type]

    # ---------- 1. 标签闭合 ----------
    parser = TagBalance()
    parser.feed(html)
    if parser.errors:
        fails.append("标签闭合错误 %d 处；首条：%s" % (len(parser.errors), parser.errors[0]))
    elif parser.stack:
        fails.append("未闭合标签：%s" % ", ".join("<%s> 第 %d 行" % t for t in parser.stack))
    else:
        oks.append("标签闭合正常")

    # ---------- 2. 占位符残留 ----------
    left = sorted(set(re.findall(r"\{\{[^}]+\}\}", html)))
    if left:
        fails.append("模板占位符未替换：%s" % "、".join(left[:8]) + ("…" if len(left) > 8 else ""))
    else:
        oks.append("无未替换的占位符")

    # ---------- 3. id 重复 ----------
    ids = re.findall(r'\sid="([^"]+)"', html)
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        fails.append("id 重复：%s" % ", ".join(dup))
    else:
        oks.append("id 无重复（共 %d 个）" % len(ids))

    # ---------- 4. 目录链接 ↔ 锚点 ----------
    hrefs = set(re.findall(r'href="#([^"]+)"', html))
    id_set = set(ids)
    dangling = sorted(hrefs - id_set)
    orphan = sorted(
        i for i in (id_set - hrefs - ALLOW_UNLINKED_IDS)
        if not i.startswith(ALLOW_UNLINKED_PREFIXES)
    )
    if dangling:
        fails.append("目录链接找不到锚点：%s" % ", ".join(dangling))
    if orphan:
        warns.append("有锚点但目录没链接：%s" % ", ".join(orphan))
    if not dangling:
        oks.append("目录 %d 个跳转全部命中锚点" % len(hrefs))

    # ---------- 5. 目录标注 vs 实际数量（仅乐队专项） ----------
    chapters = re.findall(r"<section\b[^>]*\sid=\"([^\"]+)\"[^>]*>", html)
    album_starts = [m.start() for m in re.finditer(r'<article\b[^>]*class="[^"]*\blp\b', html)]
    albums = [html[s:].split("</article>")[0] for s in album_starts]

    if doc_type == "monograph":
        nums = [int(n) for n in re.findall(r"\d+", meta_text)]
        if len(nums) >= 2:
            if nums[0] != len(chapters):
                fails.append("目录标「%s」，正文实际 %d 节" % (meta_text, len(chapters)))
            elif nums[1] != len(albums):
                fails.append("目录标「%s」，正文实际 %d 张专辑条目" % (meta_text, len(albums)))
            else:
                oks.append("目录标注与实际一致：%d 节 / %d 张" % (len(chapters), len(albums)))
        if len(chapters) != len(hrefs):
            warns.append("章节数 %d 与目录链接数 %d 不一致" % (len(chapters), len(hrefs)))
    else:
        oks.append("%s（%s）：跳过专辑级检查" % (label, meta_text or "无标注"))

    # ---------- 6. 专辑条目完整性（仅乐队专项） ----------
    if doc_type == "monograph":
        incomplete, no_pick = [], []
        for idx, body in enumerate(albums, start=1):
            title = re.search(r"<h3[^>]*>([^<]+)</h3>", body)
            name = title.group(1) if title else "#%d" % idx
            missing = [k for k in ("听点", "结论") if k not in body]
            if missing:
                incomplete.append("%s 缺 %s" % (name, "/".join(missing)))
            if "必听" not in body:
                no_pick.append(name)
        if incomplete:
            fails.append("专辑条目不完整：" + "；".join(incomplete))
        if no_pick:
            warns.append("以下条目没有「必听」字段（磁带/合辑可忽略）：" + "、".join(no_pick))
        if albums and not incomplete and not no_pick:
            oks.append("%d 张专辑条目均含「听点 / 必听 / 结论」" % len(albums))

    # ---------- 7. 篇幅 ----------
    cjk = len(re.findall(r"[\u4e00-\u9fff]", re.sub(r"<[^>]+>", "", html)))
    limit = MIN_CJK.get(doc_type)
    if limit is None:
        oks.append("中文正文约 %d 字（未设该类型下限）" % cjk)
    elif cjk < limit:
        warns.append("中文正文约 %d 字，低于%s %d 字下限，可能内容偏薄" % (cjk, label, limit))
    else:
        oks.append("中文正文约 %d 字" % cjk)

    # ---------- 输出 ----------
    for x in oks:
        print("[ OK ] " + x)
    for x in warns:
        print("[WARN] " + x)
    for x in fails:
        print("[FAIL] " + x)

    print("-" * 62)
    print("类型：%s   结果：%d 通过 / %d 警告 / %d 失败"
          % (label, len(oks), len(warns), len(fails)))

    if fails or (strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
