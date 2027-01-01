-- Basari AI — Migration 0003: Explicit service_role grants for newer Supabase projects
-- Safe and idempotent to re-run.

grant usage on schema public to service_role;
grant select, insert, update, delete on table public.profiles to service_role;
grant select, insert, update, delete on table public.provider_credentials to service_role;
grant select, insert, update, delete on table public.brands to service_role;
grant select, insert, update, delete on table public.generations to service_role;
grant select, insert, update, delete on table public.audit_logs to service_role;

-- Authenticated users also rely on RLS policies (no direct writes to provider_credentials or audit_logs)
grant usage on schema public to authenticated;
grant select, update on table public.profiles to authenticated;
grant select on table public.provider_credentials to authenticated;
grant select, insert, update, delete on table public.brands to authenticated;
grant select, insert, update, delete on table public.generations to authenticated;
