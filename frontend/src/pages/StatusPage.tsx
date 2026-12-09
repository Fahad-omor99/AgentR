import { useCallback, useEffect, useState, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'

import { API_URL, getHealth, type Health } from '../api/client'

type State = { kind: 'loading' } | { kind: 'error' } | { kind: 'ready'; health: Health }

function Row({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex items-center justify-between">
      <dt className="text-sm text-slate-600">{label}</dt>
      <dd>{children}</dd>
    </div>
  )
}

function Badge({ ok, children }: { ok: boolean; children: ReactNode }) {
  const color = ok ? 'bg-teal-500/10 text-teal-600' : 'bg-red-100 text-red-700'
  return <span className={`rounded-full px-3 py-1 text-xs font-medium ${color}`}>{children}</span>
}

export function StatusPage() {
  const { t } = useTranslation()
  const [state, setState] = useState<State>({ kind: 'loading' })

  const load = useCallback(() => {
    getHealth()
      .then((health) => setState({ kind: 'ready', health }))
      .catch(() => setState({ kind: 'error' }))
  }, [])

  useEffect(load, [load])

  const retry = () => {
    setState({ kind: 'loading' })
    load()
  }

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-semibold text-navy-900">{t('status.title')}</h1>
      <p className="mt-2 text-sm text-slate-600">{t('status.description')}</p>

      <div className="mt-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        {state.kind === 'loading' && <p role="status">{t('status.loading')}</p>}

        {state.kind === 'error' && (
          <div role="alert" className="space-y-4">
            <p className="text-red-700">{t('status.error', { url: API_URL })}</p>
            <button
              onClick={retry}
              className="rounded-md bg-teal-500 px-4 py-2 text-sm font-medium text-white hover:bg-teal-600"
            >
              {t('status.retry')}
            </button>
          </div>
        )}

        {state.kind === 'ready' && (
          <dl className="space-y-4">
            <Row label={t('status.api')}>
              <Badge ok>{t('status.ok')}</Badge>
            </Row>
            <Row label={t('status.database')}>
              <Badge ok={state.health.database === 'ok'}>
                {t(state.health.database === 'ok' ? 'status.ok' : 'status.unavailable')}
              </Badge>
            </Row>
            <Row label={t('status.environment')}>
              <span className="text-sm font-medium">{state.health.environment}</span>
            </Row>
          </dl>
        )}
      </div>
    </div>
  )
}