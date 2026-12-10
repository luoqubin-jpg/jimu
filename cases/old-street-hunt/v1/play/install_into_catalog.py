"""Generate a portable AI index and add this pack to an existing local catalog."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TITLE = '里份游艺厅'
GAMES = {
    'old-street-hunt': ('老街寻物', 'hunt', ['在图里找东西', '照片找细节', '看线索点目标'],
                         '原创街景上的线索寻物，点击热点或文字选项完成三关。', 'config.js → hunt',
                         ['game-rounds', 'game-hotspots', 'game-score-feedback', 'game-result-replay', 'game-theme']),
    'museum-card-sort': ('文物归档', 'sort', ['把卡片按类别分组', '分类小游戏', '给物品归档'],
                         '根据材质点选类别，六题逐题给出正误反馈。', 'config.js → sort',
                         ['game-rounds', 'game-card-categories', 'game-score-feedback', 'game-result-replay', 'game-theme']),
    'lantern-tap-game': ('限时点灯', 'lights', ['点亮出现的目标', '20秒小游戏', '越快越好'],
                         '20 秒内点击移动目标，结束时显示点亮数量。', 'config.js → lights',
                         ['game-deadline', 'game-score-feedback', 'game-result-replay', 'game-theme']),
}
BRICKS = {
    'game-rounds': ('关卡与重试规则', ['下一关', '答错再试', '闯关进度'], 'engine.js → createGame / advance',
                    '数据驱动的逐关状态。配置答错重试或给反馈后推进。', '重复答题每关最多计一次，末关后退出答题态。'),
    'game-hotspots': ('图片百分比热点', ['看图寻宝', '点图片找目标', '图片点击区域'], 'config.js → hunt.objects；app.js → hunt',
                      '使用图片相对中心坐标和宽高百分比，配套文字选项。', '375 像素宽手机上热点与画面匹配，键盘可选文字按钮。'),
    'game-card-categories': ('卡片与类别判定', ['卡片分类', '选标签', '用类别分组'], 'config.js → sort；app.js → sort',
                             '将题库卡片关联到类别 ID，显示正误和正确类别。', '答错显示正确类别，该题不会被第二次计分。'),
    'game-deadline': ('基于截止时间的倒计时', ['20秒挑战', '计时', '超时结算'], 'config.js → lights.durationMs；engine.js → tick',
                      '按单调时间计算剩余时间，输入时同时检查截止时间。', '剩余时间归零后停止计分，重开获得全新截止时间。'),
    'game-score-feedback': ('记分与点击反馈', ['分数', '点中反馈', '防重复得分'], 'engine.js → answer；app.js → choose',
                            '每项有效动作只计一次，并显示及时反馈。', '连续点同一目标只命中一次，错选无分。'),
    'game-result-replay': ('结算与重玩', ['结束页', '再玩一局', '通关庆祝'], 'app.js → result / start；theme.css → .stage-result',
                           '结算信息和庆祝样式独立。重玩重新初始化本局状态。', '再次开局从首题和零分开始，减少动态效果时仍可查看成绩。'),
    'game-theme': ('统一视觉主题', ['老街风', '换颜色', '市集主题'], 'theme.css → :root',
                   '统一主题颜色、圆角、排版与移动端规则。', '替换主题后，触屏操作、焦点和文字可读。'),
}
SOURCES = {
    'old-street-hunt': ('Hidden Folks 官网', 'https://hiddenfolks.com/'),
    'museum-card-sort': ('Wordwall Group Sort', 'https://wordwall.net/about/template/group'),
    'lantern-tap-game': ('Human Benchmark Aim Trainer', 'https://humanbenchmark.com/tests/aim'),
}
RUNTIME = ('index.html', 'theme.css', 'config.js', 'engine.js', 'app.js', 'assets/hankou-lane.png',
           'README.md', 'AGENTS.md', 'AI-INDEX.json', 'SOURCES.md', 'CHECKS.md', 'tests/engine.test.cjs', 'install_into_catalog.py')


def create_index():
    data = {'title': TITLE, 'entry_point': 'index.html', 'verification': 'CHECKS.md', 'cases': [], 'elements': []}
    for key, (title, mode, aliases, summary, place, bricks) in GAMES.items():
        data['cases'].append(dict(id=key + '@1', title=title, mode=mode, aliases=aliases, summary=summary,
                                  edit_at=place, use=[ref + '@1' for ref in bricks]))
    for key, (title, aliases, place, summary, checks) in BRICKS.items():
        data['elements'].append(dict(id=key + '@1', title=title, aliases=aliases, edit_at=place, summary=summary, check=checks))
    return json.dumps(data, ensure_ascii=False, indent=2) + '\n'


def load_catalog(root):
    spec = importlib.util.spec_from_file_location('local_catalog', root / 'catalog.py')
    catalog = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(catalog)
    return catalog


def install(root):
    catalog = load_catalog(root)
    catalog.check(root, quiet=True)
    demo_path = 'cases/old-street-hunt/v1/play'
    runtime = root / demo_path
    for name in RUNTIME:
        local = runtime / name
        if local.exists() and local.read_bytes() != (HERE / name).read_bytes():
            raise ValueError('试玩文件已有本地修改，请保留并另存新版本：' + str(local))

    def base(key, title, kind, tags, summary):
        return dict(id=key, version=1, title=title, kind=kind, tags=['小游戏', *tags], summary=summary,
                    sources=[], tests=[])

    def save(group, metadata, load, checks):
        category = 'elements' if group == 'element' else 'cases'
        folder = root / category / metadata['id'] / 'v1'
        expected = {
            group + '.json': json.dumps(metadata, ensure_ascii=False, indent=2) + '\n',
            'LOAD.md': load.rstrip() + '\n', 'CHECKS.md': checks.rstrip() + '\n',
        }
        if folder.exists():
            if any(not (folder / name).is_file() or catalog.text_file(folder / name) != text
                   for name, text in expected.items()):
                raise ValueError('已有同编号的不同版本内容：' + str(folder))
        else:
            catalog.save_version(root, group, metadata, load, checks)
        return folder

    all_bricks = {}
    for key, (title, aliases, place, summary, checks) in BRICKS.items():
        metadata = base(key, title, '游戏组件', aliases, summary)
        metadata.update(reuse='原创规格及对应示例代码', stack='静态 HTML、CSS、JavaScript')
        load = '# ' + title + '\n\n' + summary + '\n\n实现入口位于 ' + demo_path + '/' + place + '。'
        all_bricks[key] = catalog.entry_digest(save('element', metadata, load, checks))
    for key, (title, _, aliases, summary, place, bricks) in GAMES.items():
        metadata = base(key, title, '小游戏', aliases, summary)
        name, url = SOURCES[key]
        metadata['sources'] = [dict(name=name, url=url, note='用于拆解一般交互机制', checked_on='2026-12-03')]
        metadata['tests'] = [dict(scenario=BRICKS[ref][0], expected=BRICKS[ref][4]) for ref in bricks]
        metadata.update(deliverable='可运行浏览器游戏、参数和验收步骤',
                        use=[dict(ref=ref + '@1', required=True, digest=all_bricks[ref]) for ref in bricks])
        load = '# ' + title + '\n\n' + summary + '\n\n打开 ' + demo_path + '/index.html。改版入口为 ' + place + '。'
        save('case', metadata, load, '按玩法走通一局并重玩，再检查手机宽度与键盘操作。')
    for name in RUNTIME:
        local = runtime / name
        if not local.exists():
            local.parent.mkdir(parents=True, exist_ok=True)
            with local.open('xb') as target, (HERE / name).open('rb') as original:
                shutil.copyfileobj(original, target)
    catalog.rebuild(root)
    catalog.check(root)
    print('三个小游戏和七块游戏积木可从菜单搜索。试玩页：' + str(runtime / 'index.html'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, nargs='?')
    parser.add_argument('--write-index', action='store_true')
    args = parser.parse_args()
    if args.write_index:
        (HERE / 'AI-INDEX.json').write_text(create_index(), encoding='utf-8', newline='\n')
    if args.root:
        install(args.root.resolve())
    if not args.root and not args.write_index:
        parser.error('请提供积木库路径或选择 --write-index')
