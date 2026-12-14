# -*- coding: utf-8 -*-
"""判定册覆盖账（2026-12-14）：ufthub 主归档 ZIP × openuft 判定册。

用途：回答「还有哪些包只有整理册、没有被判定册点名」，给下一次开册提供机器可读的靶。
口径三条，必须同时看：
  STRICT  判定册正文/标题逐字点名该版本（V<n> 精确出现）或全名匹配；
  RANGE   只落在某个区间式引用里（如「V119–V135」）—— 区间引用 ≠ 逐包判定；
  TITLE   只靠标题前 8 字撞上 —— 可能是无关正文，仅作弱证据；
  NONE    三级皆不命中。
限制（已由 r486 实证）：
  ①按 ZIP 计，无独立归档的包整体缺席（如 V159 只嵌套在 V160 内）；
  ②「零命中」≠「未判」——来料正文可能已被单独判定册覆盖（V159 正文归 r457）。
只读脚本；纯标准库；输出确定性（同输入同字节）。
"""
import hashlib
import io
import json
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

DATE = '2026-12-14'
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OPENUFT = os.path.dirname(os.path.dirname(BASE))
ROOT = os.path.dirname(OPENUFT)
UFTHUB = os.path.join(ROOT, 'ufthub')
ARCH = os.path.join(UFTHUB, '01_原始下载包')
DATA = os.path.join(BASE, '数据')
TAG = '覆盖账_判定册_' + DATE


def flat(s):
    return re.sub(r'[^0-9A-Za-z\u4e00-\u9fff]', '', s)


