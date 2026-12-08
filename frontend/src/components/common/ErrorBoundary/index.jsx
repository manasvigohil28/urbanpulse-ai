import React from 'react'

// =============================================
// ERROR BOUNDARY
// A crash inside a page used to unmount the tree and leave a blank screen
// with nothing on-screen to explain it. This catches the error, keeps the
// shell alive, and shows what actually failed.
// =============================================

export class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { error: null, info: null }
  }

  static getDerivedStateFromError(error) {
    return { error }
  }

  componentDidCatch(error, info) {
    this.setState({ info })
    console.error('[UrbanPulse] Page crashed:', error, info)
  }

  handleReset = () => this.setState({ error: null, info: null })

  render() {
    const { error, info } = this.state
    if (!error) return this.props.children

    return (
      <div className="p-8 max-w-3xl mx-auto">
        <div className="rounded-xl border border-red-500/30 bg-red-500/5 p-6">
          <h2 className="text-lg font-semibold text-red-400 mb-2">
            This page failed to render
          </h2>
          <p className="text-sm text-text-secondary mb-4">
            The rest of the console is still running. The error below is what broke.
          </p>

          <pre className="text-[12px] font-mono text-red-300 bg-black/40 rounded-lg p-4 overflow-x-auto whitespace-pre-wrap">
{String(error?.message || error)}
          </pre>

          {info?.componentStack && (
            <details className="mt-3">
              <summary className="text-[11px] font-mono text-text-tertiary cursor-pointer">
                Component stack
              </summary>
              <pre className="mt-2 text-[11px] font-mono text-text-tertiary bg-black/30 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap">
{info.componentStack}
              </pre>
            </details>
          )}

          <button
            onClick={this.handleReset}
            className="mt-4 px-4 py-2 rounded-lg bg-white/10 border border-white/20 text-sm text-text-primary hover:bg-white/15"
          >
            Retry
          </button>
        </div>
      </div>
    )
  }
}

export default ErrorBoundary
