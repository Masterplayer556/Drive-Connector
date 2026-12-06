-- Statistik ohne den Erst-Upload: Was schon vor dem ersten Upload über die App in Drive lag (darunter der grosse
-- Umzug Anfang November), zählt nicht als „neu“. Sonst überdeckt dieser eine Tag alle Monate danach.
-- Start = erster Upload-Eintrag im Protokoll (das Protokoll wird nie gelöscht), 3 Stunden früher: der Eintrag
-- entsteht erst, wenn der Upload fertig ist (der erste dauerte 20 Minuten).

create or replace function public.pool_start()
returns timestamptz
language sql
stable
security invoker
set search_path = ''
as $$
  select min(created_at) - interval '3 hours' from public.activity_log where kind = 'upload';
$$;
revoke execute on function public.pool_start() from public, anon;
grant execute on function public.pool_start() to authenticated;

create or replace function public.upload_months(p_months int default 18)
returns table (month date, files bigint, bytes bigint)
language sql
stable
security invoker
set search_path = ''
as $$
  select date_trunc('month', created_time)::date as month, count(*), coalesce(sum(size), 0)::bigint
    from public.items
   where not is_folder and path is not null
     and created_time >= date_trunc('month', now()) - make_interval(months => p_months - 1)
     and created_time >= coalesce(public.pool_start(), '-infinity')
   group by 1
   order by 1;
$$;

create or replace function public.upload_months_media(p_months int default 12)
returns table (month date, files bigint, videos bigint, bytes bigint)
language sql
stable
security invoker
set search_path = ''
as $$
  select date_trunc('month', created_time)::date as month,
         count(*),
         count(*) filter (where mime_type like 'video/%'),
         coalesce(sum(size), 0)::bigint
    from public.items
   where not is_folder and path is not null
     and created_time >= date_trunc('month', now()) - make_interval(months => p_months - 1)
     and created_time >= coalesce(public.pool_start(), '-infinity')
   group by 1
   order by 1;
$$;

-- Zuwachs (Prognose „Voll in“, „Pro Monat“) ebenfalls erst ab dem Start; tracked_days = wie viele der letzten
-- 90 Tage schon zählen, damit der Monatsschnitt am Anfang nicht durch 3 geteilt wird
create or replace function public.pool_stats()
returns jsonb
language sql
stable
security invoker
set search_path = ''
as $$
  with s as (select coalesce(public.pool_start(), '-infinity') as t)
  select jsonb_build_object(
    'files', count(*) filter (where not is_folder),
    'bytes', coalesce(sum(size) filter (where not is_folder), 0),
    'added_30d', coalesce(sum(size) filter (where not is_folder and created_time > now() - interval '30 days' and created_time >= (select t from s)), 0),
    'added_90d', coalesce(sum(size) filter (where not is_folder and created_time > now() - interval '90 days' and created_time >= (select t from s)), 0),
    'tracked_days', (select case when t = '-infinity' then 90 else least(90, greatest(1, extract(epoch from now() - t) / 86400)) end from s),
    'duplicates', (
      select count(*) from (
        select d.md5, array_agg(d.parent_key order by d.parent_key) as keys
          from public.items d
         where d.md5 is not null and not d.is_folder and d.path is not null
         group by d.md5, d.size having count(*) > 1
      ) x
      where not exists (
        select 1 from public.duplicate_ignores y
         where y.md5 = x.md5 and y.owner_id = (select auth.uid()) and y.parent_keys = x.keys
      )
    )
  )
  from public.items
  where path is not null;
$$;
