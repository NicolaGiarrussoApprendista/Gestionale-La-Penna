-- ============================================================
--  Pennaapp · Migrazione 2026-12-02 — D14 + correzioni A1-A4
--  Progetto Supabase: Pennapp (twidnymuuavqkworqcix)
--  Approvata dall'utente: "Sì, correggi" (2026-12-02).
--  Come si applica: Supabase → SQL Editor → incolla tutto → Run.
--  Sicurezza: tutto in una transazione. Le verifiche finali (sezione 5)
--  usano dati di prova temporanei; se una sola fallisce, NULLA cambia.
--  Modello di riferimento: algoritmo/ (35 prove Python con gli stessi numeri).
-- ============================================================
begin;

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

-- Righe già presenti che violano la regola: solo segnalate, non toccate
do $$
declare n integer;
begin
  select count(*) into n
    from public.fatture_righe fr
    join public.fatture f on f.id = fr.fattura_id
    join public.articoli a on a.id = fr.articolo_id
   where a.tenant_id <> f.tenant_id;
  if n > 0 then
    raise warning 'A3: % righe di fattura esistenti puntano ad articoli di un altro locale: da controllare', n;
  end if;
end $$;

-- 5. Verifiche (dati di prova creati e cancellati qui dentro) ---
do $$
declare
  r record; t uuid; t2 uuid; a uuid; a2 uuid; a3 uuid; pepe uuid;
  f1 uuid; f2 uuid; f3 uuid; f4 uuid; n integer; bloccato boolean;
