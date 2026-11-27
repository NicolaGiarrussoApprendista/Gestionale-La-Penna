-- ============================================================
--  Pennapp · schema prenotazioni ristorante
--  Esegui questo file in Supabase → SQL Editor (una sola volta)
-- ============================================================

create extension if not exists pgcrypto;

-- ------------------------------------------------------------
-- 1. Impostazioni del ristorante (una sola riga)
-- ------------------------------------------------------------
create table if not exists public.restaurant_settings (
  id                       smallint primary key default 1 check (id = 1),
  restaurant_name          text        not null default 'Pennapp',
  tagline                  text        not null default 'Cucina italiana, tutti i giorni',
  phone                    text        not null default '',
  address                  text        not null default '',
  notification_email       text        not null default 'drivenikgiarru@gmail.com',
  max_covers_per_service   integer     not null default 40 check (max_covers_per_service between 1 and 400),
  slot_minutes             integer     not null default 30 check (slot_minutes in (15, 30, 60)),
  lunch_start              time        not null default '12:00',
  lunch_end                time        not null default '14:30',
  dinner_start             time        not null default '19:00',
  dinner_end               time        not null default '22:30',
  closed_days              integer[]   not null default '{1}',   -- 0 = domenica, 1 = lunedì
  updated_at               timestamptz not null default now()
);

insert into public.restaurant_settings (id)
values (1)
on conflict (id) do nothing;

-- ------------------------------------------------------------
-- 2. Profili staff (collegati a Supabase Auth)
-- ------------------------------------------------------------
create table if not exists public.profiles (
  id           uuid primary key references auth.users (id) on delete cascade,
  username     text        not null unique check (username ~ '^[a-z0-9._-]{3,24}$'),
  display_name text        not null default '',
  role         text        not null default 'staff' check (role in ('owner', 'staff')),
  created_at   timestamptz not null default now()
);

-- Il primo account creato diventa titolare. Gli account successivi
-- vanno abilitati da un amministratore (vedi README).
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_username text;
  v_display  text;
begin
  if exists (select 1 from public.profiles) then
    return new;
  end if;

  v_username := lower(coalesce(nullif(new.raw_user_meta_data ->> 'username', ''), split_part(new.email, '@', 1)));
  v_display  := coalesce(nullif(new.raw_user_meta_data ->> 'display_name', ''), v_username);

  insert into public.profiles (id, username, display_name, role)
  values (new.id, v_username, v_display, 'owner')
  on conflict (id) do nothing;

  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- Nome utente e ruolo non sono modificabili dall'app: solo un
-- amministratore (SQL Editor / service_role) può cambiarli.
create or replace function public.profiles_protect()
returns trigger
language plpgsql
set search_path = public
as $$
begin
  if auth.uid() is not null
     and (new.role is distinct from old.role
          or new.username is distinct from old.username) then
    raise exception 'Nome utente e ruolo non modificabili.';
  end if;
  return new;
end;
$$;

drop trigger if exists profiles_protect on public.profiles;
create trigger profiles_protect
  before update on public.profiles
  for each row execute function public.profiles_protect();

-- ------------------------------------------------------------
-- 3. Prenotazioni
-- ------------------------------------------------------------
do $$
begin
  create type public.booking_status as enum
    ('pending', 'confirmed', 'seated', 'completed', 'cancelled', 'no_show');
exception
  when duplicate_object then null;
end $$;

create table if not exists public.bookings (
  id             uuid primary key default gen_random_uuid(),
  code           text        not null unique,
  customer_name  text        not null check (length(trim(customer_name)) between 2 and 80),
  customer_phone text        not null,
  customer_email text,
  booking_date   date        not null,
  booking_time   time        not null,
  guests         integer     not null check (guests between 1 and 40),
  status         public.booking_status not null default 'pending',
  notes          text,
  source         text        not null default 'public' check (source in ('public', 'staff', 'phone')),
  created_by     uuid references public.profiles (id) on delete set null,
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now()
);

create index if not exists bookings_date_idx on public.bookings (booking_date, booking_time);
create index if not exists bookings_status_idx on public.bookings (status);

create or replace function public.bookings_before_write()
returns trigger
language plpgsql
set search_path = public
as $$
declare
  v_code text;
begin
  if tg_op = 'INSERT' and (new.code is null or new.code = '') then
    loop
      v_code := upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 6));
      exit when not exists (select 1 from public.bookings where code = v_code);
    end loop;
    new.code := v_code;
  end if;

  new.updated_at := now();
  return new;
end;
$$;

drop trigger if exists bookings_before_write on public.bookings;
create trigger bookings_before_write
  before insert or update on public.bookings
  for each row execute function public.bookings_before_write();

