import { useEffect, useState, type ReactNode } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import Home from '../pages/home';
import Signup from '../pages/signup';
import Signin from '../pages/signin';
import MonitorDetail from '../pages/monitor-detail';
import App from '../src/App';

function RequireAuth({ children }: { children: ReactNode }) {
  const [checking, setChecking] = useState(true);
  const [authenticated, setAuthenticated] = useState(false);

  useEffect(() => {
    let cancelled = false;

    fetch('/api/auth/me')
      .then((response) => {
        if (!cancelled) {
          setAuthenticated(response.ok);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setAuthenticated(false);
        }
      })
      .finally(() => {
        if (!cancelled) {
          setChecking(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  if (checking) {
    return <main aria-live="polite">Checking your session...</main>;
  }

  return authenticated ? <>{children}</> : <Navigate to="/signin" replace />;
}

function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/signin" element={<Signin />} />
        <Route path="/app" element={<RequireAuth><App /></RequireAuth>} />
        <Route path="/monitores/:monitorId" element={<RequireAuth><MonitorDetail /></RequireAuth>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default AppRouter;