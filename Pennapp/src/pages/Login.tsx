import { useEffect, useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowLeft, ArrowRight } from 'lucide-react';
import { useAuth } from '../lib/auth';
import { isDemo } from '../lib/demo';
import { staffExists } from '../lib/data';
import { Button, Field } from '../components/ui';
import { Wordmark } from '../components/Wordmark';

export default function Login() {
  const { signIn } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState(isDemo ? 'demo' : '');
  const [password, setPassword] = useState(isDemo ? 'demo' : '');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [hasStaff, setHasStaff] = useState<boolean | null>(null);

  useEffect(() => {
    let active = true;
    staffExists()
      .then((exists) => {
        if (active) setHasStaff(exists);
      })
      .catch(() => {
        if (active) setHasStaff(null);
      });
    return () => {
      active = false;
    };
  }, []);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await signIn(username, password);
      navigate('/admin', { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Accesso non riuscito.');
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
            <ArrowLeft size={15} strokeWidth={1.8} /> Torna al sito
          </Link>
        </div>
        <div className="auth__aside-copy">
          <h1 className="auth__headline">
            Ogni tavolo,
            <br />
            al suo posto.
          </h1>
          <p>
            Prenotazioni, coperti e servizi della giornata in un unico posto. Senza carta,
            senza doppioni.
          </p>
        </div>
        <p className="auth__note">Area riservata al personale del ristorante.</p>
      </aside>

      <main className="auth__main">
        <div className="auth__card">
          <h2>Accedi</h2>
          <p className="auth__sub">Usa il nome utente e la password che ti hanno consegnato.</p>

          {isDemo ? (
            <p className="auth__demo">
              Modalità demo: i campi sono già compilati con <strong>demo</strong> /{' '}
              <strong>demo</strong>. I dati restano solo in questo browser.
            </p>
          ) : null}

          <form onSubmit={handleSubmit} className="auth__form">
            <Field label="Nome utente">
              {(props) => (
                <input
                  {...props}
                  className="input"
                  type="text"
                  autoComplete="username"
                  autoCapitalize="none"
                  spellCheck={false}
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  placeholder="es. mario"
                  autoFocus
                />
              )}
            </Field>

            <Field label="Password">
              {(props) => (
                <input
                  {...props}
                  className="input"
                  type="password"
                  autoComplete="current-password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="••••••••"
                />
              )}
            </Field>

            {error ? (
              <p className="form-error" role="alert">
                {error}
              </p>
            ) : null}

            <Button type="submit" loading={busy} className="btn--block btn--tall">
              Entra in sala <ArrowRight size={16} strokeWidth={2} />
            </Button>
          </form>

          {hasStaff === false ? (
            <p className="auth__hint">
              È il primo accesso? <Link to="/setup">Crea l’account del ristorante</Link>
            </p>
          ) : null}
        </div>
      </main>
    </div>
  );
}
