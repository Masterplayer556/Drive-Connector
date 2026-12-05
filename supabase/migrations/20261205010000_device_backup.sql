-- Gerätesicherung: Einstellungen, die nur auf dem Gerät liegen (Design, Live-Wetter, KI-Schalter, Suchmodus …),
-- zusätzlich hier sichern – eine Zeile pro Geräteart (iphone, ipad, windows …). iOS löscht den App-Speicher,
-- wenn die App vom Home-Bildschirm entfernt wird; nach dem erneuten Hinzufügen holt die App sie zurück
-- (src/lib/deviceBackup.ts).
create table if not exists public.device_backup (
  owner_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  device text not null check (char_length(device) between 1 and 20),
  data jsonb not null default '{}'::jsonb check (jsonb_typeof(data) = 'object' and pg_column_size(data) < 32768),
  updated_at timestamptz not null default now(),
  primary key (owner_id, device)
);
alter table public.device_backup enable row level security;
create policy device_backup_all on public.device_backup
  for all to authenticated
  using (owner_id = (select auth.uid()) and (select public.is_app_owner()))
  with check (owner_id = (select auth.uid()) and (select public.is_app_owner()));
revoke all on public.device_backup from anon;
