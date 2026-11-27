import { useEffect, useMemo, useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, CalendarPlus, Check, Minus, Plus } from 'lucide-react';
import { supabaseConfigured } from '../lib/supabase';
import { isDemo } from '../lib/demo';
import { createPublicBooking, fetchAvailability, fetchPublicConfig } from '../lib/data';
import { sendBookingEmail } from '../lib/notify';
import {
  addDays,
  downloadCalendarInvite,
  formatFullDate,
  minutesOf,
  todayISO,
  WEEKDAYS,
} from '../lib/dates';
import type { Availability, PublicBookingResult, PublicConfig } from '../lib/types';
import { Button, Field, Spinner } from '../components/ui';
import { Wordmark } from '../components/Wordmark';
import SetupRequired from './SetupRequired';

const SERVICE_LABEL: Record<'lunch' | 'dinner', string> = {
  lunch: 'Pranzo',
  dinner: 'Cena',
};

function isPastSlot(date: string, time: string) {
  if (date !== todayISO()) return false;
  const now = new Date();
  return minutesOf(time) <= now.getHours() * 60 + now.getMinutes();
}

function openingSummary(config: PublicConfig) {
  const closed = [...config.closed_days].sort((a, b) => a - b);
  if (closed.length === 0) return 'Aperto tutti i giorni';
  if (closed.length === 7) return 'Chiuso';
  const names = closed.map((day) => WEEKDAYS[day].toLowerCase());
  return `Chiuso ${names.join(' e ')}`;
}

function serviceHours(config: PublicConfig) {
  return `${config.lunch_start}–${config.lunch_end} · ${config.dinner_start}–${config.dinner_end}`;
}

