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
    for ref, (kind, folder, item, _) in entries(ROOT).items():
        path = folder.relative_to(ROOT)
        row = dict(ref=ref, title=item['title'], kind=item['kind'], tags=item['tags'],
                   summary=item['summary'], load=(path / 'LOAD.md').as_posix(),
                   checks=(path / 'CHECKS.md').as_posix())
        for field in ('deliverable', 'stack', 'source_files'):
            if field in item:
                row[field] = item[field]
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

