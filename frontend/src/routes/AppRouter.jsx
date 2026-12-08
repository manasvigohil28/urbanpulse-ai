import { lazy, Suspense } from 'react'
import { Routes, Route } from 'react-router-dom'
import AppLayout from '@components/layout/AppLayout'
import { PageLoader } from '@components/common/Loader'
import ErrorBoundary from '@components/common/ErrorBoundary'
import { ROUTES } from '@config/routes'

// =============================================
// ROUTES: AppRouter.jsx
// Lazy-loaded pages with the frozen route architecture
// =============================================

const Overview    = lazy(() => import('@pages/overview'))
const Observe     = lazy(() => import('@pages/observe'))
const Predict     = lazy(() => import('@pages/predict'))
const Optimize    = lazy(() => import('@pages/optimize'))
const Simulate    = lazy(() => import('@pages/simulate'))
const Decision    = lazy(() => import('@pages/decision'))
const Health      = lazy(() => import('@pages/health'))
const Runtime     = lazy(() => import('@pages/runtime'))
const Measure     = lazy(() => import('@pages/measure'))
const Reports     = lazy(() => import('@pages/reports'))
const Copilot     = lazy(() => import('@pages/copilot'))
const Settings    = lazy(() => import('@pages/settings'))
const NotFound    = lazy(() => import('@pages/not-found'))

export default function AppRouter() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path={ROUTES.OVERVIEW}  element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Overview /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.OBSERVE}   element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Observe /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.PREDICT}   element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Predict /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.OPTIMIZE}  element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Optimize /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.SIMULATE}  element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Simulate /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.DECISION}  element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Decision /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.HEALTH}    element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Health /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.RUNTIME}   element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Runtime /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.MEASURE}   element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Measure /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.REPORTS}   element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Reports /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.COPILOT}   element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Copilot /></Suspense></ErrorBoundary>} />
        <Route path={ROUTES.SETTINGS}  element={<ErrorBoundary><Suspense fallback={<PageLoader />}><Settings /></Suspense></ErrorBoundary>} />
      </Route>
      <Route path={ROUTES.NOT_FOUND}   element={<ErrorBoundary><Suspense fallback={<PageLoader />}><NotFound /></Suspense></ErrorBoundary>} />
    </Routes>
  )
}
