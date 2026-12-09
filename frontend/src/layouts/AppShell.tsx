import type { ReactNode } from 'react'
import { useTranslation } from 'react-i18next'

import { LANGUAGES, setLanguage, type Language } from '../i18n'

export function AppShell({ children }: { children: ReactNode }) {
  const { t, i18n } = useTranslation()

  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <aside className="flex flex-col bg-navy-900 text-white md:w-64 md:shrink-0">
        <div className="px-6 py-5">
          <div className="text-lg font-semibold tracking-wide">AgentR</div>
          <div className="text-xs text-slate-300">{t('app.tagline')}</div>
        </div>
        <div className="mt-auto px-6 pb-5">
          <label htmlFor="language" className="mb-1 block text-xs text-slate-300">
            {t('language.label')}
          </label>
          <select
            id="language"
            value={i18n.resolvedLanguage}
            onChange={(event) => setLanguage(event.target.value as Language)}
            className="w-full rounded-md border border-navy-700 bg-navy-800 px-2 py-1.5 text-sm"
          >
            {LANGUAGES.map((language) => (
              <option key={language} value={language}>
                {t(`language.${language}`)}
              </option>
            ))}
          </select>
        </div>
      </aside>
      <main className="flex-1 p-6 md:p-10">{children}</main>
    </div>
  )
}