-- ============================================================
--  Pennaapp · Modulo magazzino e prezzi — FOTOGRAFIA del database
--  Letta dal progetto Supabase Pennapp (twidnymuuavqkworqcix) il 2026-12-03,
--  dopo la migrazione storico_prezzi_alla_data_fattura (D19).
--
--  COS'È: il riferimento leggibile di come sono fatte OGGI, sul database,
--  le tabelle, le funzioni, i trigger e le regole di accesso del modulo.
--  NON È uno script da rilanciare: il database si costruisce con le migrazioni
--  registrate in supabase_migrations.schema_migrations; quelle del modulo, nell'ordine:
--    fase1_2_magazzino_prezzi → fase1_2_indici_e_search_path (2026-11-26)
--    → magazzino_d14_a1_a4 → sicurezza_ordini_vista_e_trigger
--    → chiudi_funzioni_security_definer → gestionale_20261127 → sito_20261128
--    → sala_20261129 → operativita_mobile_20261130 (2 parti) → sicurezza_pennassist_20261201
--    → correzioni profili (2) → ordini_asporto_sito → seme_locali_dal_penna
--    → seme_pizze_del_sito → risposte_1b_3b_ricarico_nota_credito → storico_prezzi_alla_data_fattura.
--  Le migrazioni dal 2026-12-02 23:33 UTC (gestionale_… → seme_pizze_…) non hanno
--  un file in questa cartella: il loro effetto sul modulo è descritto qui sotto.
--
--  Regole: D01 tenant_id ovunque · D03 ultima fattura vince · D07 tutte le derivate
--  della LEGENDA · D08 multi-tenant · D14 carta ai 50 cent. per eccesso ·
--  D18 ricarico enoteca sul prezzo esatto, nota di credito fuori dal costo.
--
--  Come scorre un prezzo (dal 2026-12-02 sera):
--    riga di fattura inserita/modificata/cancellata
--      → trigger fatture_righe_prezzo → prezzo_da_ultima_fattura(locale, articolo)
--      → aggiorna SOLO articoli.valore_unitario (fonte in pennapp.fonte_fattura)
--      → trigger articoli_derivate ricalcola le 6 colonne derivate con calcola_prezzi
--      → trigger articoli_storico scrive una riga in prezzi_storico se il costo cambia,
--        con i prezzi calcolati alle regole della data della fattura (D19).
--    data della fattura cambiata → fatture_data_cambiata ricalcola i suoi articoli.
--    fattura cancellata → fatture_prima_di_cancellare riporta il costo alla fattura
--      precedente, o al valore di prima se non ce n'è un'altra.
--    Le note di credito (fatture.tipo = 'nota_credito') non entrano mai nel costo.
--
--  Altre tabelle dello stesso database, di altri moduli (non descritte qui):
--    bolle, bolle_righe, bolle_foto, pagamenti_fornitori, registro_operazioni,
--    ricette, ricette_versioni, ricetta_ingredienti, piatti, schede_vino,
--    venduto_giorni, tavoli, ordini, ordini_righe, asporto_impostazioni, pizze,
--    pizze_esaurite, orders, order_items, v_orders_today, bookings,
--    restaurant_settings, profiles, survey_responses.
-- ============================================================


-- 1. Locali (tenant) ------------------------------------------
create table public.ristoranti (
  id uuid not null default gen_random_uuid(),
  nome text not null,
  created_at timestamp with time zone not null default now(),
  food_cost_base text not null default 'lordo'::text,
  food_cost_obiettivo numeric(5,2) not null default 30,
  food_cost_allarme numeric(5,2) not null default 35,
  slug text,
  nome_pubblico text,
  indirizzo text,
  telefono text,
  orari jsonb not null default '{}'::jsonb,
  prenotazioni_dal_sito boolean not null default true,
  asporto_attivo boolean not null default false,
  ordini_in_pausa boolean not null default false,
  asporto_capienza integer not null default 8,
  asporto_passo_minuti integer not null default 15,
  asporto_anticipo_minuti integer not null default 20,
  asporto_riserva_minuti integer not null default 15,
  ultimo_numero_ordine integer not null default 100,
  durata_turno_minuti integer not null default 105,
  constraint ristoranti_pkey primary key (id),
  constraint ristoranti_food_cost_check check (food_cost_base in ('lordo','netto')
    and food_cost_obiettivo > 0 and food_cost_allarme >= food_cost_obiettivo and food_cost_allarme <= 100),
  constraint ristoranti_sito_check check ((slug is null or slug ~ '^[a-z0-9][a-z0-9-]{1,30}$')
    and orari_validi(orari) and asporto_capienza between 1 and 200
    and asporto_passo_minuti in (5, 10, 15, 20, 30) and asporto_anticipo_minuti between 0 and 240
    and asporto_riserva_minuti between 5 and 120 and ultimo_numero_ordine >= 0),
  constraint ristoranti_turno_check check (durata_turno_minuti between 30 and 300)
);
create unique index ristoranti_slug_idx on public.ristoranti (slug) where slug is not null;

