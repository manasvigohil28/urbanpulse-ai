import { motion } from 'framer-motion'
import { BarChart3, Download, FileText, Calendar, Filter, ExternalLink } from 'lucide-react'
import { Button } from '@components/common/Button'
import { Tag } from '@components/common/Badge'
import { cn, formatRelativeTime } from '@utils'
import { useReportsData } from '@features/reports'
import { API_CONFIG } from '@config/api'

// =============================================
// REPORTS PAGE
// =============================================

export default function Reports() {
  const {
    templates,
    recentReports,
    todayKPIs,
    loading,
    error,
    triggerGenerate
  } = useReportsData()

  if (loading) {
    return (
      <div className="p-6 max-w-[1600px] mx-auto text-center font-mono text-text-secondary">
        Loading intelligence templates...
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-6 max-w-[1600px] mx-auto text-center font-mono text-red-400 border border-red-500/20 bg-red-500/5 rounded-xl">
        Error: {error}
      </div>
    )
  }

  return (
    <div className="p-6 max-w-[1600px] mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-heading-1 font-display font-bold text-text-primary">Intelligence Reports</h1>
          <p className="text-body-m text-text-secondary mt-1">
            AI-generated reports · Compliance exports · Custom analytics
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" icon={<Filter size={13} />}>Filter</Button>
          <Button variant="primary" size="sm" icon={<FileText size={13} />}>New Report</Button>
        </div>
      </div>

      {/* Report templates */}
      <div className="mb-6">
        <h2 className="text-[13px] font-semibold text-text-primary mb-4">Report Templates</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {templates.map((tpl, i) => (
            <motion.div
              key={tpl.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.06 }}
              whileHover={{ y: -2 }}
              className="bg-bg-elevated border border-white/[0.08] rounded-xl p-5 cursor-pointer hover:border-white/[0.18] transition-all duration-200 group"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="text-2xl">{tpl.icon}</div>
                <Tag color={tpl.color}>{tpl.tag}</Tag>
              </div>
              <div className="text-[13px] font-semibold text-text-primary mb-1 group-hover:text-white transition-colors">
                {tpl.name}
              </div>
              <div className="text-[11px] text-text-tertiary leading-snug mb-4">{tpl.desc}</div>
              <Button
                variant="outline"
                size="xs"
                fullWidth
                icon={<BarChart3 size={11} />}
                onClick={() => triggerGenerate(tpl.id)}
              >
                Generate Report
              </Button>
            </motion.div>
          ))}
        </div>
      </div>

      {/* Recent reports */}
      <div className="bg-bg-elevated border border-white/[0.08] rounded-xl overflow-hidden">
        <div className="flex items-center justify-between px-5 py-4 border-b border-white/[0.06]">
          <div className="text-[14px] font-semibold text-text-primary">Recent Reports</div>
          <Button variant="ghost" size="xs">View all</Button>
        </div>
        <div className="divide-y divide-white/[0.04]">
          {recentReports.map((r, i) => {
            const downloadUrl = `${API_CONFIG.BASE_URL}/api/${API_CONFIG.VERSION}/reports/${r.id}/download`
            return (
              <motion.div
                key={r.id || i}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: i * 0.07 }}
                className="flex items-center justify-between px-5 py-4 hover:bg-white/[0.025] transition-colors"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <div className="w-8 h-8 rounded-md bg-white/[0.06] flex items-center justify-center flex-shrink-0">
                    <FileText size={14} className="text-text-secondary" />
                  </div>
                  <div className="min-w-0">
                    <div className="text-[13px] font-medium text-text-primary truncate">{r.name}</div>
                    <div className="flex items-center gap-3 mt-0.5">
                      <span className="text-[10px] font-mono text-text-tertiary">{r.size}</span>
                      <span className="text-[10px] text-text-tertiary">Generated {formatRelativeTime(r.generated_at)}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  <Tag color={r.status === 'ready' ? 'blue' : 'amber'}>{r.status}</Tag>
                  {r.status === 'ready' ? (
                    <>
                      <a href={downloadUrl} download>
                        <Button variant="ghost" size="xs" icon={<Download size={11} />}>Download</Button>
                      </a>
                      <a href={downloadUrl} target="_blank" rel="noreferrer">
                        <Button variant="ghost" size="xs" icon={<ExternalLink size={11} />}>Open</Button>
                      </a>
                    </>
                  ) : (
                    <>
                      <Button variant="ghost" size="xs" icon={<Download size={11} />} disabled>Download</Button>
                      <Button variant="ghost" size="xs" icon={<ExternalLink size={11} />} disabled>Open</Button>
                    </>
                  )}
                </div>
              </motion.div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
