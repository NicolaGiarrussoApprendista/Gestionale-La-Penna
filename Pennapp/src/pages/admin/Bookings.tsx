import { useCallback, useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Check, Pencil, Plus, Search } from 'lucide-react';
import { supabase } from '../../lib/supabase';
import { isDemo } from '../../lib/demo';
import { fetchBookings, setBookingStatus } from '../../lib/data';
import { addDays, formatFullDate, formatTime, sumGuests, todayISO } from '../../lib/dates';
import type { Booking, BookingStatus } from '../../lib/types';
import {
  Button,
  EmptyState,
  PageLoader,
  StatusBadge,
  useToast,
} from '../../components/ui';
import BookingEditor from './BookingEditor';

const FILTERS: { value: BookingStatus | 'all'; label: string }[] = [
  { value: 'all', label: 'Tutte' },
  { value: 'pending', label: 'In attesa' },
  { value: 'confirmed', label: 'Confermate' },
  { value: 'seated', label: 'A tavola' },
  { value: 'completed', label: 'Concluse' },
  { value: 'cancelled', label: 'Annullate' },
];

const SOURCE_LABEL: Record<Booking['source'], string> = {
  public: 'Online',
  staff: 'Staff',
  phone: 'Telefono',
};

function isStatus(value: string | null): value is BookingStatus {
  return (
    value !== null &&
    ['pending', 'confirmed', 'seated', 'completed', 'cancelled', 'no_show'].includes(value)
  );
}

