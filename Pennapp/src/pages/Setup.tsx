import { useEffect, useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { useAuth } from '../lib/auth';
import { fetchSettings, staffExists, updateSettings } from '../lib/data';
import { Button, Field, useToast } from '../components/ui';
import { Wordmark } from '../components/Wordmark';

export default function Setup() {
  const { createOwner } = useAuth();
  const navigate = useNavigate();
  const { push } = useToast();
  const [checking, setChecking] = useState(true);
  const [restaurant, setRestaurant] = useState('Pennapp');
  const [displayName, setDisplayName] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let active = true;
    staffExists()
      .then((exists) => {
        if (active && exists) navigate('/login', { replace: true });
      })
      .catch(() => undefined)
      .finally(() => {
        if (active) setChecking(false);
      });
    return () => {
      active = false;
    };
  }, [navigate]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);

    if (password !== confirm) {
      setError('Le due password non coincidono.');
      return;
    }
    if (!restaurant.trim()) {
      setError('Inserisci il nome del ristorante.');
      return;
    }

    setBusy(true);
    try {
      await createOwner({ username, displayName, password });
      try {
        const current = await fetchSettings();
        if (current.restaurant_name !== restaurant.trim()) {
          await updateSettings({ restaurant_name: restaurant.trim() });
        }
      } catch {
        // il nome si può sempre cambiare dalle impostazioni
      }
      push('Account creato. Benvenuto in sala.');
      navigate('/admin', { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Registrazione non riuscita.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth">
      <aside className="auth__aside">
        <div className="auth__aside-top">
          <Wordmark />
          <Link to="/" className="auth__site-link">
            Torna al sito
          </Link>
        </div>
        <div className="auth__aside-copy">
          <h1 className="auth__headline">
            Prepariamo
            <br />
            la sala.
          </h1>
          <p>
            Crea l’account del ristorante. Sarà il primo profilo e potrà gestire prenotazioni e
            impostazioni.
          </p>
        </div>
        <p className="auth__note">Il nome utente è quello che userai ogni giorno per entrare.</p>
      </aside>

      <main className="auth__main">
        <div className="auth__card auth__card--wide">
          <h2>Primo accesso</h2>
          <p className="auth__sub">Bastano pochi dati, poi sei operativo.</p>

          <form onSubmit={handleSubmit} className="auth__form">
            <Field label="Nome del ristorante">
              {(props) => (
                <input
                  {...props}
                  className="input"
                  value={restaurant}
                  onChange={(event) => setRestaurant(event.target.value)}
                  placeholder="Pennapp"
                  autoFocus
                />
              )}
            </Field>

            <div className="form-grid">
              <Field label="Il tuo nome">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    value={displayName}
                    onChange={(event) => setDisplayName(event.target.value)}
                    placeholder="Mario Rossi"
                    autoComplete="name"
                  />
                )}
              </Field>
              <Field label="Nome utente" hint="Minuscole, numeri, punto o trattino.">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    value={username}
                    onChange={(event) => setUsername(event.target.value.toLowerCase())}
                    placeholder="mario"
                    autoComplete="username"
                    autoCapitalize="none"
                    spellCheck={false}
                  />
                )}
              </Field>
            </div>

            <div className="form-grid">
              <Field label="Password" hint="Almeno 8 caratteri.">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="password"
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    autoComplete="new-password"
                    placeholder="••••••••"
                  />
                )}
              </Field>
              <Field label="Ripeti la password">
                {(props) => (
                  <input
                    {...props}
                    className="input"
                    type="password"
                    value={confirm}
                    onChange={(event) => setConfirm(event.target.value)}
                    autoComplete="new-password"
                    placeholder="••••••••"
                  />
                )}
              </Field>
            </div>

            {error ? (
              <p className="form-error" role="alert">
                {error}
              </p>
            ) : null}

            <Button
              type="submit"
              loading={busy || checking}
              disabled={checking}
              className="btn--block btn--tall"
            >
              Crea l’account <ArrowRight size={16} strokeWidth={2} />
            </Button>
          </form>
        </div>
      </main>
    </div>
  );
}
