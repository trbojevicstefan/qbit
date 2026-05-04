import { useEffect, useRef, useState } from "react";
import type { DragEvent, FormEvent, ReactNode } from "react";
import {
  Activity,
  Brain,
  BrushCleaning,
  Cigarette,
  Coffee,
  Dna,
  Droplets,
  Heart,
  LibraryBig,
  MessageSquare,
  Moon,
  Settings2,
  ShieldPlus,
  Sparkles,
  Zap,
} from "lucide-react";
import { GlowFilters, itemIcons } from "./components/ItemIcons";
import { PixelPetStage, type CostumeId } from "./components/PixelPetStage";
import {
  loadHealth,
  loadMemory,
  loadOllamaModels,
  saveVersion,
  sendInteraction,
  tickPet,
  updatePetProfile,
  wakePet,
} from "./lib/api";
import { getItemMeta, PRD_ITEM_IDS } from "./lib/itemCatalog";
import type {
  ActionType,
  DebugHealthResponse,
  MemoryResponse,
  NeedHint,
  OllamaModelsResponse,
  PetAnimation,
  PetEmotion,
  PetResponse,
  PetView,
} from "./types";

type DraftProfile = {
  pet_name: string;
  player_name: string;
  player_role: string;
  business_role: string;
  company_name: string;
  project_name: string;
  body_color: string;
  eye_shape: "round" | "sleepy" | "spark" | "soft";
};

type AppReaction = {
  speech: string;
  animation: PetAnimation;
  emotion: PetEmotion;
  needHint: NeedHint;
  memoryNote: string;
  itemId: string | null;
};

type UiLog = {
  id: number;
  text: string;
  time: string;
};

const PRD_ITEM_ID_SET = new Set<string>(PRD_ITEM_IDS);
const LEGACY_VISIBLE_ITEM_IDS = new Set(["smoke_break", "cigar_break", "breathing_break", "tea_cup", "coffee_cup", "espresso_shot"]);
const DEFAULT_PROFILE: DraftProfile = {
  pet_name: "Byteling",
  player_name: "Player",
  player_role: "caregiver",
  business_role: "CEO",
  company_name: "Qbit",
  project_name: "Project Hatchling",
  body_color: "#ffc857",
  eye_shape: "round",
};

function toErrorMessage(error: unknown): string {
  if (error instanceof Error && error.message) {
    return error.message;
  }
  return "Unexpected runtime issue.";
}

function formatClock(date = new Date()): string {
  return `${date.getHours().toString().padStart(2, "0")}:${date.getMinutes().toString().padStart(2, "0")}`;
}

function profileFromView(view: PetView): DraftProfile {
  return {
    pet_name: view.state.pet_name,
    player_name: view.state.player_name,
    player_role: view.state.player_role,
    business_role: view.state.business_role,
    company_name: view.state.company_name,
    project_name: view.state.project_name,
    body_color: view.state.body_color,
    eye_shape: view.state.eye_shape,
  };
}

function stageLabel(level: number): string {
  if (level >= 48) {
    return "COSMIC";
  }
  if (level >= 20) {
    return "SAGE";
  }
  if (level >= 12) {
    return "COMPANION";
  }
  if (level >= 7) {
    return "LEARNER";
  }
  if (level >= 4) {
    return "TODDLER";
  }
  if (level >= 2) {
    return "INFANT";
  }
  return "EGG";
}

function visibleInventory(view: PetView): string[] {
  const ordered = ["heart_pat"];
  if (view.state.growth_stage === "Egg") {
    ordered.push("shell_warmth");
  }
  for (const itemId of view.state.unlocked_items) {
    if (PRD_ITEM_ID_SET.has(itemId) || LEGACY_VISIBLE_ITEM_IDS.has(itemId)) {
      ordered.push(itemId);
    }
  }
  if (view.state.level >= 11) {
    ordered.push("smoke_break", "breathing_break", "tea_cup", "coffee_cup");
  }
  if (view.state.level >= 19) {
    ordered.push("cigar_break", "espresso_shot");
  }

  const seen = new Set<string>();
  return ordered.filter((itemId) => {
    if ((!PRD_ITEM_ID_SET.has(itemId) && !LEGACY_VISIBLE_ITEM_IDS.has(itemId)) || seen.has(itemId)) {
      return false;
    }
    seen.add(itemId);
    return true;
  });
}

function buildReaction(response: PetResponse, itemId: string | null): AppReaction {
  return {
    speech: response.speech,
    animation: response.animation,
    emotion: response.emotion,
    needHint: response.need_hint,
    memoryNote: response.memory_note,
    itemId,
  };
}

