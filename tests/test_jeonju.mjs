// Run with node --test tests/test_jeonju.mjs. No browser or dependencies.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const file = new URL('../skills/lazyest-guide/assets/jeonju.html', import.meta.url);
const page = readFileSync(file, 'utf8');
const start = page.indexOf('const stays=Object.freeze');
const stop = page.indexOf('const $=id=>document.getElementById', start);
assert.ok(start > 0 && stop > start);
const logic = runInNewContext(
  page.slice(start, stop) + '\n({pair,questions,fee,shuttle})', {}, { timeout: 1000 }
);

test('only two matching name and street pairs can produce a card', () => {
  for (const a of ['a', 'b', '?', '', null]) {
    for (const b of ['a', 'b', '?', '', null]) {
      const valid = (a === 'a' || a === 'b') && a === b;
      assert.equal(logic.pair(a, b) === 'match', valid);
      const result = logic.questions(a, b, 0, {kind: 'none'});
      assert.equal(result !== null, valid);
      if (valid) {
        assert.equal(result.title, a === 'a' ? '이화고택' : '이화원고택');
        assert.equal(result.address, a === 'a' ? '한지길 91' : '전주천동로 54-3');
        assert.match(result.ask, /어느 주차장/);
      }
    }
  }
});

test('the same row number on a different sheet is insufficient', () => {
  const expected = ['기린대로 99', '어진길 30-10', '간납로 20', '춘향로 5299'];
  for (const stay of ['a', 'b']) {
    expected.forEach((road, index) => {
      const result = logic.questions(stay, stay, index + 1, {kind: 'none'});
      assert.ok(result.ask.includes('제' + (index + 1) + '공영주차장(' + road + ')'));
      assert.equal(result.extra.includes('할인'), index < 3);
      assert.equal(result.extra.includes('셔틀'), index === 3);
    });
  }
});

test('posted units and daily limit, with no discount assumed', () => {
  for (let m = 30; m <= 360; m += 15) assert.equal(logic.fee(m), m * 40);
  for (let h = 7; h <= 12; h++) assert.equal(logic.fee(h * 60), 14400);
  for (const m of [-1, 0, 29, 31, 361, 399, 721, '120', NaN, null]) {
    assert.equal(logic.fee(m), null);
  }
});

test('weekday gap, flexible days, partial inputs and last run', () => {
  const run = logic.shuttle;
  assert.equal(run('week', 10, 0).time, '10:20');
  assert.equal(run('week', 11, 50).kind, 'listed');
  assert.equal(run('week', 11, 51).time, '13:00');
  assert.equal(run('week', 12, 40).time, '13:00');
  assert.equal(run('off', 12, 40).kind, 'flex');
  for (const day of ['week', 'off']) {
    assert.equal(run(day, '', '').kind, 'none');
    assert.equal(run(day, 12, '').kind, 'partial');
    assert.equal(run(day, 24, 0).kind, 'partial');
    assert.equal(run(day, 18, 60).kind, 'partial');
    assert.equal(run(day, 9, 59).kind, 'outside');
    assert.equal(run(day, 18, 30).kind, 'last');
    const late = run(day, 18, 31);
    assert.equal(late.kind, 'outside');
    assert.match(logic.questions('b', 'b', 4, late).extra, /운행 시간 밖/);
  }
});