def main():
    t0 = time.time()
    zips = []
    for dirpath, _dirnames, filenames in os.walk(ARCH):
        if '99_重复副本封存' in dirpath:
            continue
        for fn in filenames:
            if fn.lower().endswith('.zip'):
                p = os.path.join(dirpath, fn)
                zips.append((p, os.path.relpath(p, UFTHUB)))
    zips.sort(key=lambda x: x[1])

    judg = []
    for dirpath, _dirnames, filenames in os.walk(OPENUFT):
        for fn in filenames:
            # 只收「判定」语料；必须排除本工具自己的产物（曾用名以「判定」开头，
            # 次轮把自己读进去 ⇒ 227/227 全覆盖的假读数）
            if fn.startswith('判定') and fn.endswith('.md') and not fn.startswith('判定册覆盖账'):
                judg.append(os.path.join(dirpath, fn))
    judg.sort()
    # 逐册语料：文件名 + 正文（文件名本身即「点名」）。避免整库压平成一条，
    # 否则无法回答「是谁点名的」，且本轮新写的判定册会污染历史覆盖状态。
    docs = []
    for p in judg:
        try:
            body = open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            body = ''
        fn = os.path.basename(p)
        rnd = re.search(r'r(\d+)', fn)
        docs.append({'file': fn, 'round': ('r%s' % rnd.group(1)) if rnd else '-',
                     'flat': flat(fn[:-3] + '\n' + body), 'raw': fn[:-3] + '\n' + body})
    rawtext = '\n'.join(d['raw'] for d in docs)      # 未扁平：区间要保留分隔符
    corpus = flat(rawtext)

    explicit = set(int(m) for m in re.findall(r'(?<![0-9])V(\d+)(?![0-9])', corpus))
    ranges = []
    for a, b in re.findall(r'V(\d+)\s*[\-–—~至]\s*V?(\d+)', rawtext):
        lo, hi = sorted((int(a), int(b)))
        if lo < hi:
            ranges.append((lo, hi))
    in_range = set()
    for lo, hi in ranges:
        if hi - lo <= 400:
            in_range.update(range(lo, hi + 1))

    rows = []
    for path, rel in zips:
        name = os.path.basename(path)
        fn = flat(name[:-4])
        m = re.search(r'V(\d+)', name)
        ver = int(m.group(1)) if m else None
        vtag = 'V%d' % ver if ver is not None else None
        by_full, by_ver = [], []
        for d in docs:
            t = d['flat']
            if fn and fn in t:
                by_full.append(d)
            elif vtag is not None and re.search(r'(?<![0-9])%s(?![0-9])' % vtag, t):
                by_ver.append(d)
        att = (by_full or by_ver)[:4]
        full = bool(by_full)
        strict = bool(by_full or by_ver)
        rng = (not strict) and (ver is not None and ver in in_range)
        title = (not strict) and (not rng) and len(fn[:8]) >= 6 and fn[:8] in corpus
        tier = 'STRICT' if strict else ('RANGE' if rng else ('TITLE' if title else 'NONE'))
        rows.append({'zip': rel, 'name': name, 'bytes': os.path.getsize(path),
                     'version': vtag, 'tier': tier,
                     'attested_by': [a['file'] for a in att],
                     'attested_rounds': [a['round'] for a in att]})

    def batch(rel):
        parts = rel.replace('\\', '/').split('/')
        return parts[1] if len(parts) > 2 else '(root)'

    summary = {}
    for r in rows:
        b = batch(r['zip'])
        s = summary.setdefault(b, {'total': 0, 'STRICT': 0, 'RANGE': 0, 'TITLE': 0, 'NONE': 0})
        s['total'] += 1
        s[r['tier']] += 1

    counts = {t: sum(1 for r in rows if r['tier'] == t) for t in ('STRICT', 'RANGE', 'TITLE', 'NONE')}
    none_list = sorted([r for r in rows if r['tier'] == 'NONE'], key=lambda r: -r['bytes'])
    range_list = sorted([r for r in rows if r['tier'] == 'RANGE'], key=lambda r: -r['bytes'])
    title_list = sorted([r for r in rows if r['tier'] == 'TITLE'], key=lambda r: -r['bytes'])
    self_named = sorted([r for r in rows if r['attested_rounds'][:1] == ['r486'] or
                         (r['attested_rounds'] and set(r['attested_rounds']) <= {'r486'})],
                        key=lambda r: -r['bytes'])

    res = {'tag': TAG, 'date': DATE,
           'inputs': {'arch_dir': 'ufthub/01_原始下载包', 'zip_count': len(rows),
                      'judgment_md_count': len(judg),
                      'judgment_corpus_sha256': hashlib.sha256(corpus.encode('utf-8')).hexdigest(),
                      'explicit_versions': len(explicit), 'ranges': len(ranges),
                      'range_union_size': len(in_range)},
           'tiers': counts, 'by_batch': summary,
           'NONE': none_list, 'RANGE': range_list, 'TITLE': title_list,
           'only_named_by_r486': self_named,
           'caveats': ['按 ZIP 计，无独立归档的包整体缺席（V159 只嵌套于 V160）',
                       '零命中 ≠ 未判：来料正文可能已被单独判定册覆盖（V159 正文归 r457）',
                       'RANGE 档只是落在区间式引用里，不等于逐包判定',
                       'TITLE 档只作弱证据，可能撞上无关正文',
                       '本账是「当前状态」：r486 自己的判定册已计入，'
                       '故 V155/V156/V157/V158/V160 现归 STRICT 且归属 r486；'
                       'r486 之前的覆盖状态见 r486 判定册 §1.1（内容口径，五包零命中）']}

    if not os.path.isdir(DATA):
        os.makedirs(DATA)
    jp = os.path.join(DATA, TAG + '.json')
    mp = os.path.join(DATA, TAG + '.md')
    rp = os.path.join(DATA, TAG + '_report.txt')

    with io.open(jp, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write('\n')

    L = ['# ' + TAG, '',
         '> 对象：`ufthub/01_原始下载包` 的 %d 个 ZIP（不含封存区）× openuft 的 %d 份判定册。'
         % (len(rows), len(judg)),
         '> 口径：STRICT（逐字点名 / 全名）＞ RANGE（落在 V 区间引用）＞ TITLE（标题前 8 字）＞ NONE。', '',
         '## 一、总数', '',
         '| 口径 | 包数 | 占比 |', '|---|---|---|']
    for t in ('STRICT', 'RANGE', 'TITLE', 'NONE'):
        L.append('| %s | %d | %.1f%% |' % (t, counts[t], 100.0 * counts[t] / max(1, len(rows))))
    L += ['', '判定册语料：%d 份，压平后 sha256 `%s…`；显式版本号 %d 个，区间引用 %d 段（并集 %d 个版本）。'
          % (len(judg), res['inputs']['judgment_corpus_sha256'][:16],
             len(explicit), len(ranges), len(in_range)), '',
          '## 二、按批次', '', '| 批次 | 总数 | STRICT | RANGE | TITLE | NONE |', '|---|---|---|---|---|---|']
    for b in sorted(summary):
        s = summary[b]
        L.append('| %s | %d | %d | %d | %d | %d |' % (b, s['total'], s['STRICT'], s['RANGE'], s['TITLE'], s['NONE']))
    L += ['', '## 三、NONE（%d 个，按体积降序）' % len(none_list), '',
          '| 字节 | 版本 | 包 |', '|---|---|---|']
    for r in none_list:
        L.append('| %d | %s | `%s` |' % (r['bytes'], r['version'] or '-', r['name']))
    L += ['', '## 四、RANGE（%d 个：只被区间引用覆盖，不等于逐包判定）' % len(range_list), '',
          '| 字节 | 版本 | 包 |', '|---|---|---|']
    for r in range_list:
        L.append('| %d | %s | `%s` |' % (r['bytes'], r['version'] or '-', r['name']))
    L += ['', '## 五、TITLE（%d 个：只靠标题前 8 字撞上，须人工复核）' % len(title_list), '',
          '| 字节 | 版本 | 包 | 归属 |', '|---|---|---|---|']
    for r in title_list:
        L.append('| %d | %s | `%s` | %s |' % (r['bytes'], r['version'] or '-', r['name'],
                                             ' / '.join(r['attested_rounds']) or '-'))
    L += ['', '## 六、仅由 r486 点名的包（%d 个：即本轮新判的禁闭线及其同族）' % len(self_named), '',
          '| 字节 | 版本 | 包 | 归属 |', '|---|---|---|---|']
    for r in self_named:
        L.append('| %d | %s | `%s` | %s |' % (r['bytes'], r['version'] or '-', r['name'],
                                             ' / '.join(r['attested_rounds'])))
    L += ['', '## 七、口径限制（必读）', '']
    for c in res['caveats']:
        L.append('- ' + c)
    L += ['', '## 八、复跑', '', '```bash',
          'python 04_公共成果/算法联盟_全维自洽与归一化/源码/' + os.path.basename(__file__),
          '```', '']
    with io.open(mp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(L))

    R = ['%s report · %s' % (TAG, DATE),
         'zips: %d  judgments: %d' % (len(rows), len(judg)),
         'tiers: STRICT %d / RANGE %d / TITLE %d / NONE %d' % (counts['STRICT'], counts['RANGE'],
                                                               counts['TITLE'], counts['NONE'])]
    with io.open(rp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(R) + '\n')

    print('ZIPS', len(rows), 'JUDGMENTS', len(judg))
    print('TIERS', counts)
    print('WROTE', jp)
    print('DONE %.1fs' % (time.time() - t0))


if __name__ == '__main__':
    main()
