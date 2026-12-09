import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import '../i18n'
import { StatusPage } from './StatusPage'

function mockFetch(response: Partial<Response> | Error) {
  const fetch =
    response instanceof Error
      ? vi.fn().mockRejectedValue(response)
      : vi.fn().mockResolvedValue(response)
  vi.stubGlobal('fetch', fetch)
}

afterEach(() => vi.unstubAllGlobals())

describe('StatusPage', () => {
  it('shows connected when the backend and database are up', async () => {
    const body = { database: 'ok', environment: 'local' }
    mockFetch({ ok: true, status: 200, json: async () => body })

    render(<StatusPage />)

    expect(screen.getByRole('status')).toBeInTheDocument()
    expect(await screen.findByText('Backend API')).toBeInTheDocument()
    expect(screen.getAllByText('Connected')).toHaveLength(2)
  })

  it('shows the database as unavailable when the backend answers 503', async () => {
    const body = { database: 'unavailable', environment: 'local' }
    mockFetch({ ok: false, status: 503, json: async () => body })

    render(<StatusPage />)

    expect(await screen.findByText('Unavailable')).toBeInTheDocument()
    expect(screen.getAllByText('Connected')).toHaveLength(1)
  })

  it('shows an error and a retry button when the backend is unreachable', async () => {
    mockFetch(new Error('offline'))

    render(<StatusPage />)

    expect(await screen.findByRole('alert')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Check again' })).toBeInTheDocument()
  })
})