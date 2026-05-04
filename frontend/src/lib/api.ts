import type {
  CodeGrowthApplyResult,
  CodeGrowthListResponse,
  CodeGrowthProposal,
  CodeGrowthRequest,
  CreatePetRequest,
  DebugHealthResponse,
  InteractionRequest,
  InteractionResult,
  MemoryResponse,
  OllamaModelsResponse,
  PetView,
  SessionsResponse,
  TickRequest,
  UpdatePetProfileRequest,
  VersionSummary,
  VersionsResponse,
  WakeResult,
} from "../types";

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? "/api";

function joinApiPath(path: string): string {
  const base = API_BASE.replace(/\/$/, "");
  return `${base}${path}`;
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(joinApiPath(path), {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed with ${response.status}`);
  }

  return (await response.json()) as T;
}

export function loadPetState(): Promise<PetView> {
  return requestJson<PetView>("/pet/state");
}

export function wakePet(): Promise<WakeResult> {
  return requestJson<WakeResult>("/pet/wake", {
    method: "POST",
  });
}

export function createPet(payload: CreatePetRequest): Promise<PetView> {
  return requestJson<PetView>("/pet/create", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updatePetProfile(payload: UpdatePetProfileRequest): Promise<PetView> {
  return requestJson<PetView>("/pet/profile", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function tickPet(payload?: TickRequest): Promise<PetView> {
  return requestJson<PetView>("/pet/tick", {
    method: "POST",
    body: JSON.stringify(payload ?? {}),
  });
}

export function sendInteraction(payload: InteractionRequest): Promise<InteractionResult> {
  return requestJson<InteractionResult>("/pet/interact", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function loadMemory(): Promise<MemoryResponse> {
  return requestJson<MemoryResponse>("/pet/memory");
}

export function loadHealth(): Promise<DebugHealthResponse> {
  return requestJson<DebugHealthResponse>("/debug/health");
}

export function loadOllamaModels(): Promise<OllamaModelsResponse> {
  return requestJson<OllamaModelsResponse>("/debug/models");
}

export function loadSessions(): Promise<SessionsResponse> {
  return requestJson<SessionsResponse>("/pet/sessions");
}

export function loadSession(sessionId: string): Promise<PetView> {
  return requestJson<PetView>(`/pet/sessions/${encodeURIComponent(sessionId)}/load`, {
    method: "POST",
  });
}

export function loadVersions(): Promise<VersionsResponse> {
  return requestJson<VersionsResponse>("/pet/versions");
}

export function saveVersion(): Promise<VersionSummary> {
  return requestJson<VersionSummary>("/pet/versions", {
    method: "POST",
  });
}

export function loadVersion(versionId: string): Promise<PetView> {
  return requestJson<PetView>(`/pet/versions/${encodeURIComponent(versionId)}/load`, {
    method: "POST",
  });
}

export function loadCodeGrowthProposals(): Promise<CodeGrowthListResponse> {
  return requestJson<CodeGrowthListResponse>("/growth/proposals");
}

export function createCodeGrowthProposal(payload: CodeGrowthRequest): Promise<CodeGrowthProposal> {
  return requestJson<CodeGrowthProposal>("/growth/proposals", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function applyCodeGrowthProposal(proposalId: string): Promise<CodeGrowthApplyResult> {
  return requestJson<CodeGrowthApplyResult>(`/growth/proposals/${encodeURIComponent(proposalId)}/apply`, {
    method: "POST",
  });
}
