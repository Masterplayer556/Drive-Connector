-- Startseite: wie viele Duplikate würde die Duplikate-Ansicht aufräumen? Bisher holte die App dafür alle
-- Gruppen samt Fotos (find_duplicates, über 600 kB) und zählte im Browser. Gleiche Regel wie
-- suggestRemoval() in src/lib/duplicates.ts:
--   1. Kopien direkt in einem Ordner „Random“ fallen weg, wenn es das Foto auch ausserhalb gibt
--   2. Von mehreren Kopien im selben Ordner bleibt eine
-- Bewusst behaltene Gruppen (duplicate_ignores) zählen nicht.
create or replace function public.duplicate_removable_count()
returns bigint
language sql
stable
security invoker
set search_path = ''
as $$
  with g as (
    select i.md5, i.size, array_agg(i.parent_key order by i.parent_key) as keys
      from public.items i
     where i.md5 is not null and not i.is_folder and i.path is not null
     group by i.md5, i.size
    having count(*) > 1
  ),
  live as (
    select g.md5, g.size from g
     where not exists (
       select 1 from public.duplicate_ignores x
        where x.md5 = g.md5 and x.owner_id = (select auth.uid()) and x.parent_keys = g.keys
     )
  ),
  m as (
    select i.md5, i.size, i.parent_key,
           coalesce(lower(trim((string_to_array(i.path, '/'))[cardinality(string_to_array(i.path, '/')) - 1])) = 'random', false) as rnd
      from public.items i
      join live l on l.md5 = i.md5 and l.size is not distinct from i.size
     where not i.is_folder and i.path is not null
  ),
  grp as (
    select md5, size, bool_or(not rnd) as outside from m group by md5, size
  ),
  -- Random-Kopien, die wegfallen (nur wenn es das Foto auch ausserhalb gibt)
  random_out as (
    select count(*) as n from m join grp using (md5, size) where grp.outside and m.rnd
  ),
  -- Übrige Kopien pro Ordner: alle bis auf eine
  same_folder as (
    select coalesce(sum(c - 1), 0) as n from (
      select count(*) as c
        from m join grp using (md5, size)
       where not (grp.outside and m.rnd)
       group by m.md5, m.size, m.parent_key
    ) f
  )
  select (select n from random_out) + (select n from same_folder);
$$;
revoke execute on function public.duplicate_removable_count() from public, anon;
grant execute on function public.duplicate_removable_count() to authenticated;
