-- ============================================================
--  Pennaapp · Fase 1-2 — Magazzino e prezzi
--  Stato: APPLICATO al progetto Supabase il 2026-11-26 (D10).
--  Funzioni aggiornate il 2026-12-02 (D14, A1-A4) — da applicare con migrazione-2026-12-02-D14-A1-A4.sql.
--  Progetto Supabase: Pennapp (twidnymuuavqkworqcix).
--  Idempotente: può essere rilanciato senza perdere dati.
--  Regole: D01 tenant_id ovunque · D03 ultima fattura vince ·
--          D07 tutte le derivate della LEGENDA · D08 multi-tenant.
-- ============================================================

create extension if not exists pgcrypto;

-- 1. Tenant (ristorante / marchio) ---------------------------
create table if not exists public.ristoranti (
  id         uuid primary key default gen_random_uuid(),
  nome       text not null,
  created_at timestamptz not null default now()
);

insert into public.ristoranti (nome)
select 'La Pagoda / Osteria dal Penna'
where not exists (select 1 from public.ristoranti);

-- Collega i profili esistenti al primo tenant. Non cambia i ruoli:
-- owner/staff restano invariati per non rompere l'app prenotazioni.
alter table public.profiles add column if not exists tenant_id uuid references public.ristoranti(id) on delete set null;

update public.profiles
set tenant_id = (select id from public.ristoranti order by created_at limit 1)
where tenant_id is null;

-- 2. LEGENDA dei ricarichi ----------------------------------
create table if not exists public.leggenda_ricarichi (
  tenant_id          uuid not null references public.ristoranti(id) on delete cascade,
  codice_settore     text not null check (codice_settore in ('V','A','B','C','P')),
  descrizione        text not null,
  perc_trasferimento numeric(6,3) not null check (perc_trasferimento >= 0),
  perc_vendita       numeric(6,3) not null check (perc_vendita >= 0),
  da_nr              integer,
  a_nr               integer,
  primary key (tenant_id, codice_settore)
);

do $$
declare v_tenant uuid;
begin
  select id into v_tenant from public.ristoranti order by created_at limit 1;
  insert into public.leggenda_ricarichi
    (tenant_id, codice_settore, descrizione, perc_trasferimento, perc_vendita, da_nr, a_nr)
  values
    (v_tenant, 'V', 'Vino',        5, 50,    0,  999),
    (v_tenant, 'A', 'Alimentare',  5, 75, 2000, 2999),
    (v_tenant, 'B', 'Bar',         5, 75, 1000, 1999),
    (v_tenant, 'C', 'Cespiti',     5, 20, 5000, 5999),
    (v_tenant, 'P', 'Prestazioni', 0, 25, 3000, 3100)
  on conflict (tenant_id, codice_settore) do nothing;
end $$;

-- 3. Fornitori e articoli -----------------------------------
create table if not exists public.fornitori (
  id           uuid primary key default gen_random_uuid(),
  tenant_id    uuid not null references public.ristoranti(id) on delete cascade,
  nome         text not null,
  partita_iva  text,
  created_at   timestamptz not null default now(),
  unique (tenant_id, nome)
);

create table if not exists public.articoli (
  id                        uuid primary key default gen_random_uuid(),
  tenant_id                 uuid not null references public.ristoranti(id) on delete cascade,
  codice                    text not null,
  nome                      text not null,
  marca                     text,
  settore                   text not null check (settore in ('V','A','B','C','P')),
  sottosettore              text,
  um                        text not null default 'pz',
  valore_unitario           numeric(14,4) not null default 0,
  trasferimento_iva         numeric(14,2),
  vendita_botega            numeric(14,2),
  prezzo_osteria            numeric(14,2),
  prezzo_glovo              numeric(14,2),
  prezzo_enoteca            numeric(14,2),
  ricarico_enoteca          numeric(14,2),
  barcode                   text,
  attivo                    boolean not null default true,
  created_at                timestamptz not null default now(),
  updated_at                timestamptz not null default now(),
  unique (tenant_id, codice),
  unique (tenant_id, barcode)
);

-- 4. Fatture e righe (fonte di verità dei prezzi) ------------
create table if not exists public.fatture (
  id          uuid primary key default gen_random_uuid(),
  tenant_id   uuid not null references public.ristoranti(id) on delete cascade,
  fornitore_id uuid references public.fornitori(id) on delete set null,
  numero      text not null,
  data_fattura date not null,
  file_path   text,
  totale      numeric(14,2),
  created_at  timestamptz not null default now(),
  unique (tenant_id, fornitore_id, numero)
);

