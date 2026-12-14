-- Ordner, die es im selben Konto unter demselben Pfad mehrfach gibt (z. B. vom Rebalancing am 3.11., bevor
-- 52fd441 doppeltes Anlegen verhinderte). In Google Drive sieht man dann mehrere gleichnamige Ordner,
-- die Fotos sind darauf verteilt. Die App führt sie auf Knopfdruck zusammen (src/lib/folderMerge.ts).
-- Pro Gruppe: der Ordner mit dem meisten Inhalt zuerst (der bleibt).
create or replace function public.duplicate_folders()
returns table (account_id uuid, path text, drive_ids text[])
language sql
stable
security invoker
set search_path = ''
as $$
  with f as (
    select i.account_id, i.path, i.drive_id, i.created_time,
           (select count(*) from public.items c where c.account_id = i.account_id and c.parent_drive_id = i.drive_id) as kids
      from public.items i
     where i.is_folder and i.path is not null
  )
  select f.account_id, min(f.path) as path, array_agg(f.drive_id order by f.kids desc, f.created_time nulls last) as drive_ids
    from f
   group by f.account_id, lower(f.path)
  having count(*) > 1;
$$;
revoke execute on function public.duplicate_folders() from public, anon;
grant execute on function public.duplicate_folders() to authenticated;
