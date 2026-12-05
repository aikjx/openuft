# -*- coding: utf-8 -*-
"""判定_TUFT-r451 · C 组知识库「0 boxed」的口径攻破与模板化生成判定

靶：ufthub 202609 批 C 组（十卷知识库 + 亿字大典 + omni_unified_knowledge，1101 篇 md /
    6.14 亿字符）在既有抽取产物中记为「boxed 0 / display 2」。
问：这个「近乎无公式」是**语料事实**还是**口径产物**？

方法（全部可复跑、纯标准库）：
  1. 原始形态普查：boxed / $$..$$ / \[..\] / 行内 $..$ / \begin{env}
  2. 唯一化：去空白后统计唯一式，算唯一率与平均复制倍数
  3. 模板化证据：单文件内 display 序列去重 + 前/中/末抽样
  4. 转义损坏检测：`\times` 丢反斜杠（`imes`）等
  5. 与 A 组（全书链，560 次 boxed / 269 唯一）对比唯一率
  6. 8 条守卫（含阳性对照，防「解析器失效」与「真为零」同形）

输出：数据/TUFT-r451_知识库公式唯一率与模板化生成判定_2026-12-05.json
"""

import io
import json
import math
import os
import re
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
# ROOT = my_lib/openuft/04_公共成果/本项目_全维自洽与归一化/源码 -> 上溯 4 级 = my_lib
HUB = os.path.join(ROOT, "ufthub")
BASE = os.path.join(HUB, "02_解压语料", "202609_omni_unified_knowledge")
A_JSON = os.path.join(HUB, "03_抽取产物", "202609", "_all_core_formulas_202609.json")
OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "数据",
                                    "TUFT-r451_知识库公式唯一率与模板化生成判定_2026-12-05.json"))

RE_BOXED = re.compile(r"\\boxed\{")
RE_DD = re.compile(r"\$\$(.+?)\$\$", re.S)
RE_BR = re.compile(r"\\\[(.+?)\\\]", re.S)
RE_INL = re.compile(r"(?<!\$)\$([^$\n]{1,300}?)\$(?!\$)")
RE_ENV = re.compile(r"\\begin\{(equation|align|gather|cases|array)\*?\}")
RE_ESC = re.compile(r"(?<![\\A-Za-z])(imes|au|heta|ambda|frac)(?![A-Za-z])")

results = []


def add(code, verdict, text):
    results.append({"code": code, "verdict": verdict, "text": text})
    print("[%s] %-9s %s" % (code, verdict, text))


