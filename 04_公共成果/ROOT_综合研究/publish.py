"""Render the paper and book as self-contained, printable MathML HTML."""
import argparse
import re
import subprocess
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]/"书籍/07_ROOT统一场论_方程与证据/book.md"
STYLE = """
:root{color:#19243a}
html,body{margin:0;padding:0}
body{font:10.25pt/1.65 "Microsoft YaHei","Noto Sans CJK SC",sans-serif;
     box-sizing:border-box;max-width:52rem;margin:0 auto;padding:2rem 1.35rem;background:#fff}
header#title-block-header{border-top:3px solid #18386e;padding-top:13pt;margin:0 0 18pt}
header h1.title{border:0;margin:0 0 5pt;font-size:23pt;line-height:1.32}
header p.subtitle{font-size:12pt;font-weight:600;color:#284f87;margin:0 0 7pt}
header p.author,header p.date{margin:0;font-size:9pt;color:#42546b}
nav#TOC{border-left:2px solid #7896bf;margin-bottom:18pt;padding:0 9pt;font-size:9pt}
nav#TOC ul{list-style-type:none;margin:0;padding-left:12pt}
nav#TOC a{color:#274e81}
h1,h2,h3{break-after:avoid;color:#193761;line-height:1.35}
h1{font-size:18pt;margin:17pt 0 8pt;border-bottom:1px solid #bbcadc;padding-bottom:4pt}
h2{font-size:14pt;margin:13pt 0 6pt}
h3{font-size:11.5pt;margin:10pt 0 4pt}
p,li{orphans:2;widows:2}
p{margin:0 0 7pt}
a{color:#234d89;text-decoration:none;overflow-wrap:anywhere}
math{font-family:"Cambria Math","STIX Two Math",math}
math[display="block"]{margin:8pt auto}
div.math,span.math.display{break-inside:avoid;max-width:100%}
table{border-collapse:collapse;width:100%;margin:10pt 0;font-size:8.7pt}
thead{background:#e9f0f9}
th,td{text-align:left;vertical-align:top;padding:4pt 6pt;border-bottom:1px solid #b1c1d3}
tr{break-inside:avoid}
@page{size:A4;margin:14mm 16mm 16mm}
@media print{body{max-width:none;margin:0;padding:0}}
"""


def render(source, destination):
    result = subprocess.run(
        ["pandoc", str(source), "--from=markdown", "--to=html5", "--standalone",
         "--mathml", "--toc", "--toc-depth=2", "--metadata=lang:zh"],
        check=True, capture_output=True, encoding="utf-8", timeout=45,
    )
    if "Could not convert TeX math" in result.stderr:
        raise ValueError(result.stderr)
    html = re.sub(r"<style\b[^>]*>.*?</style>", "", result.stdout, count=1, flags=re.S)
    local_link = re.compile(r'<a href="(?![a-zA-Z][a-zA-Z0-9+.-]*:|#)[^"]*">(.*?)</a>', re.S)
    html = local_link.sub(r"\1", html)
    html = html.replace("</head>", "<style>"+STYLE+"</style>\n</head>", 1)
    if "<math" not in html or 'id="TOC"' not in html:
        raise ValueError("Missing MathML formulas or table of contents")
    destination.write_bytes(html.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE/"出版稿", help="HTML destination directory.")
    args = parser.parse_args()
    if which("pandoc") is None:
        parser.error("Pandoc must be on PATH")
    args.output.mkdir(parents=True, exist_ok=True)
    render(HERE/"paper.md", args.output/"openuft-research-paper.html")
    render(BOOK, args.output/"openuft-research-book.html")


if __name__ == "__main__":
    main()
