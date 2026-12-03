-- ============================================================
--  Pennaapp · Migrazione 2026-12-03 — risposte 1b e 3b (D18)
--  Progetto Supabase: Pennapp (twidnymuuavqkworqcix)
--  Approvata dall'utente: "Sì, applicala" (2026-12-03).
--  Risposte dell'utente del 2026-12-03:
--   1b: il ricarico enoteca si calcola sul prezzo enoteca ESATTO, non su quello
--       arrotondato in carta (corregge la scelta provvisoria di D14).
--       articoli, fatture e prezzi_storico erano vuote: nessun prezzo passato cambia.
--   3b: la nota di credito muove solo le scorte, non cambia il costo.
--  Risposta 2 (LEGENDA dal 21-01-2026): nessun effetto qui, il DB non ha date
--  di validità della LEGENDA; vale nel modello algoritmo/.
--
--  ATTENZIONE — scritta sopra lo stato del DB del 2026-12-03, non sopra i file
--  del progetto: la migrazione `gestionale_20261127` (applicata il 2026-12-02
--  alle 23:33 UTC, non presente in questa cartella) ha già cambiato il flusso:
--  prezzo_da_ultima_fattura aggiorna solo articoli.valore_unitario; le derivate
--  le calcola il trigger articoli_derivate e lo storico il trigger
--  articoli_storico; tre trigger su fatture/fatture_righe richiamano la funzione.
--  Qui si aggiunge SOLO il filtro sul tipo di documento a quelle funzioni,
--  lasciando il resto com'è.
-- ============================================================

