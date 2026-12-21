import { useEffect, useState } from 'react'
import './App.css'

type Monitor = {
  id: number
  origin: string
  destination: string
  date_flight: string
  price_target: number
  currency: string
  active: boolean
}

type MonitorForm = {
  origin: string
  destination: string
  date_flight: string
  price_target: string
}

function todayAsInputValue() {
  const today = new Date()
  const offset = today.getTimezoneOffset() * 60_000
  return new Date(today.getTime() - offset).toISOString().slice(0, 10)
}

const initialForm: MonitorForm = {
  origin: '',
  destination: '',
  date_flight: todayAsInputValue(),
  price_target: '',
}

function formatPrice(amount: number, currency: string) {
  return new Intl.NumberFormat('pt-BR', {
    style: 'currency',
    currency,
  }).format(amount)
}

function formatDate(value: string) {
  return new Date(`${value}T00:00:00`).toLocaleDateString('pt-BR')
}

async function getApiError(response: Response) {
  const body: unknown = await response.json().catch(() => null)
  if (
    typeof body === 'object' &&
    body !== null &&
    'detail' in body &&
    typeof body.detail === 'string'
  ) {
    return body.detail
  }
  if (
    typeof body === 'object' &&
    body !== null &&
    'detail' in body &&
    Array.isArray(body.detail)
  ) {
    const messages = body.detail
      .map((item: unknown) =>
        typeof item === 'object' &&
        item !== null &&
        'msg' in item &&
        typeof item.msg === 'string'
          ? item.msg
          : null,
      )
      .filter((message): message is string => message !== null)
    if (messages.length > 0) {
      return messages.join(' ')
    }
  }
  return 'Não foi possível concluir a solicitação.'
}

function App() {
  const [form, setForm] = useState(initialForm)
  const [monitors, setMonitors] = useState<Monitor[]>([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false

    async function fetchMonitors() {
      try {
        const response = await fetch('/api/monitors')
        if (!response.ok) {
          throw new Error(await getApiError(response))
        }
        const savedMonitors = (await response.json()) as Monitor[]
        if (!cancelled) {
          setMonitors(savedMonitors)
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(
            loadError instanceof Error
              ? loadError.message
              : 'Não foi possível carregar os monitoramentos.',
          )
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    void fetchMonitors()
    return () => {
      cancelled = true
    }
  }, [])

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSaving(true)
    setError('')

    try {
      const response = await fetch('/api/monitors', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...form,
          origin: form.origin.trim().toUpperCase(),
          destination: form.destination.trim().toUpperCase(),
          price_target: Number(form.price_target),
          currency: 'BRL',
        }),
      })
      if (!response.ok) {
        throw new Error(await getApiError(response))
      }
      const created = (await response.json()) as Monitor
      setMonitors((current) => [created, ...current])
      setForm({ ...initialForm, date_flight: todayAsInputValue() })
    } catch (saveError) {
      setError(
        saveError instanceof Error
          ? saveError.message
          : 'Não foi possível salvar o monitoramento.',
      )
    } finally {
      setSaving(false)
    }
  }

  return (
    <main className="page-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Rota — início">
          <span className="brand-mark" aria-hidden="true">R</span>
          <span>rota<span className="brand-period">.</span></span>
        </a>
        <span className="topbar-note">Seu próximo destino, no preço certo.</span>
      </header>

      <section className="intro">
        <p className="eyebrow">MONITOR DE PASSAGENS</p>
        <h1>Viajar fica melhor<br />quando custa menos.</h1>
        <p className="intro-copy">
          Cadastre uma rota e seu preço ideal. Estamos preparando o
          acompanhamento automático das tarifas.
        </p>
      </section>

      <section className="dashboard" aria-label="Monitor de preços">
        <div className="form-panel">
          <div className="panel-heading">
            <span className="step-number">01</span>
            <div>
              <h2>Nova busca</h2>
              <p>Qual viagem você quer acompanhar?</p>
            </div>
          </div>

          <form onSubmit={handleSubmit}>
            <div className="field-row">
              <label>
                Origem
                <input
                  autoComplete="off"
                  maxLength={3}
                  minLength={3}
                  name="origin"
                  onChange={(event) =>
                    setForm({ ...form, origin: event.target.value })
                  }
                  placeholder="GRU"
                  required
                  value={form.origin}
                />
                <span className="field-hint">Código do aeroporto</span>
              </label>
              <span className="route-arrow" aria-hidden="true">→</span>
              <label>
                Destino
                <input
                  autoComplete="off"
                  maxLength={3}
                  minLength={3}
                  name="destination"
                  onChange={(event) =>
                    setForm({ ...form, destination: event.target.value })
                  }
                  placeholder="REC"
                  required
                  value={form.destination}
                />
                <span className="field-hint">Código do aeroporto</span>
              </label>
            </div>

            <label>
              Data do voo
              <input
                name="date_flight"
                onChange={(event) =>
                  setForm({ ...form, date_flight: event.target.value })
                }
                required
                type="date"
                value={form.date_flight}
              />
            </label>

            <label>
              Preço máximo desejado
              <div className="price-input">
                <span>R$</span>
                <input
                  min="0.01"
                  name="price_target"
                  onChange={(event) =>
                    setForm({ ...form, price_target: event.target.value })
                  }
                  placeholder="1.200,00"
                  required
                  step="0.01"
                  type="number"
                  value={form.price_target}
                />
              </div>
            </label>

            {error && <p className="error-message" role="alert">{error}</p>}

            <button className="submit-button" disabled={saving} type="submit">
              {saving ? 'Salvando...' : 'Salvar monitoramento'}
              {!saving && <span aria-hidden="true">↗</span>}
            </button>
            <p className="form-footnote">Seus dados ficam salvos no banco deste app.</p>
          </form>
        </div>

        <div className="list-panel">
          <div className="list-heading">
            <div>
              <p className="eyebrow">SUAS ROTAS</p>
              <h2>Monitoramentos</h2>
            </div>
            <span className="count-badge">{monitors.length}</span>
          </div>

          {loading ? (
            <p className="empty-state">Carregando suas rotas...</p>
          ) : monitors.length === 0 ? (
            <div className="empty-state">
              <span className="empty-icon" aria-hidden="true">✳</span>
              <p>Nenhuma rota por aqui ainda.</p>
              <span>Adicione sua primeira viagem ao lado.</span>
            </div>
          ) : (
            <ul className="monitor-list">
              {monitors.map((monitor) => (
                <li className="monitor-card" key={monitor.id}>
                  <div className="monitor-route">
                    <span>{monitor.origin}</span>
                    <span className="route-line" aria-hidden="true">→</span>
                    <span>{monitor.destination}</span>
                  </div>
                  <div className="monitor-details">
                    <span>{formatDate(monitor.date_flight)}</span>
                    <span>Alvo: {formatPrice(monitor.price_target, monitor.currency)}</span>
                  </div>
                  <span className="monitor-status">
                    {monitor.active ? 'Aguardando acompanhamento' : 'Pausado'}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>

      <footer className="page-footer">
        <span>ROTA · PLANEJE COM MAIS LEVEZA</span>
        <span>O preço certo muda tudo.</span>
      </footer>
    </main>
  )
}

export default App
