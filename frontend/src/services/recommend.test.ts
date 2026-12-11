import { describe, expect, it } from 'vitest'
import { makeFrame, matchingPreferences } from '@/test/fixtures'
import { recommend, scoreFrame } from './recommend'

describe('recommendations', () => {
  it('awards a full score when all preferences match', () => {
    const result = scoreFrame(makeFrame(), matchingPreferences)

    expect(result.score).toBe(100)
    expect(Object.values(result.parts)).toEqual([1, 1, 1, 1, 1])
  })

  it('excludes inactive frames and sorts active frames by score', () => {
    const best = makeFrame({ id: 1, sku: 'BEST' })
    const worse = makeFrame({
      id: 2,
      sku: 'WORSE',
      style: 'vintage',
      usage: ['mengemudi'],
      color: 'perak',
      faceShapes: ['kotak'],
    })
    const inactive = makeFrame({ id: 3, sku: 'INACTIVE', status: 'inactive' })

    const results = recommend([worse, inactive, best], matchingPreferences)

    expect(results.map(({ frame }) => frame.sku)).toEqual(['BEST', 'WORSE'])
    expect(results[0].score).toBeGreaterThan(results[1].score)
  })

  it('matches a requested color available in a frame variant without changing its score weight', () => {
    const frame = makeFrame({
      color: 'emas',
      colorName: 'Emas',
      variants: [{ name: 'Hitam Doff', hex: '#1B1B1B', color: 'hitam' }],
    })

    const result = scoreFrame(frame, matchingPreferences)

    expect(result.parts.color).toBe(1)
    expect(result.score).toBe(100)
  })
})
