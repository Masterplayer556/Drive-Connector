-- „Zuletzt hinzugefügt“ (NeuView): die neusten Fotos und Videos über alle Konten, sortiert nach created_time.
create index if not exists items_recent_idx on public.items (owner_id, created_time desc) where not is_folder and path is not null;
