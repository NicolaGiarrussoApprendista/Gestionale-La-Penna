-- ============================================================
--  Pennaapp · Migrazione 2026-12-02 — sicurezza ordini (D16)
--  Progetto Supabase: Pennapp (twidnymuuavqkworqcix)
--  Approvata dall'utente: "Sì, sistemale" (2026-12-02).
--  Problemi (avvisi Supabase):
--   1. v_orders_today: vista SECURITY DEFINER (ERROR). Mostra nome, telefono,
--      email dei clienti e ID Stripe con i permessi di postgres, aggirando le
--      regole "solo staff" di orders/order_items; anon aveva SELECT e scrittura.
--   2. set_updated_at: search_path non fissato (WARN).
--  Al momento della correzione orders aveva 0 righe: nessun dato esposto.
-- ============================================================

-- 1. La vista rispetta le regole di chi la interroga (staff vede, gli altri no)
alter view public.v_orders_today set (security_invoker = true);

-- Solo utenti autenticati, solo lettura (le regole di orders decidono cosa vedono)
revoke all on public.v_orders_today from anon, authenticated;
grant select on public.v_orders_today to authenticated;

-- 2. search_path fisso: now() è in pg_catalog, sempre raggiungibile
alter function public.set_updated_at() set search_path = '';

-- 3. Verifiche: se una fallisce, la migrazione viene annullata
do $$
declare
  v_id public.pizze.id%type; v_prima public.pizze.updated_at%type; v_dopo public.pizze.updated_at%type;
begin
  assert (select 'security_invoker=true' = any(reloptions) from pg_class where oid = 'public.v_orders_today'::regclass),
    'la vista non è security_invoker';
  assert not exists (select 1 from information_schema.role_table_grants
                      where table_schema = 'public' and table_name = 'v_orders_today' and grantee = 'anon'),
    'anon ha ancora permessi sulla vista';
  assert (select array_agg(privilege_type::text) from information_schema.role_table_grants
           where table_schema = 'public' and table_name = 'v_orders_today' and grantee = 'authenticated') = array['SELECT'],
    'authenticated deve avere solo SELECT';
  assert (select proconfig from pg_proc where oid = 'public.set_updated_at()'::regprocedure) = array['search_path=""'],
    'set_updated_at senza search_path';

  -- Il trigger funziona ancora: prova su una pizza, poi annullata (nessun dato cambia)
  select id, updated_at into v_id, v_prima from public.pizze limit 1;
  if v_id is not null then
    begin
      update public.pizze set nome = nome where id = v_id returning updated_at into v_dopo;
      raise exception using errcode = 'P0001', message = 'annulla_prova';
    exception when sqlstate 'P0001' then null;
    end;
    assert v_dopo = now(), 'set_updated_at non aggiorna più updated_at';
    assert (select updated_at from public.pizze where id = v_id) is not distinct from v_prima, 'la prova ha cambiato dati veri';
  end if;
  raise notice 'Sicurezza ordini: tutte le verifiche superate';
end $$;
