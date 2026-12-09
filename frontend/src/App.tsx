import { BrowserRouter, Route, Routes } from 'react-router-dom'

import { AppShell } from './layouts/AppShell'
import { StatusPage } from './pages/StatusPage'

export default function App() {
  return (
    <BrowserRouter>
      <AppShell>
        <Routes>
          <Route path="/" element={<StatusPage />} />
        </Routes>
      </AppShell>
    </BrowserRouter>
  )
}