-- Aufzählung und Zahlenschutz: höchstens 9 Ziffern. Längere Namen sind Zeitstempel (z. B. „1701432000000.jpg“
-- aus Browser- oder Chat-Downloads) – mit 15 Ziffern galten sie als Teil der Aufzählung, die nächste Nummer
-- im Ordner wurde 1701432000001 und alles mit einer Ziffer am Anfang stand „dazwischen“.
-- Gleiche Regel wie pureNumber (src/lib/naming.ts) und isSequenceName (supabase/functions/_shared/aufzaehlung.ts).
create or replace function public.pure_number(p_name text)
returns numeric
language sql
immutable
set search_path = ''
as $$
  select case
    when regexp_replace(p_name, '\.[^.]*$', '') ~ '^[0-9]{1,9}$'
      then regexp_replace(p_name, '\.[^.]*$', '')::numeric
  end;
$$;

create or replace function public.numbered_folder_files(p_owner uuid default null)
returns table (account_id uuid, drive_id text, name text, parent_key text, path text, description text)
language sql
stable
security invoker
set search_path = ''
as $$
  with keys as (
    select distinct i.parent_key
      from public.items i
     where not i.is_folder
       and i.path is not null
       and i.name ~* '^[0-9]{1,9}[a-z]{0,2}(\.[^.]*)?$'
       and (p_owner is null or i.owner_id = p_owner)
  )
  select i.account_id, i.drive_id, i.name, i.parent_key, i.path, i.description
    from public.items i
    join keys k on k.parent_key = i.parent_key
   where not i.is_folder
     and i.path is not null
     and (p_owner is null or i.owner_id = p_owner)
   order by i.parent_key, i.account_id, i.drive_id;
$$;
