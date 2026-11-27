import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Check, ChevronLeft, ChevronRight, Pencil, Plus, X } from 'lucide-react';
import { supabase } from '../../lib/supabase';
import { isDemo } from '../../lib/demo';
import { fetchBookings, setBookingStatus } from '../../lib/data';
import { addDays, formatLongDate, formatTime, minutesOf, sumGuests, todayISO, WEEKDAYS_SHORT, parseISODate } from '../../lib/dates';
import type { Booking, BookingStatus } from '../../lib/types';
import { Button, EmptyState, PageLoader, StatusBadge, useToast } from '../../components/ui';
import { useRestaurant } from '../../lib/restaurant';
import BookingEditor from './BookingEditor';

const NEXT_STATUS: Partial<Record<BookingStatus, { status: BookingStatus; label: string }>> = {
  pending: { status: 'confirmed', label: 'Conferma' },
  confirmed: { status: 'seated', label: 'Segna a tavola' },
  seated: { status: 'completed', label: 'Concludi' },
};

const SOURCE_LABEL: Record<Booking['source'], string> = {
  public: 'Online',
  staff: 'Staff',
  phone: 'Telefono',
};

function serviceOf(booking: Booking, lunchEnd: string, dinnerStart: string) {
  const time = formatTime(booking.booking_time);
  if (time <= lunchEnd) return 'lunch';
  if (time >= dinnerStart) return 'dinner';
  return time < '16:00' ? 'lunch' : 'dinner';
}

