-- Aufzählungs-Schutz (Regel 16): Fotos ohne reine Zahl dürfen nicht zwischen den nummerierten Fotos
-- eines Ordners stehen. Der Nacht-Job prüft jeden Ordner und benennt solche Fotos mit „Foto_“ vorne um
-- (oder meldet sie nur – Einstellung order_guard).

-- null = 'auto' (nachts umbenennen), 'melden' = nur ins Protokoll schreiben
alter table public.settings
  add column if not exists order_guard text check (order_guard is null or order_guard in ('auto', 'melden'));

-- Alle Fotos aus Ordnern, in denen mindestens ein Foto eine reine Zahl als Namen hat („12.png“, „0080.jpg“).
-- Ordner über alle Konten zusammengeführt (parent_key). Eindeutig sortiert, damit seitenweises Lesen nichts verliert.
-- security invoker: die App sieht über RLS nur ihre eigenen Einträge, der Nacht-Job (service_role) gibt p_owner mit.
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
       and i.name ~ '^[0-9]{1,15}(\.[^.]*)?$'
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