-- Ogni utente ha un locale principale in profiles.tenant_id; può lavorare anche
-- su altri locali elencati qui e sceglierli con l'intestazione x-pennapp-locale.
create table public.accessi_locali (
  user_id uuid not null references auth.users(id) on delete cascade,
  tenant_id uuid not null references public.ristoranti(id) on delete cascade,
  created_at timestamp with time zone not null default now(),
  primary key (user_id, tenant_id)
);

-- Locale in uso: quello principale, oppure quello scelto se l'utente ci ha accesso.
create or replace function public.tenant_corso()
returns uuid language sql stable set search_path to 'public' as $$
  select case
           when h.scelto is null or h.scelto = p.tenant_id::text
             then p.tenant_id
           when h.scelto !~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
             then null
           when exists (select 1 from public.accessi_locali a
                         where a.user_id = (select auth.uid()) and a.tenant_id::text = h.scelto)
             then h.scelto::uuid
           else null
         end
    from (select nullif(lower(trim(nullif(current_setting('request.headers', true), '')::json ->> 'x-pennapp-locale')), '') as scelto) h
    left join public.profiles p on p.id = (select auth.uid());
$$;


-- 2. LEGENDA dei ricarichi --------------------------------------
create table public.leggenda_ricarichi (
  tenant_id uuid not null references public.ristoranti(id) on delete cascade,
  codice_settore text not null check (codice_settore in ('V','A','B','C','P')),
  descrizione text not null,
  perc_trasferimento numeric(6,3) not null check (perc_trasferimento >= 0),
  perc_vendita numeric(6,3) not null check (perc_vendita >= 0),
  da_nr integer,
  a_nr integer,
  primary key (tenant_id, codice_settore)
);

-- Ogni nuovo locale riceve la LEGENDA standard (D07).
create or replace function public.ristoranti_legenda()
returns trigger language plpgsql security definer set search_path to 'public' as $$
begin
  insert into public.leggenda_ricarichi
    (tenant_id, codice_settore, descrizione, perc_trasferimento, perc_vendita, da_nr, a_nr)
  values
    (new.id, 'V', 'Vino',        5, 50,    0,  999),
    (new.id, 'A', 'Alimentare',  5, 75, 2000, 2999),
    (new.id, 'B', 'Bar',         5, 75, 1000, 1999),
    (new.id, 'C', 'Cespiti',     5, 20, 5000, 5999),
    (new.id, 'P', 'Prestazioni', 0, 25, 3000, 3100)
  on conflict (tenant_id, codice_settore) do nothing;
  return new;
end $$;
create trigger ristoranti_legenda after insert on public.ristoranti
  for each row execute function public.ristoranti_legenda();


-- 3. Fornitori e articoli ---------------------------------------
create table public.fornitori (
  id uuid not null default gen_random_uuid() primary key,
  tenant_id uuid not null default tenant_corso() references public.ristoranti(id) on delete cascade,
  nome text not null,
  partita_iva text,
  created_at timestamp with time zone not null default now(),
  telefono text,
  note text,
  unique (tenant_id, nome)
);

