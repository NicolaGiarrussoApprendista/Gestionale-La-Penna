# Pennapp

Web app per gestire le prenotazioni di un ristorante, con pagina pubblica di
prenotazione e area riservata al personale. Interfaccia in italiano, backend
Supabase, notifiche email a ogni nuova prenotazione.

- **Pubblico** — chiunque può prenotare un tavolo da `/`, senza account.
- **Staff** — accesso con nome utente e password a `/login`, gestione di
  prenotazioni, servizi, capienza, calendario e impostazioni.
- **Email** — ogni prenotazione viene inviata all'indirizzo configurato
  (predefinito: `drivenikgiarru@gmail.com`).

Stack: React 19 + TypeScript + Vite, React Router, Supabase (database, auth,
RPC), CSS scritto a mano. Nessun servizio di posta da configurare: le email
passano da [FormSubmit](https://formsubmit.co).

> **Stato di questa copia.** Il progetto Supabase `Pennapp`
> (`twidnymuuavqkworqcix`, `eu-west-1`) è già configurato: schema applicato,
> conferma email disattivata, chiavi pubbliche scritte in `.env`. Restano due
> passaggi una tantum, da fare la prima volta: creare l'account del ristorante
> da `/setup` e attivare l'indirizzo di notifica (§4).

---

## 1. Avvio rapido

```bash
npm install
cp .env.example .env     # su Windows: copy .env.example .env
npm run dev
```

Apri <http://localhost:5173>. Senza credenziali Supabase l'app mostra le
istruzioni di configurazione. Per provare subito l'interfaccia con dati finti
vedi [Modalità demo](#6-modalità-demo).

---

## 2. Configurare Supabase

Serve un progetto Supabase (piano gratuito sufficiente). Tre passaggi.

### 2.1 Creare il progetto e copiare le chiavi

1. Crea un progetto su <https://supabase.com/dashboard>.
2. Vai in **Project Settings → API**.
3. Copia **Project URL** e la chiave pubblica (`anon` / `publishable`).
4. Incollali nel file `.env`:

```env
VITE_SUPABASE_URL=https://xxxxxxxxxxxx.supabase.co
VITE_SUPABASE_ANON_KEY=sb_publishable_xxxxxxxxxxxxxxxxxxxx
VITE_STAFF_EMAIL_DOMAIN=staff.pennapp.app
```

> La chiave `service_role` **non** va mai messa nel file `.env` del frontend:
> scavalca ogni regola di sicurezza.

### 2.2 Creare tabelle e funzioni

Apri **SQL Editor** nel dashboard Supabase, incolla tutto il contenuto di
[`supabase/migrations/20261029000000_init.sql`](supabase/migrations/20261029000000_init.sql)
ed esegui. Lo script è idempotente: puoi rilanciarlo senza perdere dati.

Crea:

| Oggetto | A cosa serve |
| --- | --- |
| `restaurant_settings` | nome, contatti, orari, capienza, email di notifica |
| `profiles` | profili dello staff collegati agli utenti Supabase |
| `bookings` | prenotazioni, con codice pubblico e stato |
| `get_public_config()` | impostazioni leggibili dal sito senza login |
| `get_availability(date)` | posti liberi per data, calcolati sul servizio |
| `create_public_booking(...)` | crea una prenotazione validando capienza e orari |
| `staff_exists()` | capisce se esiste già un account del ristorante |
| `is_staff()` | usata dalle policy RLS |

La sicurezza è demandata alle policy RLS: le prenotazioni sono leggibili solo
dagli utenti con un profilo staff, mentre il pubblico può solo chiamare le
funzioni `security definer` elencate sopra.

### 2.3 Disattivare la conferma email

L'accesso è con **nome utente + password**, ma Supabase Auth identifica gli
utenti con un'email. L'app costruisce un indirizzo tecnico
`nomeutente@staff.pennapp.app` su un dominio che non deve esistere.

Perché la registrazione funzioni subito:

1. **Authentication → Providers → Email**.
2. Disattiva **Confirm email**.
3. Salva.

Senza questo passaggio il primo accesso restituisce un errore esplicito.

---

## 3. Primo accesso

1. Apri `/login` e scegli **Crea l'account del ristorante** (oppure vai a
   `/setup`).
2. Inserisci nome del ristorante, il tuo nome, nome utente e password
   (minimo 8 caratteri).
3. Il primo account creato diventa **titolare** e viene collegato
   automaticamente al profilo staff dal trigger `handle_new_user()`.

Da quel momento la pagina `/setup` reindirizza al login.

### Aggiungere altri membri dello staff

Il trigger crea un profilo solo per il **primo** utente: gli account successivi
restano senza profilo e non possono entrare (vedono "Account non abilitato").
È una scelta voluta: nessuno può autocertificarsi come staff.

Per abilitare una persona:

1. **Authentication → Users → Add user**, con:
   - email: `nomeutente@staff.pennapp.app` (usando il dominio configurato)
   - password: quella da consegnare
   - **Auto Confirm User**: attivo
2. Poi, nello **SQL Editor**:

```sql
insert into public.profiles (id, username, display_name, role)
select id, 'nomeutente', 'Nome Cognome', 'staff'
from auth.users
where email = 'nomeutente@staff.pennapp.app'
on conflict (id) do nothing;
```

Sostituisci nome utente e nome visualizzato. Per rimuovere un accesso, elimina
l'utente da **Authentication → Users** (il profilo segue a cascata).

---

## 4. Email delle prenotazioni

L'indirizzo predefinito è `drivenikgiarru@gmail.com`. Si cambia da
**Impostazioni → Notifiche email**.

L'invio usa l'endpoint AJAX di FormSubmit: nessuna chiave API, ma serve
un'attivazione una tantum.

1. Apri **Impostazioni → Invia email di prova**.
2. FormSubmit risponde inviando un'email di attivazione all'indirizzo
   configurato.
3. Apri quel messaggio (controlla anche lo spam) e conferma l'indirizzo.
4. Da quel momento ogni prenotazione arriva come email con codice, cliente,
   telefono, data, ora, ospiti e note.

Note:

- L'indirizzo di notifica è leggibile dal sito (serve al browser per inviare
  l'email). Se preferisci non esporlo, la strada è spostare l'invio in una
  Edge Function Supabase con un provider come Resend.
- Se l'invio fallisce, la prenotazione resta salvata: l'app avvisa lo staff ma
  non blocca l'operazione.
- FormSubmit è un servizio gratuito e ogni tanto va in errore (risposta `521` o
  `5xx`). In quel caso le prenotazioni continuano ad arrivare nell'area
  riservata e si può riprovare l'invio da **Impostazioni → Invia email di
  prova** quando il servizio torna disponibile.

---

## 5. Come funziona la capienza

- La capienza è **per servizio**, non per singolo orario: pranzo e cena hanno
  ciascuno `max_covers_per_service` posti (default 40).
- La funzione SQL blocca la riga delle impostazioni durante la creazione, così
  due richieste simultanee non possono superare il limite.
- I giorni di chiusura bloccano le prenotazioni online.
- Le prenotazioni pubbliche nascono **In attesa**; lo staff le conferma.
- Stati: `pending`, `confirmed`, `seated`, `completed`, `cancelled`,
  `no_show`.
- La dashboard si aggiorna in tempo reale via Supabase Realtime.

Cosa si configura da **Impostazioni**:

- nome, telefono, indirizzo e riga di presentazione del ristorante;
- orari di pranzo e cena, intervallo tra gli orari proposti (15/30/60 minuti);
- coperti per servizio;
- giorni di chiusura;
- email di notifica;
- nome visualizzato e password del proprio account.

---

## 6. Modalità demo

Utile per vedere l'interfaccia senza Supabase. I dati sono finti e restano nel
`localStorage` del browser; nessuna email parte.

```bash
# PowerShell
$env:VITE_DEMO='1'; npm run dev

# macOS / Linux
VITE_DEMO=1 npm run dev
```

Accedi con **demo / demo** (i campi sono già compilati). In
**Impostazioni → Modalità demo** puoi ripristinare i dati iniziali.

La demo non va usata in produzione: senza `VITE_DEMO=1` l'app torna a leggere
Supabase.

---

## 7. Pubblicazione

Il progetto è una SPA: il server deve rimandare tutte le rotte a `index.html`.
Sono già inclusi:

- `vercel.json` per Vercel;
- `public/_redirects` per Netlify.

Su Vercel:

1. Importa la cartella nel dashboard.
2. Framework preset: **Vite** (build `npm run build`, output `dist`).
3. Aggiungi le variabili d'ambiente `VITE_SUPABASE_URL`,
   `VITE_SUPABASE_ANON_KEY` e, se serve, `VITE_STAFF_EMAIL_DOMAIN`.
4. Deploy.

Non impostare `VITE_DEMO` in produzione.

---

## 8. Comandi

```bash
npm run dev       # sviluppo con hot reload
npm run build     # type-check + build in dist/
npm run preview   # anteprima della build
```

## 9. Struttura

```
src/
  App.tsx                 rotte e protezioni
  components/             UI di base, wordmark
  lib/
    supabase.ts           client e dominio account staff
    auth.tsx              sessione, login, primo titolare
    data.ts               accesso dati (Supabase o demo)
    demo.ts               dati finti per la modalità demo
    notify.ts             invio email (FormSubmit)
    restaurant.tsx        impostazioni condivise
    dates.ts              utilità date, ICS
    types.ts              tipi e stati
  pages/
    PublicBooking.tsx     pagina pubblica + ricevuta
    Login.tsx Setup.tsx   accesso e primo avvio
    admin/                dashboard, prenotazioni, calendario, impostazioni
  styles.css              design system
supabase/migrations/      schema SQL
```
