import type { SnapshotData, WsMessage } from '../types/session'

const BASE = '/api/v1'

export async function fetchStats(): Promise<SnapshotData> {
  const res = await fetch(`${BASE}/stats`)
  if (!res.ok) throw new Error('Failed to fetch stats')
  return res.json()
}
