-- ============================================================
--  Pennaapp · Migrazione 2026-12-03 — storico prezzi alla data della fattura (D19, risposta 1a)
--  Progetto Supabase: Pennapp (twidnymuuavqkworqcix)
--  Risposta dell'utente del 2026-12-03: "1a" — i prezzi scritti nello storico si calcolano
--  con le regole valide ALLA DATA DELLA FATTURA che ha cambiato il costo, non con quelle
--  del giorno in cui la fattura viene caricata.
--  L'articolo (prezzi correnti, trigger articoli_derivate) resta calcolato con le regole
--  di OGGI: è il prezzo da applicare adesso. Come il modello algoritmo/.
--  Senza fattura di origine (costo scritto a mano, ripiego dopo una cancellazione):
--  regole di oggi, come prima.
--  Limite noto: il database non ha ancora la data di inizio della LEGENDA (21-01-2026,
--  risposta 2): per fatture precedenti il modello lascia i prezzi vuoti, il DB li calcola.
--  Arriva con il passo 8 (regole in tabelle).
--  Si applica in una transazione; se una verifica fallisce, nulla cambia.
-- ============================================================

create or replace function public.articoli_storico()
returns trigger
language plpgsql
set search_path = public
as $$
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

  -- 1a: prezzi con le regole della data della fattura di origine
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

-- Verifiche (dati di prova creati e cancellati qui dentro)
do $$
declare
  t uuid; t2 uuid; a uuid; b uuid; f1 uuid; s record; r record; bloccato boolean;
begin
  insert into public.ristoranti (nome) values ('TEST migrazione 2026-12-03 storico A') returning id into t;
  insert into public.ristoranti (nome) values ('TEST migrazione 2026-12-03 storico B') returning id into t2;
  insert into public.articoli (tenant_id, codice, nome, settore) values (t, 'WINE001', 'Chianti prova', 'V') returning id into a;
  insert into public.articoli (tenant_id, codice, nome, settore) values (t2, 'WINE001', 'Chianti prova B', 'V') returning id into b;

  -- Fattura del 25-11 (prima di D14) caricata oggi
  insert into public.fatture (tenant_id, numero, data_fattura) values (t, 'FT-1125', date '2026-11-25') returning id into f1;
  insert into public.fatture_righe (fattura_id, articolo_id, quantita, prezzo_listino) values (f1, a, 6, 15.50);

  select * into r from public.articoli where id = a;
  assert r.valore_unitario = 15.50 and r.prezzo_glovo = 35.00, 'articolo: prezzi correnti non con le regole di oggi';
  select * into s from public.prezzi_storico where articolo_id = a and fonte_fattura_id = f1;
  assert s.valore_unitario = 15.50, 'storico: costo sbagliato';
  assert s.prezzo_glovo = 34.88 and s.prezzo_osteria = 46.50 and s.ricarico_enoteca = 6.05,
    '1a: storico non calcolato con le regole del 25-11';

  -- Costo scritto a mano (senza fattura): regole di oggi
  update public.articoli set valore_unitario = 15.60 where id = b;
  select * into s from public.prezzi_storico where articolo_id = b order by created_at desc, id desc limit 1;
  assert s.fonte_fattura_id is null and s.prezzo_glovo = 35.50, 'costo manuale: storico non con le regole di oggi';

  -- T10 sul database: locale A su articolo del locale B → errore (nessuna fattura di A per quell'articolo)
  bloccato := false;
  begin perform public.prezzo_da_ultima_fattura(t, b); exception when others then bloccato := true; end;
  assert bloccato, 'T10: nessun errore su articolo di un altro locale';
  assert (select valore_unitario from public.articoli where id = b) = 15.60, 'T10: articolo dell''altro locale modificato';

  delete from public.fatture where tenant_id in (t, t2);
  delete from public.prezzi_storico where tenant_id in (t, t2);
  delete from public.ristoranti where id in (t, t2);
  raise notice 'Migrazione storico alla data della fattura: tutte le verifiche superate';
end $$;
