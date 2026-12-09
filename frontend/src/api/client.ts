export const API_URL: string = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export type Status = {
  database: 'ok' | 'unavailable'
  environment: string
}

export async function getStatus(): Promise<Status> {
  const response = await fetch(`${API_URL}/ready`)
  // A 503 still has a valid body: the API is up, the database is not.
  if (!response.ok && response.status !== 503) {
    throw new Error(`Status check failed: ${response.status}`)
  }
  return response.json()
}