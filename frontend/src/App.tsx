import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { Roadmap } from './pages/Roadmap'
import { Chapter } from './pages/Chapter'
import { Lesson } from './pages/Lesson'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Roadmap />} />
          <Route path="/chapter/:slug" element={<Chapter />} />
          <Route path="/lesson/:slug" element={<Lesson />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
