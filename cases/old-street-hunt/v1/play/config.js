window.ArcadeConfig = {
  hunt: {
    title: '老街寻物', stamp: '寻物', description: '循着线索，在一张老街插画里找齐三件小东西。',
    mode: 'rounds', image: 'assets/hankou-lane.png', imageAlt: '一条红砖老巷，画面中有自行车、路灯和鱼形招牌',
    objects: [
      { id: 'lamp', label: '黄铜街灯', x: 43.8, y: 24.3, width: 10, height: 18 },
      { id: 'fish', label: '金鱼招牌', x: 86.5, y: 21.7, width: 13, height: 15 },
      { id: 'bike', label: '绿色自行车', x: 49.4, y: 75.5, width: 26, height: 34 },
    ],
    rounds: [
      { clue: '它不在水里游，却挂在屋檐下迎客。', answer: 'fish', detail: '找到了金鱼招牌。' },
      { clue: '它有两个轮子，静静靠着红砖墙。', answer: 'bike', detail: '找到了绿色自行车。' },
      { clue: '天色一暗，它就替行人照路。', answer: 'lamp', detail: '找到了黄铜街灯。' },
    ],
  },
  sort: {
    title: '文物归档', stamp: '归档', description: '六件物品等着归位。读一读材质，把它送入对应的收藏柜。',
    mode: 'rounds', retry: false,
    groups: [{ id: 'paper', label: '纸品', glyph: '▤' }, { id: 'metal', label: '金属', glyph: '✦' }, { id: 'ceramic', label: '陶瓷', glyph: '◒' }],
    rounds: [
      { name: '手写明信片', detail: '厚卡纸上写着手绘地图。', answer: 'paper', glyph: '✉' },
      { name: '黄铜挂锁', detail: '摸起来冰凉，表面有浅浅的铜绿。', answer: 'metal', glyph: '⌑' },
      { name: '青花杯', detail: '经烧制的杯身，釉下画着蓝色花枝。', answer: 'ceramic', glyph: '◒' },
      { name: '旧电影票', detail: '印在薄纸上的座位号。', answer: 'paper', glyph: '▤' },
      { name: '铜制铃铛', detail: '金属薄壳轻碰就会响。', answer: 'metal', glyph: '◇' },
      { name: '素白陶罐', detail: '黏土成型后入窑烧制。', answer: 'ceramic', glyph: '◉' },
    ],
  },
  lights: {
    title: '限时点灯', stamp: '点灯', description: '20 秒内，尽可能点亮每一盏出现的灯。',
    mode: 'timed', choices: 9, durationMs: 20000,
  },
};