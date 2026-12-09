import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'

import de from './de.json'
import en from './en.json'

export const LANGUAGES = ['en', 'de'] as const
export type Language = (typeof LANGUAGES)[number]

function savedLanguage(): Language {
  try {
    const value = localStorage.getItem('language')
    if (LANGUAGES.some((language) => language === value)) return value as Language
  } catch {
    // storage unavailable, use the default
  }
  return 'en'
}

void i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, de: { translation: de } },
  lng: savedLanguage(),
  fallbackLng: 'en',
  interpolation: { escapeValue: false },
})

export function setLanguage(language: Language) {
  void i18n.changeLanguage(language)
  try {
    localStorage.setItem('language', language)
  } catch {
    // not persisted, still applied for this session
  }
}