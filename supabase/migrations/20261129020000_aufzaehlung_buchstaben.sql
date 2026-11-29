-- Aufzählungs-Schutz (Regel 16): zur Aufzählung gehören jetzt auch Zahlen mit ein oder zwei Buchstaben
-- (1a, 3b, 4e …). Ordner, die nur solche Namen haben, werden darum auch geprüft.
-- Gleiche Regel wie isSequenceName in supabase/functions/_shared/aufzaehlung.ts.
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
       and i.name ~* '^[0-9]{1,15}[a-z]{0,2}(\.[^.]*)?$'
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

revoke execute on function public.numbered_folder_files(uuid) from public, anon;
grant execute on function public.numbered_folder_files(uuid) to authenticated, service_role;
