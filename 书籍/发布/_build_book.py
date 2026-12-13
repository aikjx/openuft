#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《统一场论全书》合订本构建器（2026-12-13）

职责：把 `v1_正文/` 的 94 章正文按编序装订成单一文件阅读版。

装订只做四件事，**不改正文一个字**：
  1. 标题降级：`# 第N章` → `## 第N章`，章内 `##` → `###`（代码块内的 `#` 不动）；
  2. 链接重定向：章内相对链接按输出文件所在目录 `发布/` 重新计算，指向原文件；
  3. 生成总目录：按磁盘实扫结果生成（不引用历史目录文件，避免口径漂移）；
  4. 生成总账：章号连续性、链接解析结果、字数公式数、零改字校验。

零改字校验：对每一章，把「源行」与「合订段行」同时做归一（去掉行首 `#`、把链接目标替换为占位符）后逐行比对，必须完全相同；否则退出码 1。

幂等：输出不含时间戳，确定性排序；`--check` 只比对不写盘，用于门禁。

用法：
  python 书籍/发布/_build_book.py            # 生成/覆盖
  python 书籍/发布/_build_book.py --check    # 仅校验是否与磁盘一致
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # openuft/书籍
SRC = os.path.join(ROOT, "v1_正文")
OUT = os.path.join(ROOT, "发布")

BOOK_MD = os.path.join(OUT, "统一场论全书_v2_2026-12-13.md")
LEDGER_JSON = os.path.join(OUT, "_合订本总账.json")
LEDGER_MD = os.path.join(OUT, "_合订本总账.md")

BOOK_NAME = "统一场论全书"
VERSION = "v2.0 合订本"
DATE = "2026-12-13"

CN = {c: i for i, c in enumerate("零一二三四五六七八九", 0)}
CN["十"] = 10


def cn_to_int(s):
    """解析一~二十的汉数字。"""
    if s in ("十",):
        return 10
    if s.startswith("十"):
        return 10 + CN.get(s[1:], 0)
    if "十" in s:
        a, b = s.split("十", 1)
        return CN.get(a, 0) * 10 + (CN.get(b, 0) if b else 0)
    return CN.get(s, 0)


