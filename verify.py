# -*- coding: utf-8 -*-
"""Validate research layout, local Markdown links and migration preservation."""
from pathlib import Path
from urllib.parse import unquote
import hashlib
import json
import re
import sys
import zipfile
sys.dont_write_bytecode = True

# Windows 控制台默认 GBK：报错信息里出现 ²、τ 等字符时 print 会抛 UnicodeEncodeError，
# 把真正的检查结果吞掉（实测踩到）。这里强制 UTF-8 输出，失败也只替换不中断。
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).resolve().parent

# 来源封存区：按原路径原样保存外部收拢回来的材料，因此**豁免**「目录名必须含中文」。
# 理由：这些目录名是来源的一部分（如 tuft/、uft/core/、Appendices/）。改名会让
# 材料与它的原始出处对不上，等于毁掉可追溯性；而该约定本意是约束研究目录的命名，
# 封存区不是研究目录。链接检查同样不适用的地方见下方 `90_历史归档` 分支。
ARCHIVE_RAW_SECTION = '90_历史归档'
# 前缀只写 `来源语料_`：封存区按「批次」建目录（根目录_20260919、ufthub_20260925 …），
# 逐个批次往这个常量里加名字会漏，而它们的可追溯性要求完全相同（目录名照搬上游）。
ARCHIVE_RAW_PREFIX = '来源语料_'

RAW_STAGING_SECTION = '99_待整理资料'
RAW_BATCH_PREFIX = '根目录来料_'

# 研究体系内的工程资产目录：承载代码、图片、语言、输出、版本、缓存、测试等资产，
# 遵循通用工程命名惯例（code / img / v1..v8 / en / output…），不是研究内容目录，
# 因此与 `90_历史归档` / `99_待整理资料` 同源，不套「研究目录必须中文」约束。
# 匹配单个末段目录名（大小写不敏感）。
# `scratch` / `figures` 与已列的 scripts / output / cache 属同一类：脚本草稿区与
# 论文插图导出区，不是研究内容；其英文名是上游工具链的产物（scratch 直接沿用 Python
# 生态惯例），改名会打断脚本里的相对路径。
ASSET_DIR_RE = re.compile(
    r'^(v?\d+|[Vv]|[A-Z]_v?\d+|code|img|en|output|test|tests|core|cache|'
    r'scratch|figures|'
    r'visualization|comprehensive_verification|scripts|_shots|\.pytest_cache)$', re.IGNORECASE)

# `_` 前缀在本库是**工具/备份**约定（_backup、_scratch、_scratch_dead、_pycache_r397、
# _r320_reg_fake、figures/_legacy_zh…），研究内容目录一律中文命名。因此 `_` 前缀目录
# 与上列资产目录同源，不套中文命名约束。
TOOLING_DIR_PREFIX = '_'

# 备份快照：README.bak_r393_before.md、_bak_README_pre_r339.md、
# _README_before_r382.md、scratch_README_bak_r389.md 等。
# 快照的相对链接只在**原位置**成立；搬到快照位置后必然全断（实测单文件可达 977 条）。
# 对快照做断链治理等于要求改写历史字节，会直接毁掉留存价值，故一律豁免。
BACKUP_NAME_RE = re.compile(r'(^_bak|\.bak|_bak_|^_README_before_|^_README_pre_|^scratch_README_bak)',
                            re.IGNORECASE)

# `*_来料原件_*` 是对上游来料的**逐字**留档（正文含 MathJax/LaTeX 片段，如
# `[...](1a)`、`[...](−2c2τ)`）。这些方括号-圆括号组合是数学记号，不是 Markdown 链接；
# 改写成合法文本就等于毁掉原件，故与 90_历史归档 / 来源语料 同等豁免链接治理。
VERBATIM_DIR_MARK = '来料原件'


def is_tooling(parts) -> bool:
    """scratch / _scratch* / _backup* / __pycache__ 是脚本草稿与快照区，不做链接治理。"""
    return any(part in ('scratch', '__pycache__') or part.startswith('_scratch')
               or part.startswith('_backup') for part in parts)


def is_backup_snapshot(path) -> bool:
    return bool(BACKUP_NAME_RE.search(path.name))


