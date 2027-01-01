-- Basari AI — Upgrade Migration 0002: Add OpenAI as default BYOK provider
-- Run this ONCE in Supabase SQL Editor if you already executed 0001_initial_schema.sql.
-- Safe and idempotent to re-run.

alter table public.provider_credentials
    drop constraint if exists provider_credentials_provider_check;
alter table public.provider_credentials
    add constraint provider_credentials_provider_check
    check (provider in ('openai', 'gemini'));

alter table public.generations
    drop constraint if exists generations_provider_check;
alter table public.generations
    add constraint generations_provider_check
    check (provider in ('openai', 'gemini'));
alter table public.generations
    alter column provider set default 'openai';

create or replace function public.basari_admin_analytics()
returns jsonb
language sql
security definer
set search_path = public
as $$
    select jsonb_build_object(
        'total_users', (select count(*) from public.profiles),
        'total_brands', (select count(*) from public.brands),
        'active_credentials', (select count(*) from public.provider_credentials where status = 'valid'),
        'total_generations', (select count(*) from public.generations),
        'succeeded_generations', (select count(*) from public.generations where status = 'succeeded'),
        'failed_generations', (select count(*) from public.generations where status = 'failed'),
        'generations_by_provider', coalesce(
            (select jsonb_object_agg(provider, cnt)
             from (select provider, count(*) as cnt from public.generations group by provider) p),
            '{}'::jsonb
        ),
        'generations_by_model', coalesce(
            (select jsonb_object_agg(model, cnt)
             from (select model, count(*) as cnt from public.generations group by model) m),
            '{}'::jsonb
        ),
        'generations_by_language', coalesce(
            (select jsonb_object_agg(language, cnt)
             from (select language, count(*) as cnt from public.generations group by language) l),
            '{}'::jsonb
        )
    );
$$;

revoke all on function public.basari_admin_analytics() from public, anon, authenticated;
grant execute on function public.basari_admin_analytics() to service_role;
