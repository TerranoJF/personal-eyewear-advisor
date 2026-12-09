import type { Frame, Preferences } from '@/types'

export function makeFrame(overrides: Partial<Frame> = {}): Frame {
  return {
    id: 1,
    sku: 'FRAME-1',
    name: 'Frame',
    brand: 'Brand',
    origin: 'Indonesia',
    material: 'Acetate',
    subtitle: '',
    description: '',
    price: 250_000,
    shape: 'round',
    shapeLabel: 'Bulat',
    style: 'minimalis',
    usage: ['harian'],
    color: 'hitam',
    colorName: 'Hitam',
    faceShapes: ['oval'],
    lensMm: 50,
    bridgeMm: 18,
    templeMm: 140,
    weightG: 20,
    stock: 5,
    bridgeType: 'Standard',
    lensType: 'Clear',
    status: 'active',
    popularity: 1,
    ...overrides,
  }
}

export const matchingPreferences: Preferences = {
  faceShape: 'oval',
  usages: ['harian'],
  style: 'minimalis',
  color: 'hitam',
  budget: 0,
}
