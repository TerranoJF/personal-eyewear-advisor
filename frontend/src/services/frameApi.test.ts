import { describe, expect, it } from 'vitest'
import { makeFrame } from '@/test/fixtures'
import { API_BASE_URL } from './api'
import { fromApi, toApi } from './frameApi'

describe('frame API conversion', () => {
  it('converts snake_case fields and media URLs from backend responses', () => {
    const frame = fromApi({
      id: 7,
      lens_mm: 50,
      old_price: null,
      images: [{ slot: 'front', url: '/media/front.jpg', thumb_url: '/media/front-sm.jpg' }],
    })

    expect(frame.lensMm).toBe(50)
    expect(frame.oldPrice).toBeUndefined()
    expect(frame.images).toEqual([{
      slot: 'front',
      url: `${API_BASE_URL}/media/front.jpg`,
      thumbUrl: `${API_BASE_URL}/media/front-sm.jpg`,
    }])
  })

  it('omits response-only fields and converts camelCase request fields', () => {
    const frame = makeFrame({
      images: [{ slot: 'front', url: '/front.jpg', thumbUrl: '/front-sm.jpg' }],
      revisionNote: undefined,
    })
    const body = toApi(frame)

    expect(body).toMatchObject({ sku: 'FRAME-1', lens_mm: 50, face_shapes: ['oval'] })
    expect(body).not.toHaveProperty('id')
    expect(body).not.toHaveProperty('images')
    expect(body).not.toHaveProperty('revision_note')
  })
})
