import { beforeEach, describe, expect, it, vi } from 'vitest'
import { makeFrame } from '@/test/fixtures'

const mocks = vi.hoisted(() => ({
  frames: { value: [] as { id: number; status: string }[] },
  framesError: { value: '' },
  loadPublic: vi.fn(async () => {}),
}))

vi.mock('@/services/api', () => ({
  ApiError: class ApiError extends Error {},
  USE_API: false,
  api: vi.fn(),
}))

vi.mock('@/stores/framesStore', () => ({
  useFrames: () => ({
    frames: mocks.frames,
    loadPublic: mocks.loadPublic,
    error: mocks.framesError,
  }),
}))

import { useAdvisor } from './useAdvisor'

describe('advisor workflow', () => {
  beforeEach(() => {
    mocks.frames.value = [makeFrame()]
    mocks.framesError.value = ''
    mocks.loadPublic.mockClear()
    mocks.loadPublic.mockResolvedValue(undefined)
    useAdvisor().reset()
  })

  it('tracks sample photo, manual face selection, and preference completion', () => {
    const advisor = useAdvisor()

    advisor.useSample('oval')

    expect(advisor.previewSrc.value).toBe('/images/models/oval%2062.jpeg')
    expect(advisor.photoDone.value).toBe(true)
    expect(advisor.progress.value).toBe(50)

    advisor.chooseShape('kotak')
    advisor.toggleUsage('harian')
    advisor.state.style = 'minimalis'
    advisor.state.color = 'hitam'
    advisor.state.budget = 0

    expect(advisor.face.auto).toBe(false)
    expect(advisor.complete.value).toBe(true)
    expect(advisor.progress.value).toBe(100)
  })

  it('calculates ranked recommendations after all required preferences are set', async () => {
    const advisor = useAdvisor()
    advisor.useSample('oval')
    advisor.toggleUsage('harian')
    advisor.state.style = 'minimalis'
    advisor.state.color = 'hitam'
    advisor.state.budget = 0

    await expect(advisor.calculate()).resolves.toBe(true)

    expect(mocks.loadPublic).toHaveBeenCalledOnce()
    expect(advisor.prefs.value).toMatchObject({
      faceShape: 'oval',
      usages: ['harian'],
      style: 'minimalis',
      color: 'hitam',
      budget: 0,
    })
    expect(advisor.results.value).toHaveLength(1)
    expect(advisor.results.value[0].score).toBe(100)
  })

  it('does not calculate incomplete preferences and reset clears advisor state', async () => {
    const advisor = useAdvisor()
    advisor.useSample('oval')
    advisor.toggleUsage('harian')

    await expect(advisor.calculate()).resolves.toBe(false)
    expect(mocks.loadPublic).not.toHaveBeenCalled()

    advisor.reset()

    expect(advisor.hasPhoto.value).toBe(false)
    expect(advisor.complete.value).toBe(false)
    expect(advisor.progress.value).toBe(0)
    expect(advisor.results.value).toEqual([])
    expect(advisor.prefs.value).toBeNull()
  })

  it('returns a catalog error instead of calculating with failed catalog data', async () => {
    const advisor = useAdvisor()
    advisor.useSample('oval')
    advisor.toggleUsage('harian')
    advisor.state.style = 'minimalis'
    advisor.state.color = 'hitam'
    advisor.state.budget = 0
    mocks.framesError.value = 'Katalog gagal dimuat'

    await expect(advisor.calculate()).resolves.toBe(false)

    expect(advisor.error.value).toBe('Katalog gagal dimuat')
    expect(advisor.results.value).toEqual([])
  })
})