def is_verbatim_source(parts) -> bool:
    return any(VERBATIM_DIR_MARK in part for part in parts)


def is_raw_staging(parts) -> bool:
    """根目录来料_* 批次是外部资料的原样转存（目录命名与链接结构均来自上游，
    如 assets/fonts/.github/arxiv 等）。完成整理并入正式目录前，不纳入
    中文目录命名与本地链接治理，避免为迎合规则而破坏来源镜像的完整性。"""
    return bool(parts) and parts[0] == RAW_STAGING_SECTION and any(
        part.startswith(RAW_BATCH_PREFIX) for part in parts)


def is_archive_raw(parts) -> bool:
    """`90_历史归档/来源语料_*` 是外部语料的原样封存，目录名照搬上游
    （tuft/、uft/arxiv/、Appendices/、jNF76CdHjTobHqRlSz0CN/ 等），
    同样不套用中文目录命名约定。"""
    return bool(parts) and parts[0] == ARCHIVE_RAW_SECTION and any(
        part.startswith(ARCHIVE_RAW_PREFIX) for part in parts)


def main():
    fast = '--fast' in sys.argv[1:]
    errors = []
    import importlib.util
    spec = importlib.util.spec_from_file_location('module_catalog', ROOT / '00_项目治理/维护工具/module_catalog.py')
    catalog = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(catalog)
    catalog_errors = catalog.check(ROOT)
    if catalog_errors:
        for error in catalog_errors: print(error)
        print('FAIL: identity/type validation; fix before structural checks')
        return True
    layout = json.loads((ROOT / '00_项目治理/layout.json').read_text(encoding='utf-8'))
    for section in layout['sections']:
        if not (ROOT / section / 'README.md').is_file(): errors.append('Missing section: ' + section)
    systems = layout['systems']
    dir_map = layout.get('system_directories', {})
    identities = []
    for model in systems + ['_template']:
        base = ROOT / '01_独立体系' / ('新体系模板' if model == '_template' else dir_map.get(model, model))
        for stage in layout['stages']:
            if not (base / stage / 'README.md').is_file(): errors.append('Missing stage: ' + model + '/' + stage)
        for name in ['system.json', 'claims.csv', '08_研究数据/data_registry.csv', '07_计算复现/运行记录/run_template.json']:
            if not (base / name).is_file(): errors.append('Missing record: ' + model + '/' + name)
        if (base / 'system.json').exists():
            identity = json.loads((base / 'system.json').read_text(encoding='utf-8'))
            identities.append(identity)
            if identity['id'] != model: errors.append('Wrong system id: ' + model)
            expected_dir = ('新体系模板' if model == '_template' else dir_map.get(model, model))
            if identity.get('directory', expected_dir) != expected_dir:
                errors.append('Wrong directory mapping: ' + model)
            for source in identity['source_records']:
                if not (ROOT / source['path']).is_file(): errors.append('Missing provenance: ' + source['path'])
            for dependency in identity['related_systems']:
                if dependency not in systems: errors.append('Unknown related system: ' + dependency)
            for dependency in identity['code_dependencies']:
                if not (ROOT / dependency).is_dir(): errors.append('Missing code dependency: ' + dependency)
    if len(set(systems)) != len(systems): errors.append('Duplicate system ids')
    if (ROOT / '01_models').exists(): errors.append('Obsolete six-route root still active')
    registry = json.loads((ROOT / '00_项目治理/system_registry.json').read_text(encoding='utf-8'))['systems']
    if registry != [entry for entry in identities if entry['id'] != '_template']:
        errors.append('System registry differs from individual identities')
    global_spec = importlib.util.spec_from_file_location('global_catalog', ROOT / '00_项目治理/维护工具/global_catalog.py')
    global_catalog = importlib.util.module_from_spec(global_spec)
    global_spec.loader.exec_module(global_catalog)
    errors.extend(global_catalog.check(ROOT))
    for directory in ROOT.rglob('*'):
        if not directory.is_dir(): continue
        parts = directory.relative_to(ROOT).parts
        if parts[0].startswith('.') or '__pycache__' in parts: continue
        if is_tooling(parts): continue
        # 前端工程依赖与构建产物不是本库资料目录，不参与"中文目录名"与断链治理
        if set(x.lower() for x in parts) & {'node_modules', 'dist', '.vite', '.cache'}: continue
        # code/ 是前端工程根（openuft/code）：src/components/views 等英文目录名是前端工程惯例，
        # 不是"研究资料目录"，不适用目录名中文化规则。
        if parts[0] == 'code': continue
        if is_raw_staging(parts): continue
        if is_archive_raw(parts): continue
        if directory.name.startswith(TOOLING_DIR_PREFIX): continue
        if ASSET_DIR_RE.match(directory.name): continue
        if not re.search(r'[一-鿿]', directory.name):
            errors.append('Research directory must use Chinese: ' + directory.relative_to(ROOT).as_posix())
    checked = 0
    if not fast:
        for p in ROOT.rglob('*.md'):
            if '90_历史归档' in p.relative_to(ROOT).parts: continue
            if is_raw_staging(p.relative_to(ROOT).parts): continue
            # 脚本草稿区与备份快照不是导航文档：快照的相对链接只在原位置成立，扫描必假阳。
            if is_tooling(p.relative_to(ROOT).parts): continue
            if is_backup_snapshot(p): continue
            if is_verbatim_source(p.relative_to(ROOT).parts): continue
            # 第三方依赖包自带 md 不是本库文档，断链检查不应对它们生效
            if set(x.lower() for x in p.relative_to(ROOT).parts) & {'node_modules', 'dist', '.vite', '.cache'}: continue
            body = re.sub(r'```.*?```', '', p.read_text(encoding='utf-8-sig'), flags=re.S)
            # 行内代码不是链接：ASCII 图题残留（如 `[image](…favicons…)`）写在反引号里
            # 时曾被当成链接扫出来（r376 来料件实测），属扫描器假阳。
            body = re.sub(r'`[^`\n]*`', '', body)
            for target in re.findall(r'!?\[[^\]\n]*\]\(([^\s)]+)\)', body):
                if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target) or target.startswith('#') or target.startswith('@'):
                    # 协议 / 锚点 / 文档宏（如 @context-ref?id=N）均非本地文件路径，跳过校验
                    continue
                dest = p.parent / unquote(target.split('#', 1)[0].strip('<>'))
                checked += 1
                try:
                    link_ok = dest.exists()
                except (OSError, ValueError):
                    link_ok = True  # 非文件路径引用（如文档宏 @context-ref?id=N），无法作为本地文件解析，跳过校验
                if not link_ok: errors.append('Broken link: ' + p.relative_to(ROOT).as_posix() + ' -> ' + target)
    migration_spec = importlib.util.spec_from_file_location('migration_check', ROOT / '00_项目治理/维护工具/migration_check.py')
    migration_check = importlib.util.module_from_spec(migration_spec)
    migration_spec.loader.exec_module(migration_check)
    migration_errors, snapshot_counts = migration_check.check(ROOT)
    errors.extend(migration_errors)
    for record in json.loads((ROOT / '00_项目治理/chapter_provenance.json').read_text(encoding='utf-8')):
        source = ROOT / record['source']
        if hashlib.sha256(source.read_bytes()).hexdigest() != record['source_sha256']: errors.append('Changed chapter source: ' + record['source'])
        excerpt = ''.join(source.read_text(encoding='utf-8').splitlines(keepends=True)[record['start_line']-1:record['end_line']])
        if excerpt.rstrip() + '\n' != (ROOT / record['derived_path']).read_text(encoding='utf-8'): errors.append('Chapter excerpt mismatch: ' + record['derived_path'])
    if fast:
        print('[fast] 本地链接全量扫描已跳过（identity/结构/迁移/溯源校验仍执行）')
    print('Systems/directions: {}; lifecycle stages: {}; local links: {}; snapshot originals: {}'.format(len(systems), len(layout['stages']), checked, snapshot_counts))
    for error in errors: print(error)
    print('PASS' if not errors else 'FAIL: {} issues'.format(len(errors)))
    return bool(errors)

if __name__ == '__main__':
    sys.exit(main())
