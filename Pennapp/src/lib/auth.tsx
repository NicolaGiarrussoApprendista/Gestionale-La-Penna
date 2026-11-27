import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import type { Session } from '@supabase/supabase-js';
import { STAFF_EMAIL_DOMAIN, supabase, supabaseConfigured, usernameToEmail } from './supabase';
import { demoIsSignedIn, demoSetSignedIn, isDemo } from './demo';
import type { Profile } from './types';

function normalizeUsername(value: string) {
  return value.trim().toLowerCase();
}

function mapAuthError(message: string) {
  if (/invalid login credentials/i.test(message)) return 'Nome o password non corretti.';
  if (/email not confirmed/i.test(message))
    return 'Account non confermato. Contatta chi gestisce il ristorante.';
  if (/user already registered/i.test(message)) return 'Questo nome è già in uso.';
  if (/password should be at least/i.test(message)) return 'La password deve avere almeno 6 caratteri.';
  if (/rate limit|too many/i.test(message)) return 'Troppi tentativi. Riprova tra qualche minuto.';
  if (/database error saving new user/i.test(message))
    return 'Registrazione non disponibile. Contatta chi gestisce il ristorante.';
  return message;
}

async function fetchProfile(userId: string): Promise<Profile | null> {
  const { data, error } = await supabase
    .from('profiles')
    .select('*')
    .eq('id', userId)
    .maybeSingle();
  if (error) return null;
  return (data as Profile | null) ?? null;
}

const DEMO_PROFILE: Profile = {
  id: 'demo-owner',
  username: 'demo',
  display_name: 'Mario Rossi',
  role: 'owner',
  created_at: new Date().toISOString(),
};

function demoSession(): Session {
  return {
    access_token: 'demo',
    refresh_token: 'demo',
    expires_in: 3600,
    token_type: 'bearer',
    user: {
      id: DEMO_PROFILE.id,
      email: usernameToEmail(DEMO_PROFILE.username),
      app_metadata: {},
      user_metadata: { username: DEMO_PROFILE.username, display_name: DEMO_PROFILE.display_name },
      aud: 'authenticated',
      created_at: DEMO_PROFILE.created_at,
    },
  } as unknown as Session;
}

interface AuthContextValue {
  demo: boolean;
  configured: boolean;
  ready: boolean;
  session: Session | null;
  profile: Profile | null;
  signIn: (username: string, password: string) => Promise<void>;
  createOwner: (input: {
    username: string;
    displayName: string;
    password: string;
  }) => Promise<void>;
  signOut: () => Promise<void>;
  updatePassword: (password: string) => Promise<void>;
  updateDisplayName: (name: string) => Promise<void>;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    if (isDemo) {
      const signedIn = demoIsSignedIn();
      setSession(signedIn ? demoSession() : null);
      setProfile(signedIn ? DEMO_PROFILE : null);
      setReady(true);
      return;
    }

    if (!supabaseConfigured) {
      setReady(true);
      return;
    }

    let active = true;

    supabase.auth
      .getSession()
      .then(async ({ data }) => {
        if (!active) return;
        setSession(data.session);
        if (data.session) setProfile(await fetchProfile(data.session.user.id));
        setReady(true);
      })
      .catch(() => {
        if (active) setReady(true);
      });

    const { data: subscription } = supabase.auth.onAuthStateChange((_event, next) => {
      if (!active) return;
      setSession(next);
      if (!next) {
        setProfile(null);
        return;
      }
      void fetchProfile(next.user.id).then((nextProfile) => {
        if (active) setProfile(nextProfile);
      });
    });

