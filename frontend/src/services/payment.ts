import { api } from '@/services/api'

interface CheckoutResponse {
  order_id: string
  snap_token: string
  amount: number
  duration_days: number
}

export interface ProCheckoutResult {
  orderId: string
  amount: number
  durationDays: number
  status: 'success' | 'pending' | 'closed'
}

let snapScriptPromise: Promise<void> | null = null

function loadSnapScript(clientKey: string): Promise<void> {
  if (window.snap) return Promise.resolve()
  if (snapScriptPromise) return snapScriptPromise

  snapScriptPromise = new Promise((resolve, reject) => {
    const script = document.createElement('script')
    script.src = `https://app.sandbox.midtrans.com/snap/snap.js?client-key=${encodeURIComponent(clientKey)}`
    script.async = true
    script.onload = () => resolve()
    script.onerror = () => {
      snapScriptPromise = null
      reject(new Error('Halaman pembayaran Midtrans tidak dapat dimuat.'))
    }
    document.head.appendChild(script)
  })
  return snapScriptPromise
}

export async function beginProCheckout(token: string): Promise<ProCheckoutResult> {
  const clientKey = import.meta.env.VITE_MIDTRANS_CLIENT_KEY?.trim()
  if (!clientKey) throw new Error('Client Key Midtrans belum dikonfigurasi di frontend.')
  await loadSnapScript(clientKey)

  const checkout = await api<CheckoutResponse>('/api/payments/midtrans/checkout', { method: 'POST' }, token)
  if (!window.snap) throw new Error('SDK pembayaran Midtrans gagal dimulai.')

  const status = await new Promise<ProCheckoutResult['status']>((resolve, reject) => {
    window.snap!.pay(checkout.snap_token, {
      onSuccess: () => resolve('success'),
      onPending: () => resolve('pending'),
      onError: () => reject(new Error('Pembayaran gagal diproses oleh Midtrans.')),
      onClose: () => resolve('closed'),
    })
  })
  return { orderId: checkout.order_id, amount: checkout.amount, durationDays: checkout.duration_days, status }
}

export async function syncProCheckout(orderId: string, token: string): Promise<string> {
  const result = await api<{ status: string }>(
    `/api/payments/midtrans/orders/${encodeURIComponent(orderId)}/sync`,
    { method: 'POST' },
    token,
  )
  return result.status
}
