"""Persistence & Vault adapter protocol with Supabase and InMemory implementations."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Protocol
from uuid import uuid4

import httpx

from app.config import Settings
from app.domain.exceptions import NotFoundError, ProviderError
from app.domain.models import (
    AdminAnalyticsOut,
    AIProvider,
    BrandCreate,
    BrandOut,
    BrandUpdate,
    CredentialStatus,
    CredentialStatusOut,
    GenerationOut,
    GenerationStatus,
    GenerationUpdate,
    Language,
    ProfileOut,
    ProfileUpdate,
    UserRole,
)


def _utcnow() -> datetime:
    return datetime.now(UTC)


class AppRepository(Protocol):
    """Tenant-scoped persistence and Vault secret storage interface."""

    def get_or_create_profile(self, user_id: str) -> ProfileOut: ...
    def update_profile(self, user_id: str, payload: ProfileUpdate) -> ProfileOut: ...

    def get_credential_status(
        self, user_id: str, provider: str = "openai"
    ) -> CredentialStatusOut: ...
    def save_credential(
        self,
        user_id: str,
        api_key: str,
        status: CredentialStatus,
        provider: str = "openai",
    ) -> CredentialStatusOut: ...
    def get_decrypted_credential(self, user_id: str, provider: str = "openai") -> str | None: ...
    def revoke_credential(self, user_id: str, provider: str = "openai") -> CredentialStatusOut: ...

    def list_brands(self, user_id: str) -> list[BrandOut]: ...
    def get_brand(self, user_id: str, brand_id: str) -> BrandOut: ...
    def create_brand(self, user_id: str, payload: BrandCreate) -> BrandOut: ...
    def update_brand(self, user_id: str, brand_id: str, payload: BrandUpdate) -> BrandOut: ...
    def delete_brand(self, user_id: str, brand_id: str) -> None: ...

    def find_generation_by_idempotency_key(
        self, user_id: str, idempotency_key: str
    ) -> GenerationOut | None: ...
    def create_generation(self, user_id: str, data: dict[str, Any]) -> GenerationOut: ...
    def finalize_generation(
        self, user_id: str, generation_id: str, data: dict[str, Any]
    ) -> GenerationOut: ...
    def get_generation(self, user_id: str, generation_id: str) -> GenerationOut: ...
    def list_generations(
        self,
        user_id: str,
        *,
        brand_id: str | None = None,
        status: GenerationStatus | None = None,
        query: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[GenerationOut], int]: ...
    def update_generation(
        self, user_id: str, generation_id: str, payload: GenerationUpdate
    ) -> GenerationOut: ...
    def delete_generation(self, user_id: str, generation_id: str) -> None: ...

    def write_audit_log(
        self,
        actor_user_id: str,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None: ...
    def get_admin_analytics(self) -> AdminAnalyticsOut: ...


class InMemoryRepository:
    """In-memory repository enforcing strict user_id tenant isolation for dev/tests."""

    def __init__(self) -> None:
        self._profiles: dict[str, ProfileOut] = {}
        self._credentials: dict[tuple[str, str], dict[str, Any]] = {}
        self._vault: dict[str, str] = {}
        self._brands: dict[str, BrandOut] = {}
        self._generations: dict[str, GenerationOut] = {}
        self._audit_logs: list[dict[str, Any]] = []

    def set_role(self, user_id: str, role: UserRole) -> ProfileOut:
        profile = self.get_or_create_profile(user_id)
        updated = profile.model_copy(update={"role": role, "updated_at": _utcnow()})
        self._profiles[user_id] = updated
        return updated

    def get_or_create_profile(self, user_id: str) -> ProfileOut:
        existing = self._profiles.get(user_id)
        if existing is not None:
            return existing
        now = _utcnow()
        profile = ProfileOut(
            id=user_id,
            display_name="",
            preferred_language=Language.EN,
            role=UserRole.USER,
            created_at=now,
            updated_at=now,
        )
        self._profiles[user_id] = profile
        return profile

    def update_profile(self, user_id: str, payload: ProfileUpdate) -> ProfileOut:
        profile = self.get_or_create_profile(user_id)
        updates: dict[str, Any] = {"updated_at": _utcnow()}
        if payload.display_name is not None:
            updates["display_name"] = payload.display_name.strip()
        if payload.preferred_language is not None:
            updates["preferred_language"] = payload.preferred_language
        updated = profile.model_copy(update=updates)
        self._profiles[user_id] = updated
        return updated

    def get_credential_status(self, user_id: str, provider: str = "openai") -> CredentialStatusOut:
        row = self._credentials.get((user_id, provider))
        if row is None or row["status"] == CredentialStatus.REVOKED:
            return CredentialStatusOut(
                provider=AIProvider(provider),
                configured=False,
                key_last4="",
                status=CredentialStatus.REVOKED,
                validated_at=row["validated_at"] if row else None,
            )
        return CredentialStatusOut(
            provider=AIProvider(provider),
            configured=True,
            key_last4=str(row["key_last4"]),
            status=row["status"],
            validated_at=row["validated_at"],
        )

    def save_credential(
        self,
        user_id: str,
        api_key: str,
        status: CredentialStatus,
        provider: str = "openai",
    ) -> CredentialStatusOut:
        existing = self._credentials.get((user_id, provider))
        secret_id = (
            str(existing["vault_secret_id"])
            if existing and existing.get("vault_secret_id")
            else str(uuid4())
        )
        self._vault[secret_id] = api_key
        now = _utcnow()
        row = {
            "vault_secret_id": secret_id,
            "key_last4": api_key[-4:],
            "status": status,
            "validated_at": now,
        }
        self._credentials[(user_id, provider)] = row
        return CredentialStatusOut(
            provider=AIProvider(provider),
            configured=status != CredentialStatus.REVOKED,
            key_last4=str(row["key_last4"]),
            status=status,
            validated_at=now,
        )

    def get_decrypted_credential(self, user_id: str, provider: str = "openai") -> str | None:
        row = self._credentials.get((user_id, provider))
        if row is None or row["status"] != CredentialStatus.VALID:
            return None
        secret_id = row.get("vault_secret_id")
        if not isinstance(secret_id, str):
            return None
        return self._vault.get(secret_id)

    def revoke_credential(self, user_id: str, provider: str = "openai") -> CredentialStatusOut:
        row = self._credentials.get((user_id, provider))
        if row is not None:
            secret_id = row.get("vault_secret_id")
            if isinstance(secret_id, str):
                self._vault.pop(secret_id, None)
            row["vault_secret_id"] = None
            row["key_last4"] = ""
            row["status"] = CredentialStatus.REVOKED
            row["validated_at"] = None
        return CredentialStatusOut(
            provider=AIProvider(provider),
            configured=False,
            key_last4="",
            status=CredentialStatus.REVOKED,
            validated_at=None,
        )

    def list_brands(self, user_id: str) -> list[BrandOut]:
        items = [b for b in self._brands.values() if b.user_id == user_id]
        items.sort(key=lambda b: b.created_at, reverse=True)
        return items

    def get_brand(self, user_id: str, brand_id: str) -> BrandOut:
        brand = self._brands.get(brand_id)
        if brand is None or brand.user_id != user_id:
            raise NotFoundError("Brand not found.")
        return brand

    def create_brand(self, user_id: str, payload: BrandCreate) -> BrandOut:
        now = _utcnow()
        brand = BrandOut(
            id=str(uuid4()),
            user_id=user_id,
            name=payload.name.strip(),
            description=payload.description.strip(),
            target_audience=payload.target_audience.strip(),
            tone_of_voice=payload.tone_of_voice.strip(),
            preferred_language=payload.preferred_language,
            guidance=payload.guidance.strip(),
            visual_style_notes=payload.visual_style_notes.strip(),
            created_at=now,
            updated_at=now,
        )
        self._brands[brand.id] = brand
        return brand

    def update_brand(self, user_id: str, brand_id: str, payload: BrandUpdate) -> BrandOut:
        brand = self.get_brand(user_id, brand_id)
        updates: dict[str, Any] = {"updated_at": _utcnow()}
        for field_name in (
            "name",
            "description",
            "target_audience",
            "tone_of_voice",
            "guidance",
            "visual_style_notes",
        ):
            value = getattr(payload, field_name)
            if value is not None:
                updates[field_name] = value.strip()
        if payload.preferred_language is not None:
            updates["preferred_language"] = payload.preferred_language
        updated = brand.model_copy(update=updates)
        self._brands[brand_id] = updated
        return updated

    def delete_brand(self, user_id: str, brand_id: str) -> None:
        self.get_brand(user_id, brand_id)
        del self._brands[brand_id]
        to_delete = [
            gid
            for gid, gen in self._generations.items()
            if gen.user_id == user_id and gen.brand_id == brand_id
        ]
        for gid in to_delete:
            del self._generations[gid]

    def find_generation_by_idempotency_key(
        self, user_id: str, idempotency_key: str
    ) -> GenerationOut | None:
        for gen in self._generations.values():
            if gen.user_id == user_id and gen.idempotency_key == idempotency_key:
                return gen
        return None

    def create_generation(self, user_id: str, data: dict[str, Any]) -> GenerationOut:
        now = _utcnow()
        record = {
            **data,
            "id": str(uuid4()),
            "user_id": user_id,
            "created_at": now,
            "updated_at": now,
        }
        gen = GenerationOut.model_validate(record)
        self._generations[gen.id] = gen
        return gen

    def finalize_generation(
        self, user_id: str, generation_id: str, data: dict[str, Any]
    ) -> GenerationOut:
        gen = self.get_generation(user_id, generation_id)
        merged = {**gen.model_dump(), **data, "updated_at": _utcnow()}
        updated = GenerationOut.model_validate(merged)
        self._generations[generation_id] = updated
        return updated

    def get_generation(self, user_id: str, generation_id: str) -> GenerationOut:
        gen = self._generations.get(generation_id)
        if gen is None or gen.user_id != user_id:
            raise NotFoundError("Generation not found.")
        return gen

    def list_generations(
        self,
        user_id: str,
        *,
        brand_id: str | None = None,
        status: GenerationStatus | None = None,
        query: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[GenerationOut], int]:
        items = [g for g in self._generations.values() if g.user_id == user_id]
        if brand_id:
            items = [g for g in items if g.brand_id == brand_id]
        if status is not None:
            items = [g for g in items if g.status == status]
        if query:
            needle = query.lower().strip()
            items = [
                g
                for g in items
                if needle in g.brief.lower()
                or needle in (g.edited_text or "").lower()
                or any(needle in v.caption.lower() for v in g.output_variations)
            ]
        items.sort(key=lambda g: g.created_at, reverse=True)
        total = len(items)
        return items[offset : offset + limit], total

    def update_generation(
        self, user_id: str, generation_id: str, payload: GenerationUpdate
    ) -> GenerationOut:
        gen = self.get_generation(user_id, generation_id)
        updated = gen.model_copy(
            update={"edited_text": payload.edited_text, "updated_at": _utcnow()}
        )
        self._generations[generation_id] = updated
        return updated

    def delete_generation(self, user_id: str, generation_id: str) -> None:
        self.get_generation(user_id, generation_id)
        del self._generations[generation_id]

    def write_audit_log(
        self,
        actor_user_id: str,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self._audit_logs.append(
            {
                "id": str(uuid4()),
                "actor_user_id": actor_user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "metadata": metadata or {},
                "created_at": _utcnow().isoformat(),
            }
        )

    def get_admin_analytics(self) -> AdminAnalyticsOut:
        all_gens = list(self._generations.values())
        total_gens = len(all_gens)
        succeeded = sum(1 for g in all_gens if g.status == GenerationStatus.SUCCEEDED)
        failed = sum(1 for g in all_gens if g.status == GenerationStatus.FAILED)
        by_provider: dict[str, int] = {}
        by_model: dict[str, int] = {}
        by_lang: dict[str, int] = {}
        for g in all_gens:
            prov_key = g.provider.value
            by_provider[prov_key] = by_provider.get(prov_key, 0) + 1
            by_model[g.model] = by_model.get(g.model, 0) + 1
            lang_key = g.language.value
            by_lang[lang_key] = by_lang.get(lang_key, 0) + 1
        active_creds = sum(
            1 for c in self._credentials.values() if c["status"] == CredentialStatus.VALID
        )
        rate = round((succeeded / total_gens) * 100.0, 2) if total_gens > 0 else 0.0
        return AdminAnalyticsOut(
            total_users=len(self._profiles),
            total_brands=len(self._brands),
            active_credentials=active_creds,
            total_generations=total_gens,
            succeeded_generations=succeeded,
            failed_generations=failed,
            success_rate=rate,
            generations_by_provider=by_provider,
            generations_by_model=by_model,
            generations_by_language=by_lang,
        )


class SupabaseRepository:
    """Server-side Supabase PostgREST + Vault RPC adapter (uses service_role key)."""

    def __init__(self, settings: Settings) -> None:
        self._rest_url = f"{settings.supabase_url}/rest/v1"
        self._key = settings.supabase_service_role_key
        self._timeout = httpx.Timeout(15.0)

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = {
            "apikey": self._key,
            "Content-Type": "application/json",
        }
        # New opaque sb_secret_ keys MUST NOT be sent as Authorization: Bearer (returns 401).
        # Legacy JWT service_role keys (eyJ...) still require Authorization: Bearer.
        if not self._key.startswith("sb_secret_"):
            headers["Authorization"] = f"Bearer {self._key}"
        if extra:
            headers.update(extra)
        return headers

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, str] | None = None,
        json_body: Any = None,
        extra_headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        try:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.request(
                    method,
                    f"{self._rest_url}{path}",
                    headers=self._headers(extra_headers),
                    params=params,
                    json=json_body,
                )
        except httpx.HTTPError as exc:
            raise ProviderError("Database service is temporarily unavailable.") from exc
        if response.status_code >= 400:
            raise ProviderError("Database request failed.")
        return response

    def _get_credential_row(self, user_id: str, provider: str) -> dict[str, Any] | None:
        res = self._request(
            "GET",
            "/provider_credentials",
            params={
                "user_id": f"eq.{user_id}",
                "provider": f"eq.{provider}",
                "select": "id,vault_secret_id,key_last4,status,validated_at",
                "limit": "1",
            },
        )
        rows: list[dict[str, Any]] = res.json()
        return rows[0] if rows else None

    def get_or_create_profile(self, user_id: str) -> ProfileOut:
        res = self._request(
            "GET",
            "/profiles",
            params={"id": f"eq.{user_id}", "select": "*", "limit": "1"},
        )
        rows: list[dict[str, Any]] = res.json()
        if rows:
            return ProfileOut.model_validate(rows[0])
        created = self._request(
            "POST",
            "/profiles",
            json_body={
                "id": user_id,
                "display_name": "",
                "preferred_language": "en",
                "role": "user",
            },
            extra_headers={"Prefer": "return=representation"},
        )
        return ProfileOut.model_validate(created.json()[0])

    def update_profile(self, user_id: str, payload: ProfileUpdate) -> ProfileOut:
        self.get_or_create_profile(user_id)
        body: dict[str, Any] = {}
        if payload.display_name is not None:
            body["display_name"] = payload.display_name.strip()
        if payload.preferred_language is not None:
            body["preferred_language"] = payload.preferred_language.value
        if not body:
            return self.get_or_create_profile(user_id)
        res = self._request(
            "PATCH",
            "/profiles",
            params={"id": f"eq.{user_id}"},
            json_body=body,
            extra_headers={"Prefer": "return=representation"},
        )
        rows: list[dict[str, Any]] = res.json()
        return ProfileOut.model_validate(rows[0])

    def get_credential_status(self, user_id: str, provider: str = "openai") -> CredentialStatusOut:
        row = self._get_credential_row(user_id, provider)
        if row is None or row.get("status") == CredentialStatus.REVOKED.value:
            return CredentialStatusOut(
                provider=AIProvider(provider),
                configured=False,
                key_last4="",
                status=CredentialStatus.REVOKED,
                validated_at=None,
            )
        return CredentialStatusOut(
            provider=AIProvider(provider),
            configured=True,
            key_last4=str(row.get("key_last4", "")),
            status=CredentialStatus(row["status"]),
            validated_at=row.get("validated_at"),
        )

    def save_credential(
        self,
        user_id: str,
        api_key: str,
        status: CredentialStatus,
        provider: str = "openai",
    ) -> CredentialStatusOut:
        existing = self._get_credential_row(user_id, provider)
        existing_secret_id = existing.get("vault_secret_id") if existing else None
        rpc_res = self._request(
            "POST",
            "/rpc/basari_upsert_provider_secret",
            json_body={
                "p_user_id": user_id,
                "p_provider": provider,
                "p_secret_value": api_key,
                "p_existing_secret_id": existing_secret_id,
            },
        )
        secret_id: str = rpc_res.json()
        now_iso = _utcnow().isoformat()
        payload = {
            "user_id": user_id,
            "provider": provider,
            "vault_secret_id": secret_id,
            "key_last4": api_key[-4:],
            "status": status.value,
            "validated_at": now_iso,
        }
        self._request(
            "POST",
            "/provider_credentials",
            params={"on_conflict": "user_id,provider"},
            json_body=payload,
            extra_headers={"Prefer": "resolution=merge-duplicates,return=representation"},
        )
        return CredentialStatusOut(
            provider=AIProvider(provider),
            configured=status != CredentialStatus.REVOKED,
            key_last4=api_key[-4:],
            status=status,
            validated_at=datetime.fromisoformat(now_iso),
        )

    def get_decrypted_credential(self, user_id: str, provider: str = "openai") -> str | None:
        row = self._get_credential_row(user_id, provider)
        if row is None or row.get("status") != CredentialStatus.VALID.value:
            return None
        secret_id = row.get("vault_secret_id")
        if not secret_id:
            return None
        res = self._request(
            "POST",
            "/rpc/basari_get_provider_secret",
            json_body={"p_secret_id": secret_id},
        )
        value: Any = res.json()
        return value if isinstance(value, str) and value else None

    def revoke_credential(self, user_id: str, provider: str = "openai") -> CredentialStatusOut:
        row = self._get_credential_row(user_id, provider)
        if row is not None:
            secret_id = row.get("vault_secret_id")
            if secret_id:
                self._request(
                    "POST",
                    "/rpc/basari_delete_provider_secret",
                    json_body={"p_secret_id": secret_id},
                )
            self._request(
                "PATCH",
                "/provider_credentials",
                params={"user_id": f"eq.{user_id}", "provider": f"eq.{provider}"},
                json_body={
                    "vault_secret_id": None,
                    "key_last4": "",
                    "status": CredentialStatus.REVOKED.value,
                    "validated_at": None,
                },
            )
        return CredentialStatusOut(
            provider=AIProvider(provider),
            configured=False,
            key_last4="",
            status=CredentialStatus.REVOKED,
            validated_at=None,
        )

    def list_brands(self, user_id: str) -> list[BrandOut]:
        res = self._request(
            "GET",
            "/brands",
            params={"user_id": f"eq.{user_id}", "select": "*", "order": "created_at.desc"},
        )
        return [BrandOut.model_validate(row) for row in res.json()]

    def get_brand(self, user_id: str, brand_id: str) -> BrandOut:
        res = self._request(
            "GET",
            "/brands",
            params={
                "id": f"eq.{brand_id}",
                "user_id": f"eq.{user_id}",
                "select": "*",
                "limit": "1",
            },
        )
        rows: list[dict[str, Any]] = res.json()
        if not rows:
            raise NotFoundError("Brand not found.")
        return BrandOut.model_validate(rows[0])

    def create_brand(self, user_id: str, payload: BrandCreate) -> BrandOut:
        res = self._request(
            "POST",
            "/brands",
            json_body={
                "user_id": user_id,
                "name": payload.name.strip(),
                "description": payload.description.strip(),
                "target_audience": payload.target_audience.strip(),
                "tone_of_voice": payload.tone_of_voice.strip(),
                "preferred_language": payload.preferred_language.value,
                "guidance": payload.guidance.strip(),
                "visual_style_notes": payload.visual_style_notes.strip(),
            },
            extra_headers={"Prefer": "return=representation"},
        )
        return BrandOut.model_validate(res.json()[0])

    def update_brand(self, user_id: str, brand_id: str, payload: BrandUpdate) -> BrandOut:
        self.get_brand(user_id, brand_id)
        body: dict[str, Any] = {}
        for field_name in (
            "name",
            "description",
            "target_audience",
            "tone_of_voice",
            "guidance",
            "visual_style_notes",
        ):
            value = getattr(payload, field_name)
            if value is not None:
                body[field_name] = value.strip()
        if payload.preferred_language is not None:
            body["preferred_language"] = payload.preferred_language.value
        if not body:
            return self.get_brand(user_id, brand_id)
        res = self._request(
            "PATCH",
            "/brands",
            params={"id": f"eq.{brand_id}", "user_id": f"eq.{user_id}"},
            json_body=body,
            extra_headers={"Prefer": "return=representation"},
        )
        return BrandOut.model_validate(res.json()[0])

    def delete_brand(self, user_id: str, brand_id: str) -> None:
        self.get_brand(user_id, brand_id)
        self._request(
            "DELETE",
            "/brands",
            params={"id": f"eq.{brand_id}", "user_id": f"eq.{user_id}"},
        )

    def find_generation_by_idempotency_key(
        self, user_id: str, idempotency_key: str
    ) -> GenerationOut | None:
        res = self._request(
            "GET",
            "/generations",
            params={
                "user_id": f"eq.{user_id}",
                "idempotency_key": f"eq.{idempotency_key}",
                "select": "*",
                "limit": "1",
            },
        )
        rows: list[dict[str, Any]] = res.json()
        return GenerationOut.model_validate(rows[0]) if rows else None

    def create_generation(self, user_id: str, data: dict[str, Any]) -> GenerationOut:
        res = self._request(
            "POST",
            "/generations",
            json_body={**data, "user_id": user_id},
            extra_headers={"Prefer": "return=representation"},
        )
        return GenerationOut.model_validate(res.json()[0])

    def finalize_generation(
        self, user_id: str, generation_id: str, data: dict[str, Any]
    ) -> GenerationOut:
        res = self._request(
            "PATCH",
            "/generations",
            params={"id": f"eq.{generation_id}", "user_id": f"eq.{user_id}"},
            json_body=data,
            extra_headers={"Prefer": "return=representation"},
        )
        rows: list[dict[str, Any]] = res.json()
        if not rows:
            raise NotFoundError("Generation not found.")
        return GenerationOut.model_validate(rows[0])

    def get_generation(self, user_id: str, generation_id: str) -> GenerationOut:
        res = self._request(
            "GET",
            "/generations",
            params={
                "id": f"eq.{generation_id}",
                "user_id": f"eq.{user_id}",
                "select": "*",
                "limit": "1",
            },
        )
        rows: list[dict[str, Any]] = res.json()
        if not rows:
            raise NotFoundError("Generation not found.")
        return GenerationOut.model_validate(rows[0])

    def list_generations(
        self,
        user_id: str,
        *,
        brand_id: str | None = None,
        status: GenerationStatus | None = None,
        query: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[GenerationOut], int]:
        params: dict[str, str] = {
            "user_id": f"eq.{user_id}",
            "select": "*",
            "order": "created_at.desc",
            "limit": str(limit),
            "offset": str(offset),
        }
        if brand_id:
            params["brand_id"] = f"eq.{brand_id}"
        if status is not None:
            params["status"] = f"eq.{status.value}"
        if query:
            safe_q = query.replace("*", "").replace(",", " ").strip()
            if safe_q:
                params["or"] = f"(brief.ilike.*{safe_q}*,edited_text.ilike.*{safe_q}*)"
        res = self._request(
            "GET",
            "/generations",
            params=params,
            extra_headers={"Prefer": "count=exact"},
        )
        content_range = res.headers.get("content-range", "")
        total = (
            int(content_range.split("/")[-1])
            if "/" in content_range and content_range.split("/")[-1].isdigit()
            else len(res.json())
        )
        items = [GenerationOut.model_validate(row) for row in res.json()]
        return items, total

    def update_generation(
        self, user_id: str, generation_id: str, payload: GenerationUpdate
    ) -> GenerationOut:
        self.get_generation(user_id, generation_id)
        res = self._request(
            "PATCH",
            "/generations",
            params={"id": f"eq.{generation_id}", "user_id": f"eq.{user_id}"},
            json_body={"edited_text": payload.edited_text},
            extra_headers={"Prefer": "return=representation"},
        )
        return GenerationOut.model_validate(res.json()[0])

    def delete_generation(self, user_id: str, generation_id: str) -> None:
        self.get_generation(user_id, generation_id)
        self._request(
            "DELETE",
            "/generations",
            params={"id": f"eq.{generation_id}", "user_id": f"eq.{user_id}"},
        )

    def write_audit_log(
        self,
        actor_user_id: str,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self._request(
            "POST",
            "/audit_logs",
            json_body={
                "actor_user_id": actor_user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "metadata": metadata or {},
            },
        )

    def get_admin_analytics(self) -> AdminAnalyticsOut:
        res = self._request("POST", "/rpc/basari_admin_analytics", json_body={})
        raw: dict[str, Any] = res.json()
        total = int(raw.get("total_generations", 0))
        succeeded = int(raw.get("succeeded_generations", 0))
        rate = round((succeeded / total) * 100.0, 2) if total > 0 else 0.0
        return AdminAnalyticsOut(
            total_users=int(raw.get("total_users", 0)),
            total_brands=int(raw.get("total_brands", 0)),
            active_credentials=int(raw.get("active_credentials", 0)),
            total_generations=total,
            succeeded_generations=succeeded,
            failed_generations=int(raw.get("failed_generations", 0)),
            success_rate=rate,
            generations_by_provider={
                str(k): int(v) for k, v in dict(raw.get("generations_by_provider", {})).items()
            },
            generations_by_model={
                str(k): int(v) for k, v in dict(raw.get("generations_by_model", {})).items()
            },
            generations_by_language={
                str(k): int(v) for k, v in dict(raw.get("generations_by_language", {})).items()
            },
        )
