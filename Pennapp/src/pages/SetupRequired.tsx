import { Wordmark } from '../components/Wordmark';

export default function SetupRequired() {
  return (
    <div className="setup-required">
      <header className="setup-required__head">
        <Wordmark />
        <span>Configurazione</span>
      </header>
      <main className="setup-required__body">
        <p className="setup-required__step">Prima di iniziare</p>
        <h1>Collega il tuo progetto Supabase.</h1>
        <p className="setup-required__lead">
          L’app usa Supabase per prenotazioni, utenti e impostazioni. Servono due valori presi
          dal progetto Supabase, nella sezione <strong>Project Settings → API</strong>.
        </p>

        <ol className="setup-required__list">
          <li>
            <div>
              <h2>Crea il file <code>.env</code></h2>
              <p>Copia <code>.env.example</code> e incolla URL e chiave pubblica del progetto.</p>
              <pre>
{`VITE_SUPABASE_URL=https://xxxx.supabase.co
VITE_SUPABASE_ANON_KEY=sb_publishable_xxxx`}
              </pre>
            </div>
          </li>
          <li>
            <div>
              <h2>Esegui lo schema</h2>
              <p>
                Apri <strong>SQL Editor</strong> in Supabase e lancia il contenuto di{' '}
                <code>supabase/migrations/20261029000000_init.sql</code>.
              </p>
            </div>
          </li>
          <li>
            <div>
              <h2>Riavvia l’app</h2>
              <p>
                Ferma e riavvia <code>npm run dev</code>, poi crea l’account del ristorante dal
                primo accesso.
              </p>
            </div>
          </li>
        </ol>

        <p className="setup-required__note">
          Le istruzioni complete, compresa l’attivazione delle email, sono nel file{' '}
          <code>README.md</code>.
        </p>
      </main>
    </div>
  );
}
