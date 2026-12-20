"""Build/check the portable AI index from the versioned catalog manifests."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from catalog import entries


def render():
    index = {'schema': 1, 'instructions': 'AGENTS.md', 'cases': [], 'elements': []}
    if (ROOT / 'design/routes.json').is_file():
        import scripts.design as planner
        db = planner.data(ROOT)
        index['design'] = {
            'start': 'design/START.md', 'studio': planner.DESIGN_PAGE,
            'command': 'python -B -X utf8 catalog.py design "页面需求"',
            'rules': 'design/routes.json', 'research': 'docs/前端设计拆解.md',
            'note': '先选业务与范围，再选一个视觉方向。只改一处时仅取命中组件。没有运行环境就按 start 的表格执行。',
            'directions': {k: {'ref': 'ui-'+k+'@1', 'title': v['name'], 'use': v['forWhat']}
                           for k,v in db['profiles'].items()},
            'local': db['rules']['refs']['core'],
            'tasks': [{'intent': t['name'], 'base': t['base'], 'direction': 'ui-'+t['style']+'@1'}
                      for t in db['rules']['tasks'] if t['base']]
        }
    for ref, (kind, folder, item, _) in entries(ROOT).items():
        path = folder.relative_to(ROOT)
        row = dict(ref=ref, title=item['title'], kind=item['kind'], tags=item['tags'],
                   summary=item['summary'], load=(path / 'LOAD.md').as_posix(),
                   checks=(path / 'CHECKS.md').as_posix())
        for field in ('deliverable', 'stack', 'source_files'):
            if field in item:
                row[field] = item[field]
        if 'design' in item:
            meta=item['design']
            row['design'] = {'key':meta['key'], 'code':(path/meta['code']).as_posix()}
            if 'demo' in meta:
                row['demo']=(path/meta['demo']).as_posix()
                row['design'].update(references=meta['sources'], example=meta['example'],
                                     interaction=meta['tryIt'], palette=meta['colors'])
        if kind == 'case':
            row['use'] = [{key: child.get(key, True) for key in ('ref', 'required')} for child in item['use']]
        for filename, field in (('SOURCE.md', 'source_notes'), ('PREVIEW.md', 'preview'), ('AI-INDEX.json', 'detail_index')):
            if (folder / filename).is_file():
                row[field] = (path / filename).as_posix()
        if item['id'] in {'lantern-tap-game', 'museum-card-sort', 'old-street-hunt'}:
            row['demo'] = 'cases/old-street-hunt/v1/play/index.html'
        index[kind + 's'].append(row)
    return json.dumps(index, ensure_ascii=False, indent=2) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    output = ROOT / 'AI-INDEX.json'
    data = render()
    if args.check:
        if not output.exists() or output.read_text(encoding='utf-8') != data:
            parser.exit(1, 'AI-INDEX.json 已过期，请重新生成。\n')
    else:
        output.write_text(data, encoding='utf-8', newline='\n')
    index = json.loads(data)
    print(f"AI 索引 · {len(index['cases'])} 个案例版本 · {len(index['elements'])} 个积木版本")

