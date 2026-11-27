import type { ReactNode } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './lib/auth';
import { ToastProvider, PageLoader } from './components/ui';
import { RestaurantProvider } from './lib/restaurant';
import PublicBooking from './pages/PublicBooking';
import Login from './pages/Login';
import Setup from './pages/Setup';
import SetupRequired from './pages/SetupRequired';
import AdminLayout from './pages/admin/AdminLayout';
import Dashboard from './pages/admin/Dashboard';
import Bookings from './pages/admin/Bookings';
import CalendarPage from './pages/admin/CalendarPage';
import SettingsPage from './pages/admin/SettingsPage';
import UnlinkedAccount from './pages/UnlinkedAccount';

function RequireAuth({ children }: { children: ReactNode }) {
  const { configured, ready, session, profile } = useAuth();

  if (!configured) return <SetupRequired />;
  if (!ready) return <PageLoader label="Apro la sala…" />;
  if (!session) return <Navigate to="/login" replace />;
  if (!profile) return <UnlinkedAccount />;
  return <>{children}</>;
}

function GuestOnly({ children }: { children: ReactNode }) {
  const { configured, ready, profile } = useAuth();
  if (!configured) return <SetupRequired />;
  if (!ready) return <PageLoader label="Apro la sala…" />;
  if (profile) return <Navigate to="/admin" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <AuthProvider>
      <ToastProvider>
        <Routes>
          <Route path="/" element={<PublicBooking />} />
          <Route
            path="/login"
            element={
              <GuestOnly>
                <Login />
              </GuestOnly>
            }
          />
          <Route
            path="/setup"
            element={
              <GuestOnly>
                <Setup />
              </GuestOnly>
            }
          />
          <Route
            path="/admin"
            element={
              <RequireAuth>
                <RestaurantProvider>
                  <AdminLayout />
                </RestaurantProvider>
              </RequireAuth>
            }
          >
            <Route index element={<Dashboard />} />
            <Route path="prenotazioni" element={<Bookings />} />
            <Route path="calendario" element={<CalendarPage />} />
            <Route path="impostazioni" element={<SettingsPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </ToastProvider>
    </AuthProvider>
  );
}