export default function PublicBooking() {
  const [config, setConfig] = useState<PublicConfig | null>(null);
  const [configError, setConfigError] = useState<string | null>(null);

  const [date, setDate] = useState(todayISO());
  const [guests, setGuests] = useState(2);
  const [time, setTime] = useState('');
  const [availability, setAvailability] = useState<Availability | null>(null);
  const [availLoading, setAvailLoading] = useState(true);
  const [availError, setAvailError] = useState<string | null>(null);

  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [notes, setNotes] = useState('');
  const [website, setWebsite] = useState('');

  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<PublicBookingResult | null>(null);

  const today = todayISO();
  const maxDate = addDays(today, 180);

  useEffect(() => {
    let active = true;
    fetchPublicConfig()
      .then((data) => {
        if (active) setConfig(data);
      })
      .catch((err) => {
        if (active) setConfigError(err instanceof Error ? err.message : 'Configurazione non disponibile.');
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    let active = true;
    setAvailLoading(true);
    setAvailError(null);

    fetchAvailability(date)
      .then((data) => {
        if (!active) return;
        setAvailability(data);
        setTime((current) => {
          const available = data.services
            .flatMap((service) => service.slots)
            .filter((slot) => slot.seats_left >= guests && !isPastSlot(date, slot.time));
          if (current && available.some((slot) => slot.time === current)) return current;
          return available[0]?.time ?? '';
        });
      })
      .catch((err) => {
        if (!active) return;
        setAvailability(null);
        setAvailError(err instanceof Error ? err.message : 'Disponibilità non caricata.');
      })
      .finally(() => {
        if (active) setAvailLoading(false);
      });

    return () => {
      active = false;
    };
  }, [date, guests]);

  const visibleServices = useMemo(() => {
    if (!availability) return [];
    return availability.services.map((service) => ({
      ...service,
      slots: service.slots.filter((slot) => !isPastSlot(date, slot.time)),
    }));
  }, [availability, date]);

  const noSlots = !availLoading && !availability?.closed && visibleServices.every((s) => s.slots.length === 0);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);

    if (!time) {
      setError('Scegli un orario per il tuo tavolo.');
      return;
    }
    if (name.trim().length < 2) {
      setError('Inserisci nome e cognome.');
      return;
    }
    if (phone.replace(/\D/g, '').length < 6) {
      setError('Inserisci un numero di telefono valido.');
      return;
    }

    setBusy(true);
    try {
      const booking = await createPublicBooking({
        name: name.trim(),
        phone: phone.trim(),
        email: email.trim(),
        date,
        time,
        guests,
        notes: notes.trim(),
        website,
      });
      setResult(booking);

      if (config) {
        void sendBookingEmail(config.notification_email, {
          code: booking.code,
          customer_name: name.trim(),
          customer_phone: phone.trim(),
          customer_email: email.trim() || null,
          booking_date: date,
          booking_time: time,
          guests,
          notes: notes.trim() || null,
          status: 'pending',
          source: 'public',
        });
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Prenotazione non riuscita.');
      void fetchAvailability(date).then(setAvailability);
    } finally {
      setBusy(false);
    }
  }

  function resetForm() {
    setResult(null);
    setName('');
    setPhone('');
    setEmail('');
    setNotes('');
    setError(null);
    setDate(todayISO());
    setGuests(2);
  }

  if (!supabaseConfigured && !isDemo) return <SetupRequired />;

  const name_ = config?.restaurant_name ?? 'Pennapp';

  return (
    <div className="public">
      <aside className="public__brand">
        <div className="public__brand-top">
          <Wordmark name={name_} />
          <span className="public__badge">Prenotazioni</span>
        </div>

        <div className="public__brand-copy">
          <h1>
            Una tavola
            <br />
            per te.
          </h1>
          <p>
            {config?.tagline ??
              'Cucina italiana, ogni giorno. Scegli data e orario, al resto pensiamo noi.'}
          </p>
        </div>

        <div className="public__brand-meta">
          <div>
            <span>Quando</span>
            <p>{config ? serviceHours(config) : '12:00–14:30 · 19:00–22:30'}</p>
            <p className="public__muted">{config ? openingSummary(config) : 'Chiuso il lunedì'}</p>
          </div>
          <div>
            <span>Dove</span>
            <p>{config?.address || 'Indirizzo da definire'}</p>
          </div>
          <div>
            <span>Telefono</span>
            <p>{config?.phone || '—'}</p>
          </div>
          <Link to="/login" className="public__staff-link">
            Accesso staff <ArrowLeft size={14} className="flip" strokeWidth={1.8} />
          </Link>
        </div>
      </aside>

      <main className="public__main">
        {configError ? (
          <div className="public__notice public__notice--error">
            <p>Impossibile leggere le impostazioni del ristorante.</p>
            <p className="muted">{configError}</p>
          </div>
        ) : null}

        {result ? (
          <section className="receipt" aria-live="polite">
            <p className="receipt__kicker">Richiesta ricevuta</p>
            <h2>
              Ci vediamo {formatFullDate(result.date)}, alle {result.time}.
            </h2>
            <div className="receipt__code">
              <span>Codice prenotazione</span>
              <strong>{result.code}</strong>
            </div>
            <dl className="receipt__rows">
              <div>
                <dt>A nome di</dt>
                <dd>{result.name}</dd>
              </div>
              <div>
                <dt>Ospiti</dt>
                <dd>{result.guests}</dd>
              </div>
              <div>
                <dt>Data</dt>
                <dd>{formatFullDate(result.date)}</dd>
              </div>
              <div>
                <dt>Ora</dt>
                <dd>{result.time}</dd>
              </div>
            </dl>
            <p className="receipt__note">
              Ti aspettiamo. Se non ricevi nostre notizie entro poche ore, chiamaci al{' '}
              <strong>{config?.phone || 'numero del ristorante'}</strong>.
            </p>
            <div className="receipt__actions">
              <Button
                type="button"
                onClick={() =>
                  downloadCalendarInvite({
                    code: result.code,
                    date: result.date,
                    time: result.time,
                    name: result.name,
                    guests: result.guests,
                    restaurant: name_,
                    address: config?.address || '',
                  })
                }
              >
                <CalendarPlus size={16} strokeWidth={1.9} /> Aggiungi al calendario
              </Button>
              <Button type="button" variant="ghost" onClick={resetForm}>
                Prenota un altro tavolo
              </Button>
            </div>
          </section>
        ) : (
          <section className="booking">
            <header className="booking__head">
              <h2>Prenota il tuo tavolo</h2>
              <p>La richiesta è immediata. Ti confermiamo noi, di persona o al telefono.</p>
            </header>

            <form onSubmit={handleSubmit} className="booking__form">
              <div className="booking__section">
                <h3>Quando</h3>
                <div className="booking__when">
                  <Field label="Data">
                    {(props) => (
                      <input
                        {...props}
                        className="input"
                        type="date"
                        min={today}
                        max={maxDate}
                        value={date}
                        onChange={(event) => setDate(event.target.value || today)}
                        required
                      />
                    )}
                  </Field>

                  <Field label="Ospiti">
                    {() => (
                      <div className="stepper">
                        <button
                          type="button"
                          className="stepper__btn"
                          onClick={() => setGuests((value) => Math.max(1, value - 1))}
                          aria-label="Riduci ospiti"
                        >
                          <Minus size={16} />
                        </button>
                        <span className="stepper__value">{guests}</span>
                        <button
                          type="button"
                          className="stepper__btn"
                          onClick={() => setGuests((value) => Math.min(12, value + 1))}
                          aria-label="Aumenta ospiti"
                        >
                          <Plus size={16} />
                        </button>
                      </div>
                    )}
                  </Field>
                </div>
              </div>

              <div className="booking__section">
                <div className="booking__section-head">
                  <h3>Orario</h3>
                  {availability && !availability.closed ? (
                    <span className="booking__hint">
                      {availability.services.reduce(
                        (max, service) => Math.max(max, service.seats_left),
                        0,
                      )}{' '}
                      posti liberi nel servizio
                    </span>
                  ) : null}
                </div>

                {availLoading ? (
                  <div className="slots-loading">
                    <Spinner /> <span>Controllo disponibilità…</span>
                  </div>
                ) : null}

                {availError ? <p className="form-error">{availError}</p> : null}

                {!availLoading && availability?.closed ? (
                  <p className="booking__closed">
                    Siamo chiusi in questa data. Scegli un altro giorno o chiamaci al{' '}
                    <strong>{config?.phone || 'ristorante'}</strong>.
                  </p>
                ) : null}

                {!availLoading && noSlots ? (
                  <p className="booking__closed">
                    Nessun orario disponibile per {guests} ospiti. Prova un altro giorno o
                    chiamaci.
                  </p>
                ) : null}

                {!availLoading && !availability?.closed
                  ? visibleServices.map((service) => (
                      <div className="service" key={service.name}>
                        <div className="service__head">
                          <span>{SERVICE_LABEL[service.name]}</span>
                          <span className="service__hours">
                            {service.start}–{service.end}
                          </span>
                        </div>
                        <div className="slots">
                          {service.slots.map((slot) => {
                            const disabled = slot.seats_left < guests;
                            return (
                              <button
                                key={slot.time}
                                type="button"
                                className={`slot ${time === slot.time ? 'slot--active' : ''}`}
                                disabled={disabled}
                                aria-pressed={time === slot.time}
                                onClick={() => setTime(slot.time)}
                                title={disabled ? 'Posti esauriti' : undefined}
                              >
                                {slot.time}
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    ))
                  : null}
              </div>

              <div className="booking__section">
                <h3>I tuoi dati</h3>
                <div className="form-grid">
                  <Field label="Nome e cognome">
                    {(props) => (
                      <input
                        {...props}
                        className="input"
                        value={name}
                        onChange={(event) => setName(event.target.value)}
                        autoComplete="name"
                        placeholder="Mario Rossi"
                        required
                      />
                    )}
                  </Field>
                  <Field label="Telefono">
                    {(props) => (
                      <input
                        {...props}
                        className="input"
                        type="tel"
                        value={phone}
                        onChange={(event) => setPhone(event.target.value)}
                        autoComplete="tel"
                        inputMode="tel"
                        placeholder="333 123 4567"
                        required
                      />
                    )}
                  </Field>
                </div>
                <Field label="Email" hint="Facoltativa, per qualche comunicazione.">
                  {(props) => (
                    <input
                      {...props}
                      className="input"
                      type="email"
                      value={email}
                      onChange={(event) => setEmail(event.target.value)}
                      autoComplete="email"
                      placeholder="mario@esempio.it"
                    />
                  )}
                </Field>
                <Field label="Note" hint="Allergie, seggioloni, occasioni speciali.">
                  {(props) => (
                    <textarea
                      {...props}
                      className="input input--textarea"
                      value={notes}
                      onChange={(event) => setNotes(event.target.value)}
                      rows={3}
                      placeholder="Scrivi qui se serve qualcosa in particolare."
                    />
                  )}
                </Field>
              </div>

              <div className="visually-hidden" aria-hidden="true">
                <label htmlFor="website">Non compilare</label>
                <input
                  id="website"
                  tabIndex={-1}
                  autoComplete="off"
                  value={website}
                  onChange={(event) => setWebsite(event.target.value)}
                />
              </div>

              {error ? (
                <p className="form-error" role="alert">
                  {error}
                </p>
              ) : null}

              <Button
                type="submit"
                loading={busy}
                disabled={availLoading || availability?.closed}
                className="btn--block btn--tall"
              >
                <Check size={17} strokeWidth={2} /> Invia richiesta
              </Button>
              <p className="booking__privacy">
                Usiamo i tuoi dati solo per gestire questa prenotazione. Riceverai una conferma
                dal ristorante.
              </p>
            </form>
          </section>
        )}
      </main>
    </div>
  );
}
