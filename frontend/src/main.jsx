import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import '@styles/globals.css'
import 'leaflet/dist/leaflet.css'
import App from './App'
import { AIProvider } from './providers/AIProvider'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // Don't fire an extra burst of requests the moment the window regains focus.
      refetchOnWindowFocus: false,
      // ...but DO keep the polling intervals running while the window is in the
      // background. Without this, React Query pauses every refetchInterval as soon
      // as the window loses focus, so the whole dashboard silently freezes on the
      // last frame it saw and keeps presenting it as live.
      refetchIntervalInBackground: true,
    },
  },
})

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <AIProvider>
        <App />
      </AIProvider>
    </QueryClientProvider>
  </StrictMode>
)
