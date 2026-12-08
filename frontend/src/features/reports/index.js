// =============================================
// FEATURE: reports
// Orchestrates templates, KPI summaries, and generation triggers.
// =============================================

import { useReports, useGenerateReport } from '../../hooks/useReports'

export function useReportsData() {
  const { data, isLoading: loading, error, refetch } = useReports()
  const { mutateAsync: generateReportMutation } = useGenerateReport()

  const triggerGenerate = async (type) => {
    try {
      const res = await generateReportMutation(type)
      await refetch()
      return res
    } catch (err) {
      console.error('Failed to trigger report run:', err)
      throw err
    }
  }

  return {
    templates:      data?.templates || [],
    recentReports:  data?.recent_reports || [],
    todayKPIs:      data?.today_kpis || [],
    loading,
    error:          error?.message || null,
    triggerGenerate,
    refetch,
  }
}
