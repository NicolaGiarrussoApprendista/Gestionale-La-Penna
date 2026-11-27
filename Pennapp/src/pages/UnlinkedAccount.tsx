import { useAuth } from '../lib/auth';
import { Button } from '../components/ui';
import { Wordmark } from '../components/Wordmark';

export default function UnlinkedAccount() {
  const { signOut, session } = useAuth();

  return (
    <div className="auth">
      <aside className="auth__aside">
        <Wordmark />
        <div>
          <h1 className="auth__headline">Quasi dentro.</h1>
        </div>
        <p className="auth__note">L’account esiste, ma non è ancora abilitato alla sala.</p>
      </aside>
      <main className="auth__main">
        <div className="auth__card">
          <h2>Account non abilitato</h2>
          <p className="auth__sub">
            {session?.user.email ? (
              <>
                L’accesso <strong>{session.user.email}</strong> non ha un profilo staff.
                Chiedi al titolare di aggiungerlo, oppure esci e usa un altro account.
              </>
            ) : (
              'Questo accesso non ha un profilo staff.'
            )}
          </p>
          <Button variant="ghost" onClick={() => void signOut()}>
            Esci
          </Button>
        </div>
      </main>
    </div>
  );
}
