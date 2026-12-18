import { test } from 'node:test'
import assert from 'node:assert/strict'
import { filterEntries, audioError, manualRecipe } from './recipes.js'
import { samples } from './samples.js'

test('combine ingredient or cook search with language filtering', () => {
  assert.equal(filterEntries(samples, ' POTATO ', 'ta-IN')[0].recipe.recipe_name, 'Masala Dosa')
  assert.equal(filterEntries(samples, 'Paati', 'hi-IN').length, 0)
  assert.equal(filterEntries(samples, 'Paati', '').length, 1)
})

test('keep original text and leave unspecified amounts unknown', () => {
  const r = manualRecipe('1', ' Dal ', 'hi-IN', 'थोड़ा नमक', 'Salt\n\nDal', 'Wash\n\nCook')
  assert.equal(r.original_transcript, 'थोड़ा नमक')
  assert.equal(r.ingredients.length, 2)
  assert.equal(r.ingredients[0].quantity, null)
  assert.deepEqual(r.steps.map(s => s.step_number), [1, 2])
  assert.deepEqual(Object.keys(r).sort(), Object.keys(samples[0].recipe).sort())
})

test('validate supported media and match backend size limit', () => {
  const audio = { name: 'test.M4A', type: 'audio/mp4', size: 20 * 1024 * 1024 }
  assert.equal(audioError(audio), undefined)
  assert.ok(audioError({ ...audio, size: 0 }))
  assert.ok(audioError({ ...audio, size: audio.size + 1 }))
  assert.ok(audioError({ ...audio, type: 'text/plain' }))
  assert.ok(audioError({ ...audio, name: 'image.gif' }))
})
