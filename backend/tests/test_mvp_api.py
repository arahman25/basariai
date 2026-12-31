"""Comprehensive API, security, BYOK, and cross-tenant isolation tests."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
import pytest
from fastapi.testclient import TestClient

from app.adapters.gemini_adapter import (
    GenerationInput,
    GenerationResult,
    _extract_json_variations,
)
from app.adapters.repository import InMemoryRepository
from app.config import Settings
from app.domain.exceptions import ConfigurationError, ProviderError
from app.domain.models import GenerationVariation, UserRole
from app.main import create_app

TEST_JWT_SECRET = "test-only-hs256-signing-secret-do-not-use-in-prod-123456"


class FakeGeminiAdapter:
    """Deterministic test double for AIProviderAdapter."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, GenerationInput]] = []
        self.valid_keys: set[str] = {"AIza-valid-user-a-key-9999", "AIza-valid-user-b-key-8888"}
        self.fail_with: ProviderError | None = None

    def validate_key(self, api_key: str) -> bool:
        return api_key in self.valid_keys

    def generate_instagram_posts(self, api_key: str, payload: GenerationInput) -> GenerationResult:
        self.calls.append((api_key, payload))
        if self.fail_with is not None:
            raise self.fail_with
        variations = [
            GenerationVariation(
                caption=f"[{payload.language.value}] Post #{i + 1} for {payload.brand_name}",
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
        "app_version": "0.2.0",
        "app_env": "test",
        "cors_allowed_origins": ("http://localhost:3000",),
        "supabase_url": "",
        "supabase_service_role_key": "",
        "supabase_jwt_secret": TEST_JWT_SECRET,
        "supabase_jwks_url": "",
        "supabase_jwt_audience": "authenticated",
        "default_gemini_model": "gemini-2.5-flash",
        "allowed_gemini_models": ("gemini-2.5-flash", "gemini-2.0-flash"),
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


def _build_env() -> tuple[TestClient, InMemoryRepository, FakeGeminiAdapter]:
    repo = InMemoryRepository()
    ai = FakeGeminiAdapter()
    application = create_app(_make_settings(), repo=repo, ai_adapter=ai)
    return TestClient(application), repo, ai


def test_auth_required_and_rejects_expired_or_invalid_tokens() -> None:
    client, _, _ = _build_env()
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
    client, _, _ = _build_env()
    res1 = client.get("/health")
    assert res1.headers.get("X-Request-ID")
    res2 = client.get("/health", headers={"X-Request-ID": "req-custom-123"})
    assert res2.headers.get("X-Request-ID") == "req-custom-123"


def test_profile_update_supports_arabic_and_egyptian_preferences() -> None:
    client, _, _ = _build_env()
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


def test_byok_gemini_credential_lifecycle_never_exposes_plaintext_key() -> None:
    client, _, _ = _build_env()
    headers = _auth_headers("user-a")

    # Initially not configured
    init = client.get("/api/v1/credentials/gemini", headers=headers)
    assert init.status_code == 200
    assert init.json()["configured"] is False

    # Invalid key rejected
    bad = client.put(
        "/api/v1/credentials/gemini",
        headers=headers,
        json={"api_key": "AIza-totally-invalid-key"},
    )
    assert bad.status_code == 422
    assert "AIza-totally-invalid-key" not in bad.text

    # Valid key stored; only last4 returned
    secret_key = "AIza-valid-user-a-key-9999"
    saved = client.put(
        "/api/v1/credentials/gemini",
        headers=headers,
        json={"api_key": secret_key},
    )
    assert saved.status_code == 200
    assert saved.json()["configured"] is True
    assert saved.json()["key_last4"] == "9999"
    assert secret_key not in saved.text

    # GET status never exposes plaintext key
    status_res = client.get("/api/v1/credentials/gemini", headers=headers)
    assert status_res.status_code == 200
    assert secret_key not in status_res.text

    # Revoke removes key
    revoked = client.delete("/api/v1/credentials/gemini", headers=headers)
    assert revoked.status_code == 200
    assert revoked.json()["configured"] is False


def test_cross_tenant_isolation_for_brands_credentials_and_generations() -> None:
    client, _, ai = _build_env()
    headers_a = _auth_headers("user-a")
    headers_b = _auth_headers("user-b")

    # User A sets up Gemini key and creates a brand
    client.put(
        "/api/v1/credentials/gemini",
        headers=headers_a,
        json={"api_key": "AIza-valid-user-a-key-9999"},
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

    # User B cannot see, read, update, or delete User A's brand
    assert client.get("/api/v1/brands", headers=headers_b).json() == []
    assert client.get(f"/api/v1/brands/{brand_a_id}", headers=headers_b).status_code == 404
    assert (
        client.patch(
            f"/api/v1/brands/{brand_a_id}", headers=headers_b, json={"name": "Hijacked"}
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/brands/{brand_a_id}", headers=headers_b).status_code == 404

    # User B cannot see User A's credential status
    assert client.get("/api/v1/credentials/gemini", headers=headers_b).json()["configured"] is False

    # User A generates content
    gen = client.post(
        "/api/v1/generations",
        headers=headers_a,
        json={"brand_id": brand_a_id, "brief": "Launch iced spanish latte", "variation_count": 2},
    )
    assert gen.status_code == 201
    gen_id = gen.json()["id"]
    assert gen.json()["status"] == "succeeded"
    assert len(gen.json()["output_variations"]) == 2
    assert len(ai.calls) == 1

    # User B cannot read, edit, regenerate, or delete User A's generation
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


def test_generation_blocks_when_user_has_no_api_key_and_supports_idempotency() -> None:
    client, _, ai = _build_env()
    headers = _auth_headers("user-a")
    brand = client.post("/api/v1/brands", headers=headers, json={"name": "Basari Studio"}).json()

    # FR-AI-009: missing key must fail without calling provider
    blocked = client.post(
        "/api/v1/generations",
        headers=headers,
        json={"brand_id": brand["id"], "brief": "Spring sale announcement"},
    )
    assert blocked.status_code == 422
    assert blocked.json()["error"]["code"] == "missing_api_key"
    assert len(ai.calls) == 0

    # Add valid key and run with Idempotency-Key twice
    client.put(
        "/api/v1/credentials/gemini",
        headers=headers,
        json={"api_key": "AIza-valid-user-a-key-9999"},
    )
    first = client.post(
        "/api/v1/generations",
        headers={**headers, "Idempotency-Key": "idem-001"},
        json={"brand_id": brand["id"], "brief": "Spring sale announcement", "language": "ar-msa"},
    )
    second = client.post(
        "/api/v1/generations",
        headers={**headers, "Idempotency-Key": "idem-001"},
        json={"brand_id": brand["id"], "brief": "Spring sale announcement", "language": "ar-msa"},
    )
    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] == second.json()["id"]
    assert len(ai.calls) == 1  # No duplicate provider call


def test_generation_records_safe_error_and_preserves_brand_snapshot() -> None:
    client, _, ai = _build_env()
    headers = _auth_headers("user-a")
    client.put(
        "/api/v1/credentials/gemini",
        headers=headers,
        json={"api_key": "AIza-valid-user-a-key-9999"},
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
    # Update brand afterwards; historical snapshot must stay intact
    client.patch(f"/api/v1/brands/{brand['id']}", headers=headers, json={"name": "Renamed Brand"})
    fetched = client.get(f"/api/v1/generations/{ok['id']}", headers=headers).json()
    assert fetched["brand_snapshot"]["name"] == "Original Name"

    # Provider failure recorded safely
    ai.fail_with = ProviderError("Gemini rate limit or quota exceeded. Please try again later.")
    failed = client.post(
        "/api/v1/generations",
        headers=headers,
        json={"brand_id": brand["id"], "brief": "Second post"},
    )
    assert failed.status_code == 201
    assert failed.json()["status"] == "failed"
    assert "rate limit" in failed.json()["error_message_safe"].lower()


def test_super_admin_analytics_rbac_and_no_secret_leak() -> None:
    client, repo, _ = _build_env()
    repo.set_role("admin-1", UserRole.SUPER_ADMIN)

    # Regular user denied
    user_res = client.get("/api/v1/admin/analytics", headers=_auth_headers("user-a"))
    assert user_res.status_code == 403

    # Seed data
    headers_a = _auth_headers("user-a")
    secret = "AIza-valid-user-a-key-9999"
    client.put("/api/v1/credentials/gemini", headers=headers_a, json={"api_key": secret})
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
    parsed = _extract_json_variations(fenced)
    assert len(parsed) == 1
    assert parsed[0].caption == "Hi"
    with pytest.raises(ProviderError):
        _extract_json_variations("not json at all")
