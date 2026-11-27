import { useEffect, useState } from 'react';
import { FlaskConical, KeyRound, Save } from 'lucide-react';
import { useAuth } from '../../lib/auth';
import { useRestaurant } from '../../lib/restaurant';
import { updateSettings } from '../../lib/data';
import { sendBookingEmail } from '../../lib/notify';
import { demo } from '../../lib/demo';
import { todayISO, WEEKDAYS } from '../../lib/dates';
import { Button, Field, PageLoader, useToast } from '../../components/ui';

export default function SettingsPage() {
  const { settings, setSettings, loading, error, reload } = useRestaurant();
  const { profile, updateDisplayName, updatePassword, demo: demoMode } = useAuth();
  const { push } = useToast();

  const [info, setInfo] = useState({
    restaurant_name: '',
    tagline: '',
    phone: '',
    address: '',
  });

  const [service, setService] = useState({
    lunch_start: '12:00',
    lunch_end: '14:30',
    dinner_start: '19:00',
    dinner_end: '22:30',
    slot_minutes: 30,
    max_covers_per_service: 40,
    closed_days: [] as number[],
  });

  const [notificationEmail, setNotificationEmail] = useState('');

  const [savingInfo, setSavingInfo] = useState(false);
  const [savingService, setSavingService] = useState(false);
  const [savingEmail, setSavingEmail] = useState(false);
  const [testing, setTesting] = useState(false);

  const [displayName, setDisplayName] = useState(profile?.display_name ?? '');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [savingName, setSavingName] = useState(false);
  const [savingPassword, setSavingPassword] = useState(false);

  useEffect(() => {
    if (!settings) return;
    setInfo({
      restaurant_name: settings.restaurant_name,
      tagline: settings.tagline,
      phone: settings.phone,
      address: settings.address,
    });
    setService({
      lunch_start: settings.lunch_start,
      lunch_end: settings.lunch_end,
      dinner_start: settings.dinner_start,
      dinner_end: settings.dinner_end,
      slot_minutes: settings.slot_minutes,
      max_covers_per_service: settings.max_covers_per_service,
      closed_days: [...settings.closed_days],
    });
    setNotificationEmail(settings.notification_email);
  }, [settings]);

  useEffect(() => {
    setDisplayName(profile?.display_name ?? '');
  }, [profile?.display_name]);

  if (loading && !settings) return <PageLoader label="Carico le impostazioni…" />;

  if (!settings) {
    return (
      <div className="panel panel--error">
        <p>{error ?? 'Impostazioni non disponibili.'}</p>
        <Button variant="ghost" onClick={() => void reload()}>
          Riprova
        </Button>
      </div>
    );
  }

  async function saveInfo() {
    if (!settings) return;
    if (!info.restaurant_name.trim()) {
      push('Inserisci il nome del ristorante.', 'error');
      return;
    }
    setSavingInfo(true);
    try {
      await updateSettings(info);
      setSettings({ ...settings, ...info });
      push('Dati del ristorante salvati.');
    } catch (err) {
      push(err instanceof Error ? err.message : 'Salvataggio non riuscito.', 'error');
    } finally {
      setSavingInfo(false);
    }
  }

  async function saveService() {
    if (!settings) return;
    if (service.lunch_start >= service.lunch_end) {
      push('L’orario di fine pranzo deve venire dopo l’inizio.', 'error');
      return;
    }
    if (service.dinner_start >= service.dinner_end) {
      push('L’orario di fine cena deve venire dopo l’inizio.', 'error');
      return;
    }
    setSavingService(true);
    try {
      await updateSettings(service);
      setSettings({ ...settings, ...service });
      push('Servizi e capienza aggiornati.');
    } catch (err) {
      push(err instanceof Error ? err.message : 'Salvataggio non riuscito.', 'error');
    } finally {
      setSavingService(false);
    }
  }

  async function saveEmail() {
    if (!settings) return;
    const clean = notificationEmail.trim();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(clean)) {
      push('Inserisci un indirizzo email valido.', 'error');
      return;
    }
    setSavingEmail(true);
    try {
      await updateSettings({ notification_email: clean });
      setSettings({ ...settings, notification_email: clean });
      push('Indirizzo di notifica salvato.');
    } catch (err) {
      push(err instanceof Error ? err.message : 'Salvataggio non riuscito.', 'error');
    } finally {
      setSavingEmail(false);
    }
  }

  async function sendTest() {
    setTesting(true);
    const result = await sendBookingEmail(notificationEmail.trim(), {
      code: 'PROVA1',
      customer_name: 'Mario Rossi',
      customer_phone: '333 123 4567',
      customer_email: 'mario.rossi@esempio.it',
      booking_date: todayISO(),
      booking_time: '20:00',
      guests: 4,
      notes: 'Email di prova inviata dal pannello impostazioni.',
      status: 'pending',
      source: 'staff',
    });
    setTesting(false);
    if (result.ok) {
      push('Email di prova inviata. Controlla la casella e la posta indesiderata.');
    } else {
      push(result.error ?? 'Invio non riuscito.', 'error');
    }
  }

  function toggleClosedDay(day: number) {
    setService((current) => ({
      ...current,
      closed_days: current.closed_days.includes(day)
        ? current.closed_days.filter((value) => value !== day)
        : [...current.closed_days, day].sort((a, b) => a - b),
    }));
  }

  async function saveName() {
    setSavingName(true);
    try {
      await updateDisplayName(displayName);
      push('Nome aggiornato.');
    } catch (err) {
      push(err instanceof Error ? err.message : 'Aggiornamento non riuscito.', 'error');
    } finally {
      setSavingName(false);
    }
  }

  async function savePassword() {
    if (newPassword !== confirmPassword) {
      push('Le due password non coincidono.', 'error');
      return;
    }
    setSavingPassword(true);
    try {
      await updatePassword(newPassword);
      setNewPassword('');
      setConfirmPassword('');
      push('Password aggiornata.');
    } catch (err) {
      push(err instanceof Error ? err.message : 'Aggiornamento non riuscito.', 'error');
    } finally {
      setSavingPassword(false);
    }
  }

  async function resetDemo() {
    demo.reset();
    await reload();
    push('Dati dimostrativi ripristinati.');
  }

  return (
    <div className="settings">
      <header className="page-head">
        <div>
          <h1>Impostazioni</h1>
          <p className="page-head__sub">Dati del ristorante, servizi e notifiche.</p>
        </div>
      </header>

      <div className="settings-stack">
        <section className="panel">
          <header className="panel__head">
            <div>
              <h2>Ristorante</h2>
              <p>Queste informazioni compaiono sulla pagina di prenotazione.</p>
            </div>
          </header>
          <div className="panel__body">
            <div className="form-grid">
              <Field label="Nome del ristorante">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    value={info.restaurant_name}
                    onChange={(event) =>
                      setInfo((current) => ({ ...current, restaurant_name: event.target.value }))
                    }
                  />
                )}
              </Field>
              <Field label="Telefono">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    value={info.phone}
                    onChange={(event) =>
                      setInfo((current) => ({ ...current, phone: event.target.value }))
                    }
                    placeholder="+39 0123 456789"
                  />
                )}
              </Field>
            </div>
            <Field label="Indirizzo">
              {(props) => (
                <input
                  {...props}
                  className="input"
                  value={info.address}
                  onChange={(event) =>
                    setInfo((current) => ({ ...current, address: event.target.value }))
                  }
                  placeholder="Via Roma 1, Milano"
                />
              )}
            </Field>
            <Field label="Riga di presentazione" hint="Una frase breve, mostrata in home.">
              {(props) => (
                <input
                  {...props}
                  className="input"
                  value={info.tagline}
                  onChange={(event) =>
                    setInfo((current) => ({ ...current, tagline: event.target.value }))
                  }
                />
              )}
            </Field>
          </div>
          <footer className="panel__foot">
            <Button onClick={saveInfo} loading={savingInfo}>
              <Save size={15} strokeWidth={1.9} /> Salva dati
            </Button>
          </footer>
        </section>

        <section className="panel">
          <header className="panel__head">
            <div>
              <h2>Servizi e capienza</h2>
              <p>Orari delle prenotazioni, posti per servizio e giorni di chiusura.</p>
            </div>
          </header>
          <div className="panel__body">
            <div className="form-grid form-grid--four">
              <Field label="Pranzo dalle">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="time"
                    value={service.lunch_start}
                    onChange={(event) =>
                      setService((current) => ({ ...current, lunch_start: event.target.value }))
                    }
                  />
                )}
              </Field>
              <Field label="Pranzo fino alle">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="time"
                    value={service.lunch_end}
                    onChange={(event) =>
                      setService((current) => ({ ...current, lunch_end: event.target.value }))
                    }
                  />
                )}
              </Field>
              <Field label="Cena dalle">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="time"
                    value={service.dinner_start}
                    onChange={(event) =>
                      setService((current) => ({ ...current, dinner_start: event.target.value }))
                    }
                  />
                )}
              </Field>
              <Field label="Cena fino alle">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="time"
                    value={service.dinner_end}
                    onChange={(event) =>
                      setService((current) => ({ ...current, dinner_end: event.target.value }))
                    }
                  />
                )}
              </Field>
            </div>

            <div className="form-grid">
              <Field label="Intervallo orari" hint="Distanza tra gli orari proposti online.">
                {(props) => (
                  <select
                    {...props}
                    className="input input--select"
                    value={service.slot_minutes}
                    onChange={(event) =>
                      setService((current) => ({
                        ...current,
                        slot_minutes: Number(event.target.value),
                      }))
                    }
                  >
                    <option value={15}>Ogni 15 minuti</option>
                    <option value={30}>Ogni 30 minuti</option>
                    <option value={60}>Ogni ora</option>
                  </select>
                )}
              </Field>
              <Field label="Coperti per servizio" hint="Posti totali disponibili a pranzo e a cena.">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="number"
                    min={1}
                    max={400}
                    value={service.max_covers_per_service}
                    onChange={(event) =>
                      setService((current) => ({
                        ...current,
                        max_covers_per_service: Number(event.target.value),
                      }))
                    }
                  />
                )}
              </Field>
            </div>

            <div className="field">
              <span className="field__label">Giorni di chiusura</span>
              <div className="day-chips">
                {WEEKDAYS.map((day, index) => {
                  const active = service.closed_days.includes(index);
                  return (
                    <button
                      key={day}
                      type="button"
                      aria-pressed={active}
                      className={`chip ${active ? 'chip--active' : ''}`}
                      onClick={() => toggleClosedDay(index)}
                    >
                      {day}
                    </button>
                  );
                })}
              </div>
              <p className="field__hint">Nei giorni chiusi le prenotazioni online sono bloccate.</p>
            </div>
          </div>
          <footer className="panel__foot">
            <Button onClick={saveService} loading={savingService}>
              <Save size={15} strokeWidth={1.9} /> Salva servizi
            </Button>
          </footer>
        </section>

        <section className="panel">
          <header className="panel__head">
            <div>
              <h2>Notifiche email</h2>
              <p>Ogni nuova prenotazione viene inviata a questo indirizzo.</p>
            </div>
          </header>
          <div className="panel__body">
            <Field
              label="Invia le prenotazioni a"
              hint="Puoi cambiarlo quando vuoi. Il primo invio richiede un’attivazione."
            >
              {(props) => (
                <input
                  {...props}
                  className="input"
                  type="email"
                  value={notificationEmail}
                  onChange={(event) => setNotificationEmail(event.target.value)}
                />
              )}
            </Field>
            <div className="info-box">
              <p>
                Le email passano da FormSubmit. Al primo invio riceverai un messaggio di
                attivazione: aprilo e conferma l’indirizzo, poi le notifiche arriveranno
                regolarmente. Controlla anche la posta indesiderata.
              </p>
            </div>
          </div>
          <footer className="panel__foot panel__foot--split">
            <Button variant="ghost" onClick={() => void sendTest()} loading={testing}>
              <FlaskConical size={15} strokeWidth={1.8} /> Invia email di prova
            </Button>
            <Button onClick={saveEmail} loading={savingEmail}>
              <Save size={15} strokeWidth={1.9} /> Salva indirizzo
            </Button>
          </footer>
        </section>

        <section className="panel">
          <header className="panel__head">
            <div>
              <h2>Il tuo account</h2>
              <p>Nome visualizzato e password di accesso.</p>
            </div>
          </header>
          <div className="panel__body">
            <div className="form-grid">
              <Field label="Nome visualizzato">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    value={displayName}
                    onChange={(event) => setDisplayName(event.target.value)}
                  />
                )}
              </Field>
              <Field label="Nome utente" hint="Non modificabile.">
                {(props) => (
                  <input {...props} className="input" value={profile?.username ?? ''} readOnly />
                )}
              </Field>
            </div>
            <Button variant="ghost" onClick={() => void saveName()} loading={savingName}>
              Salva nome
            </Button>

            <hr className="rule" />

            <div className="form-grid">
              <Field label="Nuova password" hint="Almeno 8 caratteri.">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="password"
                    autoComplete="new-password"
                    value={newPassword}
                    onChange={(event) => setNewPassword(event.target.value)}
                    placeholder="••••••••"
                  />
                )}
              </Field>
              <Field label="Ripeti la nuova password">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="password"
                    autoComplete="new-password"
                    value={confirmPassword}
                    onChange={(event) => setConfirmPassword(event.target.value)}
                    placeholder="••••••••"
                  />
                )}
              </Field>
            </div>
            <Button
              variant="ghost"
              onClick={() => void savePassword()}
              loading={savingPassword}
              disabled={!newPassword}
            >
              <KeyRound size={15} strokeWidth={1.8} /> Cambia password
            </Button>
          </div>
        </section>

        {demoMode ? (
          <section className="panel panel--demo">
            <header className="panel__head">
              <div>
                <h2>Modalità demo</h2>
                <p>
                  Stai provando l’app senza Supabase: prenotazioni e impostazioni vivono solo in
                  questo browser e nessuna email parte davvero.
                </p>
              </div>
            </header>
            <div className="panel__body">
              <p className="muted">
                Per usare l’app con dati reali, crea il file <code>.env</code> con le chiavi del
                progetto Supabase e riavvia senza <code>VITE_DEMO</code>.
              </p>
            </div>
            <footer className="panel__foot">
              <Button variant="ghost" onClick={() => void resetDemo()}>
                Ripristina i dati dimostrativi
              </Button>
            </footer>
          </section>
        ) : null}
      </div>
    </div>
  );
}
