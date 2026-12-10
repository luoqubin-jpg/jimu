(() => {
  'use strict';
  const config = window.ArcadeConfig;
  const createGame = window.ArcadeEngine.createGame;
  const find = (id) => document.getElementById(id);
  const stage = find('stage');
  const action = find('action');
  const message = find('feedback');
  const navigation = [...document.querySelectorAll('[data-game]')];
  let key;
  let rules;
  let game;
  let ticker;
  let lamps = [];

  function make(tag, label, classname) {
    const item = document.createElement(tag);
    if (label) item.textContent = label;
    if (classname) item.className = classname;
    return item;
  }

  function say(text, status = '') {
    message.textContent = text;
    message.className = 'feedback ' + status;
  }

  function button(label, handler, classname) {
    const item = make('button', label, classname);
    item.type = 'button';
    item.addEventListener('click', handler);
    return item;
  }

  function select(selected) {
    clearInterval(ticker);
    key = selected;
    rules = config[key];
    game = createGame(rules);
    lamps = [];
    for (const tab of navigation) tab.setAttribute('aria-pressed', String(tab.dataset.game === key));
    find('title').textContent = rules.title;
    say('');
    render();
  }

  function start() {
    clearInterval(ticker);
    game.start(performance.now());
    say(key === 'lights' ? '点亮着的灯，再找下一盏。' : '');
    render();
    if (key === 'lights') ticker = setInterval(clock, 100);
    focusChoices();
  }

  function focusChoices() {
    if (key === 'hunt') stage.querySelector('.choices button')?.focus({ preventScroll: true });
    else stage.querySelector('button')?.focus({ preventScroll: true });
  }

  function clock() {
    const left = game.tick(performance.now());
    find('progress').textContent = Math.ceil(left / 1000) + ' 秒';
    if (game.state.phase === 'ended') {
      clearInterval(ticker);
      say('时间到。');
      render();
      action.focus({ preventScroll: true });
    }
  }

  function choose(value) {
    const result = game.answer(value, performance.now());
    if (!result) return;
    if (key === 'lights') {
      if (result.correct) {
        find('score').textContent = game.state.score;
        lamps.forEach(paintLamp);
      }
      return;
    }
    const round = rules.rounds[game.state.round];
    const category = key === 'sort' ? rules.groups.find((group) => group.id === round.answer).label : '';
    say(result.correct
      ? (key === 'hunt' ? round.detail : '归档正确。')
      : (key === 'hunt' ? '还差一点，再看看线索。' : '这件物品属于' + category + '。'), result.correct ? 'good' : 'bad');
    if (game.state.phase === 'feedback') {
      render();
      action.focus({ preventScroll: true });
    }
  }

  function next() {
    game.advance();
    say('');
    render();
    if (game.state.phase === 'playing') focusChoices();
    else action.focus({ preventScroll: true });
  }

  function hunt() {
    const area = make('div', '', 'scene');
    const image = make('img');
    image.src = rules.image;
    image.alt = rules.imageAlt;
    area.append(image);
    if (game.state.phase === 'ready') return area;
    const choices = make('div', '', 'choices');
    for (const object of rules.objects) {
      const point = button('', () => choose(object.id), 'hotspot');
      Object.assign(point.style, { left: object.x + '%', top: object.y + '%', width: object.width + '%', height: object.height + '%' });
      point.setAttribute('aria-label', object.label);
      point.tabIndex = -1;
      point.disabled = game.state.phase === 'feedback';
      if (game.state.feedback?.correct && game.state.feedback.choice === object.id) point.classList.add('correct');
      area.append(point);
      const choice = button(object.label, () => choose(object.id));
      choice.disabled = game.state.phase === 'feedback';
      choices.append(choice);
    }
    const view = make('div');
    view.append(area, choices);
    return view;
  }

  function sort() {
    const board = make('div', '', 'sort-board');
    const round = rules.rounds[game.state.round];
    const artifact = make('div', round.glyph, 'artifact');
    artifact.setAttribute('aria-hidden', 'true');
    const choices = make('div', '', 'choices');
    for (const group of rules.groups) {
      const choice = button(group.label, () => choose(group.id));
      choice.disabled = game.state.phase !== 'playing';
      choices.append(choice);
    }
    board.append(artifact, make('h2', round.name), make('p', round.detail), choices);
    return board;
  }

  function paintLamp(item, index) {
    const lit = index === game.state.target;
    item.classList.toggle('lit', lit);
    item.textContent = lit ? '✦' : '◌';
    item.setAttribute('aria-label', '第 ' + (index + 1) + ' 盏灯' + (lit ? '，已点亮' : ''));
  }

  function lights() {
    const board = make('div', '', 'light-board');
    const grid = make('div', '', 'light-grid');
    lamps = Array.from({ length: rules.choices }, (_, i) => {
      const item = button('', () => choose(i));
      item.disabled = game.state.phase !== 'playing';
      paintLamp(item, i);
      return item;
    });
    grid.append(...lamps);
    board.append(grid);
    return board;
  }

  function result() {
    const box = make('div', '', 'stage-result');
    box.append(make('span', rules.stamp, 'seal'), make('h2', '本局结束'),
      make('p', key === 'lights' ? '点亮 ' + game.state.score + ' 盏灯' : '答对 ' + game.state.score + ' / ' + rules.rounds.length));
    return box;
  }

  function render() {
    const phase = game.state.phase;
    const timed = key === 'lights';
    find('score').textContent = game.state.score;
    find('progress-label').textContent = timed ? '剩余时间' : '进度';
    find('progress').textContent = timed
      ? (phase === 'ended' ? 0 : rules.durationMs / 1000) + ' 秒'
      : Math.min(game.state.round + Number(phase !== 'ready'), rules.rounds.length) + ' / ' + rules.rounds.length;
    find('instructions').textContent = phase === 'ended'
      ? '可以再玩一局，也可以从顶部切换玩法。'
      : key === 'hunt' && phase !== 'ready' ? rules.rounds[game.state.round].clue : rules.description;
    action.hidden = phase === 'playing';
    action.textContent = phase === 'feedback' ? (game.state.round + 1 === rules.rounds.length ? '查看成绩' : '下一关')
      : phase === 'ended' ? '再玩一次' : '开始游戏';
    stage.replaceChildren(phase === 'ended' ? result() : ({ hunt, sort, lights })[key]());
  }

  action.addEventListener('click', () => game.state.phase === 'feedback' ? next() : start());
  for (const tab of navigation) tab.addEventListener('click', () => {
    if (tab.dataset.game !== key) select(tab.dataset.game);
  });
  select('hunt');
})();