def cjk_count(text):
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def int_to_cn(n):
    d = "零一二三四五六七八九"
    if n < 10:
        return d[n]
    if n < 20:
        return "十" + (d[n % 10] if n % 10 else "")
    return d[n // 10] + "十" + (d[n % 10] if n % 10 else "")


def check_book_links(book):
    """对成品文件实扫链接：相对目标必须能从 `发布/` 解析到真实文件。"""
    missing = []
    for m in LINK_RE.finditer(book):
        target, _ = split_target(m.group(1))
        if not target or target.startswith(("http://", "https://", "mailto:", "#", "data:")):
            continue
        path = target.split("#", 1)[0]
        if not path:
            continue
        if not os.path.exists(os.path.normpath(os.path.join(OUT, path))):
            missing.append(target)
    return missing


def formula_counts(text):
    disp = text.count("$$") // 2
    inline = len(re.findall(r"(?<!\$)\$[^$\n]{1,200}\$(?!\$)", text))
    return disp, inline


LINK_RE = re.compile(r"\]\(([^)\n]*)\)")


def split_target(raw):
    """拆出链接目标与可能的标题部分：`path "title"`。"""
    raw = raw.strip()
    if not raw:
        return "", ""
    if raw.startswith("<"):
        end = raw.find(">")
        if end > 0:
            return raw[1:end], raw[end + 1:]
    parts = raw.split(None, 1)
    return parts[0], ((" " + parts[1]) if len(parts) > 1 else "")


def rewrite_links(line, base_dir, stats):
    """把行内相对链接重定向到相对 `OUT` 的路径；解析不到的原样保留并登记。"""
    out = []
    pos = 0
    for m in LINK_RE.finditer(line):
        out.append(line[pos:m.start()])
        target, tail = split_target(m.group(1))
        new = target
        if target and not target.startswith(("http://", "https://", "mailto:", "#", "data:")):
            path, anchor = target, ""
            if "#" in target:
                path, anchor = target.split("#", 1)
                anchor = "#" + anchor
            if path:
                cand = os.path.normpath(os.path.join(base_dir, path))
                if os.path.exists(cand):
                    new = os.path.relpath(cand, OUT).replace("\\", "/") + anchor
                    if new != target:
                        stats["link_rewrites"] += 1
                else:
                    stats["unresolved_links"].append(
                        {"from": os.path.relpath(base_dir, ROOT).replace("\\", "/"),
                         "target": target}
                    )
        out.append("](" + (new + tail if tail else new) + ")")
        pos = m.end()
    out.append(line[pos:])
    return "".join(out)


def transform_body(text, base_dir, stats):
    """降级标题 + 重定向链接；返回 (行列表, 是否丢弃了原标题行)。"""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    dropped = False
    if lines and re.match(r"^#\s+\S", lines[0]):
        lines.pop(0)
        dropped = True
    while lines and not lines[-1].strip():
        lines.pop()
    fence = None
    out = []
    for ln in lines:
        stripped = ln.lstrip()
        if fence is None and (stripped.startswith("```") or stripped.startswith("~~~")):
            fence = stripped[:3]
            out.append(ln)
            continue
        if fence is not None:
            if stripped.startswith(fence):
                fence = None
            out.append(ln)
            continue
        if re.match(r"^#{1,6}\s+\S", ln):
            ln = "#" + ln
            stats["headings_demoted"] += 1
        out.append(rewrite_links(ln, base_dir, stats))
    return out, dropped


def norm_line(s):
    """归一：去掉行首标题标记、把链接目标替换为占位符，用于零改字比对。"""
    s = re.sub(r"^#{1,6}\s+", "", s)
    s = re.sub(r"\]\([^)\n]*\)", "](L)", s)
    return s.rstrip()


def collect():
    """按编序收集章节与附篇。"""
    parts = []
    for name in os.listdir(SRC):
        d = os.path.join(SRC, name)
        if not os.path.isdir(d):
            continue
        if name.startswith("前言与导论"):
            key, title, kind = (0, 0), "前言与导论", "front"
        elif name.startswith("结语与附录"):
            key, title, kind = (99, 0), "结语与附录", "back"
        else:
            m = re.match(r"^第([一二三四五六七八九十]+)编_(.+)$", name)
            if not m:
                continue
            key, title, kind = (cn_to_int(m.group(1)), 0), "第%s编 %s" % (
                m.group(1), m.group(2).replace("_", " · ")), "body"
        parts.append({"key": key, "dir": name, "path": d, "title": title, "kind": kind,
                      "chapters": [], "supps": []})
    parts.sort(key=lambda p: p["key"])

    for p in parts:
        files = [f for f in os.listdir(p["path"]) if f.endswith(".md") and f != "_章节账本.md"]
        chapters, supps = [], []
        for f in files:
            m = re.match(r"^第(\d+)章_(.+)\.md$", f)
            if m:
                chapters.append({"no": int(m.group(1)), "title": m.group(2), "file": f,
                                 "path": os.path.join(p["path"], f)})
            else:
                supps.append({"no": None, "title": os.path.splitext(f)[0].replace("_", " "),
                              "file": f, "path": os.path.join(p["path"], f)})
        chapters.sort(key=lambda c: c["no"])
        p["chapters"] = chapters
        if p["kind"] == "front":
            order = {"前言.md": 0, "导论.md": 1}
            supps.sort(key=lambda s: order.get(s["file"], 9))
        elif p["kind"] == "back":
            supps.sort(key=lambda s: (0 if s["file"].startswith("结语") else 1, s["file"]))
        else:
            supps.sort(key=lambda s: s["file"])
        p["supps"] = supps
    return parts


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def build():
    parts = collect()
    stats = {"link_rewrites": 0, "unresolved_links": [], "headings_demoted": 0,
             "integrated": 0, "chars": 0, "cjk": 0, "disp": 0, "inline": 0,
             "mismatches": [], "toc_missing": []}

    body_blocks = []
    toc_rows = []
    for p in parts:
        seg = ["", "# " + p["title"], ""]
        toc_rows.append(("part", p["title"], "", ""))
        for ch in p["chapters"] + p["supps"]:
            text = read_text(ch["path"])
            lines, dropped = transform_body(text, os.path.dirname(ch["path"]), stats)
            if ch["no"] is not None:
                head = "## 第%d章 %s" % (ch["no"], ch["title"])
                label = "第%d章" % ch["no"]
            elif p["kind"] in ("front", "back"):
                head = "## %s" % ch["title"]
                label = ch["title"].split(" ")[0]
            else:
                head = "## 附篇 · %s" % ch["title"]
                label = "附篇"
            seg.append(head)
            seg.append("")
            seg.extend(lines)
            seg.append("")

            joined = "\n".join(lines)
            cjk = cjk_count(joined)
            disp, inline = formula_counts(joined)
            stats["chars"] += len(joined)
            stats["cjk"] += cjk
            stats["disp"] += disp
            stats["inline"] += inline
            stats["integrated"] += 1

            # 零改字校验：源（同规则去首标题/去首尾空行）vs 合订段，逐行归一比对
            raw = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
            while raw and not raw[0].strip():
                raw.pop(0)
            if raw and re.match(r"^#\s+\S", raw[0]):
                raw.pop(0)
            while raw and not raw[-1].strip():
                raw.pop()
            exp = [norm_line(x) for x in raw]
            got = [norm_line(x) for x in lines]
            if exp != got:
                for i in range(min(len(exp), len(got))):
                    if exp[i] != got[i]:
                        stats["mismatches"].append(
                            {"file": os.path.relpath(ch["path"], ROOT).replace("\\", "/"),
                             "line": i + 1, "src": exp[i][:120], "out": got[i][:120]})
                        break
                else:
                    stats["mismatches"].append(
                        {"file": os.path.relpath(ch["path"], ROOT).replace("\\", "/"),
                         "line": min(len(exp), len(got)) + 1,
                         "src": "len=%d" % len(exp), "out": "len=%d" % len(got)})

            toc_rows.append(("ch", label, ch["title"], ch["path"]))
        body_blocks.extend(seg)

    chapters = [c for p in parts for c in p["chapters"]]
    for kind, label, title, target in toc_rows:
        if kind == "ch" and not os.path.isfile(target):
            stats["toc_missing"].append(os.path.relpath(target, ROOT).replace("\\", "/"))
    n_parts = len([p for p in parts if p["kind"] == "body"])
    n_appendix = len([s for p in parts if p["kind"] == "back" for s in p["supps"]
                      if s["file"].startswith("附录")])

    front = []
    front.append("# " + BOOK_NAME)
    front.append("")
    front.append("> **%s编 · %s章 · %s附录**（本行数字由构建器实扫校验）｜%s｜%s"
                 % (int_to_cn(n_parts), int_to_cn(len(chapters)), int_to_cn(n_appendix), VERSION, DATE))
    front.append(">")
    front.append("> 本书把 `openuft/书籍/v1_正文/` 的正文按编序装订成**单一文件阅读版**。"
                 "装订只做排版三件事：标题降级、链接重定向、目录生成；**不改正文一个字**"
                 "（零改字由构建器逐行归一比对，见总账）。")
    front.append("")
    front.append("## 读数基准（先于一切结论）")
    front.append("")
    front.append("| 项 | 读数 | 含义 |")
    front.append("|---|---|---|")
    front.append("| UFT-1..6 达成度 | **`0/6`** | 六条判据（数学自洽／引力统一／常数派生／观测复现／可证伪预言／外部验证）无一条整体成立 |")
    front.append("| 体系 validated | **`0/22`** | 22 个编号体系中零个进入 `validated` |")
    front.append("| UFT-3 | **`0`** | 耦合绝对标度未被锁定 |")
    front.append("| L3 | **`0`** | 完整第一性推导闭环数量 |")
    front.append("| validated | **`0`** | 同上，全库计数 |")
    front.append("| 含引力四力正确方程 | **0 条** | 同时覆盖引力与另三力且量纲/符号自洽的方程 |")
    front.append("| 层级跃迁 | **`L3↛L4`** | L3 到 L4 的跃迁未被证明 |")
    front.append("")
    front.append("**口径差异（必须知道）**：正文成稿于 2026-09～10，部分章节（共 45 个文件）"
                 "保留当时的「联盟层 UFT 达成度 2/6」表述；2026-10-08 起的独立审计链（至 r482）"
                 "按更严口径给出 `0/6`。两处并存时**以现行审计链为准**；正文历史表述不改，"
                 "以保留可追溯性，差异在此集中声明。")
    front.append("")
    front.append("**本书性质**：不是「统一场论已成立」的证明，而是**多候选 + 可复算审计**的治理型专著。"
                 "收录 ≠ 背书；数学自洽 ≠ 物理成立；目录完整、脚本可跑、公式漂亮，都不构成理论成立。")
    front.append("")
    front.append("## 怎么读")
    front.append("")
    front.append("1. **先读判据，再读候选**：第 55 章（什么叫实现了统一场论）、第 59–61 章（达成度总账与判据校准）"
                 "是全书标尺；任何候选章节的结论都放在这把尺上读。")
    front.append("2. **想看清「哪里断了」**：第十二编（动力学本征值路线）、第十四编（OPEN-7 正面攻关）、"
                 "第十五编（能力边界白皮书）、第十六编（内部群统一建设与封板）连成一条 no-go → 出路的链。")
    front.append("3. **想看标准物理主干**：第十三编（四力本源谱系）以 `[A]` 标准物理为骨架，"
                 "候选映射一律标 `[B]/[C]`，是全书中物理上最可靠的部分。")
    front.append("4. **只想读一册**：`03_宇宙的本源_统一场论全书/`（十篇三十七章）与 "
                 "`05_全维全链路总账/`（总账体例）是两部可独立成立的单册；本合订本是它们的母集与延伸。")
    front.append("")
    front.append("## 标签约定")
    front.append("")
    front.append("- 诚实分级：**H**（自洽无硬冲突）／**O**（欠定、缺独立约束）／**C**（已登记 falsified）／**U**（未立项占位）；"
                 "全库当前 **C6 · O10 · H2 · U4**。")
    front.append("- 证据等级：`[A]` 标准物理／`[B]` 候选映射／`[C]` 待定或类比；"
                 "身份标签 `[已证]/[标准]/[OPEN]/[已排除]/[账本]`。")
    front.append("- 每章开头三行是固定元数据：**整合体系 / 诚实分级 / 关键事实**。")
    front.append("")
    front.append("## 章号与编序（读目录前必看）")
    front.append("")
    front.append("- 全书按**编**装订（一→十八），编内章号严格递增；章号集合 **1–94 完整无缺**（构建器核验）。")
    front.append("- **跨编有两处历史交叉**：第 80、81 章收在**第十三编**，而第 76–79 章在**第十四编**；"
                 "第 86 章单独成**第十七编**，而第 87–90 章在**第十六编**。补章随所属编而非按号插入，是本库既定结构。")
    front.append("- 因此按页序通读时章号会**回跳两次**；按编读不受影响。引用时请同时给编名与章号。")
    front.append("")
    front.append("## 总目录")
    front.append("")
    front.append("| 编 / 章 | 标题 | 返回原文 |")
    front.append("|---|---|---|")
    for kind, label, title, target in toc_rows:
        if kind == "part":
            front.append("| **%s** | | |" % label)
        elif label == title:
            front.append("| %s | | [打开](%s) |" % (
                label, os.path.relpath(target, OUT).replace("\\", "/")))
        else:
            front.append("| %s | %s | [打开](%s) |" % (
                label, title, os.path.relpath(target, OUT).replace("\\", "/")))
    front.append("")

    tail = []
    tail.append("")
    tail.append("# 卷末 · 版本、校验与复现")
    tail.append("")
    tail.append("## 本次装订做了什么")
    tail.append("")
    tail.append("| 动作 | 数量 |")
    tail.append("|---|---|")
    tail.append("| 并入正文单元（章 + 附篇 + 前言/导论/结语/附录） | %d |" % stats["integrated"])
    tail.append("| 标题降级 | %d 处 |" % stats["headings_demoted"])
    tail.append("| 链接重定向 | %d 条 |" % stats["link_rewrites"])
    tail.append("| 未能解析的链接 | %d 条（见总账） |" % len(stats["unresolved_links"]))
    tail.append("| 零改字校验不一致 | %d 处 |" % len(stats["mismatches"]))
    tail.append("")
    tail.append("装订**不做**的事：不改任何公式与结论、不重算任何数字、不合并章节、不删除附篇、"
                 "不把候选提升为已验证。各编 `_章节账本.md` 不入正文，保留原位做编级元数据。")
    tail.append("")
    tail.append("## 本书之后的审计链")
    tail.append("")
    tail.append("正文第 83–94 章写到 2026-10-07。此后到 2026-12-13 的工作以**独立判定册**形式累积在 "
                 "`04_公共成果/算法联盟_全维自洽与归一化/`（r1 … r482），每册含判定册 + 引擎 + 数据三件，"
                 "退出码 0 且多次连跑逐字节一致；最新一册 r482 的来料直接指向 `ufthub/` 归档的原始下载包。")
    tail.append("")
    tail.append("这些册子的结论（ROOT 质量间隙与电荷封装、规范耦合统一的三重失败、几何 α 恒等复读、"
                 "挠率作为统一力载体的不可行性等）**没有并入本书正文**：本书是 2026-09～10 的成稿快照，"
                 "保持其可追溯性；现行读数以审计链为准（`0/6`）。")
    tail.append("")
    tail.append("## 读到「2/6」时怎么办")
    tail.append("")
    tail.append("正文有 45 个文件出现 `2/6`（成稿时点的「联盟层」口径，例如第 90 章的自述"
                 "「仅数学自洽 ✅ ＋ 可证伪预言 ✅ 受限」）。**它不是现行读数**：2026-10-08 起的独立审计链"
                 "按更严口径给出 `0/6`，逐项理由以判定册为准，本卷不复裁、也不回改正文。")
    tail.append("")
    tail.append("引用规则：**对外一律写 `0/6`**；需要标历史时点时才写 `2/6（2026-09 口径）`，并同时给审计链指针。")
    tail.append("")
    tail.append("## 复现")
    tail.append("")
    tail.append("```bash")
    tail.append("python 书籍/发布/_build_book.py          # 重新装订")
    tail.append("python 书籍/发布/_build_book.py --check  # 只校验，不写盘（门禁）")
    tail.append("python verify.py                         # 全库链接与目录命名门禁")
    tail.append("```")
    tail.append("")
    tail.append("## 历史目录（保留备查，不再作为口径）")
    tail.append("")
    tail.append("- `01_整合版目录.md`（v1.4，十三编七十五章口径）")
    tail.append("- `00_最完整目录.md`（v0.1，单一体系版目录蓝图）")
    tail.append("")
    tail.append("本合订本的目录由磁盘实扫生成（%d 编 / %d 章 / %d 附录），与上述历史目录口径不同，"
                 "以本卷总目录为准。" % (n_parts, len(chapters), n_appendix))
    tail.append("")

    return front, body_blocks, tail, parts, stats, chapters


def render():
    front, body, tail, parts, stats, chapters = build()
    book = "\n".join(front + body + tail)
    if not book.endswith("\n"):
        book += "\n"

    nums = [c["no"] for c in chapters]
    book_link_missing = check_book_links(book)
    jumps = []
    mono = True
    prev = None
    for p in parts:
        local = [c["no"] for c in p["chapters"]]
        if local != sorted(local):
            mono = False
        for n in local:
            if prev is not None and n < prev:
                jumps.append({"after": prev, "next": n, "part": p["title"]})
            prev = n
    checks = {
        "parts_body": len([p for p in parts if p["kind"] == "body"]),
        "chapters": len(chapters),
        "chapter_numbers_complete": sorted(nums) == list(range(1, len(nums) + 1)),
        "chapter_numbers_unique": len(set(nums)) == len(nums),
        "part_internal_monotonic": mono,
        "cross_part_jumps": len(jumps),
        "toc_targets_missing": len(stats["toc_missing"]),
        "book_links_missing": len(book_link_missing),
        "zero_edit_mismatch": len(stats["mismatches"]),
        "unresolved_links": len(stats["unresolved_links"]),
        "link_rewrites": stats["link_rewrites"],
        "headings_demoted": stats["headings_demoted"],
    }

    ledger = {
        "book": BOOK_NAME,
        "version": VERSION,
        "date": DATE,
        "source_root": "v1_正文",
        "output": "发布/统一场论全书_v2_2026-12-13.md",
        "readings": {
            "UFT_1_6": "0/6",
            "systems_validated": "0/22",
            "UFT_3": 0,
            "L3": 0,
            "validated": 0,
            "equations_with_gravity_and_three_forces": 0,
            "L3_to_L4": "not_proven",
            "note": "正文成稿口径为联盟层 2/6（45 个文件），现行审计链口径 0/6；以现行审计链为准",
        },
        "totals": {
            "parts": checks["parts_body"],
            "chapters": len(chapters),
            "supplements": sum(len(p["supps"]) for p in parts if p["kind"] == "body"),
            "front_matter": sum(len(p["supps"]) for p in parts if p["kind"] == "front"),
            "back_matter": sum(len(p["supps"]) for p in parts if p["kind"] == "back"),
            "chars": stats["chars"],
            "cjk_chars": stats["cjk"],
            "formulas_display": stats["disp"],
            "formulas_inline": stats["inline"],
            "book_bytes": len(book.encode("utf-8")),
        },
        "checks": checks,
        "numbering": {
            "complete_1_to_94": checks["chapter_numbers_complete"],
            "part_internal_monotonic": checks["part_internal_monotonic"],
            "cross_part_jumps": jumps,
            "note": "全书按编装订；补章随所属编，故页序章号有两处回跳（80→76、90→86），非缺章",
        },
        "unresolved_link_detail": stats["unresolved_links"],
        "toc_missing_detail": stats["toc_missing"],
        "book_links_missing_detail": book_link_missing[:20],
        "mismatch_detail": stats["mismatches"],
        "parts": [
            {
                "part": p["title"],
                "kind": p["kind"],
                "chapters": [{"no": c["no"], "title": c["title"],
                              "file": os.path.relpath(c["path"], ROOT).replace("\\", "/")}
                             for c in p["chapters"]],
                "supplements": [{"title": s["title"],
                                 "file": os.path.relpath(s["path"], ROOT).replace("\\", "/")}
                                for s in p["supps"]],
            }
            for p in parts
        ],
        "open_items": [
            "正文 2/6 历史口径未回改（保留可追溯性），差异见卷首读数基准",
            "2026-10-08 起的审计链（r1–r482）未并入正文，只在卷末给指针",
            "43 条回填 claims.csv 与正式发布版（对应书籍 README 未完成项）仍未做",
        ],
    }

    md = []
    md.append("# 合订本总账（%s · %s）" % (BOOK_NAME, DATE))
    md.append("")
    md.append("> 本文件由 `发布/_build_book.py` 生成，勿手改；数字全部来自磁盘实扫。")
    md.append("")
    md.append("## 规模")
    md.append("")
    md.append("| 项 | 值 |")
    md.append("|---|---|")
    md.append("| 编 | %d |" % ledger["totals"]["parts"])
    md.append("| 章 | %d |" % ledger["totals"]["chapters"])
    md.append("| 附篇 | %d |" % ledger["totals"]["supplements"])
    md.append("| 前言/导论 | %d |" % ledger["totals"]["front_matter"])
    md.append("| 结语/附录 | %d |" % ledger["totals"]["back_matter"])
    md.append("| 汉字数 | %d |" % ledger["totals"]["cjk_chars"])
    md.append("| 显示公式（`$$`） | %d |" % ledger["totals"]["formulas_display"])
    md.append("| 行内公式（`$…$`） | %d |" % ledger["totals"]["formulas_inline"])
    md.append("| 合订本字节 | %d |" % ledger["totals"]["book_bytes"])
    md.append("")
    md.append("## 校验")
    md.append("")
    md.append("| 校验项 | 结果 |")
    md.append("|---|---|")
    md.append("| 章号集合 1–%d 完整 | %s |" % (len(chapters), "PASS" if checks["chapter_numbers_complete"] else "FAIL"))
    md.append("| 章号唯一 | %s |" % ("PASS" if checks["chapter_numbers_unique"] else "FAIL"))
    md.append("| 编内章号递增 | %s |" % ("PASS" if checks["part_internal_monotonic"] else "FAIL"))
    md.append("| 目录目标文件存在 | %s（缺 %d） |" %
              ("PASS" if checks["toc_targets_missing"] == 0 else "FAIL", checks["toc_targets_missing"]))
    md.append("| 成品文件内链接实测 | %s（死链 %d） |" %
              ("PASS" if checks["book_links_missing"] == 0 else "FAIL", checks["book_links_missing"]))
    md.append("| 跨编回跳（按编装订所致） | %d 处%s |" %
              (checks["cross_part_jumps"],
               "（" + "、".join("%d→%d" % (j["after"], j["next"]) for j in ledger["numbering"]["cross_part_jumps"]) + "）"
               if checks["cross_part_jumps"] else ""))
    md.append("| 零改字（逐行归一比对） | %s（不一致 %d 处） |" %
              ("PASS" if checks["zero_edit_mismatch"] == 0 else "FAIL", checks["zero_edit_mismatch"]))
    md.append("| 链接可解析 | %d 条重写 / %d 条未解析 |" % (checks["link_rewrites"], checks["unresolved_links"]))
    md.append("| 标题降级 | %d 处 |" % checks["headings_demoted"])
    md.append("")
    md.append("## 分编明细")
    md.append("")
    md.append("| 编 | 章数 | 附篇 |")
    md.append("|---|---|---|")
    for p in ledger["parts"]:
        md.append("| %s | %d | %d |" % (p["part"], len(p["chapters"]), len(p["supplements"])))
    md.append("")
    if ledger["unresolved_link_detail"]:
        md.append("## 未解析链接")
        md.append("")
        md.append("| 出处 | 目标 |")
        md.append("|---|---|")
        for u in ledger["unresolved_link_detail"]:
            md.append("| `%s` | `%s` |" % (u["from"], u["target"]))
        md.append("")
    md.append("## 对外读数")
    md.append("")
    md.append("`0/6` · `0/22` · `UFT-3=0` · `L3=0` · `validated=0` · 含引力四力正确方程 0 条 · `L3↛L4`")
    md.append("")
    md.append("## 未完成项（如实登记）")
    md.append("")
    for item in ledger["open_items"]:
        md.append("- " + item)
    md.append("")
    return book, ledger, "\n".join(md) + "\n", checks


def main():
    check_only = "--check" in sys.argv
    book, ledger, md, checks = render()

    bad = [k for k, v in checks.items() if isinstance(v, int) and k.startswith("zero_edit") and v != 0]
    for k in ("chapter_numbers_complete", "chapter_numbers_unique", "part_internal_monotonic"):
        if not checks[k]:
            bad.append(k)
    if checks["toc_targets_missing"]:
        bad.append("toc_targets")
    if checks["book_links_missing"]:
        bad.append("book_links")
    if bad:
        print("校验失败：%s" % ", ".join(bad))
        for m in ledger["mismatch_detail"][:5]:
            print("  %s:%s\n    源: %s\n    出: %s" % (m["file"], m["line"], m["src"], m["out"]))
        raise SystemExit(1)

    if check_only:
        diffs = []
        for path, content in ((BOOK_MD, book), (LEDGER_JSON, json.dumps(ledger, ensure_ascii=False, indent=1) + "\n"),
                              (LEDGER_MD, md)):
            if not os.path.isfile(path):
                diffs.append(path + " (缺失)")
                continue
            with open(path, encoding="utf-8", newline="") as fh:
                old = fh.read()
            if old.replace("\r\n", "\n") != content:
                diffs.append(path + " (内容不同)")
        if diffs:
            print("CHECK FAIL：")
            for d in diffs:
                print("  " + d)
            raise SystemExit(1)
        print("CHECK OK：三件产物与磁盘一致")
        return

    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    with open(BOOK_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(book)
    with open(LEDGER_JSON, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(ledger, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(LEDGER_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(md)

    t = ledger["totals"]
    print("BOOK   %s" % os.path.basename(BOOK_MD))
    print("  parts=%d chapters=%d supps=%d front=%d back=%d"
          % (t["parts"], t["chapters"], t["supplements"], t["front_matter"], t["back_matter"]))
    print("  cjk=%d  chars=%d  $$=%d  $..$=%d  bytes=%d"
          % (t["cjk_chars"], t["chars"], t["formulas_display"], t["formulas_inline"], t["book_bytes"]))
    print("  checks: numbers=%s zero_edit=%d unresolved_links=%d rewrites=%d demoted=%d"
          % ("PASS" if checks["chapter_numbers_complete"] else "FAIL",
             checks["zero_edit_mismatch"], checks["unresolved_links"],
             checks["link_rewrites"], checks["headings_demoted"]))
    print("LEDGER %s / %s" % (os.path.basename(LEDGER_JSON), os.path.basename(LEDGER_MD)))


if __name__ == "__main__":
    main()