-- ------------------------------------------------------------
-- 4. Sicurezza (RLS)
-- ------------------------------------------------------------
alter table public.restaurant_settings enable row level security;
alter table public.profiles enable row level security;
alter table public.bookings enable row level security;

create or replace function public.is_staff()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (select 1 from public.profiles where id = auth.uid());
$$;

drop policy if exists "staff legge impostazioni" on public.restaurant_settings;
create policy "staff legge impostazioni"
  on public.restaurant_settings for select to authenticated
  using (public.is_staff());

drop policy if exists "staff aggiorna impostazioni" on public.restaurant_settings;
create policy "staff aggiorna impostazioni"
  on public.restaurant_settings for update to authenticated
  using (public.is_staff())
  with check (public.is_staff());

drop policy if exists "profilo personale" on public.profiles;
create policy "profilo personale"
  on public.profiles for select to authenticated
  using (id = auth.uid());

drop policy if exists "aggiorna profilo personale" on public.profiles;
create policy "aggiorna profilo personale"
  on public.profiles for update to authenticated
  using (id = auth.uid())
  with check (id = auth.uid());

drop policy if exists "staff legge prenotazioni" on public.bookings;
create policy "staff legge prenotazioni"
  on public.bookings for select to authenticated
  using (public.is_staff());

drop policy if exists "staff crea prenotazioni" on public.bookings;
create policy "staff crea prenotazioni"
  on public.bookings for insert to authenticated
  with check (public.is_staff());

drop policy if exists "staff aggiorna prenotazioni" on public.bookings;
create policy "staff aggiorna prenotazioni"
  on public.bookings for update to authenticated
  using (public.is_staff())
  with check (public.is_staff());

drop policy if exists "staff elimina prenotazioni" on public.bookings;
create policy "staff elimina prenotazioni"
  on public.bookings for delete to authenticated
  using (public.is_staff());

-- ------------------------------------------------------------
-- 5. Funzioni pubbliche (usate dal sito, senza login)
-- ------------------------------------------------------------
create or replace function public.staff_exists()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (select 1 from public.profiles);
$$;

create or replace function public.get_public_config()
returns jsonb
language sql
stable
security definer
set search_path = public
as $$
  select jsonb_build_object(
    'restaurant_name', s.restaurant_name,
    'tagline', s.tagline,
    'phone', s.phone,
    'address', s.address,
    'notification_email', s.notification_email,
    'max_covers_per_service', s.max_covers_per_service,
    'slot_minutes', s.slot_minutes,
    'lunch_start', to_char(s.lunch_start, 'HH24:MI'),
    'lunch_end', to_char(s.lunch_end, 'HH24:MI'),
    'dinner_start', to_char(s.dinner_start, 'HH24:MI'),
    'dinner_end', to_char(s.dinner_end, 'HH24:MI'),
    'closed_days', s.closed_days
  )
  from public.restaurant_settings s
  where s.id = 1;
$$;

create or replace function public.get_availability(p_date date)
returns jsonb
language plpgsql
stable
security definer
set search_path = public
as $$
declare
  s         public.restaurant_settings;
  v_dow     integer;
  v_service text;
  v_start   time;
  v_end     time;
  v_slot    time;
  v_used    integer;
  v_slots   jsonb;
  v_result  jsonb := '[]'::jsonb;
begin
  select * into s from public.restaurant_settings where id = 1;
  v_dow := extract(dow from p_date)::integer;

  if p_date < current_date or v_dow = any (s.closed_days) then
    return jsonb_build_object('closed', true, 'services', '[]'::jsonb);
  end if;

  for v_service, v_start, v_end in
    select *
    from (values
      ('lunch',  s.lunch_start,  s.lunch_end),
      ('dinner', s.dinner_start, s.dinner_end)
    ) as t(service, st, en)
  loop
    select coalesce(sum(b.guests), 0)
      into v_used
      from public.bookings b
     where b.booking_date = p_date
       and b.status not in ('cancelled', 'no_show')
       and b.booking_time between v_start and v_end;

    v_slots := '[]'::jsonb;
    v_slot := v_start;
    while v_slot <= v_end loop
      v_slots := v_slots || jsonb_build_array(jsonb_build_object(
        'time', to_char(v_slot, 'HH24:MI'),
        'seats_left', greatest(s.max_covers_per_service - v_used, 0)
      ));
      v_slot := v_slot + make_interval(mins => s.slot_minutes);
    end loop;

    v_result := v_result || jsonb_build_array(jsonb_build_object(
      'name', v_service,
      'start', to_char(v_start, 'HH24:MI'),
      'end', to_char(v_end, 'HH24:MI'),
      'seats_left', greatest(s.max_covers_per_service - v_used, 0),
      'slots', v_slots
    ));
  end loop;

  return jsonb_build_object('closed', false, 'services', v_result);
