-- Rebalancing: wann ein Lauf begonnen hat, den Plan in Aufgaben aufzuteilen. Bricht er dabei ab (Fehler,
-- Zeitlimit), blieb der Plan bisher für immer auf „läuft, noch nicht eingereiht“ stehen. Mit dem Zeitpunkt
-- darf ein späterer Lauf ihn nach 10 Minuten übernehmen.
alter table public.rebalance_plans add column if not exists claimed_at timestamptz;
