export type GrowthStage = "Egg" | "Infant" | "Toddler" | "Learner" | "Companion" | "Sage Companion";
export type LifeState = "alive" | "dead";

export type ActionType = "feed" | "sleep" | "clean" | "learn" | "play" | "pat" | "talk" | "use_item";
export type PetEmotion = "neutral" | "happy" | "content" | "excited" | "sleepy" | "sad" | "curious" | "proud" | "shy" | "sick" | "upset";
export type PetAnimation =
  | "idle"
  | "blink"
  | "hop"
  | "talk"
  | "nod"
  | "gesture"
  | "happy_bounce"
  | "drink_milk"
  | "drink"
  | "eat"
  | "sleep"
  | "clean"
  | "bathe"
  | "study"
  | "focus"
  | "play"
  | "smoke"
  | "cigar"
  | "breathe"
  | "thinking"
  | "responding"
  | "crave"
  | "evolve"
  | "cuddle"
  | "refuse";
export type PetIntent = "idle" | "consume_item" | "sleep" | "learn" | "play" | "clean" | "seek_affection" | "celebrate" | "refuse_action";
export type NeedHint = "none" | "food" | "sleep" | "hygiene" | "play" | "learning" | "affection" | "craving";
export type SafeStateComment = "ok" | "feeding_success" | "sleeping_success" | "cleaning_success" | "learning_success" | "invalid_stage_item" | "overfed" | "too_tired" | "not_hungry" | "fallback";

export interface PetState {
  pet_id: string;
  pet_name: string;
  species: "Byteling";
  player_name: string;
  player_role: string;
  business_role: string;
  company_name: string;
  project_name: string;
  body_color: string;
  eye_shape: "round" | "sleepy" | "spark" | "soft";
  profile_completed: boolean;
  growth_stage: GrowthStage;
  level: number;
  xp: number;
  hunger: number;
  energy: number;
  hygiene: number;
  curiosity: number;
  mood: number;
  trust: number;
  health: number;
  focus: number;
  coffee_tolerance: number;
  smoke_dependency: number;
  vocabulary_level: number;
  knowledge_level: number;
  bond_level: number;
  current_room: string;
  unlocked_skills: string[];
  unlocked_items: string[];
  memory_summary: string;
  last_seen_at: string;
  last_care_at: string;
  last_smoke_break_at: string | null;
  attention_prompt_level: number;
  life_state: LifeState;
  died_at: string | null;
  death_reason: string | null;
}

export interface PetDerivedState {
  dominant_need: NeedHint;
  is_sleepy: boolean;
  is_hungry: boolean;
  is_dirty: boolean;
  is_ready_to_evolve: boolean;
  temperament: string;
  xp_to_next_level: number;
  next_growth_stage: GrowthStage;
  stage_progress: number;
  is_dead: boolean;
  needs_attention: boolean;
  attention_minutes: number;
  care_status: "steady" | "calling" | "urgent" | "critical" | "dead";
  growth_variant: string;
  visual_scale: number;
  visual_emotion: PetEmotion;
  visual_animation: PetAnimation;
  body_traits: string[];
  craving_minutes: number;
  is_hooked: boolean;
}

export interface PetEvent {
  event_id: string;
  kind: string;
  title: string;
  detail: string;
  created_at: string;
}

export interface PetResponse {
  speech: string;
  emotion: PetEmotion;
  animation: PetAnimation;
  intent: PetIntent;
  need_hint: NeedHint;
  memory_note: string;
  safe_state_comment: SafeStateComment;
}

export interface PetView {
  session_id: string;
  session_started_at: string;
  state: PetState;
  derived: PetDerivedState;
  recent_events: PetEvent[];
}

export interface WakeResult extends PetView {
  wake_response: PetResponse | null;
  offline_minutes: number;
  first_run: boolean;
}

export interface InteractionResult extends PetView {
  response: PetResponse;
  primary_event: PetEvent | null;
  response_source: "deterministic" | "ollama";
  used_model: string | null;
}

export interface MemoryResponse {
  summary: string;
  recent_events: PetEvent[];
}

export interface CreatePetRequest {
  pet_name: string;
  player_name: string;
  player_role?: string;
  business_role?: string;
  company_name?: string;
  project_name?: string;
  body_color?: string;
  eye_shape?: "round" | "sleepy" | "spark" | "soft";
}

export interface UpdatePetProfileRequest {
  pet_name: string;
  player_name: string;
  player_role: string;
  business_role: string;
  company_name: string;
  project_name: string;
  body_color: string;
  eye_shape: "round" | "sleepy" | "spark" | "soft";
}

export interface TickRequest {
  minutes_elapsed?: number | null;
}

export interface InteractionRequest {
  action_type: ActionType;
  item_id?: string | null;
  item_label?: string | null;
  interaction_text?: string | null;
  use_ollama?: boolean;
  ollama_model?: string | null;
}

export interface DebugHealthResponse {
  ok: boolean;
  storage_path: string;
  ollama_enabled: boolean;
  ollama_model: string;
  ollama_base_url: string;
  ollama_timeout_seconds: number;
  last_event_count: number;
}

export interface OllamaModelInfo {
  name: string;
  source: "local" | "cloud";
  family: string | null;
  parameter_size: string | null;
  quantization_level: string | null;
  size_bytes: number | null;
  remote_host: string | null;
}

export interface OllamaModelsResponse {
  ok: boolean;
  default_model: string;
  models: OllamaModelInfo[];
  error: string | null;
}

export interface SessionSummary {
  session_id: string;
  pet_name: string;
  player_name: string;
  growth_stage: GrowthStage;
  level: number;
  life_state: LifeState;
  updated_at: string;
}

export interface SessionsResponse {
  current_session_id: string;
  sessions: SessionSummary[];
}

export interface VersionSummary {
  version_id: string;
  session_id: string;
  pet_name: string;
  level: number;
  growth_stage: GrowthStage;
  life_state: LifeState;
  saved_at: string;
}

export interface VersionsResponse {
  versions: VersionSummary[];
}

export interface CodeGrowthEdit {
  path: string;
  mode: "replace" | "append";
  find: string | null;
  replace: string;
  reason: string;
}

export interface CodeGrowthProposal {
  proposal_id: string;
  title: string;
  summary: string;
  rationale: string;
  goal: string;
  source: "ollama" | "fallback";
  model: string | null;
  status: "drafted" | "applied" | "failed";
  edits: CodeGrowthEdit[];
  checks: string[];
  risks: string[];
  created_at: string;
  applied_at: string | null;
  error: string | null;
}

export interface CodeGrowthRequest {
  goal?: string;
  ollama_model?: string | null;
  allow_fallback?: boolean;
  include_files?: string[];
}

export interface CodeGrowthApplyResult {
  proposal: CodeGrowthProposal;
  applied_paths: string[];
  backup_paths: string[];
}

export interface CodeGrowthListResponse {
  proposals: CodeGrowthProposal[];
}

