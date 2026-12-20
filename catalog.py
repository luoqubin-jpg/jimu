"""本地案例与积木库。Python 标准库实现。"""

import argparse
from contextlib import closing
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlparse
from zipfile import ZipFile, ZIP_DEFLATED


APP = Path(__file__).resolve().parent
SCHEMA = APP / 'schema.sql'
KEY = re.compile(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*')
TABLES = {'case': 'cases', 'element': 'elements'}


class CatalogError(Exception):
    pass


def text_file(path):
    return path.read_text(encoding='utf-8-sig')


def write_new(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text.rstrip() + '\n')


def require_text(record, field):
    value = record[field]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{field} 必须是非空文字')
    return value.strip()


def entries(root):
    result = {}
    families = {}
    for entry_type, directory in TABLES.items():
        for manifest in sorted((root / directory).glob(f'*/*/{entry_type}.json')):
            folder = manifest.parent
            try:
                if not folder.resolve().is_relative_to(root):
                    raise ValueError('目录须位于案例库内')
                item = json.loads(text_file(manifest))
                key = require_text(item, 'id')
                version = item['version']
                if not KEY.fullmatch(key) or type(version) is not int or version < 1:
                    raise ValueError('编号或版本格式错误')
                if folder.relative_to(root).parts != (directory, key, f'v{version}'):
                    raise ValueError('目录与编号或版本不一致')
                if families.setdefault(key, entry_type) != entry_type:
                    raise ValueError('案例和积木的编号须唯一')
                for name in ('title', 'kind', 'summary'):
                    require_text(item, name)
                if not isinstance(item['tags'], list) or any(not isinstance(tag, str) or not tag.strip() for tag in item['tags']):
                    raise ValueError('tags 须为文字列表')
                for field in ('sources', 'tests'):
                    if not isinstance(item.get(field, []), list):
                        raise ValueError(f'{field} 须为列表')
                for source in item.get('sources', []):
                    require_text(source, 'name')
                    link = urlparse(require_text(source, 'url'))
                    if link.scheme not in ('https', 'http') or not link.netloc:
                        raise ValueError('来源网址须为有效的 HTTP 或 HTTPS 地址')
                    if source.get('checked_on'):
                        date.fromisoformat(source['checked_on'])
                for test in item.get('tests', []):
                    require_text(test, 'scenario')
                    require_text(test, 'expected')
                for filename in ('LOAD.md', 'CHECKS.md'):
                    path = folder / filename
                    if not path.resolve().is_relative_to(folder) or not text_file(path).strip():
                        raise ValueError(f'{filename} 不在条目目录内或内容为空')
                if entry_type == 'case':
                    require_text(item, 'deliverable')
                    if not isinstance(item['use'], list):
                        raise ValueError('use 须为已选积木列表')
                else:
                    require_text(item, 'reuse')
                    require_text(item, 'stack')
                ref = f'{key}@{version}'
                digest = entry_digest(folder)
                result[ref] = (entry_type, folder, item, digest)
            except (OSError, ValueError, TypeError, AttributeError, KeyError) as error:
                raise CatalogError(f'{manifest.relative_to(root)} · {error}') from error
    for ref, (entry_type, _, item, _) in result.items():
        if entry_type != 'case':
            continue
        used = set()
        for use in item['use']:
            if not isinstance(use, dict) or not isinstance(use.get('ref'), str):
                raise CatalogError(f'{ref} · use 中的每一项须有版本编号')
            child = use['ref']
            if child not in result or result[child][0] != 'element':
                raise CatalogError(f'{ref} · 找不到积木版本 {child}')
            if child in used or type(use.get('required', True)) is not bool:
                raise CatalogError(f'{ref} · 积木重复或 required 格式错误 · {child}')
            if 'digest' in use and use['digest'] != result[child][3]:
                raise CatalogError(f'{ref} · 已引用的积木 {child} 被原地修改。请恢复原版，另建新版本。')
            used.add(child)
    return result


def entry_digest(folder):
    digest = hashlib.sha256()
    for path in sorted(folder.rglob('*')):
        if path.is_file():
            if not path.resolve().is_relative_to(folder):
                raise ValueError(f'发现指向版本目录之外的文件 · {path.name}')
            digest.update(path.relative_to(folder).as_posix().encode('utf-8') + b'\0')
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def connect(path, *, readonly=False):
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True) if readonly else sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


