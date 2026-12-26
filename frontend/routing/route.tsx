import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import Home from '../pages/home';
import Signup from '../pages/signup';
import Signin from '../pages/signin';
import App from '../src/App';

function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/signin" element={<Signin />} />
        <Route path="/app" element={<App />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default AppRouter;