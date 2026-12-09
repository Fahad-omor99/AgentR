export const API_URL: string = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export type Health = {
  status: string
  database: 'ok' | 'unavailable'
  environment: string
}

export async function getHealth(): Promise<Health> {
  const response = await fetch(`${API_URL}/health`)
  if (!response.ok) throw new Error(`Health check failed: ${response.status}`)
  return response.json()
}