def rebuild(root):
    records = entries(root)
    with TemporaryDirectory(prefix='.catalog-', dir=root) as work:
        staged = Path(work) / 'catalog.sqlite'
        with closing(connect(staged)) as db, db:
            db.executescript(text_file(SCHEMA))
            for ref, (entry_type, folder, item, digest) in records.items():
                base = (ref, item['id'], item['version'], item['title'], item['kind'], json.dumps(item['tags'], ensure_ascii=False), item['summary'])
                location = (folder.relative_to(root).as_posix(), digest)
                if entry_type == 'case':
                    db.execute('INSERT INTO cases VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (*base, item['deliverable'], *location))
                else:
                    db.execute('INSERT INTO elements VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (*base, item['reuse'], item['stack'], *location))
                owner = (ref, None) if entry_type == 'case' else (None, ref)
                for source in item.get('sources', []):
                    db.execute('INSERT INTO sources VALUES (?, ?, ?, ?, ?, ?)',
                               (*owner, source['name'], source['url'], source.get('checked_on', ''), source.get('note', '')))
                for position, test in enumerate(item.get('tests', []), 1):
                    db.execute('INSERT INTO test_cases VALUES (?, ?, ?, ?, ?)', (*owner, position, test['scenario'], test['expected']))
            for ref, (entry_type, _, item, _) in records.items():
                if entry_type == 'case':
                    db.executemany('INSERT INTO case_elements VALUES (?, ?, ?, ?)',
                                   ((ref, use['ref'], position, use.get('required', True)) for position, use in enumerate(item['use'], 1)))
        staged.replace(root / 'catalog.sqlite')
    cases = sum(entry[0] == 'case' for entry in records.values())
    print(f'索引已更新 · 案例版本 {cases} · 积木版本 {len(records) - cases}')


def open_index(root):
    path = root / 'catalog.sqlite'
    if not path.exists():
        raise CatalogError('找不到 catalog.sqlite。先运行 rebuild。')
    return closing(connect(path, readonly=True))


def record(db, selector):
    column = 'ref' if '@' in selector else 'id'
    for kind, table in TABLES.items():
        row = db.execute(f'SELECT * FROM {table} WHERE {column} = ? ORDER BY version DESC LIMIT 1', (selector,)).fetchone()
        if row is not None:
            return kind, row
    raise CatalogError(f'找不到条目 {selector}')


def verify_row(root, row):
    folder = (root / row['folder']).resolve()
    if not folder.is_relative_to(root) or not folder.is_dir() or entry_digest(folder) != row['digest']:
        raise CatalogError(f"{row['ref']} · 文件与索引不同步。请检查文件后运行 rebuild。")
    return folder


def search(root, query='', kind=None, tag=None, entry_type=None, all_versions=False):
    terms = query.casefold().split()
    matches = 0
    with open_index(root) as db:
        for group, table in TABLES.items():
            if entry_type and entry_type != group:
                continue
            rows = db.execute(f'SELECT * FROM {table} ORDER BY id, version DESC')
            seen = set()
            for row in rows:
                if not all_versions and row['id'] in seen:
                    continue
                seen.add(row['id'])
                tags = json.loads(row['tags'])
                if kind and kind != row['kind'] or tag and tag.casefold() not in {word.casefold() for word in tags}:
                    continue
                searchable = ' '.join(str(value) for column, value in dict(row).items() if column not in {'digest', 'folder'}).casefold()
                if all(term in searchable for term in terms):
                    label = '案例' if group == 'case' else '积木'
                    print(f"{row['ref']}  [{label} / {row['kind']}] {row['title']}  {'、'.join(tags)}")
                    matches += 1
    if not matches:
        print('没有匹配条目。可以试试更短的关键词或去掉筛选。')


def show(root, selector):
    with open_index(root) as db:
        group, row = record(db, selector)
        folder = verify_row(root, row)
        owner_field = f'{group}_ref'
        print(f"{row['title']} · {row['ref']} · {row['kind']}\n{row['summary']}")
        if group == 'case':
            print(f"交付物 · {row['deliverable']}")
            for child in case_members(db, row['ref'], json.loads(text_file(folder / 'case.json'))):
                print(f"  {'必需' if child['required'] else '可选'} · {child['element_ref']}")
        else:
            print(f"复用范围 · {row['reuse']}\n技术依赖 · {row['stack']}")
        for source in db.execute(f'SELECT * FROM sources WHERE {owner_field} = ?', (row['ref'],)):
            print(f"来源 · {source['name']} · {source['url']}")
        print(folder)


def case_members(db, ref, item):
    rows = db.execute('''SELECT element_ref, position, required, elements.digest
                         FROM case_elements JOIN elements ON element_ref = elements.ref
                         WHERE case_ref = ? ORDER BY position''', (ref,)).fetchall()
    actual = [(row['element_ref'], row['position'], row['required']) for row in rows]
    expected = [(use['ref'], position, use.get('required', True)) for position, use in enumerate(item['use'], 1)]
    if actual != expected:
        raise CatalogError(f'{ref} · SQLite 的组合与 case.json 不一致。请重建索引。')
    for row, use in zip(rows, item['use']):
        if 'digest' in use and use['digest'] != row['digest']:
            raise CatalogError(f"{ref} · 积木校验不一致 · {use['ref']}")
    return rows


def add_tests(db, group, row, folder, checks):
    rows = db.execute(f'SELECT * FROM test_cases WHERE {group}_ref = ? ORDER BY position', (row['ref'],))
    checks.append(f"# {row['title']} · {row['ref']}\n\n{text_file(folder / 'CHECKS.md').strip()}")
    checks.extend(f"- {test['scenario']} → {test['expected']}" for test in rows)


def export(root, selectors, out=None, checks_out=None, required_only=False):
    parts = ['# 现场 AI 指令包\n\n按下列积木处理当前订单。以当前订单和甲方确认材料为准，使用已获授权的素材。\n'
             '请把需要确认的关键输入列出来，并区分已验证与待验证的成果。']
    checks = []
    included = set()
    with open_index(root) as db:
        for selector in selectors:
            group, row = record(db, selector)
            pending = [(group, row)]
            if group == 'case':
                folder = verify_row(root, row)
                children = case_members(db, row['ref'], json.loads(text_file(folder / 'case.json')))
                pending.extend(record(db, child['element_ref']) for child in children if not required_only or child['required'])
            for item_group, item in pending:
                if item['ref'] in included:
                    continue
                included.add(item['ref'])
                folder = verify_row(root, item)
                parts.append(f"## {item['title']} · {item['ref']}\n\n{text_file(folder / 'LOAD.md').strip()}")
                add_tests(db, item_group, item, folder, checks)
    if (root / 'design' / 'routes.json').is_file():
        from scripts.design import export_guide
        guide, acceptance_guide = export_guide(root, included)
        if guide:
            parts.insert(1, guide)
            checks.append(acceptance_guide)
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    target = out or root / 'exports' / f'{selectors[0]}-{stamp}-LOAD.txt'
    acceptance = checks_out or target.with_name(f'{target.stem}-CHECKS.md')
    if target.resolve() == acceptance.resolve() or target.exists() or acceptance.exists():
        raise CatalogError('导出路径重合或已存在。请选择新的文件名。')
    write_new(target, '\n\n'.join(parts))
    try:
        write_new(acceptance, '\n\n'.join(checks))
    except OSError:
        target.unlink(missing_ok=True)
        raise
    print(f'AI 指令 · {target}\n验收题 · {acceptance}')


def resolve_use(root, selectors):
    if not selectors:
        return []
    with open_index(root) as db:
        result = []
        seen = set()
        for selector in selectors:
            group, row = record(db, selector)
            if group != 'element' or row['ref'] in seen:
                raise CatalogError(f'须选择不同的积木版本 · {selector}')
            verify_row(root, row)
            seen.add(row['ref'])
            result.append({'ref': row['ref'], 'required': True, 'digest': row['digest']})
    return result


def save_version(root, group, item, body, checks, previous=None):
    folder = root / TABLES[group] / item['id'] / f"v{item['version']}"
    if not folder.resolve().is_relative_to(root):
        raise CatalogError('版本目录须位于案例库内')
    folder.parent.mkdir(parents=True, exist_ok=True)
    if folder.exists():
        raise CatalogError(f'版本目录已存在 · {folder}')
    manifest = f'{group}.json'
    with TemporaryDirectory(prefix='.writing-', dir=folder.parent) as work:
        staging = Path(work) / 'version'
        if previous:
            for path in previous.rglob('*'):
                rel = path.relative_to(previous)
                if path.is_file() and rel.as_posix() not in {manifest, 'LOAD.md', 'CHECKS.md'}:
                    target = staging / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('xb') as stream:
                        stream.write(path.read_bytes())
        write_new(staging / 'LOAD.md', body)
        write_new(staging / 'CHECKS.md', checks)
        write_new(staging / manifest, json.dumps(item, ensure_ascii=False, indent=2))
        staging.rename(folder)
    return folder


def commit_version(root, group, item, body, checks, previous=None):
    entries(root)
    folder = save_version(root, group, item, body, checks, previous)
    original = entry_digest(folder)
    try:
        rebuild(root)
    except (OSError, CatalogError, ValueError, sqlite3.Error) as error:
        try:
            if not folder.resolve().is_relative_to(root) or entry_digest(folder) != original:
                raise CatalogError(f'新版本已被修改，请检查 {folder}')
            with TemporaryDirectory(prefix='.rollback-', dir=folder.parent) as work:
                folder.rename(Path(work) / 'version')
            if not any(folder.parent.iterdir()):
                folder.parent.rmdir()
        except (OSError, ValueError, CatalogError) as rollback_error:
            raise CatalogError(f'索引更新失败 · {error}。无法自动回退 · {rollback_error}') from error
        raise
    return folder


def new(root, group, key, title, kind, tags, source_file=None, chosen=None):
    if not KEY.fullmatch(key):
        raise CatalogError('编号须使用小写英文字母开头，允许数字和单个连字符。')
    if not title.strip() or not kind.strip() or any(not tag.strip() for tag in tags):
        raise CatalogError('名称、分类和填写的标签须有内容。')
    if any((root / directory / key).exists() for directory in TABLES.values()):
        raise CatalogError(f'{key} 已存在。请使用 revise 创建新版本。')
    item = {'id': key, 'version': 1, 'title': title.strip(), 'kind': kind.strip(), 'tags': tags,
            'summary': title.strip(), 'sources': [], 'tests': []}
    if group == 'case':
        item.update(deliverable='按本单约定交付', use=resolve_use(root, chosen))
    else:
        item.update(reuse='按入库资料确认使用范围', stack='由订单确定')
    body = text_file(source_file) if source_file else '# ' + title + '\n\n待编辑。请填写适用范围、输入、执行规则和输出示例。'
    if not body.strip():
        raise CatalogError('素材文件为空。')
    folder = commit_version(root, group, item, body, '# 验收\n\n待补充测试场景及预期结果。')
    print(f'已新建 · {folder}')


def revise(root, selector, source_file=None, chosen=None):
    with open_index(root) as db:
        group, row = record(db, selector)
        folder = verify_row(root, row)
        _, latest = record(db, row['id'])
    if group != 'case' and chosen is not None:
        raise CatalogError('只有案例可以设置所引用的积木。')
    item = json.loads(text_file(folder / f'{group}.json'))
    item['version'] = latest['version'] + 1
    if chosen is not None:
        item['use'] = resolve_use(root, chosen)
    body = text_file(source_file) if source_file else text_file(folder / 'LOAD.md')
    if not body.strip():
        raise CatalogError('素材文件为空。')
    saved = commit_version(root, group, item, body, text_file(folder / 'CHECKS.md'), folder)
    print(f'已创建新版本 · {saved}')


def check(root, *, quiet=False):
    records = entries(root)
    current = {ref: entry[3] for ref, entry in records.items()}
    with open_index(root) as db:
        if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok' or db.execute('PRAGMA foreign_key_check').fetchone():
            raise CatalogError('SQLite 完整性检查失败。可从素材目录重新构建索引。')
        indexed = dict(db.execute('SELECT ref, digest FROM cases UNION ALL SELECT ref, digest FROM elements').fetchall())
        for ref, (group, _, item, _) in records.items():
            if group == 'case':
                case_members(db, ref, item)
    differences = sorted(ref for ref in current.keys() | indexed.keys() if current.get(ref) != indexed.get(ref))
    if differences:
        raise CatalogError(f"文件与索引不同步 · {', '.join(differences)}。检查后运行 rebuild。")
    if not quiet:
        print(f'检查通过 · {len(current)} 个版本 · 文件、引用和 SQLite 数据一致')
    return current


def backup(root, out=None):
    snapshot = check(root, quiet=True)
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    target = out or root / 'backups' / f'library-{stamp}.zip'
    if any(target.resolve().is_relative_to(root / directory) for directory in TABLES.values()):
        raise CatalogError('请选择素材目录之外的备份路径。')
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise CatalogError('备份文件已存在。请选择新的文件名。')
    with TemporaryDirectory(prefix='.backup-', dir=target.parent) as work:
        staged = Path(work) / 'backup.zip'
        with ZipFile(staged, 'x', ZIP_DEFLATED) as archive:
            archive.write(root / 'catalog.sqlite', 'catalog.sqlite')
            for _, folder, _, _ in entries(root).values():
                for path in sorted(folder.rglob('*')):
                    if path.is_file():
                        archive.write(path, path.relative_to(root).as_posix())
            runtime = [APP / name for name in ('catalog.py', 'schema.sql', 'README.md', '打开积木库.cmd')]
            for relative in (
                'AGENTS.md',
                'AI-INDEX.json',
                'scripts/build_ai_index.py',
                'docs/前端设计室.html',
                'docs/前端设计拆解.md',
                'docs/前端设计验收.md',
                'docs/前端设计预览.png',
                'design/START.md',
                'design/references.json',
                'design/routes.json',
                'design/studio.js',
                'design/engine.js',
                'design/check-ui.mjs',
                'design/studio.html',
                'scripts/design.py',
                'scripts/build_design_page.py',
                'tests/design_browser.py',
                'tests/design_core.cjs',
                'tests/design-orders.json',
            ):
                path = root / relative
                if path.is_file():
                    archive.write(path, relative)
            runtime.extend(sorted((APP / 'tests').glob('test_*.py')))
            for path in runtime:
                if path.is_file():
                    archive.write(path, path.relative_to(APP).as_posix())
        if check(root, quiet=True) != snapshot:
            raise CatalogError('备份期间资料发生变化。请重新备份。')
        staged.rename(target)
    print(f'库备份 · {target}')


MENU = '''
积木库
1 搜索    2 查看详情    3 导出案例或积木
4 新增积木    5 新增案例    6 升版
7 重建索引    8 检查    9 备份    0 退出
11 用一句话搭前端，匹配视觉、功能和反馈
'''


def menu(root):
    while True:
        print(MENU)
        try:
            action = input('选择编号 > ').strip()
            if action == '0':
                return
            if action == '1':
                search(root, input('关键词，可留空 > '))
            elif action == '2':
                show(root, input('编号，如 govuk-chat 或 govuk-chat@1 > ').strip())
            elif action == '3':
                selectors = input('编号，多个用空格分隔 > ').split()
                if selectors:
                    export(root, selectors)
            elif action in {'4', '5'}:
                group = 'element' if action == '4' else 'case'
                key = input('英文编号，如 gallery-cards > ').strip()
                title = input('中文名称 > ')
                kind = input('分类 > ')
                tags = input('标签，多个用空格分隔 > ').split()
                chosen = input('选用积木编号，空格分隔，可留空 > ').split() if group == 'case' else None
                new(root, group, key, title, kind, tags, chosen=chosen)
            elif action == '6':
                selector = input('要升版的编号 > ').strip()
                with open_index(root) as db:
                    group, _ = record(db, selector)
                chosen = input('要改用的积木编号，空格分隔，留空保留原组合 > ').split() if group == 'case' else None
                revise(root, selector, chosen=chosen or None)
            elif action == '7':
                rebuild(root)
            elif action == '8':
                check(root)
            elif action == '9':
                backup(root)
            elif action == '11':
                from scripts.design import interactive
                interactive(root)
            else:
                print('请输入菜单上的编号。')
        except (EOFError, KeyboardInterrupt):
            return
        except (CatalogError, OSError, ValueError, sqlite3.Error) as error:
            print(f'操作失败 · {error}')


def cli():
    parser = argparse.ArgumentParser(description='本地积木库')
    parser.add_argument('--root', type=Path, default=APP, help='修改案例库根目录')
    commands = parser.add_subparsers(dest='command', required=True)
    for command in ('rebuild', 'check', 'menu'):
        commands.add_parser(command)
    find = commands.add_parser('search')
    find.add_argument('query', nargs='?', default='')
    find.add_argument('--kind')
    find.add_argument('--tag')
    find.add_argument('--type', choices=TABLES)
    find.add_argument('--all', action='store_true')
    commands.add_parser('show').add_argument('selector')
    if (APP / 'scripts' / 'design.py').is_file():
        from scripts.design import arguments
        arguments(commands.add_parser('design', help='读中文需求，选择前端积木与示例'))
    output = commands.add_parser('export')
    output.add_argument('selectors', nargs='+')
    output.add_argument('--out', type=Path)
    output.add_argument('--checks-out', type=Path)
    output.add_argument('--required-only', action='store_true')
    commands.add_parser('backup').add_argument('--out', type=Path)
    for group in TABLES:
        create = commands.add_parser(f'new-{group}')
        create.add_argument('key')
        create.add_argument('title')
        create.add_argument('--kind', required=True)
        create.add_argument('--tags', nargs='*', default=[])
        create.add_argument('--from', dest='source_file', type=Path)
        if group == 'case':
            create.add_argument('--use', nargs='*')
    update = commands.add_parser('revise')
    update.add_argument('selector')
    update.add_argument('--from', dest='source_file', type=Path)
    update.add_argument('--use', nargs='*')
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        match args.command:
            case 'rebuild': rebuild(root)
            case 'check': check(root)
            case 'menu': menu(root)
            case 'design':
                from scripts.design import execute
                execute(root,args)
            case 'search': search(root, args.query, args.kind, args.tag, args.type, args.all)
            case 'show': show(root, args.selector)
            case 'export': export(root, args.selectors, args.out, args.checks_out, args.required_only)
            case 'backup': backup(root, args.out)
            case 'new-element' | 'new-case': new(root, args.command[4:], args.key, args.title, args.kind, args.tags, args.source_file, getattr(args, 'use', None))
            case 'revise': revise(root, args.selector, args.source_file, args.use)
    except (CatalogError, OSError, ValueError, sqlite3.Error) as error:
        print(f'操作失败 · {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(cli())