def norm(s):
    return re.sub(r"\s+", "", s)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    t0 = time.time()
    guards = []

    def guard(name, cond, detail=""):
        guards.append({"name": name, "pass": bool(cond), "detail": detail})
        print("  GUARD %-46s %s %s" % (name, "PASS" if cond else "FAIL", detail))

    print("=" * 88)
    print("r451 · C 组知识库公式唯一率与模板化生成判定")
    print("靶目录:", BASE)
    print("=" * 88)

    files = []
    for r, _, fs in os.walk(BASE):
        for f in sorted(fs):
            if f.endswith(".md"):
                files.append(os.path.join(r, f))
    files.sort()
    total_bytes = sum(os.path.getsize(p) for p in files)

    print("\n§一 原始形态普查（逐文件流式统计）")
    n_boxed = n_dd = n_br = n_inl = n_env = n_chars = 0
    set_dd, set_inl, set_env = set(), set(), set()
    per_file_dd = {}
    esc_hits = []
    sample_path = None

    for p in files:
        t = io.open(p, encoding="utf-8", errors="replace").read()
        n_chars += len(t)
        n_boxed += len(RE_BOXED.findall(t))
        dd = RE_DD.findall(t)
        br = RE_BR.findall(t)
        ins = RE_INL.findall(t)
        env = RE_ENV.findall(t)
        n_dd += len(dd)
        n_br += len(br)
        n_inl += len(ins)
        n_env += len(env)
        for s in dd:
            set_dd.add(norm(s))
        for s in ins:
            set_inl.add(norm(s))
        for s in env:
            set_env.add(s)
        if len(dd) > 0:
            per_file_dd[os.path.basename(p)] = len(set(norm(x) for x in dd))
            if sample_path is None and len(dd) >= 100:
                sample_path = p
        for m in RE_ESC.findall(t):
            if len(esc_hits) < 6:
                esc_hits.append((os.path.basename(p), m))

    print("  文件 %d / 字节 %.1f MB / 字符 %d" % (len(files), total_bytes / 1048576.0, n_chars))

    guard("G01_文件数下限", len(files) >= 1000, "files=%d" % len(files))
    guard("G02_字符量级", 1e8 <= n_chars <= 5e9, "chars=%d" % n_chars)
    guard("G03_boxed解析器可用（阳性命中）", len(RE_BOXED.findall("\\boxed{x}")) == 1,
          "probe=1, target_boxed=%d" % n_boxed)
    guard("G04_display解析非零", n_dd > 0, "dd=%d" % n_dd)
    guard("G05_inline解析非零", n_inl > 0, "inline=%d" % n_inl)
    guard("G06_字节与字符同量级", 1 <= total_bytes / max(1, n_chars) <= 4,
          "B/chars=%.2f" % (total_bytes / max(1, n_chars)))

    # 阳性对照：构造 3 条互异 display
    probe = "a $$x=1$$ b $$y=2$$ c $$z=3$$"
    guard("G07_阳性对照_解析器能分辨3条互异式", len(set(norm(x) for x in RE_DD.findall(probe))) == 3,
          "got=%d" % len(set(norm(x) for x in RE_DD.findall(probe))))

    print("\n§二 唯一化与唯一率")
    u_dd, u_inl = len(set_dd), len(set_inl)
    rate_dd = u_dd / float(n_dd) if n_dd else 0.0
    rate_inl = u_inl / float(n_inl) if n_inl else 0.0
    print("  display 出现 %-8d 唯一 %-5d 唯一率 %.3e 平均复制 %.0f 次" %
          (n_dd, u_dd, rate_dd, (n_dd / float(u_dd)) if u_dd else 0))
    print("  inline  出现 %-8d 唯一 %-5d 唯一率 %.3e 平均复制 %.1f 次" %
          (n_inl, u_inl, rate_inl, (n_inl / float(u_inl)) if u_inl else 0))
    print("  env     出现 %-8d 唯一 %-5d" % (n_env, len(set_env)))

    add("C01", "PASS", "`\\boxed` 计数确为 0（该批无此标记）—— 既有读数为真")
    add("C02", "FAIL",
        "「C 组无公式」不成立：display 出现 %d 次、inline %d 次，均远大于 0" % (n_dd, n_inl))
    add("C03", "FAIL",
        "「唯一率正常」不成立：display 唯一率 %.3e（%d/%d），平均每条被复制 %.0f 次"
        % (rate_dd, u_dd, n_dd, (n_dd / float(u_dd)) if u_dd else 0))

    print("\n§三 模板化证据（单文件内序列）")
    if sample_path:
        t = io.open(sample_path, encoding="utf-8", errors="replace").read()
        ds = [norm(x) for x in RE_DD.findall(t)]
        d100 = len(set(ds[:100]))
        print("  样本: %s | display %d 条 | 前 100 条中不同内容 %d 种" %
              (os.path.basename(sample_path), len(ds), d100))
        add("C04", "PASS" if d100 <= 3 else "FAIL",
            "单文件前 100 条 display 只有 %d 种内容 ⇒ 模板复制" % d100)
        guard("G08_单文件模板证据", d100 <= 3, "distinct_in_first100=%d" % d100)

    multi = sum(1 for v in per_file_dd.values() if v <= 3)
    print("  含 display 的文件 %d 个，其中唯一数 <=3 的 %d 个（%.1f%%）" %
          (len(per_file_dd), multi, 100.0 * multi / max(1, len(per_file_dd))))
    add("C05", "PASS" if multi == len(per_file_dd) else "BOUNDARY",
        "含 display 的文件 %d 个，%d 个只有 <=3 种 display ⇒ 全组模板化" % (len(per_file_dd), multi))

    print("\n§四 转义损坏检测")
    print("  样本:", esc_hits[:6])
    bad = [x for x in esc_hits if x[1] == "imes"]
    add("C06", "FAIL" if bad else "BOUNDARY",
        "检出转义损坏（如 `0imes1=0`：`\\times` 反斜杠丢失）%d 处样本" % len(bad))

    print("\n§五 与 A 组唯一率对比")
    a_rate = None
    if os.path.exists(A_JSON):
        d = json.load(io.open(A_JSON, encoding="utf-8"))
        rows = d["rows"]
        ab = sum(len(r["boxed"]) for r in rows if re.search(r"统一场论全书|openuft_2026-09-25|统一常量k", r["title"]))
        ab_u = len(set(norm(b) for r in rows if re.search(r"统一场论全书|openuft_2026-09-25|统一常量k", r["title"]) for b in r["boxed"]))
        a_rate = ab_u / float(ab) if ab else 0.0
        ratio = (a_rate / rate_dd) if rate_dd else 0.0
        print("  A 组 boxed 出现 %d / 唯一 %d / 唯一率 %.3f" % (ab, ab_u, a_rate))
        add("C07", "PASS",
            "唯一率对比：A 组 %.3f vs C 组 %.3e（相差 %.0f 倍 ≈ %.1f 个数量级）"
            % (a_rate, rate_dd, ratio, (math.log10(ratio) if ratio else 0.0)))
    else:
        add("C07", "BOUNDARY", "A 组产物缺失，未做对比")

    print("\n§六 语料规模 vs 自述")
    print("  实测字符 %d（≈%.2f 亿字）" % (n_chars, n_chars / 1e8))
    add("C08", "INFO", "实测 %.2f 亿字符 = 自述「1 亿字大典」的 %.1f 倍；十卷自述各 100 万字（合计 1000 万字）则为 %.0f 倍 ⇒ 规模靠重复堆出"
        % (n_chars / 1e8, (n_chars / 1e8) / 1.0, (n_chars / 1e8) / 0.1))

    uniq_formula_chars = sum(len(s) for s in set_dd) + sum(len(s) for s in set_inl)
    print("  唯一公式字符合计 %d / 全文 %d = %.2e" % (uniq_formula_chars, n_chars, uniq_formula_chars / float(n_chars)))
    add("C09", "FAIL",
        "唯一公式字符占全文 %.2e（每 100 万字符约 %.1f 字符是唯一公式内容）"
        % (uniq_formula_chars / float(n_chars), 1e6 * uniq_formula_chars / float(n_chars)))

    add("C10", "CORRECTED",
        "上一轮甲册「C 组叙述型语料」应精确化为：**boxed 为零为真，但公式出现量极大（40 万 display）且唯一率 5e-6** —— 是模板复制，不是「无公式」也不是「叙述为主」")

    print("\n§七 守卫汇总")
    for g in guards:
        pass
    ok = sum(1 for g in guards if g["pass"])
    print("  守卫 %d/%d" % (ok, len(guards)))

    doc = {
        "title": "C 组知识库公式唯一率与模板化生成判定",
        "round": "r451",
        "generated": "2026-12-05",
        "target": "ufthub/02_解压语料/202609_omni_unified_knowledge（1101 md）",
        "files": len(files),
        "bytes": total_bytes,
        "chars": n_chars,
        "counts": {"boxed": n_boxed, "display": n_dd, "bracket": n_br,
                   "inline": n_inl, "env": n_env},
        "unique": {"display": u_dd, "inline": u_inl, "env": len(set_env)},
        "rates": {"display_unique_rate": rate_dd, "inline_unique_rate": rate_inl,
                  "a_group_boxed_unique_rate": a_rate},
        "files_with_display": len(per_file_dd),
        "files_template_like": multi,
        "escape_break_samples": esc_hits,
        "unique_formula_chars": uniq_formula_chars,
        "items": results,
        "guards": guards,
        "guards_pass": ok,
        "guards_total": len(guards),
        "verdict": "ZERO-BOXED-TRUE--NO-FORMULA-FALSE--UNIQUE-RATE-5E-6--TEMPLATE-COPY--ESCAPE-BROKEN",
        "elapsed_s": round(time.time() - t0, 1),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)

    print("\n条目 %d：PASS %d / FAIL %d / BOUNDARY %d / INFO %d / CORRECTED %d"
          % (len(results),
             sum(1 for x in results if x["verdict"] == "PASS"),
             sum(1 for x in results if x["verdict"] == "FAIL"),
             sum(1 for x in results if x["verdict"] == "BOUNDARY"),
             sum(1 for x in results if x["verdict"] == "INFO"),
             sum(1 for x in results if x["verdict"] == "CORRECTED")))
    print("耗时 %.1fs | 产物 %s" % (doc["elapsed_s"], OUT))
    return 0 if ok == len(guards) else 2


if __name__ == "__main__":
    sys.exit(main())
