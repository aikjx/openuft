"""Build the navigation from openuft registries and visible source archives."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def document():
    systems = json.loads((ROOT/"00_项目治理/system_registry.json").read_text(encoding="utf-8"))["systems"]
    routes = json.loads((ROOT/"05_全球研究/全球研究登记.json").read_text(encoding="utf-8"))["路线"]
    archives = sorted((ROOT/"90_历史归档").glob("来源语料_*"), key=lambda path: path.name)

    def link(path, label):
        if not path.exists():
            raise FileNotFoundError(path)
        return "[%s](../../%s)" % (label, quote(path.relative_to(ROOT).as_posix(), safe="/_-."))

    lines = [
        "# 全体系与历史来源目录",
        "",
        "本目录由仓库登记和可见的来源语料生成，用于追溯和查阅。各卷的证明范围与物理证据以正文和判定册为准。",
        "",
        "## 本地体系与研究方向",
        "",
        "| 编号 | 体系 | 公设登记 | 主张台账 |",
        "|---|---|---|---|",
    ]
    for item in sorted(systems, key=lambda row: row["directory"]):
        folder = ROOT/"01_独立体系"/item["directory"]
        number = folder.name.split("_", 1)[0]
        lines.append("| %s | %s | %s | %s |" % (number, link(folder/"README.md", item["title"]),
                     link(folder/"system.json", item["status"]), link(folder/"claims.csv", "claims.csv")))
    lines.extend(("", "## 全球研究路线", "", "| 编号 | 路线 | 登记状态 |", "|---|---|---|"))
    for item in routes:
        path = ROOT/"05_全球研究/02_全球路线"/item["目录"]/"README.md"
        lines.append("| %s | %s | %s |" % (item["编号"], link(path, item["名称"]), item["覆盖状态"]))
    lines.extend(("", "## 原始语料与 ROOT 批次", ""))
    for folder in archives:
        if folder.is_dir():
            entrance = folder/"README.md"
            lines.append("- " + link(entrance if entrance.is_file() else folder, folder.name))
    lines.extend(("", "## 证据与跨体系回链", "",
                  "- [项目归一化总账](../本项目_全维自洽与归一化/README.md)",
                  "- [四力统一专门审计](../本项目_统一场论攻破/README.md)",
                  "- [统一体系层](../../06_统一体系层/README.md)",
                  "- [历史归档总入口](../../90_历史归档/README.md)",
                  "- [书籍总入口](../../书籍/README.md)",
                  "- [R19 和近地候选的版本记录](SOURCES.md)",
                  ""))
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    destination = HERE/"CATALOG.md"
    expected = document()
    if parser.parse_args().check:
        if not destination.is_file() or destination.read_text(encoding="utf-8") != expected:
            raise SystemExit("CATALOG.md needs regeneration")
        print("PASS: catalog matches the registries and visible source batches")
    else:
        destination.write_bytes(expected.encode("utf-8"))
