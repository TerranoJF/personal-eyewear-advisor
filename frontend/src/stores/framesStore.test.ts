import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { makeFrame } from '@/test/fixtures'

vi.mock('@/services/api', () => ({
  ApiError: class ApiError extends Error {},
  USE_API: false,
  api: vi.fn(),
}))

vi.mock('@/services/auth', () => ({
  useAuth: () => ({ token: { value: null } }),
}))

import { useFrames } from './framesStore'

describe('frames store in static mode', () => {
  beforeEach(() => {
    useFrames().frames.value = [
      makeFrame({ id: 1, sku: 'ACTIVE', status: 'active', brand: 'Zenith' }),
      makeFrame({ id: 2, sku: 'INACTIVE', status: 'inactive', brand: 'Zenith' }),
      makeFrame({ id: 3, sku: 'PENDING', status: 'pending', brand: 'Beta' }),
      makeFrame({ id: 4, sku: 'REVISION', status: 'revision', brand: 'Alpha' }),
    ]
  })

  afterEach(() => {
    useFrames().reset()
  })

  it('exposes only active frames publicly and active/inactive frames in the catalog', () => {
    const store = useFrames()

    expect(store.publicFrames.value.map(({ sku }) => sku)).toEqual(['ACTIVE'])
    expect(store.catalog.value.map(({ sku }) => sku)).toEqual(['ACTIVE', 'INACTIVE'])
    expect(store.brands.value).toEqual(['Zenith'])
    expect(store.byStatus('pending').map(({ sku }) => sku)).toEqual(['PENDING'])
  })

  it('returns details only for active products', async () => {
    const store = useFrames()

    await expect(store.fetchOne(1)).resolves.toMatchObject({ sku: 'ACTIVE' })
    await expect(store.fetchOne(2)).resolves.toBeNull()
    await expect(store.fetchOne(99)).resolves.toBeNull()
  })

  it('updates local product status and removes deleted products from the catalog', async () => {
    const store = useFrames()

    await store.setStatus(3, 'active')
    expect(store.publicFrames.value.map(({ sku }) => sku)).toContain('PENDING')

    await store.remove(1)
    expect(store.getById(1)).toBeUndefined()
    expect(store.publicFrames.value.map(({ sku }) => sku)).not.toContain('ACTIVE')
  })
})
