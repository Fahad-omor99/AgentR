import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import '../i18n'
import { StatusPage } from './StatusPage'

afterEach(() => vi.unstubAllGlobals())

describe('StatusPage', () => {
  it('shows connected when the backend is healthy', async () => {
    const health = { status: 'ok', database: 'ok', environment: 'local' }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => health }))

    render(<StatusPage />)

    expect(screen.getByRole('status')).toBeInTheDocument()
    expect(await screen.findByText('Backend API')).toBeInTheDocument()
    expect(screen.getAllByText('Connected')).toHaveLength(2)
  })

  it('shows an error and a retry button when the backend is unreachable', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('offline')))

    render(<StatusPage />)

    expect(await screen.findByRole('alert')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Check again' })).toBeInTheDocument()
  })
})