create table public.articoli (
  id uuid not null default gen_random_uuid() primary key,
  tenant_id uuid not null default tenant_corso() references public.ristoranti(id) on delete cascade,
  codice text not null,
  nome text not null,
  marca text,
  settore text not null check (settore in ('V','A','B','C','P')),
  sottosettore text,
  um text not null default 'pz'::text,
  valore_unitario numeric(14,4) not null default 0,   -- costo: 4 decimali (A1)
  trasferimento_iva numeric(14,2),                     -- derivate: le calcola il trigger
  vendita_botega numeric(14,2),
  prezzo_osteria numeric(14,2),
  prezzo_glovo numeric(14,2),
  prezzo_enoteca numeric(14,2),
  ricarico_enoteca numeric(14,2),
  barcode text,
  attivo boolean not null default true,
  created_at timestamp with time zone not null default now(),
  updated_at timestamp with time zone not null default now(),
  scorta_minima numeric(14,4) not null default 0,
  contenuto_quantita numeric(14,4),                    -- es. 0,75 lt per bottiglia
  contenuto_um text,
  prezzo_carta numeric(14,2),
  unique (tenant_id, codice),
  unique (tenant_id, barcode),
  constraint articoli_contenuto_check check ((contenuto_quantita is null and contenuto_um is null)
    or (contenuto_quantita > 0 and contenuto_um in ('kg','lt'))),
  constraint articoli_valori_check check (valore_unitario >= 0 and scorta_minima >= 0
    and (prezzo_carta is null or prezzo_carta >= 0)) not valid
);

-- Vista con la giacenza (somma dei movimenti); rispetta le regole di chi la legge.
create view public.articoli_con_giacenza with (security_invoker = true) as
  select a.*, coalesce((select sum(m.quantita) from public.movimenti_scorte m
                         where m.articolo_id = a.id), 0::numeric) as giacenza
    from public.articoli a;


-- 4. Fatture e note di credito ----------------------------------
create table public.fatture (
  id uuid not null default gen_random_uuid() primary key,
  tenant_id uuid not null default tenant_corso() references public.ristoranti(id) on delete cascade,
  fornitore_id uuid references public.fornitori(id) on delete set null,
  numero text not null,
  data_fattura date not null,
  file_path text,
  totale numeric(14,2),
  created_at timestamp with time zone not null default now(),
  autore text,                                          -- segna_autore
  autore_id uuid,
  tipo text not null default 'fattura'::text check (tipo in ('fattura','nota_credito'))   -- D18 (3b)
);
create index fatture_data_idx on public.fatture (tenant_id, data_fattura desc);
create index fatture_fornitore_idx on public.fatture (fornitore_id);
-- Lo stesso numero può tornare in un anno diverso.
create unique index fatture_numero_anno_idx on public.fatture
  (tenant_id, fornitore_id, numero, extract(year from data_fattura));

create table public.fatture_righe (
  id uuid not null default gen_random_uuid() primary key,
  fattura_id uuid not null references public.fatture(id) on delete cascade,
  articolo_id uuid not null references public.articoli(id),
  descrizione text,
  quantita numeric(14,4) not null default 1,
  prezzo_listino numeric(14,4) not null,
  iva numeric(6,2),
  importo numeric(14,2),
  created_at timestamp with time zone not null default now()
);
create index fatture_righe_articolo_idx on public.fatture_righe (articolo_id);
create index fatture_righe_fattura_idx on public.fatture_righe (fattura_id);


-- 5. Movimenti di giacenza e storico prezzi ---------------------
create table public.movimenti_scorte (
  id uuid not null default gen_random_uuid() primary key,
  tenant_id uuid not null default tenant_corso() references public.ristoranti(id) on delete cascade,
  articolo_id uuid not null references public.articoli(id),
  quantita numeric(14,4) not null,
  motivo text not null check (motivo in ('fattura','ddt','scansione','produzione','scarto','inventario')),
  riferimento text,
  created_at timestamp with time zone not null default now(),
  fattura_id uuid references public.fatture(id) on delete cascade,
  autore text,
  autore_id uuid,
  operazione_id uuid references public.registro_operazioni(id)   -- per annullare un'operazione intera
);
create index movimenti_scorte_articolo_idx on public.movimenti_scorte (articolo_id);
create index movimenti_scorte_fattura_idx on public.movimenti_scorte (fattura_id);
create index movimenti_scorte_operazione_idx on public.movimenti_scorte (operazione_id) where operazione_id is not null;
create index movimenti_scorte_tenant_idx on public.movimenti_scorte (tenant_id);

