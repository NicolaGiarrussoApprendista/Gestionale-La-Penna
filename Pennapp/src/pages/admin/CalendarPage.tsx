import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { fetchBookings } from '../../lib/data';
import {
  endOfMonth,
  formatMonth,
  isSameMonth,
  monthMatrix,
  parseISODate,
  startOfMonth,
  sumGuests,
  todayISO,
  WEEKDAYS_SHORT,
} from '../../lib/dates';
import type { Booking } from '../../lib/types';
import { PageLoader } from '../../components/ui';
import { useRestaurant } from '../../lib/restaurant';

interface DaySummary {
  count: number;
  covers: number;
  pending: number;
}

export default function CalendarPage() {
  const navigate = useNavigate();
  const { settings } = useRestaurant();
  const [anchor, setAnchor] = useState(todayISO());
  const [rows, setRows] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const from = startOfMonth(anchor);
  const to = endOfMonth(anchor);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    fetchBookings({ from, to })
      .then((data) => {
        if (active) setRows(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : 'Calendario non caricato.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [from, to]);

  const byDate = useMemo(() => {
    const map = new Map<string, DaySummary>();
    rows.forEach((booking) => {
      if (booking.status === 'cancelled') return;
      const current = map.get(booking.booking_date) ?? { count: 0, covers: 0, pending: 0 };
      current.count += 1;
      current.covers += booking.guests;
      if (booking.status === 'pending') current.pending += 1;
      map.set(booking.booking_date, current);
    });
    return map;
  }, [rows]);

  const totals = useMemo(
    () => ({
      covers: sumGuests(rows.filter((b) => b.status !== 'cancelled' && b.status !== 'no_show')),
      count: rows.filter((b) => b.status !== 'cancelled').length,
    }),
    [rows],
  );

  const cells = monthMatrix(anchor);
  const monthLabel = formatMonth(anchor);

  function shiftMonth(delta: number) {
    const current = parseISODate(startOfMonth(anchor));
    setAnchor(
      `${current.getFullYear() + Math.floor((current.getMonth() + delta) / 12)}-${String(
        ((current.getMonth() + delta + 12) % 12) + 1,
      ).padStart(2, '0')}-01`,
    );
  }

  function openDay(date: string) {
    navigate(`/admin?data=${date}`);
  }

  function isClosed(date: string) {
    return settings ? settings.closed_days.includes(parseISODate(date).getDay()) : false;
  }

  return (
    <div className="calendar">
      <header className="page-head">
        <div>
          <h1>Calendario</h1>
          <p className="page-head__sub">
            {totals.count} prenotazioni · {totals.covers} coperti a {monthLabel.toLowerCase()}
          </p>
        </div>
      </header>

      <section className="panel panel--calendar">
        <div className="cal-head">
          <h2>{monthLabel}</h2>
          <div className="cal-nav">
            <button
              type="button"
              className="daybar__step"
              onClick={() => shiftMonth(-1)}
              aria-label="Mese precedente"
            >
              <ChevronLeft size={17} />
            </button>
            <button
              type="button"
              className="daybar__today"
              onClick={() => setAnchor(todayISO())}
            >
              Questo mese
            </button>
            <button
              type="button"
              className="daybar__step"
              onClick={() => shiftMonth(1)}
              aria-label="Mese successivo"
            >
              <ChevronRight size={17} />
            </button>
          </div>
        </div>

        <div className="cal-weekdays" aria-hidden="true">
          {WEEKDAYS_SHORT.map((day) => (
            <span key={day}>{day}</span>
          ))}
        </div>

        {loading ? (
          <PageLoader label="Apro il calendario…" />
        ) : error ? (
          <p className="form-error">{error}</p>
        ) : (
          <div className="cal-grid">
            {cells.map((date) => {
              const summary = byDate.get(date);
              const outside = !isSameMonth(date, anchor);
              const closed = isClosed(date);
              const isToday = date === todayISO();
              return (
                <button
                  key={date}
                  type="button"
                  className={[
                    'cal-day',
                    outside ? 'cal-day--outside' : '',
                    closed ? 'cal-day--closed' : '',
                    isToday ? 'cal-day--today' : '',
                    summary ? 'cal-day--busy' : '',
                  ]
                    .filter(Boolean)
                    .join(' ')}
                  onClick={() => openDay(date)}
                >
                  <span className="cal-day__num">{parseISODate(date).getDate()}</span>
                  {closed ? (
                    <span className="cal-day__label">Chiuso</span>
                  ) : summary ? (
                    <>
                      <span className="cal-day__covers">{summary.covers}</span>
                      <span className="cal-day__label">coperti</span>
                    </>
                  ) : (
                    <span className="cal-day__label cal-day__label--muted">—</span>
                  )}
                  {summary?.pending ? (
                    <span className="cal-day__pending" title="Richieste da confermare">
                      {summary.pending}
                    </span>
                  ) : null}
                </button>
              );
            })}
          </div>
        )}

        <div className="cal-legend">
          <span>
            <i className="legend-dot legend-dot--today" /> oggi
          </span>
          <span>
            <i className="legend-dot legend-dot--busy" /> prenotazioni
          </span>
          <span>
            <i className="legend-dot legend-dot--closed" /> chiuso
          </span>
          <span>
            <i className="legend-dot legend-dot--pending" /> da confermare
          </span>
        </div>
      </section>

      <p className="calendar__hint">
        Seleziona un giorno per aprire il servizio e gestire i tavoli.
      </p>
    </div>
  );
}
