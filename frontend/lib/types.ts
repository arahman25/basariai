export type Language = "en" | "ar-msa" | "ar-eg";
export type AIProvider = "openai" | "gemini";
export type UserRole = "user" | "super_admin";
export type CredentialStatus = "valid" | "invalid" | "revoked";
export type GenerationStatus = "pending" | "processing" | "succeeded" | "failed";

export interface Profile {
  id: string;
  display_name: string;
  preferred_language: Language;
  role: UserRole;
  created_at: string;
  updated_at: string;
}

export interface CredentialStatusOut {
  provider: AIProvider;
  configured: boolean;
  key_last4: string;
  status: CredentialStatus;
  validated_at: string | null;
}

export interface Brand {
  id: string;
  user_id: string;
  name: string;
  description: string;
  target_audience: string;
  tone_of_voice: string;
  preferred_language: Language;
  guidance: string;
  visual_style_notes: string;
  created_at: string;
  updated_at: string;
}

export interface BrandInput {
  name: string;
  description?: string;
  target_audience?: string;
  tone_of_voice?: string;
  preferred_language?: Language;
  guidance?: string;
  visual_style_notes?: string;
}

export interface GenerationVariation {
  caption: string;
  hashtags: string[];
}

export interface Generation {
  id: string;
  user_id: string;
  brand_id: string;
  platform: string;
  content_type: string;
  language: Language;
  tone: string;
  brief: string;
  constraints: string;
  variation_count: number;
  provider: AIProvider;
  model: string;
  status: GenerationStatus;
  output_variations: GenerationVariation[];
  edited_text: string | null;
  usage_metadata: Record<string, number>;
  error_message_safe: string | null;
  idempotency_key: string | null;
  brand_snapshot: Record<string, string>;
  created_at: string;
  updated_at: string;
}

export interface GenerationList {
  items: Generation[];
  total: number;
  limit: number;
  offset: number;
}

export interface AllowedModelsResponse {
  default_provider: AIProvider;
  providers: Record<AIProvider, { default: string; models: string[] }>;
}

export interface AdminAnalytics {
  total_users: number;
  total_brands: number;
  active_credentials: number;
  total_generations: number;
  succeeded_generations: number;
  failed_generations: number;
  success_rate: number;
  generations_by_provider: Record<string, number>;
  generations_by_model: Record<string, number>;
  generations_by_language: Record<string, number>;
}