-- 1. calcola_prezzi: ricarico enoteca sul prezzo esatto in ogni data (1b)
create or replace function public.calcola_prezzi(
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
      round((p_costo * 2 - p_costo * 2 * 0.75) * (1 - 0.22), 2) end;
$$;

-- 2. Tipo di documento (3b)
alter table public.fatture
  add column if not exists tipo text not null default 'fattura'
  check (tipo in ('fattura', 'nota_credito'));

-- Il tipo non si cambia dopo aver inserito righe: il costo resterebbe quello vecchio.
create or replace function public.fatture_tipo_fisso()
returns trigger
language plpgsql
set search_path = public
as $$
begin
  if new.tipo is distinct from old.tipo
     and exists (select 1 from public.fatture_righe where fattura_id = old.id) then
    raise exception 'Il documento % ha già righe: per cambiarne il tipo cancellalo e ricaricalo', old.numero;
  end if;
  return new;
end $$;

drop trigger if exists fatture_tipo_fisso on public.fatture;
create trigger fatture_tipo_fisso before update of tipo on public.fatture
  for each row execute function public.fatture_tipo_fisso();

-- 3. prezzo_da_ultima_fattura (versione attuale + filtro 3b)
create or replace function public.prezzo_da_ultima_fattura(p_tenant uuid, p_articolo_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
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

-- 4. Trigger sulle righe: ricalcola solo se l'articolo ha una FATTURA con prezzo
create or replace function public.fatture_righe_prezzo()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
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

-- 5. Data cambiata: una nota di credito non ricalcola nulla
create or replace function public.fatture_data_cambiata()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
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

-- 6. Cancellazione: il costo di ripiego viene da un'altra FATTURA, mai da una nota
create or replace function public.fatture_prima_di_cancellare()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_articolo uuid;
  v_altra    record;
  v_prima    numeric;
begin
  for v_articolo in
    select distinct fr.articolo_id from public.fatture_righe fr
     where fr.fattura_id = old.id and fr.prezzo_listino > 0
  loop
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

-- 7. Verifiche (dati di prova creati e cancellati qui dentro)
do $$
declare
  r record; t uuid; a uuid; b uuid; f1 uuid; f2 uuid; nc uuid; n integer; bloccato boolean;
begin
  select * into r from public.calcola_prezzi('V', 15.50, 5, 50, date '2026-12-03');
  assert r.prezzo_glovo = 35.00 and r.prezzo_enoteca = 31.00 and r.ricarico_enoteca = 6.05, 'Chianti dal 2026-12-02 non torna';
  select * into r from public.calcola_prezzi('V', 15.60, 5, 50, date '2026-12-03');
  assert r.prezzo_enoteca = 31.50 and r.ricarico_enoteca = 6.08, '1b: ricarico non calcolato sul prezzo esatto';
  select * into r from public.calcola_prezzi('V', 15.50, 5, 50, date '2026-11-30');
  assert r.prezzo_glovo = 34.88 and r.ricarico_enoteca = 6.05, 'regole prima di D14 cambiate';

  -- Locale di prova: la LEGENDA la crea il trigger ristoranti_legenda
  insert into public.ristoranti (nome) values ('TEST migrazione 2026-12-03') returning id into t;
  assert (select (perc_trasferimento, perc_vendita) = (5::numeric, 50::numeric) from public.leggenda_ricarichi
           where tenant_id = t and codice_settore = 'V'), 'LEGENDA automatica diversa da V 5/50';
  insert into public.articoli (tenant_id, codice, nome, settore) values (t, 'WINE001', 'Chianti prova', 'V') returning id into a;
  insert into public.articoli (tenant_id, codice, nome, settore) values (t, 'WINE002', 'Solo nota', 'V') returning id into b;
  insert into public.fatture (tenant_id, numero, data_fattura) values (t, 'FT-1125', date '2026-11-25') returning id into f1;
  insert into public.fatture (tenant_id, numero, data_fattura, tipo) values (t, 'NC-1201', date '2026-12-01', 'nota_credito') returning id into nc;
  assert (select tipo from public.fatture where id = f1) = 'fattura', 'tipo predefinito non è fattura';

  -- 3b: la fattura fa il costo, la nota successiva no
  insert into public.fatture_righe (fattura_id, articolo_id, quantita, prezzo_listino) values (f1, a, 6, 15.60);
  insert into public.fatture_righe (fattura_id, articolo_id, quantita, prezzo_listino) values (nc, a, 2, 12.00);
  select * into r from public.articoli where id = a;
  assert r.valore_unitario = 15.60, '3b: la nota di credito ha cambiato il costo';
  assert r.prezzo_enoteca = 31.50 and r.ricarico_enoteca = 6.08, '1b: derivate dell''articolo sbagliate';
  select count(*) into n from public.prezzi_storico where articolo_id = a and valore_unitario > 0;
  assert n = 1, 'storico: attesa 1 riga con costo, trovate ' || n;
  assert (select fonte_fattura_id from public.prezzi_storico where articolo_id = a and valore_unitario > 0) = f1,
    '3b: storico con fonte sbagliata';

  -- 3b: una nota di credito su un articolo senza fatture si carica senza errori e non crea un costo
  insert into public.fatture_righe (fattura_id, articolo_id, quantita, prezzo_listino) values (nc, b, 1, 9.00);
  assert (select coalesce(valore_unitario, 0) from public.articoli where id = b) = 0, '3b: la nota ha creato un costo';

  -- La data della nota cambia: nessun ricalcolo, nessun errore
  update public.fatture set data_fattura = date '2026-12-02' where id = nc;
  assert (select valore_unitario from public.articoli where id = a) = 15.60, '3b: cambio data della nota ha toccato il costo';

  -- Il tipo non si cambia se ci sono righe
  bloccato := false;
  begin update public.fatture set tipo = 'fattura' where id = nc; exception when others then bloccato := true; end;
  assert bloccato, 'tipo cambiato su documento con righe';

  -- Cancellazione della fattura più recente: il ripiego viene dalla fattura rimasta, non dalla nota
  insert into public.fatture (tenant_id, numero, data_fattura) values (t, 'FT-1031', date '2026-10-31') returning id into f2;
  insert into public.fatture_righe (fattura_id, articolo_id, quantita, prezzo_listino) values (f2, a, 1, 14.00);
  assert (select valore_unitario from public.articoli where id = a) = 15.60, 'la fattura più vecchia ha vinto';
  delete from public.fatture where id = f1;
  assert (select valore_unitario from public.articoli where id = a) = 14.00, '3b: dopo la cancellazione il costo non viene dalla fattura rimasta';

  -- pulizia: prima i documenti (le righe puntano agli articoli), poi il locale
  delete from public.fatture where tenant_id = t;
  delete from public.ristoranti where id = t;
  raise notice 'Migrazione 2026-12-03: tutte le verifiche superate';
end $$;
