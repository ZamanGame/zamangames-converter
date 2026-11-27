// Box-art matching: normalization, candidates, index lookup and URL building.
// Pure functions over the bundled indexes; no network.
const test = require('node:test'); const assert = require('node:assert');
const boxart = require('../main/boxart');

test('normKey strips everything but a-z0-9', () => {
  assert.equal(boxart.normKey('Tekken 3 (USA)'), 'tekken3usa');
  assert.equal(boxart.normKey("Spyro the Dragon"), 'spyrothedragon');
});

test('match finds a real index entry by its own display name', () => {
  const idx = require('../src/data/cover-index/ps1.json');
  const anyName = Object.values(idx.names)[0];
  assert.equal(boxart.match('ps1', anyName), anyName);
});

test('match handles underscores and tag clutter in file names', () => {
  const idx = require('../src/data/cover-index/ps1.json');
  const anyName = Object.values(idx.names)[0];
  const messy = anyName.replace(/ /g, '_') + ' [US] [v1.1]';
  assert.equal(boxart.match('ps1', messy), anyName);
});

test('match: unknown system and unknown game are clean misses', () => {
  assert.equal(boxart.match('n64', 'anything'), null);
  assert.equal(boxart.match('ps1', 'zz not a real game 12345'), null);
});

test('urls: thumbnails host first, github raw fallback, both https', () => {
  const idx = require('../src/data/cover-index/ps1.json');
  const us = boxart.urls(idx, 'Tekken 3 (USA)');
  assert.equal(us.length, 2);
  assert.ok(us[0].startsWith('https://thumbnails.libretro.com/'));
  assert.ok(us[1].startsWith('https://raw.githubusercontent.com/libretro-thumbnails/'));
  assert.ok(us[0].endsWith('/Named_Boxarts/Tekken%203%20(USA).png'));
});
