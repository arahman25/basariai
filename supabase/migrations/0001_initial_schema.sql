# Basari AI — Initial Database Schema (Features 002–006)
# Target: Supabase PostgreSQL (with Auth and Vault enabled)
# Ownership model: Personal user-owned resources (user_id + strict RLS).
# Future workspace/agency features can add nullable workspace_id without breaking rows.

create extension if not exists "pgcrypto";

-- ---------------------------------------------------------------------------
-- 1. Profiles (extends auth.users)
-- ---------------------------------------------------------------------------
create table if not exists public.profiles (
    id uuid primary key references auth.users(id) on delete cascade,
    display_name text not null default '',
    preferred_language text not null default 'en'
        check (preferred_language in ('en', 'ar-msa', 'ar-eg')),
    role text not null default 'user'
        check (role in ('user', 'super_admin')),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

alter table public.profiles enable row level security;

create policy "profiles_select_own"
    on public.profiles for select
    using (auth.uid() = id);

create policy "profiles_update_own"
    on public.profiles for update
    using (auth.uid() = id)
    with check (
        auth.uid() = id
        -- Prevent privilege escalation: users cannot change their own role
        and role = (select role from public.profiles where id = auth.uid())
    );

create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    insert into public.profiles (id, display_name, preferred_language, role)
    values (
        new.id,
        coalesce(new.raw_user_meta_data ->> 'display_name', ''),
        'en',
        'user'
    )
    on conflict (id) do nothing;
    return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
    after insert on auth.users
    for each row execute procedure public.handle_new_user();

-- ---------------------------------------------------------------------------
-- 2. Provider Credentials Metadata (ZERO plaintext secrets stored here)
-- Actual API keys live exclusively in Supabase Vault (vault.secrets).
-- ---------------------------------------------------------------------------
create table if not exists public.provider_credentials (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    provider text not null check (provider in ('openai', 'gemini')),
    vault_secret_id uuid,
    key_last4 text not null default '',
    status text not null default 'revoked'
        check (status in ('valid', 'invalid', 'revoked')),
    validated_at timestamptz,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    unique (user_id, provider)
);

alter table public.provider_credentials enable row level security;

-- Authenticated users may read their own non-secret metadata only.
-- Writes go through the backend service_role alongside Vault updates.
create policy "provider_credentials_select_own"
    on public.provider_credentials for select
    using (auth.uid() = user_id);

-- ---------------------------------------------------------------------------
-- 3. Brand Kits (personal user-owned; extensible to workspaces later)
-- ---------------------------------------------------------------------------
create table if not exists public.brands (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    name text not null check (char_length(name) between 1 and 120),
    description text not null default '',
    target_audience text not null default '',
    tone_of_voice text not null default '',
    preferred_language text not null default 'en'
        check (preferred_language in ('en', 'ar-msa', 'ar-eg')),
    guidance text not null default '',
    visual_style_notes text not null default '',
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index if not exists idx_brands_user_id on public.brands(user_id);

alter table public.brands enable row level security;

create policy "brands_select_own"
    on public.brands for select
    using (auth.uid() = user_id);

create policy "brands_insert_own"
    on public.brands for insert
    with check (auth.uid() = user_id);

create policy "brands_update_own"
    on public.brands for update
    using (auth.uid() = user_id)
    with check (auth.uid() = user_id);

create policy "brands_delete_own"
    on public.brands for delete
    using (auth.uid() = user_id);

-- ---------------------------------------------------------------------------
-- 4. Generations & History
-- ---------------------------------------------------------------------------
create table if not exists public.generations (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    brand_id uuid not null references public.brands(id) on delete cascade,
    platform text not null default 'instagram' check (platform in ('instagram')),
    content_type text not null default 'caption_hashtags'
        check (content_type in ('caption_hashtags')),
    language text not null default 'en'
        check (language in ('en', 'ar-msa', 'ar-eg')),
    tone text not null default '',
    brief text not null check (char_length(brief) between 1 and 4000),
    constraints text not null default '',
    variation_count integer not null default 3
        check (variation_count between 1 and 5),
    provider text not null default 'openai' check (provider in ('openai', 'gemini')),
    model text not null,
    status text not null default 'pending'
        check (status in ('pending', 'processing', 'succeeded', 'failed')),
    output_variations jsonb not null default '[]'::jsonb,
    edited_text text,
    usage_metadata jsonb not null default '{}'::jsonb,
    error_message_safe text,
    idempotency_key text,
    brand_snapshot jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index if not exists idx_generations_user_created
    on public.generations(user_id, created_at desc);
create index if not exists idx_generations_brand_id
    on public.generations(brand_id);
create unique index if not exists idx_generations_user_idempotency
    on public.generations(user_id, idempotency_key)
    where idempotency_key is not null;

alter table public.generations enable row level security;

create policy "generations_select_own"
    on public.generations for select
    using (auth.uid() = user_id);

create policy "generations_insert_own"
    on public.generations for insert
    with check (auth.uid() = user_id);

create policy "generations_update_own"
    on public.generations for update
    using (auth.uid() = user_id)
    with check (auth.uid() = user_id);

create policy "generations_delete_own"
    on public.generations for delete
    using (auth.uid() = user_id);

-- ---------------------------------------------------------------------------
-- 5. Audit Logs (non-secret administrative & destructive action trail)
-- ---------------------------------------------------------------------------
create table if not exists public.audit_logs (
    id uuid primary key default gen_random_uuid(),
    actor_user_id uuid references auth.users(id) on delete set null,
    action text not null,
    resource_type text not null,
    resource_id text,
    metadata jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now()
);

create index if not exists idx_audit_logs_created_at
    on public.audit_logs(created_at desc);

alter table public.audit_logs enable row level security;
-- No direct select/insert policies for regular users; backend service_role writes/reads.

-- ---------------------------------------------------------------------------
-- 6. updated_at trigger helper
-- ---------------------------------------------------------------------------
create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

drop trigger if exists trg_profiles_updated_at on public.profiles;
create trigger trg_profiles_updated_at before update on public.profiles
    for each row execute procedure public.set_updated_at();

drop trigger if exists trg_provider_credentials_updated_at on public.provider_credentials;
create trigger trg_provider_credentials_updated_at before update on public.provider_credentials
    for each row execute procedure public.set_updated_at();

drop trigger if exists trg_brands_updated_at on public.brands;
create trigger trg_brands_updated_at before update on public.brands
    for each row execute procedure public.set_updated_at();

drop trigger if exists trg_generations_updated_at on public.generations;
create trigger trg_generations_updated_at before update on public.generations
    for each row execute procedure public.set_updated_at();

-- ---------------------------------------------------------------------------
-- 7. Supabase Vault RPC helpers (SERVICE ROLE ONLY — never exposed to browser)
-- ---------------------------------------------------------------------------
create or replace function public.basari_upsert_provider_secret(
    p_user_id uuid,
    p_provider text,
    p_secret_value text,
    p_existing_secret_id uuid default null
)
returns uuid
language plpgsql
security definer
set search_path = public, vault
as $$
declare
    v_secret_id uuid;
    v_name text := format('basari:%s:%s', p_provider, p_user_id::text);
begin
    if p_existing_secret_id is not null then
        perform vault.update_secret(
            p_existing_secret_id,
            p_secret_value,
            v_name,
            format('BYOK %s credential', p_provider)
        );
        return p_existing_secret_id;
    end if;

    v_secret_id := vault.create_secret(
        p_secret_value,
        v_name,
        format('BYOK %s credential', p_provider)
    );
    return v_secret_id;
end;
$$;

create or replace function public.basari_get_provider_secret(p_secret_id uuid)
returns text
language sql
security definer
set search_path = public, vault
as $$
    select decrypted_secret
    from vault.decrypted_secrets
    where id = p_secret_id
    limit 1;
$$;

create or replace function public.basari_delete_provider_secret(p_secret_id uuid)
returns void
language plpgsql
security definer
set search_path = public, vault
as $$
begin
    delete from vault.secrets where id = p_secret_id;
end;
$$;

revoke all on function public.basari_upsert_provider_secret(uuid, text, text, uuid) from public, anon, authenticated;
revoke all on function public.basari_get_provider_secret(uuid) from public, anon, authenticated;
revoke all on function public.basari_delete_provider_secret(uuid) from public, anon, authenticated;

grant execute on function public.basari_upsert_provider_secret(uuid, text, text, uuid) to service_role;
grant execute on function public.basari_get_provider_secret(uuid) to service_role;
grant execute on function public.basari_delete_provider_secret(uuid) to service_role;

-- ---------------------------------------------------------------------------
-- 8. Super Admin aggregate analytics RPC (SERVICE ROLE ONLY; zero PII/secrets)
-- ---------------------------------------------------------------------------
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