end;
$$;

create or replace function public.create_public_booking(
  p_name    text,
  p_phone   text,
  p_email   text,
  p_date    date,
  p_time    time,
  p_guests  integer,
  p_notes   text default null,
  p_website text default null
)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  s               public.restaurant_settings;
  v_dow           integer;
  v_used          integer;
  v_service_start time;
  v_service_end   time;
  v_code          text;
  v_email         text;
begin
  if nullif(trim(coalesce(p_website, '')), '') is not null then
    raise exception 'Richiesta non valida.';
  end if;

  p_name  := trim(coalesce(p_name, ''));
  p_phone := trim(coalesce(p_phone, ''));

  if length(p_name) < 2 or length(p_name) > 80 then
    raise exception 'Inserisci nome e cognome.';
  end if;
  if length(regexp_replace(p_phone, '\D', '', 'g')) < 6 then
    raise exception 'Inserisci un numero di telefono valido.';
  end if;
  if coalesce(p_email, '') <> '' and p_email !~* '^[^@\s]+@[^@\s]+\.[^@\s]{2,}$' then
    raise exception 'Inserisci un indirizzo email valido.';
  end if;
  if p_guests is null or p_guests < 1 or p_guests > 40 then
    raise exception 'Numero di ospiti non valido.';
  end if;
  if p_date is null or p_date < current_date or p_date > current_date + 180 then
    raise exception 'Data non disponibile.';
  end if;
  if p_time is null then
    raise exception 'Scegli un orario.';
  end if;

  -- blocca la riga impostazioni: due richieste simultanee non possono
  -- superare la capienza del servizio
  select * into s from public.restaurant_settings where id = 1 for update;

  v_dow := extract(dow from p_date)::integer;
  if v_dow = any (s.closed_days) then
    raise exception 'Il ristorante è chiuso in questa data.';
  end if;

  if p_time between s.lunch_start and s.lunch_end then
    v_service_start := s.lunch_start;
    v_service_end   := s.lunch_end;
  elsif p_time between s.dinner_start and s.dinner_end then
    v_service_start := s.dinner_start;
    v_service_end   := s.dinner_end;
  else
    raise exception 'Orario fuori servizio.';
  end if;

  if p_date = current_date and p_time < current_time then
    raise exception 'Questo orario è già passato.';
  end if;

  if (select count(*) from public.bookings
       where customer_phone = p_phone
         and created_at > now() - interval '10 minutes') >= 3 then
    raise exception 'Troppe richieste in poco tempo. Chiamaci per prenotare.';
  end if;

  select coalesce(sum(guests), 0)
    into v_used
    from public.bookings
   where booking_date = p_date
     and status not in ('cancelled', 'no_show')
     and booking_time between v_service_start and v_service_end;

  if v_used + p_guests > s.max_covers_per_service then
    raise exception 'Posti esauriti in questo servizio. Prova un altro orario o chiamaci.';
  end if;

  v_email := nullif(trim(coalesce(p_email, '')), '');

  insert into public.bookings (
    customer_name, customer_phone, customer_email,
    booking_date, booking_time, guests, notes, source
  )
  values (
    p_name, p_phone, v_email,
    p_date, p_time, p_guests, nullif(trim(coalesce(p_notes, '')), ''), 'public'
  )
  returning code into v_code;

  return jsonb_build_object(
    'code', v_code,
    'name', p_name,
    'date', p_date,
    'time', to_char(p_time, 'HH24:MI'),
    'guests', p_guests
  );
end;
$$;

-- ------------------------------------------------------------
-- 6. Permessi funzioni pubbliche
-- ------------------------------------------------------------
revoke all on function public.staff_exists() from public;
revoke all on function public.get_public_config() from public;
revoke all on function public.get_availability(date) from public;
revoke all on function public.create_public_booking(text, text, text, date, time, integer, text, text) from public;

grant execute on function public.staff_exists() to anon, authenticated;
grant execute on function public.get_public_config() to anon, authenticated;
grant execute on function public.get_availability(date) to anon, authenticated;
grant execute on function public.create_public_booking(text, text, text, date, time, integer, text, text) to anon, authenticated;

-- ------------------------------------------------------------
-- 7. Realtime per la dashboard
-- ------------------------------------------------------------
do $$
begin
  alter publication supabase_realtime add table public.bookings;
exception
  when duplicate_object then null;
end $$;
