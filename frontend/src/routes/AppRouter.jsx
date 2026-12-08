import { lazy, Suspense } from 'react'
import { Routes, Route } from 'react-router-dom'
import AppLayout from '@components/layout/AppLayout'
import { PageLoader } from '@components/common/Loader'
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
        <Route path={ROUTES.OVERVIEW}  element={<Suspense fallback={<PageLoader />}><Overview /></Suspense>} />
        <Route path={ROUTES.OBSERVE}   element={<Suspense fallback={<PageLoader />}><Observe /></Suspense>} />
        <Route path={ROUTES.PREDICT}   element={<Suspense fallback={<PageLoader />}><Predict /></Suspense>} />
        <Route path={ROUTES.OPTIMIZE}  element={<Suspense fallback={<PageLoader />}><Optimize /></Suspense>} />
        <Route path={ROUTES.SIMULATE}  element={<Suspense fallback={<PageLoader />}><Simulate /></Suspense>} />
        <Route path={ROUTES.DECISION}  element={<Suspense fallback={<PageLoader />}><Decision /></Suspense>} />
        <Route path={ROUTES.HEALTH}    element={<Suspense fallback={<PageLoader />}><Health /></Suspense>} />
        <Route path={ROUTES.RUNTIME}   element={<Suspense fallback={<PageLoader />}><Runtime /></Suspense>} />
        <Route path={ROUTES.MEASURE}   element={<Suspense fallback={<PageLoader />}><Measure /></Suspense>} />
        <Route path={ROUTES.REPORTS}   element={<Suspense fallback={<PageLoader />}><Reports /></Suspense>} />
        <Route path={ROUTES.COPILOT}   element={<Suspense fallback={<PageLoader />}><Copilot /></Suspense>} />
        <Route path={ROUTES.SETTINGS}  element={<Suspense fallback={<PageLoader />}><Settings /></Suspense>} />
      </Route>
      <Route path={ROUTES.NOT_FOUND}   element={<Suspense fallback={<PageLoader />}><NotFound /></Suspense>} />
    </Routes>
  )
}
