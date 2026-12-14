import { beforeEach, describe, expect, it, vi } from 'vitest'
import { makeFrame } from '@/test/fixtures'

const mocks = vi.hoisted(() => ({
  frames: { value: [] as { id: number; status: string }[] },
  framesError: { value: '' },
  isPro: { value: false },
  loadPublic: vi.fn(async () => {}),
  analyzeFace: vi.fn(),
  freeUsage: { month: '2026-12', limit: 2, used: 0, remaining: 2 },
  getFreeUsage: vi.fn(async () => ({ ...mocks.freeUsage })),
  consumeFreeUsage: vi.fn(async () => {
    mocks.freeUsage.used += 1
    mocks.freeUsage.remaining -= 1
    return { ...mocks.freeUsage }
  }),
  useApi: false,
}))

vi.mock('@/services/api', () => ({
  ApiError: class ApiError extends Error {},
  get USE_API() { return mocks.useApi },
  api: vi.fn(),
}))

vi.mock('@/services/freeUsage', () => ({
  getFreeUsage: mocks.getFreeUsage,
  consumeFreeUsage: mocks.consumeFreeUsage,
}))

vi.mock('@/services/face', () => ({
  analyzeFace: mocks.analyzeFace,
}))

vi.mock('@/services/userAuth', () => ({
  useUserAuth: () => ({ isPro: mocks.isPro }),
}))

vi.mock('@/stores/framesStore', () => ({
  useFrames: () => ({
    frames: mocks.frames,
    loadPublic: mocks.loadPublic,
    error: mocks.framesError,
  }),
}))

import { useAdvisor } from './useAdvisor'
import { api } from '@/services/api'

describe('advisor workflow', () => {
  beforeEach(() => {
    mocks.frames.value = [makeFrame()]
    mocks.framesError.value = ''
    mocks.isPro.value = false
    mocks.useApi = false
    mocks.freeUsage = { month: '2026-12', limit: 2, used: 0, remaining: 2 }
    mocks.loadPublic.mockClear()
    mocks.loadPublic.mockResolvedValue(undefined)
    mocks.analyzeFace.mockReset()
    mocks.getFreeUsage.mockClear()
    mocks.consumeFreeUsage.mockClear()
    vi.mocked(api).mockReset()
    useAdvisor().reset()
  })

  it('tracks sample photo, manual face selection, and preference completion', () => {
    const advisor = useAdvisor()

    advisor.useSample('oval')

    expect(advisor.previewSrc.value).toBe('/images/models/oval%2062.jpeg')
    expect(advisor.faceDone.value).toBe(true)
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

  it('keeps a manual face selection when automatic analysis is still running', async () => {
    const advisor = useAdvisor()
    mocks.useApi = true
    let resolveAnalysis!: (result: {
      faceShape: 'oval'
      confidence: number
      lowConfidence: boolean
      ambiguous: boolean
      runnerUp: null
      warnings: string[]
    }) => void
    mocks.analyzeFace.mockImplementation(() => new Promise((resolve) => { resolveAnalysis = resolve }))

    advisor.setPhoto('blob:manual-selection', {} as File)
    await vi.waitFor(() => expect(mocks.analyzeFace).toHaveBeenCalledOnce())
    advisor.chooseShape('kotak')

    resolveAnalysis({
      faceShape: 'oval',
      confidence: 0.95,
      lowConfidence: false,
      ambiguous: false,
      runnerUp: null,
      warnings: [],
    })
    await Promise.resolve()

    expect(advisor.state.faceShape).toBe('kotak')
    expect(advisor.face.status).toBe('done')
    expect(advisor.face.auto).toBe(false)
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
    expect(mocks.consumeFreeUsage).toHaveBeenCalledOnce()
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

  it('allows a free user to calculate with only a manually selected face shape', async () => {
    const advisor = useAdvisor()
    advisor.chooseShape('hati')
    advisor.toggleUsage('harian')
    advisor.state.style = 'minimalis'
    advisor.state.color = 'hitam'
    advisor.state.budget = 0

    expect(advisor.hasPhoto.value).toBe(false)
    expect(advisor.faceDone.value).toBe(true)
    expect(advisor.complete.value).toBe(true)
    await expect(advisor.calculate()).resolves.toBe(true)

    expect(mocks.getFreeUsage).toHaveBeenCalledOnce()
    expect(mocks.consumeFreeUsage).toHaveBeenCalledOnce()
  })

  it('finishes saving session preferences before resolving calculation', async () => {
    const advisor = useAdvisor()
    advisor.useSample('oval')
    advisor.toggleUsage('harian')
    advisor.state.style = 'minimalis'
    advisor.state.color = 'hitam'
    advisor.state.budget = 0
    mocks.useApi = true

    let finishSave: (() => void) | undefined
    vi.mocked(api).mockImplementation(((path: string) => {
      if (path === '/api/sessions') return Promise.resolve({ session_id: 'session-id' })
      return new Promise<void>((resolve) => { finishSave = resolve })
    }) as typeof api)

    const calculation = advisor.calculate()
    await vi.waitFor(() => expect(finishSave).toBeDefined())

    let calculationFinished = false
    void calculation.then(() => { calculationFinished = true })
    await Promise.resolve()
    expect(calculationFinished).toBe(false)

    finishSave!()
    await expect(calculation).resolves.toBe(true)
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

  it('blocks a third consultation when the monthly quota is exhausted', async () => {
    const advisor = useAdvisor()
    advisor.useSample('oval')
    advisor.toggleUsage('harian')
    advisor.state.style = 'minimalis'
    advisor.state.color = 'hitam'
    advisor.state.budget = 0
    mocks.freeUsage = { month: '2026-12', limit: 2, used: 2, remaining: 0 }

    await expect(advisor.calculate()).resolves.toBe(false)

    expect(advisor.error.value).toContain('sudah habis')
    expect(mocks.loadPublic).not.toHaveBeenCalled()
    expect(mocks.consumeFreeUsage).not.toHaveBeenCalled()
  })

  it('lets PRO users consult without checking or consuming the free quota', async () => {
    const advisor = useAdvisor()
    advisor.useSample('oval')
    advisor.toggleUsage('harian')
    advisor.state.style = 'minimalis'
    advisor.state.color = 'hitam'
    advisor.state.budget = 0
    mocks.isPro.value = true
    mocks.freeUsage = { month: '2026-12', limit: 2, used: 2, remaining: 0 }

    await expect(advisor.calculate()).resolves.toBe(true)

    expect(mocks.getFreeUsage).not.toHaveBeenCalled()
    expect(mocks.consumeFreeUsage).not.toHaveBeenCalled()
    expect(advisor.results.value).toHaveLength(1)
  })

  it('does not consume quota when no active frames can be recommended', async () => {
    const advisor = useAdvisor()
    advisor.useSample('oval')
    advisor.toggleUsage('harian')
    advisor.state.style = 'minimalis'
    advisor.state.color = 'hitam'
    advisor.state.budget = 0
    mocks.frames.value = []

    await expect(advisor.calculate()).resolves.toBe(false)

    expect(advisor.error.value).toContain('Belum ada frame aktif')
    expect(mocks.consumeFreeUsage).not.toHaveBeenCalled()
  })
})
