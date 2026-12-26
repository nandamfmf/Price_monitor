import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import "./signin.css";

function Signin() {
    const navigate = useNavigate();
    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);
    const [email, setEmail] = useState<string>('');
    const [password, setPassword] = useState<string>('');

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();

    setLoading(true);
    setError(null);

    try {
        const response = await fetch("/api/signin", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email, password
            })
        });

        if (!response.ok) {
            const responseBody: { detail?: string } = await response.json();
            throw new Error(responseBody.detail ?? `HTTP error. Status: ${response.status}`);
        }

        navigate("/app", { replace: true });
    } catch (error) {
        setError(`Failed to sign in. ${error instanceof Error ? error.message : 'Please try again.'}`);
    }
    finally {
        setLoading(false);
    }
  };

  return (
        <div className="signin-page">
            <header className="signin-header">
                <Link to="/" className="signin-brand" aria-label="Flight Monitor home">
                    <span className="signin-brand-mark">FM</span>
                    <span>Flight Monitor</span>
                </Link>
            </header>

            <main className="signin-main">
                <section className="signin-panel" aria-labelledby="signin-title">
                    <h1 id="signin-title">Welcome back</h1>
                    <p className="signin-description">Sign in to manage your flight monitors.</p>

                    <form onSubmit={handleSubmit} className="signin-form">
                        {error && <p className="signin-error" role="alert">{error}</p>}
                        <label className="signin-field">
                            Email
                            <input
                                type="email"
                                name="email"
                                autoComplete="email"
                                required
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                            />
                        </label>
                        <label className="signin-field">
                            Password
                            <input
                                type="password"
                                name="password"
                                autoComplete="current-password"
                                required
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                            />
                        </label>
                        <button type="submit" className="signin-submit" disabled={loading}>
                            {loading ? "Signing in..." : "Sign in"}
                        </button>
                    </form>

                    <p className="signin-switch">
                        New to Flight Monitor? <Link to="/signup">Create an account</Link>
                    </p>
                </section>
            </main>
        </div>
  )
}

export default Signin