export default function Bookings() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { push } = useToast();

  const [from, setFrom] = useState(todayISO());
  const [to, setTo] = useState(addDays(todayISO(), 30));
  const [status, setStatus] = useState<BookingStatus | 'all'>(() => {
    const value = searchParams.get('stato');
    return isStatus(value) ? value : 'all';
  });
  const [search, setSearch] = useState('');
  const [debounced, setDebounced] = useState('');

  const [rows, setRows] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [editorOpen, setEditorOpen] = useState(false);
  const [editing, setEditing] = useState<Booking | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setRows(await fetchBookings({ from, to, status, search: debounced }));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Prenotazioni non caricate.');
    } finally {
      setLoading(false);
    }
  }, [from, to, status, debounced]);

  useEffect(() => {
    const timer = window.setTimeout(() => setDebounced(search), 320);
    return () => window.clearTimeout(timer);
  }, [search]);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    if (isDemo) return;

    const channel = supabase
      .channel('bookings-list')
      .on(
        'postgres_changes',
        { event: '*', schema: 'public', table: 'bookings' },
        () => void load(),
      )
      .subscribe();
    return () => {
      void supabase.removeChannel(channel);
    };
  }, [load]);

  useEffect(() => {
    if (searchParams.get('nuova') !== '1') return;
    setEditing(null);
    setEditorOpen(true);
    const next = new URLSearchParams(searchParams);
    next.delete('nuova');
    setSearchParams(next, { replace: true });
  }, [searchParams, setSearchParams]);

  const totals = useMemo(
    () => ({
      count: rows.length,
      covers: sumGuests(rows.filter((b) => b.status !== 'cancelled' && b.status !== 'no_show')),
    }),
    [rows],
  );

  async function confirm(booking: Booking) {
    try {
      await setBookingStatus(booking.id, 'confirmed');
      await load();
      push('Prenotazione confermata.');
    } catch (err) {
      push(err instanceof Error ? err.message : 'Aggiornamento non riuscito.', 'error');
    }
  }

  return (
    <div className="bookings">
      <header className="page-head">
        <div>
          <h1>Prenotazioni</h1>
          <p className="page-head__sub">
            {totals.count} prenotazioni · {totals.covers} coperti nel periodo
          </p>
        </div>
        <Button
          onClick={() => {
            setEditing(null);
            setEditorOpen(true);
          }}
        >
          <Plus size={16} strokeWidth={2} /> Nuova prenotazione
        </Button>
      </header>

      <div className="filters">
        <div className="filters__search">
          <Search size={16} strokeWidth={1.8} aria-hidden="true" />
          <input
            className="input input--search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Cerca nome, telefono o codice"
            aria-label="Cerca prenotazioni"
          />
        </div>

        <div className="filters__dates">
          <label className="filters__date">
            <span>Da</span>
            <input
              className="input"
              type="date"
              value={from}
              onChange={(event) => {
                const value = event.target.value || todayISO();
                setFrom(value);
                if (value > to) setTo(value);
              }}
            />
          </label>
          <label className="filters__date">
            <span>A</span>
            <input
              className="input"
              type="date"
              value={to}
              onChange={(event) => {
                const value = event.target.value || todayISO();
                setTo(value);
                if (value < from) setFrom(value);
              }}
            />
          </label>
        </div>
      </div>

      <div className="segmented" role="tablist" aria-label="Filtra per stato">
        {FILTERS.map((filter) => (
          <button
            key={filter.value}
            type="button"
            role="tab"
            aria-selected={status === filter.value}
            className={`segmented__item ${status === filter.value ? 'segmented__item--active' : ''}`}
            onClick={() => setStatus(filter.value)}
          >
            {filter.label}
          </button>
        ))}
      </div>

      {loading ? (
        <PageLoader label="Carico le prenotazioni…" />
      ) : error ? (
        <div className="panel panel--error">
          <p>{error}</p>
          <Button variant="ghost" onClick={() => void load()}>
            Riprova
          </Button>
        </div>
      ) : rows.length === 0 ? (
        <EmptyState
          title="Nessuna prenotazione trovata"
          description="Cambia il periodo o i filtri, oppure inserisci una prenotazione a mano."
          action={
            <Button
              variant="ghost"
              onClick={() => {
                setEditing(null);
                setEditorOpen(true);
              }}
            >
              <Plus size={15} /> Aggiungi prenotazione
            </Button>
          }
        />
      ) : (
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Quando</th>
                <th>Cliente</th>
                <th>Ospiti</th>
                <th>Stato</th>
                <th>Origine</th>
                <th aria-label="Azioni" />
              </tr>
            </thead>
            <tbody>
              {rows.map((booking) => (
                <tr
                  key={booking.id}
                  className="data-row"
                  tabIndex={0}
                  onClick={() => {
                    setEditing(booking);
                    setEditorOpen(true);
                  }}
                  onKeyDown={(event) => {
                    if (event.key === 'Enter') {
                      setEditing(booking);
                      setEditorOpen(true);
                    }
                  }}
                >
                  <td data-label="Quando">
                    <span className="cell-date">{formatFullDate(booking.booking_date)}</span>
                    <span className="cell-time">{formatTime(booking.booking_time)}</span>
                  </td>
                  <td data-label="Cliente">
                    <span className="cell-name">{booking.customer_name}</span>
                    <span className="cell-sub">{booking.customer_phone}</span>
                  </td>
                  <td data-label="Ospiti">{booking.guests}</td>
                  <td data-label="Stato">
                    <StatusBadge status={booking.status} />
                  </td>
                  <td data-label="Origine" className="cell-source">
                    {SOURCE_LABEL[booking.source]}
                  </td>
                  <td className="cell-actions" onClick={(event) => event.stopPropagation()}>
                    {booking.status === 'pending' ? (
                      <button
                        type="button"
                        className="icon-btn icon-btn--accent"
                        title="Conferma"
                        aria-label="Conferma prenotazione"
                        onClick={() => void confirm(booking)}
                      >
                        <Check size={16} strokeWidth={2} />
                      </button>
                    ) : null}
                    <button
                      type="button"
                      className="icon-btn"
                      title="Modifica"
                      aria-label="Modifica prenotazione"
                      onClick={() => {
                        setEditing(booking);
                        setEditorOpen(true);
                      }}
                    >
                      <Pencil size={15} strokeWidth={1.8} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <BookingEditor
        open={editorOpen}
        booking={editing}
        defaultDate={to < todayISO() ? from : todayISO()}
        onClose={() => setEditorOpen(false)}
        onSaved={() => void load()}
      />
    </div>
  );
}
