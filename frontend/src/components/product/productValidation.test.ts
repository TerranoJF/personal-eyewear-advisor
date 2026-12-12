import { describe, expect, it } from 'vitest'
import { makeFrame } from '@/test/fixtures'
import { validateProductDraft } from './productValidation'

function validDraft() {
  const { id, ...draft } = makeFrame()
  void id
  return draft
}

describe('product draft validation', () => {
  it('accepts a complete product with a valid purchase URL', () => {
    expect(validateProductDraft(validDraft())).toEqual({})
    expect(validateProductDraft({ ...validDraft(), purchaseUrl: 'https://shop.example/item' })).toEqual({})
  })

  it('rejects invalid numeric ranges and missing required selections', () => {
    const draft = validDraft()
    draft.price = 0
    draft.stock = -1
    draft.lensMm = 40.5
    draft.weightG = -0.1
    draft.usage = []
    draft.faceShapes = []

    expect(validateProductDraft(draft)).toMatchObject({
      price: expect.any(String),
      stock: expect.any(String),
      lensMm: expect.any(String),
      weightG: expect.any(String),
      usage: expect.any(String),
      faceShapes: expect.any(String),
    })
  })

  it('rejects malformed or unsafe purchase and variant image URLs', () => {
    expect(validateProductDraft({ ...validDraft(), purchaseUrl: 'javascript:alert(1)' })).toHaveProperty('purchaseUrl')
    expect(validateProductDraft({
      ...validDraft(),
      variants: [{ name: 'Hitam', hex: '#111111', imageUrl: '//outside.example/image.jpg' }],
    })).toHaveProperty('variants')
  })

  it('rejects whitespace-only required fields and incomplete variants', () => {
    expect(validateProductDraft({
      ...validDraft(),
      name: '  ',
      sku: '  ',
      variants: [{ name: '  ', hex: '#fff' }],
    })).toMatchObject({
      name: expect.any(String),
      sku: expect.any(String),
      variants: expect.any(String),
    })
  })
})
