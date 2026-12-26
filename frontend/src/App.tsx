import { useEffect, useState } from 'react'
import './App.css'
import { useNavigate } from 'react-router-dom';

type Monitor = {
  id: number
  origin: string
  destination: string
  date_flight: string
  price_target: number
  currency: string
  active: boolean
}

function App() {
  const navigate = useNavigate()

  const [origin, setOrigin] = useState<string>('')
  const [destination, setDestination] = useState<string>('')
  const [date_flight, setDateFlight] = useState<string>('')
  const [price_target, setPriceTarget] = useState<string>('')
  const [currency, setCurrency] = useState<string>('BRL')
  const [createdMonitorId, setCreatedMonitorId] = useState<number | null>(null)
  const [monitors, setMonitors] = useState<Monitor[]>([])
  const [listLoading, setListLoading] = useState<boolean>(true)
  const [listError, setListError] = useState<string | null>(null)
  const [loading, setLoading] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [signingOut, setSigningOut] = useState(false)
  const [signOutError, setSignOutError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    async function loadMonitors() {
      try {
        const response = await fetch('/api/monitors')
        if (!response.ok) {
          throw new Error(`HTTP error. Status: ${response.status}`)
        }

        const loadedMonitors: Monitor[] = await response.json()
        if (!cancelled) {
          setMonitors(loadedMonitors)
        }
      } catch (error) {
        if (!cancelled) {
          setListError(`Failed to load monitors. ${error instanceof Error ? error.message : 'Please try again.'}`)
        }
      } finally {
        if (!cancelled) {
          setListLoading(false)
        }
      }
    }

    void loadMonitors()
    return () => {
      cancelled = true
    }
  }, [])

  async function handleSubmit (e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();

    setLoading(true);
    setError(null)
    setCreatedMonitorId(null)

    const newMonitor = {
      origin: origin.trim().toUpperCase(),
      destination: destination.trim().toUpperCase(),
      date_flight,
      price_target: Number(price_target),
      currency,
    }

    try {
      const response = await fetch("/api/monitors", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(newMonitor)
      })

      if (!response.ok) {
        throw new Error(`HTTP error. Status: ${response.status}`)
      }

      const createdMonitor: Monitor = await response.json()
      setCreatedMonitorId(createdMonitor.id)
      setMonitors((currentMonitors) => [...currentMonitors, createdMonitor])
    } catch (error) {
      setError(`Failed to create monitor. ${error instanceof Error ? error.message : 'Please try again.'}`)
    }
    finally {
      setLoading(false);
    }
  }

  function handleMonitorClick(monitorId: number) {
    navigate(`/monitores/${monitorId}`)
  }

  async function handleSignOut() {
    setSigningOut(true)
    setSignOutError(null)

    try {
      const response = await fetch('/api/signout', { method: 'POST' })
      if (!response.ok) {
        throw new Error(`HTTP error. Status: ${response.status}`)
      }
      navigate('/signin', { replace: true })
    } catch (signOutError) {
      setSignOutError(
        signOutError instanceof Error ? signOutError.message : 'Please try again.',
      )
    } finally {
      setSigningOut(false)
    }
  }

  return (
    <main className="page-shell">
      <header className="topbar">
        <a href="/" className="brand">
          <span className="brand-mark">FM</span>
          <span className="brand-text">Flight Monitor</span>
        </a>
        <div className="signout-actions">
          {signOutError && <span role="alert" className="signout-error">{signOutError}</span>}
          <button
            type="button"
            className="signout-button"
            onClick={handleSignOut}
            disabled={signingOut}
          >
            {signingOut ? 'Signing out...' : 'Sign out'}
          </button>
        </div>
      </header>

      <p className="topbar-note">Type the details of the flight you want to monitor below.</p>

      <div className="dashboard">
        <section className="form-panel">
          <div className="panel-heading">
            <h2>Create a monitor</h2>
          </div>
          <form onSubmit={handleSubmit}>
            {error && <p className="error-message">{error}</p>}
            <input type="text" placeholder="Origin" maxLength={3} required onChange={(e) => setOrigin(e.target.value)} />
            <input type="text" placeholder="Destination" maxLength={3} required onChange={(e) => setDestination(e.target.value)} />
            <input type="date" placeholder="Date" required onChange={(e) => setDateFlight(e.target.value)} />
            <input type="number" placeholder="Price Target" min="0.01" step="0.01" required onChange={(e) => setPriceTarget(e.target.value)} />
            <select value={currency} className="border border-gray-300 rounded-md p-2" onChange={(e) => setCurrency(e.target.value)}>
              <option value="USD">USD</option>
              <option value="EUR">EUR</option>
              <option value="GBP">GBP</option>
              <option value="BRL">BRL</option>
              <option value="AUD">AUD</option>
              <option value="CAD">CAD</option>
              <option value="CHF">CHF</option>
              <option value="CNY">CNY</option>
              <option value="SEK">SEK</option>
            </select>
            {loading ? (
              <button className="submit-button" type="button" disabled>Loading...</button>
            ) : (
              <button className="submit-button" type="submit">Create Monitor</button>
            )}
          </form>
          {createdMonitorId !== null && <p>Monitor created with ID {createdMonitorId}.</p>}
        </section>

        <section className="list-panel">
          <div className="list-heading">
            <div>
              <h2>Monitors List</h2>
              <p>List of all created monitors.</p>
            </div>
          </div>
          
          {listLoading ? (
            <div className="empty-state">Loading monitors...</div>
          ) : listError ? (
            <p className="error-message">{listError}</p>
          ) : monitors.length === 0 ? (
            <div className="empty-state">
              <p>No monitors yet</p>
              <span>Create a monitor to see it here.</span>
            </div>
          ) : (
            <ul className="monitor-list">
              {monitors.map((monitor) => (
                <li key={monitor.id}>
                  <button
                    type="button"
                    className="monitor-card"
                    onClick={() => handleMonitorClick(monitor.id)}
                  >
                    <div className="monitor-route">
                      <span>{monitor.origin}</span>
                      <span className="route-line">-</span>
                      <span>{monitor.destination}</span>
                    </div>
                    <div className="monitor-details">
                      <span>{monitor.date_flight}</span>
                      <span>{monitor.price_target.toFixed(2)} {monitor.currency}</span>
                    </div>
                    <span className="monitor-status">
                      {monitor.active ? 'Active' : 'Inactive'}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </main>
  )
}

export default App
