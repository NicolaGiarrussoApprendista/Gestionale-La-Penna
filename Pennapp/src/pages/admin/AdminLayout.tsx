import { NavLink, Outlet, useLocation, Link } from 'react-router-dom';
import {
  BookOpen,
  CalendarDays,
  CalendarRange,
  LogOut,
  Plus,
  SlidersHorizontal,
} from 'lucide-react';
import { useAuth } from '../../lib/auth';
import { useRestaurant } from '../../lib/restaurant';
import { Wordmark } from '../../components/Wordmark';

const NAV = [
  { to: '/admin', label: 'Oggi', icon: CalendarDays, end: true },
  { to: '/admin/prenotazioni', label: 'Prenotazioni', icon: BookOpen, end: false },
  { to: '/admin/calendario', label: 'Calendario', icon: CalendarRange, end: false },
  { to: '/admin/impostazioni', label: 'Impostazioni', icon: SlidersHorizontal, end: false },
];

const TITLES: Record<string, string> = {
  '/admin': 'Servizio di oggi',
  '/admin/prenotazioni': 'Prenotazioni',
  '/admin/calendario': 'Calendario',
  '/admin/impostazioni': 'Impostazioni',
};

function initials(name: string) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join('');
}

export default function AdminLayout() {
  const { profile, signOut, demo } = useAuth();
  const { settings } = useRestaurant();
  const location = useLocation();

  const title =
    TITLES[location.pathname] ??
    (location.pathname.startsWith('/admin/prenotazioni') ? 'Prenotazioni' : 'Sala');

  return (
    <div className="admin">
      <aside className="rail">
        <div className="rail__brand">
          <Wordmark name={settings?.restaurant_name ?? 'Pennapp'} />
          <span className="rail__caption">Prenotazioni</span>
        </div>

        <nav className="rail__nav" aria-label="Sezioni">
          {NAV.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) => `rail__link ${isActive ? 'rail__link--active' : ''}`}
            >
              <Icon size={17} strokeWidth={1.7} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="rail__spacer" />

        <Link to="/admin/prenotazioni?nuova=1" className="rail__new">
          <Plus size={16} strokeWidth={2} /> Nuova prenotazione
        </Link>

        <div className="rail__user">
          <span className="avatar" aria-hidden="true">
            {initials(profile?.display_name || profile?.username || 'S')}
          </span>
          <div className="rail__user-copy">
            <strong>{profile?.display_name || profile?.username}</strong>
            <span>{profile?.role === 'owner' ? 'Titolare' : 'Staff'}</span>
          </div>
          <button
            type="button"
            className="rail__logout"
            onClick={() => void signOut()}
            title="Esci"
            aria-label="Esci"
          >
            <LogOut size={16} strokeWidth={1.8} />
          </button>
        </div>
      </aside>

      <div className="workspace">
        <header className="topbar">
          <span className="topbar__title">{title}</span>
          <div className="topbar__actions">
            {demo ? <span className="demo-badge">Demo</span> : null}
            <Link to="/admin/prenotazioni?nuova=1" className="btn btn--primary btn--small">
              <Plus size={15} strokeWidth={2.1} /> Prenotazione
            </Link>
          </div>
        </header>
        <main className="page">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