create table public.prezzi_storico (
  id uuid not null default gen_random_uuid() primary key,
  tenant_id uuid not null default tenant_corso() references public.ristoranti(id) on delete cascade,
  articolo_id uuid not null references public.articoli(id),
  valore_unitario numeric(14,4) not null,
  trasferimento_iva numeric(14,2),
  vendita_botega numeric(14,2),
  prezzo_osteria numeric(14,2),
  prezzo_glovo numeric(14,2),
  prezzo_enoteca numeric(14,2),
  ricarico_enoteca numeric(14,2),
  fonte_fattura_id uuid references public.fatture(id) on delete set null,
  created_at timestamp with time zone not null default now(),
  valore_precedente numeric(14,4),
  autore text,
  autore_id uuid
);
create index prezzi_storico_articolo_idx on public.prezzi_storico (articolo_id);
create index prezzi_storico_fattura_idx on public.prezzi_storico (fonte_fattura_id);
create index prezzi_storico_recenti_idx on public.prezzi_storico (tenant_id, created_at desc);
create index prezzi_storico_tenant_idx on public.prezzi_storico (tenant_id);


-- 6. Calcolo dei prezzi -----------------------------------------
create or replace function public.arrotonda_su(p_x numeric, p_passo numeric)
returns numeric language sql immutable set search_path to 'public' as $$
  select round(ceil(p_x / p_passo) * p_passo, 2);
$$;

-- Fino al 2026-12-01: regole di prima. Dal 2026-12-02 (D14): carta ai 50 cent. per eccesso,
-- costo a 4 decimali. Ricarico enoteca sempre sul prezzo enoteca esatto (D18, 1b).
create or replace function public.calcola_prezzi(
  p_settore text, p_costo numeric, p_trasferimento numeric, p_vendita numeric,
  p_data date default current_date
)
returns table (valore_unitario numeric, trasferimento_iva numeric, vendita_botega numeric,
               prezzo_osteria numeric, prezzo_glovo numeric, prezzo_enoteca numeric, ricarico_enoteca numeric)
language sql immutable set search_path to 'public' as $$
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
      round((p_costo * 2 - p_costo * 2 * 0.75) * (1 - 0.22), 2) end;
$$;

-- Derivate: ricalcolate a ogni cambio di costo o settore (data di oggi).
create or replace function public.articoli_derivate()
returns trigger language plpgsql set search_path to 'public' as $$
declare
  v_legenda record;
  v_prezzo  record;
begin
  select * into v_legenda
    from public.leggenda_ricarichi
   where tenant_id = new.tenant_id and codice_settore = new.settore;

  if found then
    select * into v_prezzo
      from public.calcola_prezzi(new.settore, new.valore_unitario,
                                 v_legenda.perc_trasferimento, v_legenda.perc_vendita);
    new.trasferimento_iva := v_prezzo.trasferimento_iva;
    new.vendita_botega    := v_prezzo.vendita_botega;
    new.prezzo_osteria    := v_prezzo.prezzo_osteria;
    new.prezzo_glovo      := v_prezzo.prezzo_glovo;
    new.prezzo_enoteca    := v_prezzo.prezzo_enoteca;
    new.ricarico_enoteca  := v_prezzo.ricarico_enoteca;
  end if;
  new.updated_at := now();
  return new;
end $$;
create trigger articoli_derivate before insert or update of valore_unitario, settore on public.articoli
  for each row execute function public.articoli_derivate();

-- Storico: una riga solo quando il costo cambia davvero (A4); la fonte arriva da pennapp.fonte_fattura.
-- D19 (1a): i prezzi dello storico usano le regole della DATA DELLA FATTURA di origine;
-- senza fattura (costo manuale, ripiego dopo una cancellazione) quelle di oggi.
create or replace function public.articoli_storico()
returns trigger language plpgsql set search_path to 'public' as $$
declare
  v_fonte uuid := nullif(current_setting('pennapp.fonte_fattura', true), '')::uuid;
  v_data  date;
  v_leg   record;
  v_p     record;
