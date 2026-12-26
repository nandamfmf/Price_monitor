import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import './monitor-detail.css'

type Monitor = {
  id: number
  origin: string
  destination: string
  date_flight: string
  price_target: number
  currency: string
  active: boolean
}

function MonitorDetail() {
  const { monitorId } = useParams<{ monitorId: string }>()
  const [monitor, setMonitor] = useState<Monitor | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    async function loadMonitor() {
      try {
        const response = await fetch(`/api/monitors/${monitorId}`)
        if (!response.ok) {
          const responseBody: { detail?: string } = await response.json()
          throw new Error(responseBody.detail ?? `HTTP error. Status: ${response.status}`)
        }

        const loadedMonitor: Monitor = await response.json()
        if (!cancelled) {
          setMonitor(loadedMonitor)
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : 'Please try again.')
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    void loadMonitor()
    return () => {
      cancelled = true
    }
  }, [monitorId])

  return (
    <main className="monitor-detail-page">
      <header className="topbar monitor-detail-topbar">
        <Link to="/app" className="monitor-back-link">Back to monitors</Link>
      </header>

      <section className="monitor-detail-panel" aria-labelledby="monitor-detail-title">
        <h1 id="monitor-detail-title">Monitor details</h1>
        {loading ? (
          <p aria-live="polite">Loading monitor...</p>
        ) : error ? (
          <p className="monitor-detail-error" role="alert">{error}</p>
        ) : monitor ? (
          <dl className="monitor-detail-grid">
            <div>
              <dt>Route</dt>
              <dd>{monitor.origin} - {monitor.destination}</dd>
            </div>
            <div>
              <dt>Travel date</dt>
              <dd>{monitor.date_flight}</dd>
            </div>
            <div>
              <dt>Target price</dt>
              <dd>{monitor.price_target.toFixed(2)} {monitor.currency}</dd>
            </div>
            <div>
              <dt>Status</dt>
              <dd>{monitor.active ? 'Active' : 'Inactive'}</dd>
            </div>
          </dl>
        ) : null}
      </section>
    </main>
  )
}

export default MonitorDetail