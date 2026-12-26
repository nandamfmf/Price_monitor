import React, { useState } from "react";
import { Link } from "react-router-dom";
import "./signin.css";

function Signup() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSuccess(null);

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch("/api/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, password }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error. Status: ${response.status}`);
      }

      setSuccess("Account created. You can now sign in.");
      setPassword("");
      setConfirmPassword("");
    } catch (submitError) {
      setError(
        `Failed to create account. ${submitError instanceof Error ? submitError.message : "Please try again."}`,
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="signin-page">
      <header className="signin-header">
        <Link to="/" className="signin-brand" aria-label="Flight Monitor home">
          <span className="signin-brand-mark">FM</span>
          <span>Flight Monitor</span>
        </Link>
      </header>

      <main className="signin-main">
        <section className="signin-panel" aria-labelledby="signup-title">
          <h1 id="signup-title">Create your account</h1>
          <p className="signin-description">Set up an account to keep your flight monitors together.</p>

          <form onSubmit={handleSubmit} className="signin-form">
            {error && <p className="signin-error" role="alert">{error}</p>}
            {success && <p className="signin-success" role="status">{success}</p>}
            <label className="signin-field">
              Full name
              <input
                type="text"
                name="name"
                autoComplete="name"
                required
                value={name}
                onChange={(event) => setName(event.target.value)}
              />
            </label>
            <label className="signin-field">
              Email
              <input
                type="email"
                name="email"
                autoComplete="email"
                required
                value={email}
                onChange={(event) => setEmail(event.target.value)}
              />
            </label>
            <label className="signin-field">
              Password
              <input
                type="password"
                name="password"
                autoComplete="new-password"
                minLength={8}
                required
                value={password}
                onChange={(event) => setPassword(event.target.value)}
              />
            </label>
            <label className="signin-field">
              Confirm password
              <input
                type="password"
                name="confirm-password"
                autoComplete="new-password"
                minLength={8}
                required
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
              />
            </label>
            <button type="submit" className="signin-submit" disabled={loading}>
              {loading ? "Creating account..." : "Create account"}
            </button>
          </form>

          <p className="signin-switch">
            Already have an account? <Link to="/signin">Sign in</Link>
          </p>
        </section>
      </main>
    </div>
  )
}

export default Signup