    return () => {
      active = false;
      subscription.subscription.unsubscribe();
    };
  }, []);

  const signIn = useCallback(async (username: string, password: string) => {
    const clean = normalizeUsername(username);
    if (!clean) throw new Error('Inserisci il tuo nome utente.');
    if (!password) throw new Error('Inserisci la password.');

    if (isDemo) {
      if (clean !== 'demo' || password !== 'demo') {
        throw new Error('In modalità demo usa nome utente «demo» e password «demo».');
      }
      demoSetSignedIn(true);
      setProfile(DEMO_PROFILE);
      setSession(demoSession());
      return;
    }

    const { data, error } = await supabase.auth.signInWithPassword({
      email: usernameToEmail(clean),
      password,
    });
    if (error) throw new Error(mapAuthError(error.message));

    const nextProfile = await fetchProfile(data.user.id);
    if (!nextProfile) {
      await supabase.auth.signOut();
      throw new Error('Account non abilitato. Chiedi al titolare di attivare il tuo accesso.');
    }
    setProfile(nextProfile);
    setSession(data.session);
  }, []);

  const createOwner = useCallback(
    async (input: { username: string; displayName: string; password: string }) => {
      const clean = normalizeUsername(input.username);
      if (!/^[a-z0-9._-]{3,24}$/.test(clean)) {
        throw new Error(
          'Nome utente non valido: 3–24 caratteri tra lettere minuscole, numeri, punto, trattino e underscore.',
        );
      }
      if (input.password.length < 8) throw new Error('La password deve avere almeno 8 caratteri.');
      if (input.displayName.trim().length < 2) throw new Error('Inserisci il tuo nome.');

      if (isDemo) {
        demoSetSignedIn(true);
        setProfile({ ...DEMO_PROFILE, display_name: input.displayName.trim() });
        setSession(demoSession());
        return;
      }

      const { data, error } = await supabase.auth.signUp({
        email: `${clean}@${STAFF_EMAIL_DOMAIN}`,
        password: input.password,
        options: {
          data: { username: clean, display_name: input.displayName.trim() },
        },
      });
      if (error) throw new Error(mapAuthError(error.message));
      if (!data.session) {
        throw new Error(
          'Account creato, ma Supabase chiede la conferma via email. Disattiva "Confirm email" nel progetto Supabase e riprova.',
        );
      }
      if (!data.user) {
        throw new Error('Registrazione non riuscita. Riprova.');
      }

      const nextProfile = await fetchProfile(data.user.id);
      if (!nextProfile) {
        throw new Error(
          'Account creato ma profilo non disponibile. Verifica di aver eseguito lo schema SQL.',
        );
      }
      setProfile(nextProfile);
      setSession(data.session);
    },
    [],
  );

  const signOut = useCallback(async () => {
    if (isDemo) {
      demoSetSignedIn(false);
      setProfile(null);
      setSession(null);
      return;
    }

    await supabase.auth.signOut();
    setProfile(null);
    setSession(null);
  }, []);

  const updatePassword = useCallback(async (password: string) => {
    if (password.length < 8) throw new Error('La password deve avere almeno 8 caratteri.');
    if (isDemo) return;
    const { error } = await supabase.auth.updateUser({ password });
    if (error) throw new Error(error.message);
  }, []);

  const updateDisplayName = useCallback(
    async (name: string) => {
      if (!session) return;
      const clean = name.trim();
      if (clean.length < 2) throw new Error('Inserisci un nome valido.');

      if (isDemo) {
        setProfile((current) => (current ? { ...current, display_name: clean } : current));
        return;
      }

      const { error } = await supabase
        .from('profiles')
        .update({ display_name: clean })
        .eq('id', session.user.id);
      if (error) throw new Error(error.message);
      await supabase.auth.updateUser({ data: { display_name: clean } });
      setProfile((current) => (current ? { ...current, display_name: clean } : current));
    },
    [session],
  );

  const refreshProfile = useCallback(async () => {
    if (!session || isDemo) return;
    setProfile(await fetchProfile(session.user.id));
  }, [session]);

  const value = useMemo<AuthContextValue>(
    () => ({
      demo: isDemo,
      configured: supabaseConfigured || isDemo,
      ready,
      session,
      profile,
      signIn,
      createOwner,
      signOut,
      updatePassword,
      updateDisplayName,
      refreshProfile,
    }),
    [
      ready,
      session,
      profile,
      signIn,
      createOwner,
      signOut,
      updatePassword,
      updateDisplayName,
      refreshProfile,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth deve essere usato dentro AuthProvider');
  return context;
}
