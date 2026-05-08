import { useState, useEffect, useCallback } from 'react'

const API_BASE = '/api'

interface Analysis {
  symbol: string
  timestamp: string
  current_price: number
  price_change_1d: number
  price_change_5d: number
  price_change_20d: number
  cycle_analysis: any
  pattern_analysis: any
  correlation_analysis: any
  confidence: {
    overall: number
    direction: string
    risk_level: string
    factors: Array<{ name: string; score: number; weight: number; explanation: string }>
    summary: string
  }
  price_targets: Record<string, { target: number; confidence: number }>
  risk_level: string
  key_insights: string[]
}

function App() {
  const [symbol, setSymbol] = useState('AAPL')
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'overview' | 'cycles' | 'patterns' | 'correlation'>('overview')

  const fetchAnalysis = useCallback(async (sym: string) => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(`${API_BASE}/analysis/market/${sym}`)
      const data = await res.json()
      if (data.success) {
        setAnalysis(data.data)
      } else {
        setError(data.detail || 'Analysis failed')
      }
    } catch (err: any) {
      setError(err.message || 'Network error')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchAnalysis('AAPL') }, [fetchAnalysis])

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    if (symbol.trim()) fetchAnalysis(symbol.trim().toUpperCase())
  }

  const dirColors: Record<string, string> = {
    bullish: 'text-green-400 bg-green-900/30',
    bearish: 'text-red-400 bg-red-900/30',
    neutral: 'text-yellow-400 bg-yellow-900/30',
    unknown: 'text-gray-400 bg-gray-800',
  }

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      {/* Header */}
      <header className="border-b border-gray-800 px-6 py-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <h1 className="text-2xl font-bold tracking-tight">
            <span className="text-purple-400">Siener</span> AI
          </h1>
          <form onSubmit={handleSearch} className="flex gap-2">
            <input
              type="text"
              value={symbol}
              onChange={e => setSymbol(e.target.value)}
              className="bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-purple-500 w-40"
              placeholder="Symbol..."
            />
            <button
              type="submit"
              disabled={loading}
              className="bg-purple-600 hover:bg-purple-700 disabled:opacity-50 px-4 py-2 rounded-lg text-sm font-medium transition"
            >
              {loading ? '...' : 'Analyze'}
            </button>
          </form>
        </div>
      </header>

      <main className="max-w-7xl mx-auto p-6">
        {error && (
          <div className="bg-red-900/30 border border-red-700 rounded-lg p-4 mb-6 text-red-300">
            {error}
          </div>
        )}

        {analysis && (
          <>
            {/* Price & Direction Bar */}
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 mb-6">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-3xl font-bold">{analysis.symbol}</h2>
                  <p className="text-gray-400 text-sm mt-1">{analysis.timestamp}</p>
                </div>
                <div className="text-right">
                  <p className="text-3xl font-mono">${analysis.current_price?.toFixed(2)}</p>
                  <div className="flex gap-4 mt-2 text-sm">
                    <span className={analysis.price_change_1d >= 0 ? 'text-green-400' : 'text-red-400'}>
                      1D: {analysis.price_change_1d > 0 ? '+' : ''}{analysis.price_change_1d}%
                    </span>
                    <span className={analysis.price_change_5d >= 0 ? 'text-green-400' : 'text-red-400'}>
                      5D: {analysis.price_change_5d > 0 ? '+' : ''}{analysis.price_change_5d}%
                    </span>
                    <span className={analysis.price_change_20d >= 0 ? 'text-green-400' : 'text-red-400'}>
                      20D: {analysis.price_change_20d > 0 ? '+' : ''}{analysis.price_change_20d}%
                    </span>
                  </div>
                </div>
              </div>

              {/* Confidence badge */}
              <div className="mt-4 flex items-center gap-4">
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${dirColors[analysis.confidence.direction] || dirColors.neutral}`}>
                  {analysis.confidence.direction.toUpperCase()}
                </span>
                <span className="text-sm text-gray-400">
                  Confidence: {(analysis.confidence.overall * 100).toFixed(0)}%
                </span>
                <span className="text-sm text-gray-400">
                  Risk: {analysis.risk_level}
                </span>
              </div>
            </div>

            {/* Tabs */}
            <div className="flex gap-1 mb-6 bg-gray-900 rounded-lg p-1">
              {(['overview', 'cycles', 'patterns', 'correlation'] as const).map(tab => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition ${
                    activeTab === tab ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-white'
                  }`}
                >
                  {tab.charAt(0).toUpperCase() + tab.slice(1)}
                </button>
              ))}
            </div>

            {/* Overview Tab */}
            {activeTab === 'overview' && (
              <div className="grid gap-6 md:grid-cols-2">
                {/* Key Insights */}
                <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
                  <h3 className="text-lg font-semibold mb-4">Key Insights</h3>
                  <ul className="space-y-3">
                    {analysis.key_insights.map((insight, i) => (
                      <li key={i} className="flex gap-3 text-sm text-gray-300">
                        <span className="text-purple-400 mt-0.5">▸</span>
                        {insight}
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Price Targets */}
                <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
                  <h3 className="text-lg font-semibold mb-4">Price Targets</h3>
                  <div className="space-y-3">
                    {Object.entries(analysis.price_targets).map(([label, t]) => (
                      <div key={label} className="flex items-center justify-between">
                        <span className="text-sm text-gray-400 capitalize">
                          {label.replace('_', ' ')}
                        </span>
                        <div className="text-right">
                          <span className="font-mono font-semibold">${t.target.toFixed(2)}</span>
                          <span className="text-xs text-gray-500 ml-2">
                            ({(t.confidence * 100).toFixed(0)}%)
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Factor Breakdown */}
                <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 md:col-span-2">
                  <h3 className="text-lg font-semibold mb-4">Factor Analysis</h3>
                  <div className="grid gap-3 md:grid-cols-3">
                    {analysis.confidence.factors.map(f => (
                      <div key={f.name} className="bg-gray-800 rounded-lg p-4">
                        <div className="flex justify-between items-center mb-2">
                          <span className="text-sm font-medium capitalize">{f.name}</span>
                          <span className="text-xs text-gray-500">{Math.round(f.weight * 100)}% weight</span>
                        </div>
                        <div className="w-full bg-gray-700 rounded-full h-2 mb-2">
                          <div
                            className="bg-purple-500 h-2 rounded-full transition-all"
                            style={{ width: `${f.score * 100}%` }}
                          />
                        </div>
                        <p className="text-xs text-gray-400">{f.explanation}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Cycles Tab */}
            {activeTab === 'cycles' && analysis.cycle_analysis && (
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
                <h3 className="text-lg font-semibold mb-4">Cycle Analysis</h3>
                <div className="grid gap-4 md:grid-cols-2">
                  <div>
                    <h4 className="text-sm font-medium text-gray-400 mb-2">Primary Cycle</h4>
                    <p className="text-2xl font-mono">
                      {analysis.cycle_analysis.primary_cycle.period_days?.toFixed(0)} days
                    </p>
                    <p className="text-sm text-gray-400 mt-1">
                      Phase: {analysis.cycle_analysis.primary_cycle.phase_label}
                    </p>
                    <p className="text-sm text-gray-400">
                      Position: {(analysis.cycle_analysis.primary_cycle.phase_position * 100).toFixed(0)}%
                    </p>
                    <p className="text-sm text-gray-400">
                      Strength: {(analysis.cycle_analysis.primary_cycle.strength * 100).toFixed(0)}%
                    </p>
                    {analysis.cycle_analysis.primary_cycle.next_turning_point && (
                      <p className="text-sm text-purple-400 mt-2">
                        Next turning point: {analysis.cycle_analysis.primary_cycle.next_turning_point}
                      </p>
                    )}
                  </div>
                  <div>
                    <h4 className="text-sm font-medium text-gray-400 mb-2">Harmonics</h4>
                    {analysis.cycle_analysis.harmonics?.map((h: any, i: number) => (
                      <div key={i} className="flex justify-between text-sm py-1 border-b border-gray-800">
                        <span>{h.period_days?.toFixed(0)} days</span>
                        <span className="text-gray-400">
                          strength: {(h.strength * 100).toFixed(0)}%
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Patterns Tab */}
            {activeTab === 'patterns' && analysis.pattern_analysis && (
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
                <h3 className="text-lg font-semibold mb-4">Pattern Analysis</h3>
                <p className="text-sm text-gray-400 mb-4">
                  Current formation: <span className="text-purple-400 font-medium">
                    {analysis.pattern_analysis.current_pattern || 'None detected'}
                  </span>
                </p>
                <h4 className="text-sm font-medium text-gray-400 mb-3">Best Historical Matches</h4>
                <div className="space-y-2">
                  {analysis.pattern_analysis.best_matches?.map((m: any, i: number) => (
                    <div key={i} className="flex justify-between items-center bg-gray-800 rounded-lg p-3">
                      <div>
                        <span className="font-medium text-sm capitalize">{m.type?.replace(/_/g, ' ')}</span>
                        <span className="text-xs text-gray-500 ml-2">{m.symbol}</span>
                      </div>
                      <div className="text-right text-sm">
                        <span className="text-purple-400">{(m.similarity * 100).toFixed(0)}% match</span>
                        <span className="text-gray-500 ml-3">
                          {m.price_change_pct > 0 ? '+' : ''}{m.price_change_pct}%
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Correlation Tab */}
            {activeTab === 'correlation' && analysis.correlation_analysis && (
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
                <h3 className="text-lg font-semibold mb-4">Correlation Analysis</h3>
                <p className="text-sm text-gray-400 mb-4">
                  Market sentiment: <span className="text-purple-400 font-medium">
                    {analysis.correlation_analysis.overall_sentiment}
                  </span>
                </p>
                <h4 className="text-sm font-medium text-gray-400 mb-3">Top Correlations</h4>
                <div className="space-y-2">
                  {analysis.correlation_analysis.top_correlations?.map((c: any, i: number) => (
                    <div key={i} className="flex justify-between items-center bg-gray-800 rounded-lg p-3">
                      <span className="font-medium text-sm">{c.symbol}</span>
                      <div className="flex items-center gap-3 text-sm">
                        <span className={c.correlation > 0 ? 'text-green-400' : 'text-red-400'}>
                          {c.correlation > 0 ? '+' : ''}{c.correlation?.toFixed(3)}
                        </span>
                        <span className="text-xs text-gray-500 px-2 py-0.5 bg-gray-700 rounded">
                          {c.strength}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  )
}

export default App