begin
  -- Calcolo puro: regole prima di D14 (identiche a T1)
  select * into r from public.calcola_prezzi('V', 15.50, 5, 50, date '2026-11-30');
  assert r.valore_unitario = 15.50 and r.trasferimento_iva = 16.28 and r.vendita_botega = 23.25
     and r.prezzo_osteria = 46.50 and r.prezzo_glovo = 34.88 and r.prezzo_enoteca = 31.00
     and r.ricarico_enoteca = 6.05, 'T1 con le regole di prima non torna';

  -- D14 dal 2026-12-02
  select * into r from public.calcola_prezzi('V', 15.50, 5, 50, date '2026-12-02');
  assert r.prezzo_osteria = 46.50 and r.prezzo_glovo = 35.00 and r.prezzo_enoteca = 31.00
     and r.ricarico_enoteca = 6.05 and r.trasferimento_iva = 16.28 and r.vendita_botega = 23.25, 'D14 Chianti non torna';
  select * into r from public.calcola_prezzi('V', 15.60, 5, 50, date '2026-12-02');
  assert r.prezzo_enoteca = 31.50 and r.ricarico_enoteca = 6.14, 'D14 ricarico sul prezzo arrotondato non torna';
  select * into r from public.calcola_prezzi('A', 12.00, 5, 75, date '2026-12-02');
  assert r.trasferimento_iva = 12.60 and r.vendita_botega = 21.00 and r.prezzo_osteria is null, 'T2 non torna';

  -- A1: costo al grammo
  select * into r from public.calcola_prezzi('A', 0.029, 5, 75, date '2026-12-02');
  assert r.valore_unitario = 0.0290, 'A1: il costo perde decimali';

  -- Chiamata a 4 argomenti (come prima): usa la data di oggi
  select * into r from public.calcola_prezzi('V', 15.50, 5, 50);
  assert r.prezzo_glovo = case when current_date >= date '2026-12-02' then 35.00 else 34.88 end, 'chiamata a 4 argomenti';

  -- Dati di prova: due locali con lo stesso codice WINE001
  insert into public.ristoranti (nome) values ('TEST migrazione 2026-12-02 A') returning id into t;
  insert into public.ristoranti (nome) values ('TEST migrazione 2026-12-02 B') returning id into t2;
  insert into public.leggenda_ricarichi (tenant_id, codice_settore, descrizione, perc_trasferimento, perc_vendita, da_nr, a_nr)
  values (t, 'V', 'Vino', 5, 50, 0, 999), (t, 'A', 'Alimentare', 5, 75, 2000, 2999);
  insert into public.articoli (tenant_id, codice, nome, settore) values (t, 'WINE001', 'Chianti prova', 'V') returning id into a;
  insert into public.articoli (tenant_id, codice, nome, settore) values (t2, 'WINE001', 'Chianti prova B', 'V') returning id into a2;
  insert into public.articoli (tenant_id, codice, nome, settore) values (t, 'NUOVO', 'Senza fatture', 'V') returning id into a3;
  insert into public.articoli (tenant_id, codice, nome, settore, um) values (t, 'PEPE', 'Pepe prova', 'A', 'g') returning id into pepe;
  insert into public.fatture (tenant_id, numero, data_fattura) values (t, 'FT-1031', date '2026-10-31') returning id into f1;
  insert into public.fatture (tenant_id, numero, data_fattura) values (t, 'FT-1125', date '2026-11-25') returning id into f2;
  insert into public.fatture (tenant_id, numero, data_fattura) values (t, 'FT-1130', date '2026-11-30') returning id into f3;
  insert into public.fatture (tenant_id, numero, data_fattura) values (t, 'FT-1127', date '2026-11-27') returning id into f4;
  insert into public.fatture_righe (fattura_id, articolo_id, quantita, prezzo_listino) values
    (f1, a, 12, 14.00), (f2, a, 6, 15.50), (f3, a, 1, 0), (f4, pepe, 500, 0.029);

  -- T5 + A2: vince la fattura di novembre, l'omaggio del 30-11 è ignorato
  perform public.prezzo_da_ultima_fattura(t, a);
  select * into r from public.articoli where id = a;
  assert r.valore_unitario = 15.50 and r.prezzo_osteria = 46.50, 'T5/A2: costo o prezzo Osteria sbagliati';
  assert r.prezzo_glovo = case when current_date >= date '2026-12-02' then 35.00 else 34.88 end, 'D14 su articolo';

  -- T6 + A4: una sola riga di storico, con la fattura di novembre; rilanciando non se ne aggiungono
  perform public.prezzo_da_ultima_fattura(t, a);
  select count(*) into n from public.prezzi_storico where articolo_id = a;
  assert n = 1, 'A4: storico duplicato (' || n || ' righe)';
  assert (select fonte_fattura_id from public.prezzi_storico where articolo_id = a) = f2, 'T6: fonte sbagliata';

  -- A1 su articolo reale: 0,029 resta 0,029
  perform public.prezzo_da_ultima_fattura(t, pepe);
  assert (select valore_unitario from public.articoli where id = pepe) = 0.029, 'A1: costo al grammo arrotondato';

  -- T7: articolo senza fatture → errore esplicito
  bloccato := false;
  begin perform public.prezzo_da_ultima_fattura(t, a3); exception when others then bloccato := true; end;
  assert bloccato, 'T7: nessun errore senza fatture';

  -- T10 + A3: locale A su articolo del locale B → errore
  bloccato := false;
  begin perform public.prezzo_da_ultima_fattura(t, a2); exception when others then bloccato := true; end;
  assert bloccato, 'T10/A3: funzione eseguita su articolo di un altro locale';

  -- A3: riga di fattura del locale A con articolo del locale B → rifiutata
  bloccato := false;
  begin
    insert into public.fatture_righe (fattura_id, articolo_id, prezzo_listino) values (f2, a2, 9);
  exception when others then bloccato := true;
  end;
  assert bloccato, 'A3: riga con articolo di un altro locale accettata';

  -- Pulizia: i dati di prova spariscono (cascade)
  delete from public.ristoranti where id in (t, t2);
  raise notice 'Migrazione 2026-12-02: tutte le verifiche superate';
end $$;

commit;

-- Verifica manuale dopo l'applicazione:
-- select * from public.calcola_prezzi('V', 15.50, 5, 50);
--   → 15.5000 | 16.28 | 23.25 | 46.50 | 35.00 | 31.00 | 6.05