create table if not exists public.fatture_righe (
  id             uuid primary key default gen_random_uuid(),
  fattura_id     uuid not null references public.fatture(id) on delete cascade,
  articolo_id    uuid not null references public.articoli(id) on delete cascade,
  descrizione    text,
  quantita       numeric(14,4) not null default 1,
  prezzo_listino numeric(14,4) not null,
  iva            numeric(6,2),
  importo        numeric(14,2),
  created_at     timestamptz not null default now()
);

create index if not exists fatture_righe_articolo_idx on public.fatture_righe (articolo_id);
create index if not exists fatture_righe_fattura_idx on public.fatture_righe (fattura_id);
create index if not exists fatture_data_idx on public.fatture (tenant_id, data_fattura desc);
create index if not exists fatture_fornitore_idx on public.fatture (fornitore_id);

-- 5. Movimenti di giacenza e storico prezzi ------------------
create table if not exists public.movimenti_scorte (
  id          uuid primary key default gen_random_uuid(),
  tenant_id   uuid not null references public.ristoranti(id) on delete cascade,
  articolo_id uuid not null references public.articoli(id) on delete cascade,
  quantita    numeric(14,4) not null,
  motivo      text not null check (motivo in ('fattura','scansione','produzione','scarto','inventario')),
  riferimento text,
  created_at  timestamptz not null default now()
);

create index if not exists movimenti_scorte_articolo_idx on public.movimenti_scorte (articolo_id);
create index if not exists movimenti_scorte_tenant_idx on public.movimenti_scorte (tenant_id);
create index if not exists profiles_tenant_idx on public.profiles (tenant_id);

create table if not exists public.prezzi_storico (
  id               uuid primary key default gen_random_uuid(),
  tenant_id        uuid not null references public.ristoranti(id) on delete cascade,
  articolo_id      uuid not null references public.articoli(id) on delete cascade,
  valore_unitario  numeric(14,4) not null,
  trasferimento_iva numeric(14,2),
  vendita_botega   numeric(14,2),
  prezzo_osteria   numeric(14,2),
  prezzo_glovo     numeric(14,2),
  prezzo_enoteca   numeric(14,2),
  ricarico_enoteca numeric(14,2),
  fonte_fattura_id uuid references public.fatture(id) on delete set null,
  created_at       timestamptz not null default now()
);

create index if not exists prezzi_storico_articolo_idx on public.prezzi_storico (articolo_id);
create index if not exists prezzi_storico_tenant_idx on public.prezzi_storico (tenant_id);
create index if not exists prezzi_storico_fattura_idx on public.prezzi_storico (fonte_fattura_id);

-- 6. Funzioni di calcolo ------------------------------------
-- Aggiornate dalla migrazione 2026-12-02 (D14, A1-A4): vedi migrazione-2026-12-02-D14-A1-A4.sql.

-- 1. Arrotondamento per eccesso a un passo (D14: 0,50) ---------
create or replace function public.arrotonda_su(p_x numeric, p_passo numeric)
returns numeric
language sql immutable
set search_path = public
as $$
  select round(ceil(p_x / p_passo) * p_passo, 2);
$$;

-- 2. calcola_prezzi con la data delle regole (D14 + A1) --------
-- Fino al 2026-12-01: regole di prima, identiche (prezzi passati riproducibili).
-- Dal 2026-12-02: prezzi in carta ai 50 cent. per eccesso, costo a 4 decimali,
-- ricarico enoteca sul prezzo enoteca arrotondato.
-- Le chiamate esistenti a 4 argomenti continuano a funzionare (p_data = oggi).
drop function if exists public.calcola_prezzi(text, numeric, numeric, numeric);
drop function if exists public.calcola_prezzi(text, numeric, numeric, numeric, date);

create function public.calcola_prezzi(
  p_settore text,
  p_costo numeric,
  p_trasferimento numeric,
  p_vendita numeric,
  p_data date default current_date
)
returns table (
  valore_unitario   numeric,
  trasferimento_iva numeric,
  vendita_botega    numeric,
  prezzo_osteria    numeric,
  prezzo_glovo      numeric,
  prezzo_enoteca    numeric,
  ricarico_enoteca  numeric
)
language sql immutable
set search_path = public
as $$
  select
    case when p_data >= date '2026-12-02' then round(p_costo, 4) else round(p_costo, 2) end,
    round(p_costo * (1 + p_trasferimento / 100), 2),
    round(p_costo * (1 + p_vendita / 100), 2),
    case when p_settore = 'V' then
      case when p_data >= date '2026-12-02' then public.arrotonda_su(p_costo * 3, 0.50)
           else round(p_costo * 3, 2) end end,
    case when p_settore = 'V' then
      case when p_data >= date '2026-12-02' then public.arrotonda_su(p_costo * 2.25, 0.50)
           else round(p_costo * 2.25, 2) end end,
    case when p_settore = 'V' then
      case when p_data >= date '2026-12-02' then public.arrotonda_su(p_costo * 2, 0.50)
           else round(p_costo * 2, 2) end end,
    case when p_settore = 'V' then
      case when p_data >= date '2026-12-02'
           then round(public.arrotonda_su(p_costo * 2, 0.50) * 0.25 * (1 - 0.22), 2)
           else round((p_costo * 2 - p_costo * 2 * 0.75) * (1 - 0.22), 2) end end;