function clampStat(value: number): number {
  return Math.max(0, Math.min(100, Math.round(value)));
}

function calmSummary(summary: string | null | undefined): string {
  if (!summary) {
    return "SYSTEM BOOT COMPLETE";
  }
  return summary.replace(/^(?:Recent memories:\s*)+/i, "").trim() || "SYSTEM BOOT COMPLETE";
}

function reactionDuration(animation: PetAnimation, speech: string): number {
  const readingPadding = Math.max(2600, speech.trim().split(/\s+/).filter(Boolean).length * 380);
  switch (animation) {
    case "evolve":
      return 7200 + readingPadding;
    case "eat":
    case "drink":
    case "drink_milk":
      return 3600 + readingPadding;
    case "sleep":
      return 4800 + readingPadding;
    default:
      return 4200 + readingPadding;
  }
}

function defaultItemForReaction(animation: PetAnimation, level: number): string | null {
  if (animation === "drink_milk") {
    return "milk_bottle";
  }
  if (animation === "drink") {
    return "water_cup";
  }
  if (animation === "eat") {
    return level < 4 ? "fruit_snack" : "soft_food_bowl";
  }
  if (animation === "bathe" || animation === "clean") {
    return "soap_bubble";
  }
  if (animation === "cuddle") {
    return "heart_pat";
  }
  if (animation === "study" || animation === "focus" || animation === "thinking") {
    return "story_book";
  }
  return null;
}

