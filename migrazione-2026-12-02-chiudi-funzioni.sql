-- ============================================================
--  Pennaapp · Migrazione 2026-12-02 — chiudere 3 funzioni SECURITY DEFINER (D17)
--  Progetto Supabase: Pennapp (twidnymuuavqkworqcix)
--  Approvata dall'utente: "Sì, chiudile" (2026-12-02).
--  - handle_new_user: trigger su auth.users → nessuno deve chiamarla via API.
--  - rls_auto_enable: event trigger → nessuno deve chiamarla via API.
--  - is_staff: usata dalle policy "authenticated" di bookings e restaurant_settings
--    → resta eseguibile da authenticated (necessario), tolta ad anon e PUBLIC.
--  Il permesso EXECUTE su una funzione trigger si verifica solo a CREATE TRIGGER:
--  togliendolo, i trigger continuano a scattare.
--  Restano aperte, perché servono al sito senza login: staff_exists,
--  get_public_config, get_availability, create_public_booking.
-- ============================================================

revoke execute on function public.handle_new_user() from public, anon, authenticated;
revoke execute on function public.rls_auto_enable() from public, anon, authenticated;
revoke execute on function public.is_staff() from public, anon;
grant execute on function public.is_staff() to authenticated;

do $$
declare
  v_staff uuid; v_ok boolean; n_staff integer; n_tutte integer; bloccato boolean;
begin
  -- Permessi
  assert not has_function_privilege('anon', 'public.handle_new_user()', 'execute'), 'anon esegue handle_new_user';
  assert not has_function_privilege('authenticated', 'public.handle_new_user()', 'execute'), 'authenticated esegue handle_new_user';
  assert not has_function_privilege('anon', 'public.rls_auto_enable()', 'execute'), 'anon esegue rls_auto_enable';
  assert not has_function_privilege('authenticated', 'public.rls_auto_enable()', 'execute'), 'authenticated esegue rls_auto_enable';
  assert not has_function_privilege('anon', 'public.is_staff()', 'execute'), 'anon esegue is_staff';
  assert has_function_privilege('authenticated', 'public.is_staff()', 'execute'), 'authenticated ha perso is_staff';
  -- Il sito senza login continua a funzionare
  assert has_function_privilege('anon', 'public.staff_exists()', 'execute'), 'staff_exists chiusa per errore';
  assert has_function_privilege('anon', 'public.get_public_config()', 'execute'), 'get_public_config chiusa per errore';
  assert has_function_privilege('anon', 'public.get_availability(date)', 'execute'), 'get_availability chiusa per errore';

  -- Prova come utente dello staff: vede ancora tutte le prenotazioni
  select count(*) into n_tutte from public.bookings;
  select id into v_staff from public.profiles limit 1;
  if v_staff is not null then
    perform set_config('request.jwt.claims', json_build_object('sub', v_staff::text, 'role', 'authenticated')::text, true);
    set local role authenticated;
    select public.is_staff() into v_ok;
    select count(*) into n_staff from public.bookings;
    reset role;
    assert v_ok, 'lo staff non risulta più staff';
    assert n_staff = n_tutte, 'lo staff non vede più tutte le prenotazioni';
  end if;

  -- Prova come visitatore anonimo
  perform set_config('request.jwt.claims', json_build_object('role', 'anon')::text, true);
  set local role anon;
  perform public.get_public_config();
  perform public.staff_exists();
  bloccato := false;
  begin perform public.is_staff(); exception when insufficient_privilege then bloccato := true; end;
  reset role;
  assert bloccato, 'anon può ancora chiamare is_staff';

  raise notice 'Chiusura funzioni: tutte le verifiche superate';
end $$;