begin
  if tg_op = 'UPDATE' and new.valore_unitario is not distinct from old.valore_unitario then
    return new;
  end if;
  if tg_op = 'INSERT' and new.valore_unitario = 0 then
    return new;
  end if;

  if v_fonte is not null then
    select data_fattura into v_data from public.fatture where id = v_fonte;
  end if;
  select * into v_leg from public.leggenda_ricarichi
   where tenant_id = new.tenant_id and codice_settore = new.settore;
  if found then
    select * into v_p from public.calcola_prezzi(new.settore, new.valore_unitario,
                                                 v_leg.perc_trasferimento, v_leg.perc_vendita,
                                                 coalesce(v_data, current_date));
  else
    select new.trasferimento_iva, new.vendita_botega, new.prezzo_osteria, new.prezzo_glovo,
           new.prezzo_enoteca, new.ricarico_enoteca
      into v_p;
  end if;

  insert into public.prezzi_storico (
    tenant_id, articolo_id, valore_unitario, valore_precedente, trasferimento_iva, vendita_botega,
    prezzo_osteria, prezzo_glovo, prezzo_enoteca, ricarico_enoteca, fonte_fattura_id
  ) values (
    new.tenant_id, new.id, new.valore_unitario,
    case when tg_op = 'UPDATE' then old.valore_unitario end,
    v_p.trasferimento_iva, v_p.vendita_botega,
    v_p.prezzo_osteria, v_p.prezzo_glovo, v_p.prezzo_enoteca, v_p.ricarico_enoteca, v_fonte
  );
  return new;
end $$;
create trigger articoli_storico after insert or update of valore_unitario on public.articoli
  for each row execute function public.articoli_storico();


-- 7. Costo dall'ultima fattura (D03) ------------------------------
-- Solo fatture (non note di credito, D18), solo prezzo > 0 (A2), ordine deterministico.
-- Un articolo di un altro locale non ha fatture di questo locale: errore «Nessuna fattura trovata», nulla cambia (T10).
create or replace function public.prezzo_da_ultima_fattura(p_tenant uuid, p_articolo_id uuid)
returns void language plpgsql security definer set search_path to 'public' as $$
declare
  v_riga record;
begin
  select fr.prezzo_listino, fr.fattura_id
    into v_riga
    from public.fatture_righe fr
    join public.fatture f on f.id = fr.fattura_id
   where fr.articolo_id = p_articolo_id
     and f.tenant_id = p_tenant
     and f.tipo = 'fattura'
     and fr.prezzo_listino > 0
   order by f.data_fattura desc, fr.created_at desc, fr.id desc
   limit 1;

  if not found then
    raise exception 'Nessuna fattura trovata per l''articolo %', p_articolo_id;
  end if;

  perform set_config('pennapp.fonte_fattura', v_riga.fattura_id::text, true);

  update public.articoli a
     set valore_unitario = v_riga.prezzo_listino
   where a.id = p_articolo_id
     and a.tenant_id = p_tenant;

  perform set_config('pennapp.fonte_fattura', '', true);
end $$;
revoke execute on function public.prezzo_da_ultima_fattura(uuid, uuid) from public, anon, authenticated;

create or replace function public.fatture_righe_prezzo()
returns trigger language plpgsql security definer set search_path to 'public' as $$
declare
  v_articolo uuid := coalesce(new.articolo_id, old.articolo_id);
  v_tenant   uuid;
begin
  select tenant_id into v_tenant from public.articoli where id = v_articolo;

  if exists (
    select 1 from public.fatture_righe fr
      join public.fatture f on f.id = fr.fattura_id
     where fr.articolo_id = v_articolo and f.tenant_id = v_tenant
       and f.tipo = 'fattura' and fr.prezzo_listino > 0
  ) then
    perform public.prezzo_da_ultima_fattura(v_tenant, v_articolo);
  end if;
  return null;
end $$;
create trigger fatture_righe_prezzo after insert or delete or update on public.fatture_righe
  for each row execute function public.fatture_righe_prezzo();

create or replace function public.fatture_data_cambiata()
returns trigger language plpgsql security definer set search_path to 'public' as $$
declare
  v_articolo uuid;
begin
  if new.tipo <> 'fattura' then
    return null;
  end if;
  for v_articolo in
    select distinct fr.articolo_id from public.fatture_righe fr
     where fr.fattura_id = new.id and fr.prezzo_listino > 0
  loop
    perform public.prezzo_da_ultima_fattura(new.tenant_id, v_articolo);
  end loop;
  return null;