$$;

-- 3. prezzo_da_ultima_fattura corretta (A1, A2, A3, A4) --------
create or replace function public.prezzo_da_ultima_fattura(p_tenant uuid, p_articolo_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_art     record;
  v_riga    record;
  v_legenda record;
  v_prezzo  record;
begin
  -- A3: l'articolo deve appartenere al locale indicato
  select * into v_art
    from public.articoli
   where id = p_articolo_id and tenant_id = p_tenant;
  if not found then
    raise exception 'Articolo % non appartiene al locale %', p_articolo_id, p_tenant;
  end if;

  -- D03 ultima fattura; A2: le righe a prezzo 0 (omaggi) non sono un costo;
  -- ordine deterministico anche a parità di data e di registrazione
  select fr.prezzo_listino, fr.fattura_id
    into v_riga
    from public.fatture_righe fr
    join public.fatture f on f.id = fr.fattura_id
   where fr.articolo_id = p_articolo_id
     and f.tenant_id = p_tenant
     and fr.prezzo_listino > 0
   order by f.data_fattura desc, fr.created_at desc, fr.id desc
   limit 1;
  if not found then
    raise exception 'Nessuna fattura con prezzo per l''articolo %', p_articolo_id;
  end if;

  select * into v_legenda
    from public.leggenda_ricarichi l
   where l.tenant_id = p_tenant and l.codice_settore = v_art.settore;
  if not found then
    raise exception 'Settore senza LEGENDA per l''articolo %', p_articolo_id;
  end if;

  -- A1: calcola_prezzi restituisce il costo a 4 decimali
  select * into v_prezzo
    from public.calcola_prezzi(v_art.settore, v_riga.prezzo_listino,
                               v_legenda.perc_trasferimento, v_legenda.perc_vendita, current_date);

  -- A4: se nulla cambia, nessuna riga di storico
  if (v_art.valore_unitario, v_art.trasferimento_iva, v_art.vendita_botega, v_art.prezzo_osteria,
      v_art.prezzo_glovo, v_art.prezzo_enoteca, v_art.ricarico_enoteca)
     is not distinct from
     (v_prezzo.valore_unitario, v_prezzo.trasferimento_iva, v_prezzo.vendita_botega, v_prezzo.prezzo_osteria,
      v_prezzo.prezzo_glovo, v_prezzo.prezzo_enoteca, v_prezzo.ricarico_enoteca) then
    return;
  end if;

  update public.articoli a
     set valore_unitario   = v_prezzo.valore_unitario,
         trasferimento_iva = v_prezzo.trasferimento_iva,
         vendita_botega    = v_prezzo.vendita_botega,
         prezzo_osteria    = v_prezzo.prezzo_osteria,
         prezzo_glovo      = v_prezzo.prezzo_glovo,
         prezzo_enoteca    = v_prezzo.prezzo_enoteca,
         ricarico_enoteca  = v_prezzo.ricarico_enoteca,
         updated_at        = now()
   where a.id = p_articolo_id
     and a.tenant_id = p_tenant;

  insert into public.prezzi_storico (
    tenant_id, articolo_id, valore_unitario, trasferimento_iva, vendita_botega,
    prezzo_osteria, prezzo_glovo, prezzo_enoteca, ricarico_enoteca, fonte_fattura_id
  ) values (
    p_tenant, p_articolo_id, v_prezzo.valore_unitario, v_prezzo.trasferimento_iva,
    v_prezzo.vendita_botega, v_prezzo.prezzo_osteria, v_prezzo.prezzo_glovo,
    v_prezzo.prezzo_enoteca, v_prezzo.ricarico_enoteca, v_riga.fattura_id
  );
end $$;

revoke execute on function public.prezzo_da_ultima_fattura(uuid, uuid) from public, anon, authenticated;
grant execute on function public.prezzo_da_ultima_fattura(uuid, uuid) to service_role;

-- 4. A3: una riga di fattura non può puntare a un articolo di un altro locale
create or replace function public.controlla_locale_riga_fattura()
returns trigger
language plpgsql
set search_path = public
as $$
begin
  if not exists (
    select 1
      from public.fatture f
      join public.articoli a on a.tenant_id = f.tenant_id
     where f.id = new.fattura_id and a.id = new.articolo_id
  ) then
    raise exception 'Riga di fattura con articolo di un altro locale (fattura %, articolo %)',
      new.fattura_id, new.articolo_id;
  end if;
  return new;
end $$;

drop trigger if exists fatture_righe_stesso_locale on public.fatture_righe;
create trigger fatture_righe_stesso_locale
  before insert or update of fattura_id, articolo_id on public.fatture_righe
  for each row execute function public.controlla_locale_riga_fattura();

-- 7. Isolamento dei tenant (RLS) -----------------------------
-- SECURITY INVOKER: legge i profili con i permessi di chi chiama,
-- evitando una nuova funzione SECURITY DEFINER eseguibile da anon.
create or replace function public.tenant_corso()
returns uuid
language sql stable
security invoker
set search_path = public
as $$
  select coalesce(
    (select tenant_id from public.profiles where id = (select auth.uid())),
    (select id from public.ristoranti order by created_at limit 1)
  );
$$;

-- La funzione che scrive i prezzi resta SECURITY DEFINER, ma non deve
-- essere richiamabile via /rest/v1/rpc da anon o dal frontend.
revoke execute on function public.prezzo_da_ultima_fattura(uuid, uuid) from public, anon, authenticated;
grant execute on function public.prezzo_da_ultima_fattura(uuid, uuid) to service_role;
revoke execute on function public.tenant_corso() from public, anon;
grant execute on function public.tenant_corso() to authenticated;

alter table public.ristoranti        enable row level security;
alter table public.leggenda_ricarichi enable row level security;
alter table public.fornitori         enable row level security;
alter table public.articoli          enable row level security;
alter table public.fatture           enable row level security;
alter table public.fatture_righe     enable row level security;
alter table public.movimenti_scorte  enable row level security;
alter table public.prezzi_storico    enable row level security;

drop policy if exists tenant_isolato on public.ristoranti;
create policy tenant_isolato on public.ristoranti
  for all using (id = public.tenant_corso()) with check (id = public.tenant_corso());

drop policy if exists tenant_isolato on public.leggenda_ricarichi;
create policy tenant_isolato on public.leggenda_ricarichi
  for all using (tenant_id = public.tenant_corso()) with check (tenant_id = public.tenant_corso());

drop policy if exists tenant_isolato on public.fornitori;
create policy tenant_isolato on public.fornitori
  for all using (tenant_id = public.tenant_corso()) with check (tenant_id = public.tenant_corso());

drop policy if exists tenant_isolato on public.articoli;
create policy tenant_isolato on public.articoli
  for all using (tenant_id = public.tenant_corso()) with check (tenant_id = public.tenant_corso());

drop policy if exists tenant_isolato on public.fatture;
create policy tenant_isolato on public.fatture
  for all using (tenant_id = public.tenant_corso()) with check (tenant_id = public.tenant_corso());

drop policy if exists tenant_isolato on public.fatture_righe;
create policy tenant_isolato on public.fatture_righe
  for all using (
    exists (select 1 from public.fatture f
             where f.id = fattura_id and f.tenant_id = public.tenant_corso())
  ) with check (
    exists (select 1 from public.fatture f
             where f.id = fattura_id and f.tenant_id = public.tenant_corso())
  );

drop policy if exists tenant_isolato on public.movimenti_scorte;
create policy tenant_isolato on public.movimenti_scorte
  for all using (tenant_id = public.tenant_corso()) with check (tenant_id = public.tenant_corso());

drop policy if exists tenant_isolato on public.prezzi_storico;
create policy tenant_isolato on public.prezzi_storico
  for all using (tenant_id = public.tenant_corso()) with check (tenant_id = public.tenant_corso());

-- 8. Verifiche rapide (da eseguire in SQL Editor) ------------
-- select * from public.calcola_prezzi('V', 15.50, 5, 50);
--   → 15.5000 | 16.28 | 23.25 | 46.50 | 35.00 | 31.00 | 6.05   (dal 2026-12-02, D14)
-- select * from public.calcola_prezzi('A', 12.00, 5, 75);
--   → 12.0000 | 12.60 | 21.00 | null  | null  | null  | null
