import type { QueryResponse } from '../types'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export async function postQuery(question: string, debug: boolean): Promise<QueryResponse> {
  const res = await fetch(`${API_BASE}/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, debug }),
  })
  if (!res.ok) {
    throw new Error(`API error ${res.status}`)
  }
  return await res.json()
}