end $$;
create trigger fatture_data_cambiata after update of data_fattura on public.fatture
  for each row when (new.data_fattura is distinct from old.data_fattura)
  execute function public.fatture_data_cambiata();

create or replace function public.fatture_prima_di_cancellare()
returns trigger language plpgsql security definer set search_path to 'public' as $$
declare
  v_articolo uuid;
  v_altra    record;
  v_prima    numeric;
begin
  for v_articolo in
    select distinct fr.articolo_id from public.fatture_righe fr
     where fr.fattura_id = old.id and fr.prezzo_listino > 0
  loop
    -- solo se il costo attuale viene proprio da questa fattura
    if not exists (
      select 1 from public.prezzi_storico s
       where s.id = (select s2.id from public.prezzi_storico s2
                      where s2.articolo_id = v_articolo
                      order by s2.created_at desc, s2.id desc limit 1)
         and s.fonte_fattura_id = old.id
    ) then
      continue;
    end if;

    select fr.prezzo_listino, fr.fattura_id into v_altra
      from public.fatture_righe fr
      join public.fatture f on f.id = fr.fattura_id
     where fr.articolo_id = v_articolo
       and f.tenant_id = old.tenant_id
       and f.id <> old.id
       and f.tipo = 'fattura'
       and fr.prezzo_listino > 0
     order by f.data_fattura desc, fr.created_at desc, fr.id desc
     limit 1;

    if found then
      perform set_config('pennapp.fonte_fattura', v_altra.fattura_id::text, true);
      update public.articoli set valore_unitario = v_altra.prezzo_listino
       where id = v_articolo and tenant_id = old.tenant_id;
      perform set_config('pennapp.fonte_fattura', '', true);
    else
      select s.valore_precedente into v_prima
        from public.prezzi_storico s
       where s.articolo_id = v_articolo and s.fonte_fattura_id = old.id
       order by s.created_at desc, s.id desc
       limit 1;
      if v_prima is not null then
        update public.articoli set valore_unitario = v_prima
         where id = v_articolo and tenant_id = old.tenant_id;
      end if;
    end if;
  end loop;
  return old;
end $$;
create trigger fatture_prima_di_cancellare before delete on public.fatture
  for each row execute function public.fatture_prima_di_cancellare();

-- Il tipo di un documento con righe non si cambia (D18).
create or replace function public.fatture_tipo_fisso()
returns trigger language plpgsql set search_path to 'public' as $$
begin
  if new.tipo is distinct from old.tipo
     and exists (select 1 from public.fatture_righe where fattura_id = old.id) then
    raise exception 'Il documento % ha già righe: per cambiarne il tipo cancellalo e ricaricalo', old.numero;
  end if;
  return new;
end $$;
create trigger fatture_tipo_fisso before update of tipo on public.fatture
  for each row execute function public.fatture_tipo_fisso();


-- 8. Locali mai mescolati -----------------------------------------
-- Due controlli equivalenti sulle righe di fattura (A3 del 2026-12-02 e quello successivo).
create or replace function public.controlla_locale_riga_fattura()
returns trigger language plpgsql set search_path to 'public' as $$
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
create trigger fatture_righe_stesso_locale before insert or update of fattura_id, articolo_id on public.fatture_righe
  for each row execute function public.controlla_locale_riga_fattura();

create or replace function public.fatture_righe_stesso_tenant()
returns trigger language plpgsql set search_path to 'public' as $$
begin
  if (select tenant_id from public.fatture where id = new.fattura_id)
     is distinct from
     (select tenant_id from public.articoli where id = new.articolo_id) then
    raise exception 'Articolo e fattura appartengono a locali diversi';
  end if;
  return new;
end $$;
create trigger fatture_righe_stesso_tenant before insert or update on public.fatture_righe
  for each row execute function public.fatture_righe_stesso_tenant();

create or replace function public.movimenti_stesso_tenant()
returns trigger language plpgsql security definer set search_path to 'public' as $$
begin
  if new.tenant_id is distinct from (select tenant_id from public.articoli where id = new.articolo_id) then
    raise exception 'Questo articolo appartiene a un altro locale.';
  end if;
  return new;