export default function Dashboard() {
  const [searchParams] = useSearchParams();
  const { settings } = useRestaurant();
  const { push } = useToast();

  const [date, setDate] = useState(searchParams.get('data') || todayISO());
  const [rows, setRows] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [editorOpen, setEditorOpen] = useState(false);
  const [editing, setEditing] = useState<Booking | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchBookings({ from: date, to: addDays(date, 7) });
      setRows(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Prenotazioni non caricate.');
    } finally {
      setLoading(false);
    }
  }, [date]);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    if (isDemo) return;

    const channel = supabase
      .channel(`dashboard-${date}`)
      .on(
        'postgres_changes',
        { event: '*', schema: 'public', table: 'bookings' },
        () => void load(),
      )
      .subscribe();

    return () => {
      void supabase.removeChannel(channel);
    };
  }, [date, load]);

  const dayBookings = useMemo(
    () => rows.filter((booking) => booking.booking_date === date),
    [rows, date],
  );

  const activeBookings = useMemo(
    () => dayBookings.filter((booking) => booking.status !== 'cancelled'),
    [dayBookings],
  );

  const covers = useMemo(
    () => sumGuests(dayBookings.filter((b) => b.status !== 'cancelled' && b.status !== 'no_show')),
    [dayBookings],
  );

  const capacity = settings?.max_covers_per_service ?? 40;
  const lunchCovers = useMemo(
    () =>
      settings
        ? sumGuests(
            dayBookings.filter(
              (b) =>
                b.status !== 'cancelled' &&
                b.status !== 'no_show' &&
                serviceOf(b, settings.lunch_end, settings.dinner_start) === 'lunch',
            ),
          )
        : 0,
    [dayBookings, settings],
  );
  const dinnerCovers = covers - lunchCovers;

  const pending = dayBookings.filter((booking) => booking.status === 'pending').length;

  const nextBooking = useMemo(() => {
    const now = new Date();
    const nowMinutes = now.getHours() * 60 + now.getMinutes();
    const isToday = date === todayISO();
    return activeBookings
      .filter((booking) => booking.status === 'pending' || booking.status === 'confirmed')
      .filter((booking) => !isToday || minutesOf(booking.booking_time) >= nowMinutes)
      .sort((a, b) => a.booking_time.localeCompare(b.booking_time))[0];
  }, [activeBookings, date]);

  const upcoming = useMemo(
    () =>
      Array.from({ length: 7 }, (_, index) => {
        const nextDate = addDays(date, index + 1);
        const list = rows.filter(
          (booking) =>
            booking.booking_date === nextDate &&
            booking.status !== 'cancelled' &&
            booking.status !== 'no_show',
        );
        return { date: nextDate, covers: sumGuests(list), count: list.length };
      }),
    [rows, date],
  );

  async function changeStatus(booking: Booking, status: BookingStatus) {
    try {
      await setBookingStatus(booking.id, status);
      await load();
      push('Prenotazione aggiornata.');
    } catch (err) {
      push(err instanceof Error ? err.message : 'Aggiornamento non riuscito.', 'error');
    }
  }

  function cancelBooking(booking: Booking) {
    if (window.confirm(`Annullare la prenotazione di ${booking.customer_name}?`)) {
      void changeStatus(booking, 'cancelled');
    }
  }

  function openEditor(booking: Booking | null) {
    setEditing(booking);
    setEditorOpen(true);
  }

  const lunchPct = Math.min(100, Math.round((lunchCovers / capacity) * 100));
  const dinnerPct = Math.min(100, Math.round((dinnerCovers / capacity) * 100));

  return (
    <div className="dashboard">
      <header className="day-head">
        <div>
          <h1>{formatLongDate(date)}</h1>
          <p className="day-head__sub">
            {activeBookings.length === 0
              ? 'Nessuna prenotazione'
              : `${activeBookings.length} prenotazioni · ${covers} coperti`}
          </p>
        </div>
        <div className="day-head__tools">
          <div className="daybar">
            <button
              type="button"
              className="daybar__step"
              onClick={() => setDate(addDays(date, -1))}
              aria-label="Giorno precedente"
            >
              <ChevronLeft size={17} />
            </button>
            <input
              className="daybar__input"
              type="date"
              value={date}
              aria-label="Scegli il giorno"
              onChange={(event) => setDate(event.target.value || todayISO())}
            />
            <button
              type="button"
              className="daybar__step"
              onClick={() => setDate(addDays(date, 1))}
              aria-label="Giorno successivo"
            >
              <ChevronRight size={17} />
            </button>
            {date !== todayISO() ? (
              <button type="button" className="daybar__today" onClick={() => setDate(todayISO())}>
                Oggi
              </button>
            ) : null}
          </div>
          <Button onClick={() => openEditor(null)}>
            <Plus size={16} strokeWidth={2} /> Prenotazione
          </Button>
        </div>
      </header>

      <dl className="stats">
        <div className="stat">
          <dt>Coperti</dt>
          <dd>
            {covers} <span>/ {capacity * 2}</span>
          </dd>
        </div>
        <div className="stat">
          <dt>Prenotazioni</dt>
          <dd>{activeBookings.length}</dd>
        </div>
        <div className="stat">
          <dt>Da confermare</dt>
          <dd>{pending}</dd>
        </div>
        <div className="stat">
          <dt>Prossimo tavolo</dt>
          <dd className={nextBooking ? 'stat__value--time' : undefined}>
            {nextBooking ? formatTime(nextBooking.booking_time) : '—'}
          </dd>
        </div>
      </dl>

      <div className="dash-grid">
        <section className="board" aria-label="Prenotazioni del giorno">
          <div className="board__head">
            <h2>La giornata</h2>
            <Link to={`/admin/prenotazioni`} className="text-link">
              Vedi tutte
            </Link>
          </div>

          {loading ? (
            <PageLoader label="Preparo il servizio…" />
          ) : error ? (
            <div className="panel panel--error">
              <p>{error}</p>
              <Button variant="ghost" onClick={() => void load()}>
                Riprova
              </Button>
            </div>
          ) : dayBookings.length === 0 ? (
            <EmptyState
              title="La sala è libera"
              description="Non ci sono prenotazioni per questo giorno. Puoi aggiungerne una a mano."
              action={
                <Button variant="ghost" onClick={() => openEditor(null)}>
                  <Plus size={15} /> Aggiungi prenotazione
                </Button>
              }
            />
          ) : (
            <div className="ledger">
              {dayBookings.map((booking) => {
                const next = NEXT_STATUS[booking.status];
                const canCancel = booking.status === 'pending' || booking.status === 'confirmed';
                return (
                  <article
                    key={booking.id}
                    className={`ledger__row ledger__row--${booking.status}`}
                    onClick={() => openEditor(booking)}
                    onKeyDown={(event) => {
                      if (event.key === 'Enter') openEditor(booking);
                    }}
                    tabIndex={0}
                    role="button"
                  >
                    <div className="ledger__time">{formatTime(booking.booking_time)}</div>

                    <div className="ledger__main">
                      <div className="ledger__name">
                        <span>{booking.customer_name}</span>
                        <span className="ledger__guests">{booking.guests} pax</span>
                      </div>
                      <div className="ledger__meta">
                        <span>{booking.customer_phone}</span>
                        <span aria-hidden="true">·</span>
                        <span>{SOURCE_LABEL[booking.source]}</span>
                        {booking.notes ? (
                          <>
                            <span aria-hidden="true">·</span>
                            <span className="ledger__notes">{booking.notes}</span>
                          </>
                        ) : null}
                      </div>
                    </div>

                    <StatusBadge status={booking.status} />

                    <div
                      className="ledger__actions"
                      onClick={(event) => event.stopPropagation()}
                    >
                      {next ? (
                        <button
                          type="button"
                          className="icon-btn icon-btn--accent"
                          title={next.label}
                          aria-label={next.label}
                          onClick={() => void changeStatus(booking, next.status)}
                        >
                          <Check size={16} strokeWidth={2} />
                        </button>
                      ) : null}
                      <button
                        type="button"
                        className="icon-btn"
                        title="Modifica"
                        aria-label="Modifica prenotazione"
                        onClick={() => openEditor(booking)}
                      >
                        <Pencil size={15} strokeWidth={1.8} />
                      </button>
                      {canCancel ? (
                        <button
                          type="button"
                          className="icon-btn"
                          title="Annulla"
                          aria-label="Annulla prenotazione"
                          onClick={() => cancelBooking(booking)}
                        >
                          <X size={16} strokeWidth={1.8} />
                        </button>
                      ) : null}
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </section>

        <aside className="dash-aside">
          <section className="panel">
            <h2 className="panel__title">Servizi</h2>
            <div className="meter">
              <div className="meter__head">
                <span>Pranzo</span>
                <span>
                  {lunchCovers} / {capacity}
                </span>
              </div>
              <div className="meter__track">
                <span style={{ width: `${lunchPct}%` }} />
              </div>
              <p className="meter__hint">
                {settings ? `${settings.lunch_start}–${settings.lunch_end}` : '—'} ·{' '}
                {Math.max(capacity - lunchCovers, 0)} posti liberi
              </p>
            </div>
            <div className="meter">
              <div className="meter__head">
                <span>Cena</span>
                <span>
                  {dinnerCovers} / {capacity}
                </span>
              </div>
              <div className="meter__track">
                <span style={{ width: `${dinnerPct}%` }} />
              </div>
              <p className="meter__hint">
                {settings ? `${settings.dinner_start}–${settings.dinner_end}` : '—'} ·{' '}
                {Math.max(capacity - dinnerCovers, 0)} posti liberi
              </p>
            </div>
          </section>

          <section className="panel">
            <h2 className="panel__title">In arrivo</h2>
            <ul className="upcoming">
              {upcoming.map((item) => (
                <li key={item.date}>
                  <button
                    type="button"
                    className="upcoming__row"
                    onClick={() => setDate(item.date)}
                  >
                    <span className="upcoming__day">
                      {WEEKDAYS_SHORT[parseISODate(item.date).getDay()]}
                      <strong>{parseISODate(item.date).getDate()}</strong>
                    </span>
                    <span className="upcoming__bar" aria-hidden="true">
                      <span
                        style={{
                          width: `${Math.min(100, Math.round((item.covers / (capacity * 2)) * 100))}%`,
                        }}
                      />
                    </span>
                    <span className="upcoming__value">
                      {item.covers}
                      <small> coperti</small>
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          </section>

          {pending > 0 ? (
            <section className="panel panel--alert">
              <p className="panel__title">Da confermare</p>
              <p>
                {pending === 1
                  ? 'C’è una richiesta in attesa di conferma.'
                  : `Ci sono ${pending} richieste in attesa di conferma.`}
              </p>
              <Link to="/admin/prenotazioni?stato=pending" className="text-link">
                Apri le prenotazioni
              </Link>
            </section>
          ) : null}
        </aside>
      </div>

      <BookingEditor
        open={editorOpen}
        booking={editing}
        defaultDate={date}
        onClose={() => setEditorOpen(false)}
        onSaved={() => void load()}
      />
    </div>
  );
}
