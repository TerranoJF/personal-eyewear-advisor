import { api } from './api'
import type { FaceShape } from '@/types'

export interface FaceAnalysis {
  faceShape: FaceShape
  confidence: number // 0..1
  lowConfidence: boolean
  ambiguous: boolean // dua kelas teratas hampir seimbang
  runnerUp: FaceShape | null
  warnings: string[] // saran kualitas foto dari model (menoleh, mulut terbuka, dst.)
  probabilities: Record<string, number>
}

interface Raw {
  face_shape: FaceShape; confidence: number; low_confidence: boolean; ambiguous: boolean
  runner_up: FaceShape | null; warnings: string[]; probabilities: Record<string, number>
}

/** Kirim foto ke POST /api/face/analyze (pre-check wajah + bentuk wajah). Foto tidak disimpan oleh server. */
export async function analyzeFace(file: File, sessionId?: string): Promise<FaceAnalysis> {
  const form = new FormData()
  form.append('file', file)
  if (sessionId) form.append('session_id', sessionId)
  const r = await api<Raw>('/api/face/analyze', { method: 'POST', body: form })
  return {
    faceShape: r.face_shape, confidence: r.confidence, lowConfidence: r.low_confidence, ambiguous: r.ambiguous,
    runnerUp: r.runner_up, warnings: r.warnings, probabilities: r.probabilities,
  }
}