end $$;
create trigger movimenti_stesso_tenant before insert on public.movimenti_scorte
  for each row execute function public.movimenti_stesso_tenant();

-- Ogni movimento porta l'operazione in corso (pennapp.operazione), per poterla annullare.
create or replace function public.movimenti_operazione()
returns trigger language plpgsql set search_path to 'public' as $$
begin
  new.operazione_id := nullif(current_setting('pennapp.operazione', true), '')::uuid;
  return new;
end $$;
create trigger movimenti_operazione before insert on public.movimenti_scorte
  for each row execute function public.movimenti_operazione();

-- Chi ha scritto: l'utente collegato (non modificabile dopo).
create or replace function public.segna_autore()
returns trigger language plpgsql security definer set search_path to 'public' as $$
begin
  if tg_op = 'UPDATE' then
    new.autore := old.autore;
    new.autore_id := old.autore_id;
    return new;
  end if;
  new.autore_id := auth.uid();
  new.autore := (select coalesce(nullif(trim(p.display_name), ''), p.username)
                   from public.profiles p where p.id = auth.uid());
  return new;
end $$;
create trigger segna_autore before insert or update on public.fatture
  for each row execute function public.segna_autore();
create trigger segna_autore before insert on public.movimenti_scorte
  for each row execute function public.segna_autore();
create trigger segna_autore before insert on public.prezzi_storico
  for each row execute function public.segna_autore();


-- 9. Regole di accesso (RLS attivo su tutte le tabelle del modulo) --
-- tenant_corso() non è eseguibile da anon: chi non ha fatto login non vede nulla.
create policy tenant_isolato on public.ristoranti for all to public
  using (id = tenant_corso()) with check (id = tenant_corso());
create policy accessi_propri on public.accessi_locali for select to authenticated
  using (user_id = (select auth.uid()));
create policy tenant_isolato on public.leggenda_ricarichi for all to public
  using (tenant_id = tenant_corso()) with check (tenant_id = tenant_corso());
create policy tenant_isolato on public.fornitori for all to public
  using (tenant_id = tenant_corso()) with check (tenant_id = tenant_corso());
create policy tenant_isolato on public.articoli for all to public
  using (tenant_id = tenant_corso()) with check (tenant_id = tenant_corso());
-- Fatture: tutti leggono, scrivono e modificano nel proprio locale; cancella solo il titolare.
create policy tenant_legge on public.fatture for select to authenticated
  using (tenant_id = tenant_corso());
create policy tenant_scrive on public.fatture for insert to authenticated
  with check (tenant_id = tenant_corso());
create policy tenant_aggiorna on public.fatture for update to authenticated
  using (tenant_id = tenant_corso()) with check (tenant_id = tenant_corso());
create policy titolare_cancella on public.fatture for delete to authenticated
  using (tenant_id = tenant_corso() and is_owner());
create policy tenant_isolato on public.fatture_righe for all to public
  using (exists (select 1 from fatture f where f.id = fatture_righe.fattura_id and f.tenant_id = tenant_corso()))
  with check (exists (select 1 from fatture f where f.id = fatture_righe.fattura_id and f.tenant_id = tenant_corso()));
create policy tenant_isolato on public.movimenti_scorte for all to public
  using (tenant_id = tenant_corso()) with check (tenant_id = tenant_corso());
create policy tenant_isolato on public.prezzi_storico for all to public
  using (tenant_id = tenant_corso()) with check (tenant_id = tenant_corso());


-- 10. Verifiche rapide (da eseguire in SQL Editor) -----------------
-- select * from public.calcola_prezzi('V', 15.50, 5, 50);
--   → 15.5000 | 16.28 | 23.25 | 46.50 | 35.00 | 31.00 | 6.05   (dal 2026-12-02, D14)
-- select * from public.calcola_prezzi('V', 15.60, 5, 50);
--   → 15.6000 | 16.38 | 23.40 | 47.00 | 35.50 | 31.50 | 6.08   (D18: ricarico sul prezzo esatto)
-- select * from public.calcola_prezzi('A', 12.00, 5, 75);
--   → 12.0000 | 12.60 | 21.00 | null  | null  | null  | null
