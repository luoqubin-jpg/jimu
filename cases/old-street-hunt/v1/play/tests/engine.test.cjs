const assert = require('node:assert/strict');
const { test } = require('node:test');
const { createGame, nextTarget } = require('../engine.js');

test('rounds support wrong answers, feedback, one score per round, completion and replay', () => {
  const game = createGame({ mode: 'rounds', rounds: [{ answer: 'fish' }, { answer: 'seal' }] });
  game.start(0);
  assert.equal(game.answer('door', 1).correct, false);
  assert.equal(game.state.round, 0);
  assert.equal(game.answer('fish', 2).correct, true);
  assert.equal(game.answer('fish', 3), null);
  assert.equal(game.state.score, 1);
  game.advance();
  game.answer('seal', 4);
  game.advance();
  assert.equal(game.state.phase, 'ended');
  assert.equal(game.state.score, 2);
  game.start(100);
  assert.deepEqual([game.state.phase, game.state.round, game.state.score], ['playing', 0, 0]);
});

test('classification can lock a wrong answer and advance to the next object', () => {
  const game = createGame({ mode: 'rounds', retry: false, rounds: [{ answer: 'paper' }] });
  game.start(0);
  assert.equal(game.answer('wood', 1).correct, false);
  assert.equal(game.state.phase, 'feedback');
  assert.equal(game.answer('paper', 2), null);
  game.advance();
  assert.equal(game.state.phase, 'ended');
});

test('timed targets use a deadline and cannot score late or hit the same tile twice', () => {
  const game = createGame({ mode: 'timed', durationMs: 1000, choices: 9, random: () => 0 });
  game.start(200);
  assert.equal(game.tick(700), 500);
  assert.equal(game.answer(game.state.target, 700).correct, true);
  assert.equal(game.state.score, 1);
  assert.equal(game.answer(0, 701).correct, false);
  assert.equal(game.answer(game.state.target, 1200), null);
  assert.equal(game.state.phase, 'ended');
  assert.equal(game.state.score, 1);
  game.start(2000);
  assert.equal(game.tick(2001), 999);
  assert.equal(game.state.score, 0);
});

test('nextTarget never repeats the previous index even with zero randomness', () => {
  assert.equal(nextTarget(2, 0, () => 0), 1);
  assert.equal(nextTarget(9, 8, () => 0), 0);
});