import { BrowserRouter } from 'react-router-dom'
import { Toaster } from 'sonner'
import { AppProvider } from '@context/AppContext'
import AppRouter from '@routes/AppRouter'

export default function App() {
  return (
    <BrowserRouter>
      <AppProvider>
        <AppRouter />
        <Toaster
          position="bottom-right"
          theme="dark"
          toastOptions={{
            style: {
              background: '#1C2030',
              border: '1px solid rgba(255,255,255,0.10)',
              color: '#F0F2FF',
              fontFamily: "'Inter', sans-serif",
              fontSize: '13px',
            },
          }}
        />
      </AppProvider>
    </BrowserRouter>
  )
}
