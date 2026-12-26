import { Link } from 'react-router-dom'
import './home.css'

const Home = () => {
  return (
    <div className="home-page">
      <header className="home-header">
        <Link to="/" className="home-brand" aria-label="Flight Monitor home">
          <span className="home-brand-mark">FM</span>
          <span>Flight Monitor</span>
        </Link>
        <nav className="home-nav" aria-label="Main navigation">
          <Link to="/signin" className="home-signin">Sign in</Link>
        </nav>
      </header>

      <main className="home-main">
        <section className="home-copy" aria-labelledby="home-title">
          <h1 id="home-title">All your flight price monitors, in one place.</h1>
          <p>
            Keep a route, travel date, and target price together so you can
            review the flights you care about.
          </p>
          <Link to="/signup" className="home-signup">Create a monitor</Link>
        </section>

        <aside className="home-example" aria-label="Example flight monitor">
          <div className="home-example-heading">
            <span>Example monitor</span>
            <span className="home-status">Active</span>
          </div>
          <div className="home-route">
            <strong>SFO</strong>
            <span>to</span>
            <strong>LIS</strong>
          </div>
          <dl className="home-details">
            <div>
              <dt>Travel date</dt>
              <dd>October 18</dd>
            </div>
            <div>
              <dt>Target price</dt>
              <dd>BRL 4,200</dd>
            </div>
          </dl>
          <p className="home-example-note">Sample details for illustration</p>
        </aside>
      </main>

      <footer className="home-footer">Flight Monitor</footer>
    </div>
  )
}

export default Home