export default function App() {
  const [petView, setPetView] = useState<PetView | null>(null);
  const [memory, setMemory] = useState<MemoryResponse | null>(null);
  const [reaction, setReaction] = useState<AppReaction | null>(null);
  const [booting, setBooting] = useState(true);
  const [busyAction, setBusyAction] = useState<string | null>(null);
  const [draggedItemId, setDraggedItemId] = useState<string | null>(null);
  const [draftProfile, setDraftProfile] = useState<DraftProfile>(DEFAULT_PROFILE);
  const [showSettings, setShowSettings] = useState(false);
  const [showMemoryBuffer, setShowMemoryBuffer] = useState(false);
  const [costume, setCostume] = useState<CostumeId>("none");
  const [chatInput, setChatInput] = useState("");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [health, setHealth] = useState<DebugHealthResponse | null>(null);
  const [models, setModels] = useState<OllamaModelsResponse | null>(null);
  const [selectedModel, setSelectedModel] = useState("");
  const [useOllamaForTalk, setUseOllamaForTalk] = useState(true);
  const [soundEnabled, setSoundEnabled] = useState(true);
  const [uiLogs, setUiLogs] = useState<UiLog[]>([{ id: 1, text: "SYSTEM INITIALIZED", time: formatClock() }]);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const chatInputRef = useRef<HTMLInputElement | null>(null);
  const hotkeysEnabled = busyAction === null && petView?.state.life_state === "alive";

  useEffect(() => {
    void bootstrap();
  }, []);

  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      const target = event.target as HTMLElement | null;
      const isTypingTarget =
        target instanceof HTMLInputElement ||
        target instanceof HTMLTextAreaElement ||
        target?.isContentEditable === true;

      if (isTypingTarget) {
        return;
      }

      if (!hotkeysEnabled) {
        return;
      }

      if (event.key === "1") {
        event.preventDefault();
        void performAction("feed");
      } else if (event.key === "2") {
        event.preventDefault();
        void performAction("clean", { itemId: "soap_bubble", itemLabel: "Soap Bubble" });
      } else if (event.key === "3") {
        event.preventDefault();
        void performAction("pat");
      } else if (event.key === "4") {
        event.preventDefault();
        void performAction("learn");
      } else if (event.key === "5") {
        event.preventDefault();
        void performAction("sleep");
      } else if (event.key.toLowerCase() === "t") {
        event.preventDefault();
        chatInputRef.current?.focus();
      }
    }

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [hotkeysEnabled, petView, chatInput, selectedModel, useOllamaForTalk]);

  useEffect(() => {
    if (!petView) {
      return;
    }
    setDraftProfile(profileFromView(petView));
  }, [petView?.state.pet_id]);

  useEffect(() => {
    if (!reaction) {
      return;
    }
    const timer = window.setTimeout(() => setReaction(null), reactionDuration(reaction.animation, reaction.speech));
    return () => window.clearTimeout(timer);
  }, [reaction]);

  function playSoundFor(actionType: ActionType, reactionAnimation?: PetAnimation) {
    if (!soundEnabled) {
      return;
    }

    const filename =
      reactionAnimation === "evolve"
        ? "switch31.ogg"
        : reactionAnimation === "eat" || reactionAnimation === "drink_milk"
          ? "click3.ogg"
          : reactionAnimation === "drink"
            ? "click2.ogg"
            : actionType === "sleep"
              ? "switch7.ogg"
              : actionType === "clean"
                ? "click5.ogg"
                : actionType === "learn" || actionType === "talk"
                  ? "switch20.ogg"
                  : "click1.ogg";

    try {
      if (audioRef.current) {
        audioRef.current.pause();
      }
      const audio = new Audio(`/audio/kenney-ui-audio/${filename}`);
      audio.volume = reactionAnimation === "evolve" ? 0.45 : 0.24;
      audioRef.current = audio;
      void audio.play().catch(() => undefined);
    } catch {
      // Audio is optional UI polish and should never block care actions.
    }
  }

  async function bootstrap() {
    setBooting(true);
    setErrorMessage(null);
    try {
      const [wake, memoryPayload] = await Promise.all([wakePet(), loadMemory()]);
      setPetView(wake);
      setMemory(memoryPayload);
      if (wake.wake_response) {
        setReaction(buildReaction(wake.wake_response, null));
        appendLog(wake.wake_response.memory_note || "WAKE COMPLETE");
      }
      setSelectedModel("hatchling-qwen:latest");
    } catch (error) {
      setErrorMessage(toErrorMessage(error));
    } finally {
      setBooting(false);
    }
  }

  async function refreshMemory() {
    try {
      setMemory(await loadMemory());
    } catch (error) {
      setErrorMessage(toErrorMessage(error));
    }
  }

  async function openSettings() {
    setShowSettings(true);
    try {
      const [healthResult, modelsResult] = await Promise.all([loadHealth(), loadOllamaModels()]);
      setHealth(healthResult);
      setModels(modelsResult);
      setSelectedModel((current) => current || healthResult.ollama_model || modelsResult.default_model);
    } catch (error) {
      setErrorMessage(toErrorMessage(error));
    }
  }

  function appendLog(text: string) {
    setUiLogs((current) => [{ id: Date.now(), text: text.toUpperCase(), time: formatClock() }, ...current].slice(0, 6));
  }

  async function performAction(actionType: ActionType, options?: { itemId?: string | null; itemLabel?: string | null; text?: string | null }) {
    if (!petView) {
      return;
    }

    const actionKey = options?.itemId ? `${actionType}:${options.itemId}` : actionType;
    setBusyAction(actionKey);
    setErrorMessage(null);

    try {
      const result = await sendInteraction({
        action_type: actionType,
        item_id: options?.itemId ?? undefined,
        item_label: options?.itemLabel ?? undefined,
        interaction_text: options?.text ?? undefined,
        use_ollama: actionType === "talk" && useOllamaForTalk,
        ollama_model: actionType === "talk" && selectedModel ? selectedModel : undefined,
      });

      setPetView(result);
      const reactionItemId =
        options?.itemId ?? (actionType === "pat" ? "heart_pat" : defaultItemForReaction(result.response.animation, result.state.level));
      setReaction(buildReaction(result.response, reactionItemId));
      playSoundFor(actionType, result.response.animation);
      appendLog(result.primary_event?.title || result.response.memory_note || `${actionType} EXECUTED`);
      if (actionType === "talk") {
        setChatInput("");
      }
      await refreshMemory();
    } catch (error) {
      setErrorMessage(toErrorMessage(error));
    } finally {
      setBusyAction(null);
      setDraggedItemId(null);
    }
  }

  async function handleTick() {
    setBusyAction("tick");
    try {
      const result = await tickPet({});
      setPetView(result);
      appendLog("SYSTEM REFRESH COMPLETE");
      await refreshMemory();
    } catch (error) {
      setErrorMessage(toErrorMessage(error));
    } finally {
      setBusyAction(null);
    }
  }

  async function handleSaveSnapshot() {
    setBusyAction("save");
    try {
      await saveVersion();
      appendLog("SNAPSHOT SAVED");
    } catch (error) {
      setErrorMessage(toErrorMessage(error));
    } finally {
      setBusyAction(null);
    }
  }

  async function submitProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusyAction("profile");
    try {
      const result = await updatePetProfile(draftProfile);
      setPetView(result);
      appendLog("PROFILE SYNCHRONIZED");
      await refreshMemory();
    } catch (error) {
      setErrorMessage(toErrorMessage(error));
    } finally {
      setBusyAction(null);
    }
  }

  function handleDragStart(event: DragEvent<HTMLButtonElement>, itemId: string) {
    event.dataTransfer.setData("application/x-byteling-item", itemId);
    event.dataTransfer.setData("text/plain", itemId);
    setDraggedItemId(itemId);
  }

  if (booting) {
    return (
      <main className="flex h-full items-center justify-center bg-[#0a0a0c] text-white">
        <GlowFilters />
        <div className="pixel-border border-4 border-indigo-800 bg-[#161626] px-8 py-6 text-center">
          <div className="text-sm text-indigo-400">BOOT_SEQUENCE</div>
          <div className="mt-3 text-xl text-indigo-200">Starting Byteling OS...</div>
        </div>
      </main>
    );
  }

  if (!petView) {
    return (
      <main className="flex h-full items-center justify-center bg-[#0a0a0c] text-white">
        <GlowFilters />
        <div className="pixel-border max-w-xl border-4 border-red-900 bg-[#161626] px-8 py-6">
          <div className="text-sm text-red-400">SYSTEM_FAULT</div>
          <div className="mt-3 text-lg">{errorMessage ?? "Unable to load pet state."}</div>
          <button type="button" onClick={() => void bootstrap()} className="pixel-button mt-5">
            RESTART
          </button>
        </div>
      </main>
    );
  }

  const inventory = visibleInventory(petView);
  const activeAnimation = reaction?.animation ?? petView.derived.visual_animation;
  const activeEmotion = reaction?.emotion ?? petView.derived.visual_emotion;
  const activeSpeech = reaction?.speech ?? "";
  const activeNeed = reaction?.needHint ?? petView.derived.dominant_need;
  const activeItemId = draggedItemId ?? reaction?.itemId ?? null;
  const activeResponseNote = reaction?.memoryNote ?? "";
  const canAct = busyAction === null && petView.state.life_state === "alive";
  const hunger = clampStat(100 - petView.state.hunger);
  const energy = clampStat(petView.state.energy);
  const curiosity = clampStat(petView.state.curiosity);
  const fun = clampStat(Math.min(100, petView.state.mood));
  const hygiene = clampStat(petView.state.hygiene);
  const trust = clampStat(petView.state.trust);
  const healthStat = clampStat(petView.state.health);
  const focus = clampStat(petView.state.focus);
  const coffeeTolerance = clampStat(petView.state.coffee_tolerance);
  const smokeDependency = clampStat(petView.state.smoke_dependency);
  const vocabularyBar = clampStat(petView.state.vocabulary_level * 10);
  const knowledgeBar = clampStat(petView.state.knowledge_level * 10);
  const bondBar = clampStat(petView.state.bond_level * 10);
  const vocabLimit = Math.max(3, petView.state.level * 3);
  const memorySummary = calmSummary(memory?.summary ?? petView.state.memory_summary);

  return (
    <div className="retro-shell h-full w-full overflow-hidden bg-[#0a0a0c] text-white">
      <GlowFilters />

      <header className="retro-header">
        <div className="flex items-center gap-4">
          <div className="retro-logo">
            <Dna className="h-6 w-6 text-indigo-100" />
          </div>
          <div>
            <h1 className="retro-title">BYTELING_OS.v2</h1>
            <div className="retro-subline">
              <span>LVL: {petView.state.level.toString().padStart(2, "0")}</span>
              <span>XP: {petView.state.xp}/{petView.derived.xp_to_next_level}</span>
              <span>STAGE: {stageLabel(petView.state.level)}</span>
            </div>
          </div>
        </div>

        <div className={`retro-status ${petView.derived.care_status === "critical" ? "retro-status--critical" : ""}`}>
          {petView.derived.care_status === "critical" ? "!! CRITICAL NEEDS !!" : "SIMULATION_ACTIVE"}
        </div>
      </header>

      <main className="retro-main">
        <aside className="retro-sidebar">
          <StatBar icon={<Coffee />} label="HUNGER" value={hunger} color="bg-orange-500" />
          <StatBar icon={<Zap />} label="ENERGY" value={energy} color="bg-yellow-400" />
          <StatBar icon={<Heart />} label="FUN" value={fun} color="bg-pink-500" />
          <StatBar icon={<Droplets />} label="HYGIENE" value={hygiene} color="bg-cyan-400" />
          <StatBar icon={<Brain />} label="CURIOSITY" value={curiosity} color="bg-sky-400" />
          <StatBar icon={<Heart />} label="TRUST" value={trust} color="bg-rose-400" />
          <StatBar icon={<ShieldPlus />} label="HEALTH" value={healthStat} color="bg-emerald-500" />
          <StatBar icon={<Activity />} label="FOCUS" value={focus} color="bg-violet-400" />
          <StatBar icon={<Coffee />} label="CAFFEINE" value={coffeeTolerance} color="bg-amber-600" />
          <StatBar icon={<Cigarette />} label="SMOKE_DEP" value={smokeDependency} color="bg-stone-400" />
          <StatBar icon={<LibraryBig />} label="VOCAB" value={vocabularyBar} color="bg-indigo-400" rawValue={petView.state.vocabulary_level} rawSuffix="LV" />
          <StatBar icon={<Brain />} label="KNOWLEDGE" value={knowledgeBar} color="bg-fuchsia-500" rawValue={petView.state.knowledge_level} rawSuffix="LV" />
          <StatBar icon={<Sparkles />} label="BOND" value={bondBar} color="bg-teal-400" rawValue={petView.state.bond_level} rawSuffix="LV" />

          <div className="retro-panel">
            <div className="retro-panel-title">ACTIVE_ITEMS</div>
            <div className="mt-3 space-y-2">
              {inventory.slice(0, 5).map((itemId) => (
                <div key={itemId} className="flex items-center gap-2 text-[10px] text-indigo-200">
                  <div className="h-2 w-2 bg-indigo-400" />
                  <span>{getItemMeta(itemId).label.toUpperCase()}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="retro-panel">
            <div className="retro-panel-title">PET_PROFILE</div>
            <div className="mt-3 grid gap-2 text-[9px] text-indigo-200">
              <div>PET: {petView.state.pet_name}</div>
              <div>PLAYER: {petView.state.player_name}</div>
              <div>PROJECT: {petView.state.project_name}</div>
              <div>ROLE: {petView.state.player_role}</div>
              <div>COMPANY: {petView.state.company_name}</div>
              <div>VOCAB_LIMIT: {vocabLimit} WORDS</div>
            </div>
          </div>

          <div className="retro-panel">
            <div className="retro-panel-title text-red-400">SYSTEM_LOGS</div>
            <div className="mt-3 space-y-2">
              {uiLogs.map((log) => (
                <div key={log.id} className="border-l-2 border-indigo-700 pl-2 text-[9px] text-indigo-200">
                  <span className="opacity-60">[{log.time}]</span> {log.text}
                </div>
              ))}
            </div>
          </div>
        </aside>

        <section className="retro-stage-wrap">
          <div className="retro-grid" />
          <div className="retro-stage-header">
            <div className="text-indigo-300">{petView.state.pet_name}</div>
            <div className="text-indigo-500">ROOM: {petView.state.current_room.toUpperCase()}</div>
          </div>

          <div className="retro-stage-meta">
            <button type="button" className="retro-chip" onClick={() => void handleTick()} disabled={busyAction === "tick"}>
              REFRESH
            </button>
            {(["none", "ninja", "wizard", "astronaut"] as CostumeId[]).map((option) => (
              <button key={option} type="button" className={`retro-chip ${costume === option ? "retro-chip--active" : ""}`} onClick={() => setCostume(option)}>
                {option === "none" ? "BASE_SHELL" : option.toUpperCase()}
              </button>
            ))}
            <button type="button" className="retro-chip" onClick={() => setShowMemoryBuffer((current) => !current)}>
              {showMemoryBuffer ? "HIDE_MEMORY" : "SHOW_MEMORY"}
            </button>
            <button type="button" className="retro-chip" onClick={() => setSoundEnabled((current) => !current)}>
              {soundEnabled ? "SOUND_ON" : "SOUND_OFF"}
            </button>
            <button type="button" className="retro-chip" onClick={() => void handleSaveSnapshot()} disabled={busyAction === "save"}>
              SNAPSHOT
            </button>
            <button type="button" className="retro-chip" onClick={() => void openSettings()}>
              SETTINGS
            </button>
          </div>

          <div className="retro-stage">
            <PixelPetStage
              state={petView.state}
              animation={activeAnimation}
              emotion={activeEmotion}
              dominantNeed={activeNeed}
              careStatus={petView.derived.care_status}
              speech={activeSpeech}
              activeItemId={activeItemId}
              inventoryLabels={inventory.map((itemId) => getItemMeta(itemId).label)}
              focusTarget={2}
              rendererMode="pixel"
              costume={costume}
              isDragActive={draggedItemId !== null}
              isCostumeFlashing={activeAnimation === "evolve"}
              onClick={() => void performAction("pat")}
              onDoubleClick={() => void performAction("talk", { text: chatInput.trim() || "Hello friend." })}
              onDropItem={(itemId) => void performAction("use_item", { itemId, itemLabel: getItemMeta(itemId).label })}
            />
          </div>

          <div className="retro-response">
            <div className="retro-panel-title">LIVE_RESPONSE</div>
            <div className="retro-response-main">{activeSpeech || activeResponseNote || `${petView.state.pet_name} is waiting for your next move.`}</div>
            <div className="retro-response-meta">
              <span>{activeAnimation.toUpperCase()}</span>
              <span>{activeEmotion.toUpperCase()}</span>
              <span>{activeNeed.toUpperCase()}</span>
            </div>
          </div>

          {showMemoryBuffer ? (
            <div className="retro-memory">
              <div className="flex items-center justify-between gap-3">
                <div className="retro-panel-title">MEMORY_BUFFER</div>
                <button type="button" className="retro-chip" onClick={() => setShowMemoryBuffer(false)}>
                  CLOSE
                </button>
              </div>
              <div className="mt-3 text-[10px] leading-6 text-indigo-200">{memorySummary}</div>
              <div className="mt-4 grid gap-2 md:grid-cols-2">
                {(memory?.recent_events ?? petView.recent_events).slice().reverse().slice(0, 4).map((event) => (
                  <div key={event.event_id} className="retro-event">
                    <div className="text-[9px] text-indigo-500">{event.kind.toUpperCase()}</div>
                    <div className="mt-1 text-[10px] text-indigo-100">{event.title}</div>
                  </div>
                ))}
              </div>
            </div>
          ) : null}
        </section>
      </main>

      <section className="retro-talkbar">
        <div className="retro-inventory">
          {inventory.map((itemId) => {
            const item = getItemMeta(itemId);
            const Icon = itemIcons[itemId];
            return (
              <button
                key={itemId}
                type="button"
                draggable
                className="retro-item"
                onClick={() => void performAction("use_item", { itemId, itemLabel: item.label })}
                onDragStart={(event) => handleDragStart(event, itemId)}
                onDragEnd={() => setDraggedItemId(null)}
              >
                <div className="retro-item-icon">{Icon ? <Icon className="h-8 w-8" /> : <Sparkles className="h-6 w-6" />}</div>
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>
      </section>

      <footer className="retro-footer">
        <div className="retro-dock-chat">
          <MessageSquare className="h-4 w-4 text-indigo-300" />
          <input
            ref={chatInputRef}
            value={chatInput}
            onChange={(event) => setChatInput(event.target.value)}
            placeholder="TYPE MESSAGE... (T TO FOCUS)"
            className="retro-input retro-input--dock"
          />
          <button type="button" className="pixel-button" disabled={!chatInput.trim() || !canAct} onClick={() => void performAction("talk", { text: chatInput.trim() })}>
            TALK
          </button>
        </div>
        <ActionButton
          icon={<Coffee />}
          label="FEED"
          hotkey="1"
          color="orange"
          disabled={!canAct}
          onClick={() => void performAction("feed")}
        />
        <ActionButton
          icon={<Droplets />}
          label="WASH"
          hotkey="2"
          color="cyan"
          disabled={!canAct}
          onClick={() => void performAction("clean", { itemId: "soap_bubble", itemLabel: "Soap Bubble" })}
        />
        <ActionButton
          icon={<Heart />}
          label="PET"
          hotkey="3"
          color="pink"
          disabled={!canAct}
          onClick={() => void performAction("pat")}
        />
        <ActionButton
          icon={<Activity />}
          label="TRAIN"
          hotkey="4"
          color="yellow"
          disabled={!canAct}
          onClick={() => void performAction("learn")}
        />
        <ActionButton
          icon={<Moon />}
          label="REST"
          hotkey="5"
          color="slate"
          disabled={!canAct}
          onClick={() => void performAction("sleep")}
        />
      </footer>

      {!petView.state.profile_completed ? (
        <div className="retro-modal-backdrop">
          <form className="retro-modal" onSubmit={submitProfile}>
            <div className="retro-panel-title">PROFILE_SYNC</div>
            <div className="mt-4 grid gap-3 md:grid-cols-2">
              <FormField label="PET_NAME">
                <input value={draftProfile.pet_name} onChange={(event) => setDraftProfile((current) => ({ ...current, pet_name: event.target.value }))} className="retro-input" />
              </FormField>
              <FormField label="PLAYER_NAME">
                <input value={draftProfile.player_name} onChange={(event) => setDraftProfile((current) => ({ ...current, player_name: event.target.value }))} className="retro-input" />
              </FormField>
              <FormField label="PLAYER_ROLE">
                <input value={draftProfile.player_role} onChange={(event) => setDraftProfile((current) => ({ ...current, player_role: event.target.value }))} className="retro-input" />
              </FormField>
              <FormField label="BUSINESS_ROLE">
                <input value={draftProfile.business_role} onChange={(event) => setDraftProfile((current) => ({ ...current, business_role: event.target.value }))} className="retro-input" />
              </FormField>
              <FormField label="COMPANY">
                <input value={draftProfile.company_name} onChange={(event) => setDraftProfile((current) => ({ ...current, company_name: event.target.value }))} className="retro-input" />
              </FormField>
              <FormField label="PROJECT">
                <input value={draftProfile.project_name} onChange={(event) => setDraftProfile((current) => ({ ...current, project_name: event.target.value }))} className="retro-input" />
              </FormField>
            </div>
            <button type="submit" className="pixel-button mt-5" disabled={busyAction === "profile"}>
              {busyAction === "profile" ? "SYNCING..." : "ENTER_NURSERY"}
            </button>
          </form>
        </div>
      ) : null}

      {showSettings ? (
        <div className="retro-modal-backdrop">
          <div className="retro-modal max-w-2xl">
            <div className="flex items-center justify-between gap-4">
              <div className="retro-panel-title">SETTINGS_PANEL</div>
              <button type="button" className="pixel-button" onClick={() => setShowSettings(false)}>
                CLOSE
              </button>
            </div>
          <div className="mt-5 grid gap-4 md:grid-cols-2">
              <SettingsCard label="BACKEND">
                <div>STATUS: {health?.ok ? "OK" : "UNKNOWN"}</div>
                <div>MODEL: {health?.ollama_model ?? "hatchling-qwen:latest"}</div>
                <div>OLLAMA: {health?.ollama_enabled ? "ON" : "OFF"}</div>
                <div>SOUND: {soundEnabled ? "ON" : "OFF"}</div>
                <div>VOCAB_LIMIT: {vocabLimit} WORDS</div>
              </SettingsCard>
              <SettingsCard label="TALK_MODEL">
                <select value={selectedModel} onChange={(event) => setSelectedModel(event.target.value)} className="retro-input">
                  {(models?.models.length ? models.models.map((model) => model.name) : [selectedModel || "hatchling-qwen:latest"]).map((name) => (
                    <option key={name} value={name}>
                      {name}
                    </option>
                  ))}
                </select>
                <label className="mt-3 flex items-center gap-2 text-[10px] text-indigo-200">
                  <input type="checkbox" checked={useOllamaForTalk} onChange={(event) => setUseOllamaForTalk(event.target.checked)} />
                  ENABLE_OLLAMA_TALK
                </label>
              </SettingsCard>
              <SettingsCard label="LOOK_AND_FEEL">
                <label className="block">
                  <span className="mb-2 block text-[10px] text-indigo-400">COSTUME</span>
                  <select value={costume} onChange={(event) => setCostume(event.target.value as CostumeId)} className="retro-input">
                    <option value="none">Base Shell</option>
                    <option value="ninja">Ninja</option>
                    <option value="wizard">Wizard</option>
                    <option value="astronaut">Astronaut</option>
                  </select>
                </label>
                <label className="mt-3 flex items-center gap-2 text-[10px] text-indigo-200">
                  <input type="checkbox" checked={soundEnabled} onChange={(event) => setSoundEnabled(event.target.checked)} />
                  ENABLE_SOUND
                </label>
              </SettingsCard>
              <form onSubmit={submitProfile}>
                <SettingsCard label="PLAYER_AND_PROJECT">
                  <FormField label="PET_NAME">
                    <input value={draftProfile.pet_name} onChange={(event) => setDraftProfile((current) => ({ ...current, pet_name: event.target.value }))} className="retro-input" />
                  </FormField>
                  <FormField label="PLAYER_NAME">
                    <input value={draftProfile.player_name} onChange={(event) => setDraftProfile((current) => ({ ...current, player_name: event.target.value }))} className="retro-input" />
                  </FormField>
                  <FormField label="PLAYER_ROLE">
                    <input value={draftProfile.player_role} onChange={(event) => setDraftProfile((current) => ({ ...current, player_role: event.target.value }))} className="retro-input" />
                  </FormField>
                  <FormField label="BUSINESS_ROLE">
                    <input value={draftProfile.business_role} onChange={(event) => setDraftProfile((current) => ({ ...current, business_role: event.target.value }))} className="retro-input" />
                  </FormField>
                  <FormField label="COMPANY">
                    <input value={draftProfile.company_name} onChange={(event) => setDraftProfile((current) => ({ ...current, company_name: event.target.value }))} className="retro-input" />
                  </FormField>
                  <FormField label="PROJECT">
                    <input value={draftProfile.project_name} onChange={(event) => setDraftProfile((current) => ({ ...current, project_name: event.target.value }))} className="retro-input" />
                  </FormField>
                  <FormField label="BODY_COLOR">
                    <input value={draftProfile.body_color} onChange={(event) => setDraftProfile((current) => ({ ...current, body_color: event.target.value }))} className="retro-input" />
                  </FormField>
                  <FormField label="EYE_SHAPE">
                    <select value={draftProfile.eye_shape} onChange={(event) => setDraftProfile((current) => ({ ...current, eye_shape: event.target.value as DraftProfile["eye_shape"] }))} className="retro-input">
                      <option value="round">round</option>
                      <option value="sleepy">sleepy</option>
                      <option value="spark">spark</option>
                      <option value="soft">soft</option>
                    </select>
                  </FormField>
                  <button type="submit" className="pixel-button mt-3" disabled={busyAction === "profile"}>
                    {busyAction === "profile" ? "SYNCING..." : "SAVE_PROFILE"}
                  </button>
                </SettingsCard>
              </form>
            </div>
          </div>
        </div>
      ) : null}

      {errorMessage ? <div className="retro-error">{errorMessage}</div> : null}
    </div>
  );
}

function StatBar({
  icon,
  label,
  value,
  color,
  rawValue,
  rawSuffix,
}: {
  icon: ReactNode;
  label: string;
  value: number;
  color: string;
  rawValue?: number;
  rawSuffix?: string;
}) {
  const chunks = Math.round(clampStat(value) / 10);

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between text-[10px] text-white">
        <div className="flex items-center gap-2 text-indigo-200">
          {icon}
          <span>{label}</span>
        </div>
        <span className={value < 30 ? "animate-pulse text-red-400" : "text-indigo-300"}>
          {rawValue !== undefined ? `${rawValue}${rawSuffix ? ` ${rawSuffix}` : ""}` : `${clampStat(value)}%`}
        </span>
      </div>
      <div className="flex h-4 gap-0.5 border-2 border-indigo-900 bg-black p-0.5">
        {Array.from({ length: 10 }).map((_, index) => (
          <div key={index} className={`h-full flex-1 ${index < chunks ? color : "bg-transparent"}`} />
        ))}
      </div>
    </div>
  );
}

function ActionButton({
  icon,
  label,
  color,
  hotkey,
  onClick,
  disabled,
}: {
  icon: ReactNode;
  label: string;
  color: "orange" | "cyan" | "pink" | "yellow" | "slate";
  hotkey: string;
  onClick: () => void;
  disabled: boolean;
}) {
  const colors = {
    orange: "bg-orange-600 border-orange-800 hover:bg-orange-500",
    cyan: "bg-cyan-600 border-cyan-800 hover:bg-cyan-500",
    pink: "bg-pink-600 border-pink-800 hover:bg-pink-500",
    yellow: "bg-yellow-600 border-yellow-800 hover:bg-yellow-500",
    slate: "bg-slate-600 border-slate-800 hover:bg-slate-500",
  };

  return (
    <button type="button" onClick={onClick} disabled={disabled} className={`retro-action ${colors[color]} ${disabled ? "cursor-not-allowed opacity-50 grayscale" : ""}`}>
      <div className="mb-2 text-white">{icon}</div>
      <span className="text-[8px] text-white">{label}</span>
      <div className="retro-hotkey">{hotkey}</div>
    </button>
  );
}

function FormField({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-2 block text-[10px] text-indigo-400">{label}</span>
      {children}
    </label>
  );
}

function SettingsCard({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="border-2 border-indigo-900 bg-black/50 p-4 text-[10px] text-indigo-200">
      <div className="mb-3 text-indigo-400">{label}</div>
      <div className="space-y-2">{children}</div>
    </div>
  );
}
