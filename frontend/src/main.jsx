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
      refetchOnWindowFocus: false, // Prevents aggressive refetching when switching tabs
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
