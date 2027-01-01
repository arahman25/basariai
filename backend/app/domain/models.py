"""Pydantic schemas and domain enums for the Basari AI text-first Instagram MVP."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Language(StrEnum):
    EN = "en"
    AR_MSA = "ar-msa"
    AR_EG = "ar-eg"


class AIProvider(StrEnum):
    OPENAI = "openai"
    GEMINI = "gemini"


class UserRole(StrEnum):
    USER = "user"
    SUPER_ADMIN = "super_admin"


class CredentialStatus(StrEnum):
    VALID = "valid"
    INVALID = "invalid"
    REVOKED = "revoked"


class GenerationStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class AuthenticatedUser(BaseModel):
    """Identity extracted from a verified Supabase JWT."""

    model_config = ConfigDict(frozen=True)

    user_id: str
    email: str = ""
    role: UserRole = UserRole.USER


class ProfileOut(BaseModel):
    id: str
    display_name: str
    preferred_language: Language
    role: UserRole
    created_at: datetime
    updated_at: datetime


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, max_length=120)
    preferred_language: Language | None = None


class CredentialUpsert(BaseModel):
    """Input for adding or rotating a user's personal Gemini API key."""

    api_key: str = Field(min_length=10, max_length=256)


class CredentialStatusOut(BaseModel):
    """Non-secret metadata only; plaintext API keys are NEVER returned."""

    provider: AIProvider = AIProvider.OPENAI
    configured: bool
    key_last4: str = ""
    status: CredentialStatus
    validated_at: datetime | None = None


class BrandCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)
    target_audience: str = Field(default="", max_length=1000)
    tone_of_voice: str = Field(default="", max_length=500)
    preferred_language: Language = Language.EN
    guidance: str = Field(default="", max_length=2000)
    visual_style_notes: str = Field(default="", max_length=1000)


class BrandUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    target_audience: str | None = Field(default=None, max_length=1000)
    tone_of_voice: str | None = Field(default=None, max_length=500)
    preferred_language: Language | None = None
    guidance: str | None = Field(default=None, max_length=2000)
    visual_style_notes: str | None = Field(default=None, max_length=1000)


class BrandOut(BaseModel):
    id: str
    user_id: str
    name: str
    description: str
    target_audience: str
    tone_of_voice: str
    preferred_language: Language
    guidance: str
    visual_style_notes: str
    created_at: datetime
    updated_at: datetime


class GenerationVariation(BaseModel):
    caption: str = Field(min_length=1, max_length=4000)
    hashtags: list[str] = Field(default_factory=list, max_length=30)


class GenerateRequest(BaseModel):
    brand_id: str
    provider: AIProvider = AIProvider.OPENAI
    language: Language | None = None
    tone: str = Field(default="", max_length=200)
    brief: str = Field(min_length=3, max_length=4000)
    constraints: str = Field(default="", max_length=1000)
    variation_count: int = Field(default=3, ge=1, le=5)
    model: str | None = None


class GenerationUpdate(BaseModel):
    edited_text: str = Field(max_length=8000)


class GenerationOut(BaseModel):
    id: str
    user_id: str
    brand_id: str
    platform: str = "instagram"
    content_type: str = "caption_hashtags"
    language: Language
    tone: str
    brief: str
    constraints: str
    variation_count: int
    provider: AIProvider = AIProvider.OPENAI
    model: str
    status: GenerationStatus
    output_variations: list[GenerationVariation]
    edited_text: str | None = None
    usage_metadata: dict[str, Any]
    error_message_safe: str | None = None
    idempotency_key: str | None = None
    brand_snapshot: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class GenerationListOut(BaseModel):
    items: list[GenerationOut]
    total: int
    limit: int
    offset: int


class AdminAnalyticsOut(BaseModel):
    total_users: int
    total_brands: int
    active_credentials: int
    total_generations: int
    succeeded_generations: int
    failed_generations: int
    success_rate: float
    generations_by_provider: dict[str, int]
    generations_by_model: dict[str, int]
    generations_by_language: dict[str, int]
