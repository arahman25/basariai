"""Comprehensive API, security, multi-provider BYOK, and cross-tenant isolation tests."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
import pytest
from fastapi.testclient import TestClient

from app.adapters.ai_base import (
    AIProviderAdapter,
    GenerationInput,
    GenerationResult,
    extract_json_variations,
)
from app.adapters.repository import InMemoryRepository
from app.config import Settings
from app.domain.exceptions import ConfigurationError, ProviderError
from app.domain.models import AIProvider, GenerationVariation, UserRole
from app.main import create_app

TEST_JWT_SECRET = "test-only-hs256-signing-secret-do-not-use-in-prod-123456"


class FakeAIAdapter:
    """Deterministic test double for AIProviderAdapter."""

    def __init__(self, name: str, valid_keys: set[str]) -> None:
        self.name = name
        self.calls: list[tuple[str, GenerationInput]] = []
        self.valid_keys = valid_keys
        self.fail_with: ProviderError | None = None

    def validate_key(self, api_key: str) -> bool:
        return api_key in self.valid_keys

    def list_available_models(self, api_key: str) -> list[str]:
        if api_key not in self.valid_keys:
            return []
        return (
            ["gemini-3.5-flash", "gemini-3.8-flash"] if self.name == "gemini" else ["gpt-4o-mini"]
        )

    def generate_instagram_posts(self, api_key: str, payload: GenerationInput) -> GenerationResult:
        self.calls.append((api_key, payload))
        if self.fail_with is not None:
            raise self.fail_with
        variations = [
            GenerationVariation(
                caption=(
                    f"[{self.name}:{payload.language.value}] Post #{i + 1} for {payload.brand_name}"
                ),
                hashtags=["#basariai", "#instagram"],
            )
            for i in range(payload.variation_count)
        ]
        return GenerationResult(
            variations=variations,
            usage_metadata={
                "promptTokenCount": 50,
                "candidatesTokenCount": 120,
                "totalTokenCount": 170,
            },
        )


def _make_settings(**overrides: Any) -> Settings:
    defaults: dict[str, Any] = {
        "app_name": "Basari AI Test",
        "app_version": "0.3.0",
        "app_env": "test",
        "cors_allowed_origins": ("http://localhost:3000",),
        "supabase_url": "",
        "supabase_service_role_key": "",
        "supabase_jwt_secret": TEST_JWT_SECRET,
        "supabase_jwks_url": "",
        "supabase_jwt_audience": "authenticated",
        "default_provider": "openai",
        "default_openai_model": "gpt-4o-mini",
        "allowed_openai_models": ("gpt-4o-mini", "gpt-4.1-mini", "gpt-4o"),
        "openai_api_base_url": "https://api.openai.com/v1",
        "openai_timeout_seconds": 10.0,
        "default_gemini_model": "gemini-3.5-flash",
        "allowed_gemini_models": ("gemini-3.5-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"),
        "gemini_api_base_url": "https://generativelanguage.googleapis.com/v1beta",
        "gemini_timeout_seconds": 10.0,
        "dev_allow_in_memory": True,
    }
    defaults.update(overrides)
    return Settings(**defaults)


def _make_token(user_id: str, email: str = "user@example.com", expired: bool = False) -> str:
    exp = datetime.now(UTC) + (timedelta(minutes=-5) if expired else timedelta(minutes=30))
    return jwt.encode(
        {"sub": user_id, "email": email, "aud": "authenticated", "exp": exp},
        TEST_JWT_SECRET,
        algorithm="HS256",
    )


def _auth_headers(user_id: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {_make_token(user_id)}"}
    if extra:
        headers.update(extra)
    return headers


def _build_env() -> tuple[TestClient, InMemoryRepository, FakeAIAdapter, FakeAIAdapter]:
    repo = InMemoryRepository()
    openai_ai = FakeAIAdapter("openai", {"sk-test-valid-openai-user-a-1111"})
    gemini_ai = FakeAIAdapter("gemini", {"AIza-valid-user-a-key-9999"})
    adapters: dict[AIProvider, AIProviderAdapter] = {
        AIProvider.OPENAI: openai_ai,
        AIProvider.GEMINI: gemini_ai,
    }
    application = create_app(_make_settings(), repo=repo, ai_adapters=adapters)
    return TestClient(application), repo, openai_ai, gemini_ai


def test_models_endpoint_returns_openai_default_and_gemini() -> None:
    client, _, _, _ = _build_env()
    res = client.get("/api/v1/models")
    assert res.status_code == 200
    body = res.json()
    assert body["default_provider"] == "openai"
    assert "gpt-4o-mini" in body["providers"]["openai"]["models"]
    assert "gemini-3.5-flash" in body["providers"]["gemini"]["models"]


def test_auth_required_and_rejects_expired_or_invalid_tokens() -> None:
    client, _, _, _ = _build_env()
    assert client.get("/api/v1/profile").status_code == 401
    assert (
        client.get("/api/v1/profile", headers={"Authorization": "Bearer invalid.jwt"}).status_code
        == 401
    )
    expired = _make_token("user-1", expired=True)
    assert (
        client.get("/api/v1/profile", headers={"Authorization": f"Bearer {expired}"}).status_code
        == 401
    )


def test_request_id_header_is_attached_and_propagated() -> None:
    client, _, _, _ = _build_env()
    res1 = client.get("/health")
    assert res1.headers.get("X-Request-ID")
    res2 = client.get("/health", headers={"X-Request-ID": "req-custom-123"})
    assert res2.headers.get("X-Request-ID") == "req-custom-123"


def test_profile_update_supports_arabic_and_egyptian_preferences() -> None:
    client, _, _, _ = _build_env()
    res = client.patch(
        "/api/v1/profile",
        headers=_auth_headers("user-a"),
        json={"display_name": "Ahmed", "preferred_language": "ar-eg"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["display_name"] == "Ahmed"
    assert body["preferred_language"] == "ar-eg"
    assert body["role"] == "user"


def test_byok_openai_and_gemini_credential_lifecycle_never_exposes_keys() -> None:
    client, _, _, _ = _build_env()
    headers = _auth_headers("user-a")

    listing = client.get("/api/v1/credentials", headers=headers)
    assert listing.status_code == 200
    assert {item["provider"]: item["configured"] for item in listing.json()} == {
        "openai": False,
        "gemini": False,
    }

    bad = client.put(
        "/api/v1/credentials/openai",
        headers=headers,
        json={"api_key": "sk-totally-invalid-key"},
    )
    assert bad.status_code == 422
    assert "sk-totally-invalid-key" not in bad.text

    openai_key = "sk-test-valid-openai-user-a-1111"
    saved = client.put("/api/v1/credentials/openai", headers=headers, json={"api_key": openai_key})
    assert saved.status_code == 200
    assert saved.json()["configured"] is True
    assert saved.json()["provider"] == "openai"
    assert saved.json()["key_last4"] == "1111"
    assert openai_key not in saved.text

    status_res = client.get("/api/v1/credentials/openai", headers=headers)
    assert status_res.status_code == 200
    assert openai_key not in status_res.text

    revoked = client.delete("/api/v1/credentials/openai", headers=headers)
    assert revoked.status_code == 200
    assert revoked.json()["configured"] is False


def test_cross_tenant_isolation_for_brands_credentials_and_generations() -> None:
    client, _, openai_ai, _ = _build_env()
    headers_a = _auth_headers("user-a")
    headers_b = _auth_headers("user-b")

    client.put(
        "/api/v1/credentials/openai",
        headers=headers_a,
        json={"api_key": "sk-test-valid-openai-user-a-1111"},
    )
    brand_a = client.post(
        "/api/v1/brands",
        headers=headers_a,
        json={
            "name": "Nile Coffee",
            "description": "Specialty Cairo roastery",
            "preferred_language": "ar-eg",
        },
    )
    assert brand_a.status_code == 201
    brand_a_id = brand_a.json()["id"]

    assert client.get("/api/v1/brands", headers=headers_b).json() == []
    assert client.get(f"/api/v1/brands/{brand_a_id}", headers=headers_b).status_code == 404
    assert (
        client.patch(
            f"/api/v1/brands/{brand_a_id}", headers=headers_b, json={"name": "Hijacked"}
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/brands/{brand_a_id}", headers=headers_b).status_code == 404
    assert client.get("/api/v1/credentials/openai", headers=headers_b).json()["configured"] is False

    gen = client.post(
        "/api/v1/generations",
        headers=headers_a,
        json={"brand_id": brand_a_id, "brief": "Launch iced spanish latte", "variation_count": 2},
    )
    assert gen.status_code == 201
    gen_id = gen.json()["id"]
    assert gen.json()["provider"] == "openai"
    assert gen.json()["model"] == "gpt-4o-mini"
    assert gen.json()["status"] == "succeeded"
    assert len(gen.json()["output_variations"]) == 2
    assert len(openai_ai.calls) == 1

    assert client.get(f"/api/v1/generations/{gen_id}", headers=headers_b).status_code == 404
    assert (
        client.patch(
            f"/api/v1/generations/{gen_id}", headers=headers_b, json={"edited_text": "hack"}
        ).status_code
        == 404
    )
    assert (
        client.post(f"/api/v1/generations/{gen_id}/regenerate", headers=headers_b).status_code
        == 404
    )
    assert client.delete(f"/api/v1/generations/{gen_id}", headers=headers_b).status_code == 404


def test_provider_isolation_and_idempotency() -> None:
    client, _, openai_ai, gemini_ai = _build_env()
    headers = _auth_headers("user-a")
    brand = client.post("/api/v1/brands", headers=headers, json={"name": "Basari Studio"}).json()

    # Only add Gemini key; requesting OpenAI (default) must block with missing_api_key
    client.put(
        "/api/v1/credentials/gemini",
        headers=headers,
        json={"api_key": "AIza-valid-user-a-key-9999"},
    )
    blocked = client.post(
        "/api/v1/generations",
        headers=headers,
        json={"brand_id": brand["id"], "brief": "Spring sale announcement"},
    )
    assert blocked.status_code == 422
    assert blocked.json()["error"]["code"] == "missing_api_key"
    assert len(openai_ai.calls) == 0
    assert len(gemini_ai.calls) == 0

    # Explicitly selecting Gemini works and honors Idempotency-Key
    first = client.post(
        "/api/v1/generations",
        headers={**headers, "Idempotency-Key": "idem-gem-001"},
        json={
            "brand_id": brand["id"],
            "provider": "gemini",
            "brief": "Spring sale announcement",
            "language": "ar-msa",
        },
    )
    second = client.post(
        "/api/v1/generations",
        headers={**headers, "Idempotency-Key": "idem-gem-001"},
        json={
            "brand_id": brand["id"],
            "provider": "gemini",
            "brief": "Spring sale announcement",
            "language": "ar-msa",
        },
    )
    assert first.status_code == 201
    assert first.json()["provider"] == "gemini"
    assert first.json()["model"] == "gemini-3.5-flash"
    assert first.json()["id"] == second.json()["id"]
    assert len(gemini_ai.calls) == 1


def test_generation_records_safe_error_and_preserves_brand_snapshot() -> None:
    client, _, openai_ai, _ = _build_env()
    headers = _auth_headers("user-a")
    client.put(
        "/api/v1/credentials/openai",
        headers=headers,
        json={"api_key": "sk-test-valid-openai-user-a-1111"},
    )
    brand = client.post(
        "/api/v1/brands",
        headers=headers,
        json={"name": "Original Name", "tone_of_voice": "Warm"},
    ).json()

    ok = client.post(
        "/api/v1/generations",
        headers=headers,
        json={"brand_id": brand["id"], "brief": "Morning greeting"},
    ).json()
    client.patch(f"/api/v1/brands/{brand['id']}", headers=headers, json={"name": "Renamed Brand"})
    fetched = client.get(f"/api/v1/generations/{ok['id']}", headers=headers).json()
    assert fetched["brand_snapshot"]["name"] == "Original Name"

    openai_ai.fail_with = ProviderError(
        "OpenAI rate limit or quota exceeded. Please try again later."
    )
    failed = client.post(
        "/api/v1/generations",
        headers=headers,
        json={"brand_id": brand["id"], "brief": "Second post"},
    )
    assert failed.status_code == 201
    assert failed.json()["status"] == "failed"
    assert "rate limit" in failed.json()["error_message_safe"].lower()


def test_super_admin_analytics_rbac_and_no_secret_leak() -> None:
    client, repo, _, _ = _build_env()
    repo.set_role("admin-1", UserRole.SUPER_ADMIN)

    assert client.get("/api/v1/admin/analytics", headers=_auth_headers("user-a")).status_code == 403

    headers_a = _auth_headers("user-a")
    secret = "sk-test-valid-openai-user-a-1111"
    client.put("/api/v1/credentials/openai", headers=headers_a, json={"api_key": secret})
    brand = client.post("/api/v1/brands", headers=headers_a, json={"name": "Private Brand"}).json()
    client.post(
        "/api/v1/generations",
        headers=headers_a,
        json={"brand_id": brand["id"], "brief": "TOP SECRET CAMPAIGN BRIEF"},
    )

    admin_res = client.get("/api/v1/admin/analytics", headers=_auth_headers("admin-1"))
    assert admin_res.status_code == 200
    body = admin_res.json()
    assert body["total_brands"] == 1
    assert body["active_credentials"] == 1
    assert body["total_generations"] == 1
    assert body["succeeded_generations"] == 1
    assert body["generations_by_provider"] == {"openai": 1}
    assert secret not in admin_res.text
    assert "TOP SECRET CAMPAIGN BRIEF" not in admin_res.text
    assert "Private Brand" not in admin_res.text


def test_production_mode_refuses_in_memory_fallback() -> None:
    with pytest.raises(ConfigurationError):
        create_app(
            _make_settings(app_env="production", supabase_url="", supabase_service_role_key="")
        )


def test_extract_json_variations_handles_code_fences_and_rejects_bad_output() -> None:
    fenced = '```json\n{"variations": [{"caption": "Hi", "hashtags": ["#a", "#b"]}]}\n```'
    parsed = extract_json_variations(fenced)
    assert len(parsed) == 1
    assert parsed[0].caption == "Hi"
    with pytest.raises(ProviderError):
        extract_json_variations("not json at all")


def test_supabase_repository_headers_support_opaque_and_legacy_keys() -> None:
    from app.adapters.repository import SupabaseRepository

    opaque_repo = SupabaseRepository(
        _make_settings(
            supabase_url="https://example.supabase.co",
            supabase_service_role_key="sb_secret_example_key",
        )
    )
    opaque_headers = opaque_repo._headers()
    assert opaque_headers["apikey"] == "sb_secret_example_key"
    assert "Authorization" not in opaque_headers

    legacy_repo = SupabaseRepository(
        _make_settings(
            supabase_url="https://example.supabase.co",
            supabase_service_role_key="eyJ.legacy.jwt",
        )
    )
    legacy_headers = legacy_repo._headers()
    assert legacy_headers["apikey"] == "eyJ.legacy.jwt"
    assert legacy_headers["Authorization"] == "Bearer eyJ.legacy.jwt"
