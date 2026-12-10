(() => {
  'use strict';
  function nextTarget(count, previous, random = Math.random) {
    const exclude = previous >= 0 && previous < count;
    const pick = Math.floor(random() * (count - Number(exclude)));
    return exclude && pick >= previous ? pick + 1 : pick;
  }

  function createGame(config) {
    const timed = config.mode === 'timed';
    const state = { phase: 'ready', round: 0, score: 0, target: -1, deadline: 0, feedback: null };

    function start(now) {
      Object.assign(state, {
        phase: 'playing', round: 0, score: 0, feedback: null,
        target: timed ? nextTarget(config.choices, -1, config.random) : -1,
        deadline: timed ? now + config.durationMs : 0,
      });
    }

    function tick(now) {
      if (!timed || state.phase !== 'playing') return 0;
      const remaining = Math.max(0, state.deadline - now);
      if (remaining === 0) state.phase = 'ended';
      return remaining;
    }

    function answer(choice, now) {
      if (state.phase !== 'playing' || (timed && tick(now) === 0)) return null;
      const correct = choice === (timed ? state.target : config.rounds[state.round].answer);
      state.feedback = { choice, correct };
      if (correct) state.score += 1;
      if (timed && correct) state.target = nextTarget(config.choices, state.target, config.random);
      if (!timed && (correct || config.retry === false)) state.phase = 'feedback';
      return state.feedback;
    }

    function advance() {
      if (state.phase !== 'feedback') return;
      state.round += 1;
      state.feedback = null;
      state.phase = state.round === config.rounds.length ? 'ended' : 'playing';
    }

    return { state, start, tick, answer, advance };
  }

  const api = { createGame, nextTarget };
  if (typeof module !== 'undefined') module.exports = api;
  else window.ArcadeEngine = api;
})();