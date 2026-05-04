import { useEffect, useRef, useState } from "react";
import type { DragEvent } from "react";
import type { NeedHint, PetAnimation, PetEmotion, PetState } from "../types";
import { AvatarV2 } from "./AvatarV2";
import { itemIcons } from "./ItemIcons";

type PixelMood =
  | "idle"
  | "bored"
  | "happy"
  | "sleepy"
  | "tired"
  | "exhausted"
  | "excited"
  | "energized"
  | "eating"
  | "cleaning"
  | "evolving"
  | "craving"
  | "sad"
  | "mad"
  | "sick"
  | "dirty";

const FPS = 15;
const FRAME_MS = 1000 / FPS;

export type RendererMode = "pixel" | "bio";
export type CostumeId = "none" | "wizard" | "ninja" | "astronaut";

type PositionState = {
  x: number;
  y: number;
  vx: number;
  vy: number;
  dir: 1 | -1;
};

interface PixelPetStageProps {
  state: PetState;
  animation: PetAnimation;
  emotion: PetEmotion;
  dominantNeed: NeedHint;
  careStatus: string;
  speech: string;
  activeItemId: string | null;
  inventoryLabels?: string[];
  focusTarget?: number;
  rendererMode: RendererMode;
  costume: CostumeId;
  isDragActive: boolean;
  isCostumeFlashing?: boolean;
  onClick?: () => void;
  onDoubleClick?: () => void;
  onDropItem?: (itemId: string) => void;
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function shiftHex(hex: string, amount: number): string {
  const normalized = hex.replace("#", "");
  if (!/^[0-9a-f]{6}$/i.test(normalized)) {
    return "#6366F1";
  }

  const next =
    normalized.match(/.{2}/g)?.map((chunk) => clamp(parseInt(chunk, 16) + amount, 0, 255)) ?? [99, 102, 241];
  return `#${next.map((part) => part.toString(16).padStart(2, "0")).join("")}`;
}

function normalizeAnimation(animation: PetAnimation): PetAnimation {
  if (animation === "clean") {
    return "bathe";
  }
  if (animation === "hop") {
    return "happy_bounce";
  }
  return animation;
}

function moodFromAnimation(
  animation: PetAnimation,
  emotion: PetEmotion,
  dominantNeed: NeedHint,
  careStatus: string,
  state: PetState,
): PixelMood {
  if (animation === "evolve") {
    return "evolving";
  }
  if (state.health <= 34 || emotion === "sick") {
    return "sick";
  }
  if (state.hygiene <= 28 && animation !== "bathe" && animation !== "clean") {
    return "dirty";
  }
  if (state.energy <= 14) {
    return "exhausted";
  }
  if (animation === "sleep") {
    return "sleepy";
  }
  if (state.energy <= 30) {
    return "tired";
  }
  if (animation === "eat" || animation === "drink" || animation === "drink_milk") {
    return "eating";
  }
  if (animation === "bathe" || animation === "clean") {
    return "cleaning";
  }
  if (animation === "crave" || dominantNeed === "craving" || careStatus === "critical") {
    return "craving";
  }
  if (
    animation === "play" ||
    animation === "happy_bounce" ||
    emotion === "excited" ||
    emotion === "proud" ||
    animation === "thinking" ||
    animation === "focus" ||
    animation === "study" ||
    animation === "gesture" ||
    animation === "responding" ||
    animation === "nod"
  ) {
    return "excited";
  }
  if (animation === "cuddle" || emotion === "happy" || emotion === "content") {
    return "happy";
  }
  if (state.energy >= 82 && state.focus >= 55 && state.mood >= 55) {
    return "energized";
  }
  if (animation === "refuse" || emotion === "upset") {
    return "mad";
  }
  if (emotion === "sad" || emotion === "shy") {
    return "sad";
  }
  if (dominantNeed !== "none" && careStatus !== "steady") {
    return "bored";
  }
  return "idle";
}

function tokenForState(mood: PixelMood, dominantNeed: NeedHint, activeItemId: string | null): string | null {
  if (activeItemId) {
    if (activeItemId.includes("book") || activeItemId.includes("journal") || activeItemId.includes("desk")) {
      return "STUDY";
    }
    if (activeItemId.includes("bubble") || activeItemId.includes("towel")) {
      return "CARE";
    }
    if (activeItemId.includes("bottle") || activeItemId.includes("bowl") || activeItemId.includes("cup")) {
      return "FEED";
    }
  }

  switch (dominantNeed) {
    case "food":
      return "FOOD";
    case "sleep":
      return "REST";
    case "hygiene":
      return "CLEAN";
    case "learning":
      return "THINK";
    case "play":
      return "PLAY";
    case "affection":
      return "BOND";
    case "craving":
      return "WAIT";
    default:
      break;
  }

  switch (mood) {
    case "happy":
      return "WARM";
    case "excited":
    case "energized":
      return "SPARK";
    case "sleepy":
    case "tired":
    case "exhausted":
      return "REST";
    case "sad":
      return "LOW";
    case "mad":
      return "NOPE";
    case "dirty":
      return "SCRUB";
    case "sick":
      return "HEAL";
    default:
      return null;
  }
}

function avatarMoodFor(mood: PixelMood): "idle" | "happy" | "sad" | "sleepy" | "curious" | "eating" {
  if (mood === "sleepy" || mood === "tired" || mood === "exhausted") {
    return "sleepy";
  }
  if (mood === "sad" || mood === "mad" || mood === "craving" || mood === "sick" || mood === "dirty") {
    return "sad";
  }
  if (mood === "eating") {
    return "eating";
  }
  if (mood === "excited" || mood === "cleaning" || mood === "evolving" || mood === "energized") {
    return "curious";
  }
  if (mood === "happy") {
    return "happy";
  }
  return "idle";
}

function stageTraits(level: number) {
  return {
    isEgg: level < 2,
    hasFeet: level >= 4,
    hasCrest: level >= 7,
    hasHands: level >= 12,
    isSage: level >= 20,
    isCosmic: level >= 48,
  };
}

function sceneGlow(careStatus: string, dominantNeed: NeedHint): string {
  if (careStatus === "critical") {
    return "radial-gradient(circle at 50% 35%, rgba(251, 113, 133, 0.18), transparent 42%)";
  }
  if (dominantNeed === "learning") {
    return "radial-gradient(circle at 50% 35%, rgba(56, 189, 248, 0.16), transparent 42%)";
  }
  if (dominantNeed === "play") {
    return "radial-gradient(circle at 50% 35%, rgba(250, 204, 21, 0.16), transparent 42%)";
  }
  if (dominantNeed === "sleep") {
    return "radial-gradient(circle at 50% 35%, rgba(96, 165, 250, 0.16), transparent 42%)";
  }
  return "radial-gradient(circle at 50% 35%, rgba(99, 102, 241, 0.18), transparent 42%)";
}

function propPositionClass(animation: PetAnimation, rendererMode: RendererMode): string {
  if (rendererMode === "bio") {
    switch (animation) {
      case "drink":
      case "drink_milk":
      case "eat":
        return "left-1/2 top-[57%] -translate-x-1/2 -translate-y-1/2";
      case "play":
      case "happy_bounce":
      case "cuddle":
      case "gesture":
      case "responding":
      case "nod":
        return "left-[66%] top-[55%] -translate-x-1/2 -translate-y-1/2";
      case "bathe":
        return "left-[36%] top-[62%] -translate-x-1/2 -translate-y-1/2";
      case "study":
      case "focus":
      case "thinking":
        return "left-[68%] top-[70%] -translate-x-1/2 -translate-y-1/2";
      default:
        return "left-[60%] top-[58%] -translate-x-1/2 -translate-y-1/2";
    }
  }

  switch (animation) {
    case "drink":
    case "drink_milk":
    case "eat":
      return "left-[52%] top-[57%] -translate-x-1/2 -translate-y-1/2";
    case "play":
    case "happy_bounce":
    case "cuddle":
    case "gesture":
    case "responding":
    case "nod":
      return "left-[66%] top-[52%] -translate-x-1/2 -translate-y-1/2";
    case "bathe":
      return "left-[34%] top-[61%] -translate-x-1/2 -translate-y-1/2";
    case "study":
    case "focus":
    case "thinking":
      return "left-[68%] top-[68%] -translate-x-1/2 -translate-y-1/2";
    default:
      return "left-[60%] top-[55%] -translate-x-1/2 -translate-y-1/2";
  }
}

function costumeLabel(costume: CostumeId): string {
  if (costume === "none") {
    return "base shell";
  }
  return costume;
}

function thoughtBubbleText(mood: PixelMood, dominantNeed: NeedHint, state: PetState, frame: number, inventoryThought: string): string {
  if (mood === "sleepy" || mood === "exhausted") {
    return frame % 60 < 30 ? "💤 🌙 ⭐" : "🌙 💤 ☁️";
  }
  if (mood === "tired") {
    return "🥱 ☁️ 🛏️";
  }
  if (mood === "sick") {
    return "🤒 🍵 ❤️";
  }
  if (mood === "dirty") {
    return "🫧 🧼 🚿";
  }
  if (mood === "energized" || mood === "excited") {
    return frame % 50 < 25 ? "⚡ 🚀 ✨" : "✨ 🎯 ⚡";
  }
  if (dominantNeed === "food") {
    return state.level < 4 ? "🍼 🍓 💭" : "🍎 🍲 💭";
  }
  if (dominantNeed === "learning") {
    return frame % 48 < 24 ? "💡 📘 ✨" : "🧠 📚 💭";
  }
  if (dominantNeed === "play") {
    return "🎲 🧸 ✨";
  }
  if (dominantNeed === "hygiene") {
    return "🫧 🚿 ✨";
  }
  if (dominantNeed === "affection") {
    return "💗 🫶 ✨";
  }
  if (inventoryThought) {
    return `💭 ${inventoryThought.toUpperCase().slice(0, 10)}`;
  }
  return frame % 54 < 27 ? "💭 ✨ 🧠" : "🌟 💭 🫧";
}

function biteStep(frame: number): number {
  return Math.min(3, Math.floor((frame % 72) / 24));
}

function ConsumableProp({ animation, itemId, frame }: { animation: PetAnimation; itemId: string | null; frame: number }) {
  const bites = biteStep(frame);
  const showBottle = animation === "drink_milk";
  const showCup = animation === "drink";
  const warmColor = itemId === "fruit_snack" ? "#fb7185" : "#f59e0b";

  if (showBottle) {
    return (
      <svg viewBox="0 0 64 64" className="h-full w-full overflow-visible" shapeRendering="crispEdges">
        <rect x="24" y="10" width="16" height="8" rx="2" fill="#f8fafc" />
        <rect x="20" y="18" width="24" height="32" rx="6" fill="#f8fafc" />
        <rect x="24" y="24" width="16" height="18" rx="4" fill="#fef3c7" />
        <rect x="28" y="6" width="8" height="6" rx="2" fill="#bae6fd" />
        <rect x="20" y="18" width="24" height="4" fill="#cbd5e1" opacity="0.65" />
      </svg>
    );
  }

  if (showCup) {
    return (
      <svg viewBox="0 0 64 64" className="h-full w-full overflow-visible" shapeRendering="crispEdges">
        <rect x="18" y="18" width="24" height="26" rx="4" fill="#e2e8f0" />
        <rect x="22" y="22" width="16" height="14" rx="3" fill="#7dd3fc" />
        <path d="M42 22h6a5 5 0 0 1 0 10h-6" fill="none" stroke="#cbd5e1" strokeWidth="4" strokeLinecap="round" />
      </svg>
    );
  }

  return (
    <svg viewBox="0 0 64 64" className="h-full w-full overflow-visible" shapeRendering="crispEdges">
      <rect x="10" y="18" width="44" height="8" rx="4" fill="#f59e0b" />
      <rect x="12" y="26" width="40" height="6" rx="3" fill="#84cc16" />
      <rect x="11" y="32" width="42" height="10" rx="4" fill={warmColor} />
      <rect x="8" y="42" width="48" height="9" rx="4" fill="#78350f" />
      {bites >= 1 ? <circle cx="50" cy="20" r="7" fill="#0f172a" /> : null}
      {bites >= 2 ? <circle cx="55" cy="29" r="8" fill="#0f172a" /> : null}
      {bites >= 3 ? <circle cx="44" cy="17" r="7" fill="#0f172a" /> : null}
    </svg>
  );
}

function PixelCreature({
  mood,
  animation,
  frame,
  focusTarget,
  state,
  costume,
}: {
  mood: PixelMood;
  animation: PetAnimation;
  frame: number;
  focusTarget: number;
  state: PetState;
  costume: CostumeId;
}) {
  const stage = stageTraits(state.level);
  const activeColor = {
    main: stage.isCosmic ? "#312e81" : state.body_color,
    shadow: stage.isCosmic ? "#1e1b4b" : shiftHex(state.body_color, -36),
    highlight: stage.isCosmic ? "#4338ca" : shiftHex(state.body_color, 24),
  };
  const faceYOffset = mood === "sleepy" || mood === "sad" || mood === "bored" ? 2 : mood === "excited" || mood === "mad" ? -2 : 0;
  const eyeOffsetX = clamp((focusTarget - 2) * 2, -4, 4);
  const breatheCycle = Math.sin(frame * (stage.isSage ? 0.055 : stage.isEgg ? 0.045 : 0.07));
  const bounceCycle = Math.sin(frame * 0.12);
  const swayCycle = Math.sin(frame * 0.05);
  const excitedLift = mood === "excited" || mood === "energized" ? -Math.max(0, bounceCycle) * 5.5 : 0;
  const chewCycle = animation === "eat" || animation === "drink" || animation === "drink_milk" ? Math.sin(frame * 0.36) : 0;
  const talkCycle = animation === "talk" || animation === "responding" || animation === "gesture" || animation === "nod" ? Math.sin(frame * 0.3) : 0;
  const cleanCycle = animation === "bathe" ? Math.sin(frame * 0.26) : 0;
  const playCycle = animation === "play" || animation === "happy_bounce" ? Math.sin(frame * 0.24) : 0;
  const evolveCycle = animation === "evolve" ? Math.sin(frame * 0.28) : 0;
  const yOffset = excitedLift + breatheCycle * (mood === "sleepy" ? 1.5 : 0.85) + chewCycle * 0.8 + talkCycle * 0.5 + playCycle * 1.2 - Math.max(0, evolveCycle) * 1.5;
  const scaleX =
    (mood === "excited" || mood === "energized" ? 1 + Math.max(0, bounceCycle) * 0.013 : 1 + breatheCycle * 0.007) +
    Math.abs(chewCycle) * 0.012 +
    Math.abs(cleanCycle) * 0.008;
  const scaleY =
    (mood === "excited" || mood === "energized" ? 1 - Math.max(0, bounceCycle) * 0.009 : 1 - breatheCycle * 0.005) -
    Math.abs(chewCycle) * 0.01 -
    Math.abs(cleanCycle) * 0.006;
  const rotate = (mood === "excited" || mood === "energized" ? swayCycle * 2 : swayCycle * 0.7) + talkCycle * 0.8 + cleanCycle * 1.2;
  const hairYOffset = stage.hasCrest ? Math.sin((frame - 2) * 0.32) * 3 : 0;
  const isBlinking = mood !== "sleepy" && frame % 44 < 2;
  const hygieneLow = state.hygiene < 30;
  const isDirty = mood === "dirty" || hygieneLow;
  const isHeavyLid = mood === "sleepy" || mood === "tired" || mood === "exhausted";
  const isWideEyed = mood === "energized" || mood === "excited";
  const isSick = mood === "sick";
  const handLift = animation === "gesture" || animation === "responding" || animation === "play" ? Math.max(0, Math.sin(frame * 0.24)) * 7 : 0;
  const mouthOpen =
    mood === "happy" || mood === "excited" || mood === "energized"
      ? 4 + Math.max(0, chewCycle) * 2 + Math.max(0, talkCycle) * 2
      : 1 + Math.max(0, chewCycle) * 2 + Math.max(0, talkCycle) * 2;

  return (
    <svg viewBox="0 0 64 64" className="h-full w-full overflow-visible drop-shadow-[0_20px_25px_rgba(0,0,0,0.42)]" shapeRendering="crispEdges">
      {stage.isCosmic ? (
        <g className="animate-[spin_12s_linear_infinite]" style={{ transformOrigin: "32px 32px" }}>
          <ellipse cx="32" cy="32" rx="27" ry="11" fill="none" stroke="#22d3ee" strokeWidth="1" strokeDasharray="4 4" />
          <ellipse cx="32" cy="32" rx="12" ry="28" fill="none" stroke="#818cf8" strokeWidth="1" strokeDasharray="4 4" />
        </g>
      ) : null}

      <g style={{ transformOrigin: "32px 50px", transform: `translateY(${yOffset}px) scale(${scaleX}, ${scaleY}) rotate(${rotate}deg)` }}>
        {stage.isEgg ? (
          <g>
            <ellipse cx="32" cy="39" rx="15" ry="17" fill="#f8fafc" />
            <ellipse cx="32" cy="35" rx="12" ry="13" fill="#e2e8f0" />
            <rect x="24" y="30" width="4" height="4" fill="#cbd5e1" />
            <rect x="36" y="44" width="6" height="4" fill="#cbd5e1" />
            <rect x="28" y="48" width="4" height="2" fill="#cbd5e1" />
          </g>
        ) : (
          <>
            {costume === "ninja" ? (
              <g>
                <rect x="14" y="16" width="4" height="26" transform="rotate(-32 16 29)" fill="#cbd5e1" />
                <rect x="12" y="36" width="8" height="4" transform="rotate(-32 16 29)" fill="#334155" />
              </g>
            ) : null}

            {stage.hasCrest ? (
              <g style={{ transform: `translateY(${hairYOffset}px)` }}>
                <rect x="28" y="15" width="8" height="10" fill={stage.isCosmic ? "#22d3ee" : "#fbbf24"} />
                <rect x="30" y="12" width="4" height="4" fill={stage.isCosmic ? "#67e8f9" : "#f59e0b"} />
                <rect x="31" y="13" width="2" height="2" fill="#fef3c7" />
              </g>
            ) : null}

            {costume === "wizard" ? (
              <g style={{ transform: `translateY(${hairYOffset - 4}px)` }}>
                <polygon points="32,3 18,21 46,21" fill="#7e22ce" />
                <rect x="10" y="21" width="44" height="4" rx="2" fill="#6b21a8" />
                <rect x="30" y="12" width="4" height="4" fill="#facc15" />
              </g>
            ) : null}

            {stage.hasFeet ? (
              <g>
                <rect x="20" y="49" width="8" height="4" rx="1" fill={activeColor.shadow} />
                <rect x="36" y="49" width="8" height="4" rx="1" fill={activeColor.shadow} />
              </g>
            ) : null}

            <rect x="18" y="24" width="28" height="26" rx="4" fill={activeColor.main} />
            <rect x="20" y="22" width="24" height="30" rx="4" fill={activeColor.main} />
            <rect x="20" y="24" width="20" height="4" fill={activeColor.highlight} opacity="0.5" />
            <rect x="18" y="28" width="4" height="16" fill={activeColor.shadow} />

            {stage.isSage ? (
              <>
                <rect x="26" y="26" width="12" height="1" fill="#4f46e5" opacity="0.6" />
                <rect x="28" y="28" width="8" height="1" fill="#4f46e5" opacity="0.6" />
              </>
            ) : null}

            {costume === "astronaut" ? (
              <g>
                <rect x="26" y="42" width="12" height="8" rx="1" fill="#f1f5f9" />
                <rect x="28" y="44" width="2" height="2" fill="#ef4444" />
                <rect x="32" y="44" width="4" height="2" fill="#3b82f6" />
              </g>
            ) : null}

            {isDirty ? (
              <g opacity="0.72">
                <rect x="22" y="30" width="2" height="2" fill="#78350f" />
                <rect x="38" y="40" width="4" height="2" fill="#78350f" />
                <rect x="26" y="46" width="2" height="2" fill="#78350f" />
                <rect x="40" y="26" width="2" height="2" fill="#78350f" />
              </g>
            ) : null}

            <g style={{ transform: `translateY(${faceYOffset}px)` }}>
              {costume === "ninja" ? (
                <g>
                  <rect x="16" y="26" width="32" height="4" fill="#dc2626" />
                  <rect x="10" y={26 + Math.sin(frame * 0.12) * 1.4} width="6" height="2" fill="#b91c1c" />
                  <rect x="8" y={28 + Math.cos(frame * 0.1) * 1.4} width="4" height="2" fill="#b91c1c" />
                </g>
              ) : null}

              {isBlinking || isHeavyLid || state.eye_shape === "sleepy" ? (
                <>
                  <rect x="23" y="33" width="6" height="2" fill="#111827" />
                  <rect x="35" y="33" width="6" height="2" fill="#111827" />
                </>
              ) : (
                <>
                  <rect x="22" y="31" width="8" height={isWideEyed ? 7 : 6} fill="white" />
                  <rect x="34" y="31" width="8" height={isWideEyed ? 7 : 6} fill="white" />
                  <g style={{ transform: `translate(${eyeOffsetX}px, ${mood === "excited" ? -1 : 0}px)` }}>
                    <rect x="25" y="33" width="3" height="3" fill="#000" />
                    <rect x="37" y="33" width="3" height="3" fill="#000" />
                    <rect x="25" y="33" width="1" height="1" fill="white" />
                    <rect x="37" y="33" width="1" height="1" fill="white" />
                  </g>
                </>
              )}

              <g opacity={mood === "happy" || mood === "energized" ? 0.82 : 0.34}>
                <rect x="20" y="38" width="3" height="2" fill={isSick ? "#84cc16" : "#ef4444"} />
                <rect x="41" y="38" width="3" height="2" fill={isSick ? "#84cc16" : "#ef4444"} />
              </g>

              {mood === "happy" || mood === "excited" || mood === "energized" ? (
                <rect x="30" y="42" width="4" height={mouthOpen} fill="#111827" />
              ) : mood === "sleepy" || mood === "tired" ? (
                <rect x="30" y="44" width="4" height="1" fill="#111827" />
              ) : mood === "exhausted" || mood === "sick" ? (
                <rect x="29" y="44" width="6" height="1" fill="#111827" />
              ) : mood === "bored" ? (
                <rect x="30" y="44" width="4" height="1" fill="#111827" />
              ) : mood === "craving" ? (
                <rect x="28" y="44" width="8" height="2" fill="#111827" />
              ) : mood === "sad" || mood === "mad" ? (
                <rect x="29" y="43" width="6" height="1" fill="#111827" />
              ) : (
                <rect x="31" y="43" width="2" height={Math.max(1, mouthOpen - 1)} fill="#111827" />
              )}

              {costume === "astronaut" ? (
                <g>
                  <rect x="12" y="14" width="40" height="38" rx="16" fill="#7dd3fc" opacity="0.35" />
                  <rect x="16" y="18" width="10" height="6" rx="3" fill="#ffffff" opacity="0.55" />
                </g>
              ) : null}
            </g>

            {stage.hasHands ? (
              <g>
                <rect
                  x="12"
                  y={34 + (mood === "excited" ? -8 : 0) - handLift}
                  width="6"
                  height="6"
                  rx="1"
                  fill={stage.isCosmic ? "#6366f1" : costume === "astronaut" ? "#f1f5f9" : activeColor.highlight}
                />
                <rect
                  x="46"
                  y={34 + (mood === "excited" ? -8 : 0) - handLift * 0.75}
                  width="6"
                  height="6"
                  rx="1"
                  fill={stage.isCosmic ? "#6366f1" : costume === "astronaut" ? "#f1f5f9" : activeColor.highlight}
                />
              </g>
            ) : null}

            {costume === "wizard" && stage.hasHands ? (
              <g>
                <rect x="49" y="18" width="2" height="16" fill="#854d0e" />
                <rect x="48" y="16" width="4" height="4" fill="#facc15" />
              </g>
            ) : null}
          </>
        )}
      </g>

      {mood === "cleaning" ? (
        <g>
          <circle cx="26" cy="23" r="4" fill="#bae6fd" opacity="0.6" />
          <circle cx="38" cy="25" r="3" fill="#bae6fd" opacity="0.58" />
          <circle cx="33" cy="18" r="5" fill="#bae6fd" opacity="0.52" />
        </g>
      ) : null}
    </svg>
  );
}

function BioCostumeOverlay({ costume }: { costume: CostumeId }) {
  if (costume === "wizard") {
    return (
      <>
        <div className="pointer-events-none absolute left-1/2 top-[4%] h-24 w-28 -translate-x-1/2">
          <svg viewBox="0 0 120 96" className="h-full w-full">
            <polygon points="60,4 18,72 102,72" fill="#6d28d9" />
            <rect x="10" y="70" width="100" height="12" rx="6" fill="#581c87" />
            <circle cx="62" cy="38" r="5" fill="#facc15" />
          </svg>
        </div>
        <div className="pointer-events-none absolute bottom-[28%] right-[20%] h-24 w-10 rotate-[12deg]">
          <svg viewBox="0 0 40 120" className="h-full w-full">
            <rect x="17" y="8" width="6" height="86" rx="3" fill="#8b5a2b" />
            <rect x="11" y="0" width="18" height="18" rx="4" fill="#fde047" />
          </svg>
        </div>
      </>
    );
  }

  if (costume === "ninja") {
    return (
      <>
        <div className="pointer-events-none absolute left-1/2 top-[24%] h-10 w-40 -translate-x-1/2">
          <div className="absolute left-0 right-0 top-1/2 h-4 -translate-y-1/2 rounded-full bg-red-600/90 shadow-[0_0_18px_rgba(239,68,68,0.35)]" />
          <div className="absolute -right-2 top-1/2 h-2 w-8 -translate-y-1/2 rotate-[14deg] rounded-full bg-red-500/70" />
          <div className="absolute -right-3 top-[58%] h-2 w-6 -translate-y-1/2 -rotate-[8deg] rounded-full bg-red-700/70" />
        </div>
        <div className="pointer-events-none absolute left-[18%] top-[24%] h-32 w-14 -rotate-[28deg]">
          <svg viewBox="0 0 48 140" className="h-full w-full">
            <rect x="20" y="10" width="8" height="98" rx="3" fill="#cbd5e1" />
            <rect x="14" y="96" width="20" height="16" rx="3" fill="#334155" />
          </svg>
        </div>
      </>
    );
  }

  if (costume === "astronaut") {
    return (
      <>
        <div className="pointer-events-none absolute inset-[10%] rounded-[46%] border border-sky-200/55 bg-sky-200/10 shadow-[0_0_40px_rgba(125,211,252,0.18)]" />
        <div className="pointer-events-none absolute left-1/2 top-[20%] h-12 w-16 -translate-x-1/2 rounded-[24px] bg-white/30 blur-[2px]" />
        <div className="pointer-events-none absolute left-1/2 bottom-[18%] h-16 w-20 -translate-x-1/2 rounded-[18px] border border-slate-100/25 bg-white/25 backdrop-blur-[2px]">
          <div className="absolute left-3 top-4 h-3 w-3 rounded-full bg-red-400" />
          <div className="absolute right-3 top-4 h-3 w-8 rounded-full bg-sky-400" />
          <div className="absolute left-3 bottom-4 h-3 w-4 rounded-full bg-emerald-300/80" />
        </div>
      </>
    );
  }

  return null;
}

export function PixelPetStage({
  state,
  animation,
  emotion,
  dominantNeed,
  careStatus,
  speech,
  activeItemId,
  inventoryLabels = [],
  focusTarget = 2,
  rendererMode,
  costume,
  isDragActive,
  isCostumeFlashing = false,
  onClick,
  onDoubleClick,
  onDropItem,
}: PixelPetStageProps) {
  const [frame, setFrame] = useState(0);
  const [speechIndex, setSpeechIndex] = useState(0);
  const [pos, setPos] = useState<PositionState>({ x: 0, y: 0, vx: 2.6, vy: 1.5, dir: 1 });
  const [containerSize, setContainerSize] = useState({ width: 0, height: 0 });
  const containerRef = useRef<HTMLDivElement | null>(null);
  const frameRef = useRef(0);
  const moodRef = useRef<PixelMood>("idle");
  const needRef = useRef<NeedHint>("none");

  const visualAnimation = normalizeAnimation(animation);
  const mood = moodFromAnimation(visualAnimation, emotion, dominantNeed, careStatus, state);
  const stage = stageTraits(state.level);
  const IconComponent = activeItemId ? itemIcons[activeItemId] : undefined;
  const token = tokenForState(mood, dominantNeed, activeItemId);
  const basePetWidth = rendererMode === "bio" ? 580 : 380;
  const minPetWidth = rendererMode === "bio" ? 320 : 230;
  const widthByViewport = containerSize.width > 0 ? containerSize.width * (rendererMode === "bio" ? 0.78 : 0.62) : basePetWidth;
  const widthByHeight = containerSize.height > 0 ? containerSize.height * (rendererMode === "bio" ? 0.84 : 0.78) : basePetWidth;
  const petWidth = Math.round(clamp(Math.min(basePetWidth, widthByViewport, widthByHeight), minPetWidth, basePetWidth));
  const petHeight = Math.round(petWidth * (rendererMode === "bio" ? 1.08 : 0.92));

  useEffect(() => {
    moodRef.current = mood;
    needRef.current = dominantNeed;
  }, [dominantNeed, mood]);

  useEffect(() => {
    setSpeechIndex(0);
  }, [speech]);

  useEffect(() => {
    const node = containerRef.current;
    if (!node) {
      return;
    }

    const updateSize = () => {
      setContainerSize({
        width: node.clientWidth,
        height: node.clientHeight,
      });
    };

    updateSize();

    const observer = new ResizeObserver(() => updateSize());
    observer.observe(node);
    window.addEventListener("resize", updateSize);

    return () => {
      observer.disconnect();
      window.removeEventListener("resize", updateSize);
    };
  }, []);

  useEffect(() => {
    const loop = window.setInterval(() => {
      setFrame((value) => {
        const next = (value + 1) % 10000;
        frameRef.current = next;
        return next;
      });

      setSpeechIndex((value) => {
        if (!speech) {
          return 0;
        }
        return Math.min(speech.length + 8, value + 1);
      });

      setPos((current) => {
        const currentMood = moodRef.current;
        const currentNeed = needRef.current;
        const shouldCenter = ["evolving"].includes(currentMood);

        let maxX = 120;
        let maxY = 80;
        if (containerRef.current) {
          const rect = containerRef.current.getBoundingClientRect();
          maxX = Math.max(28, rect.width / 2 - petWidth / 2 - 56);
          maxY = Math.max(18, rect.height / 2 - petHeight / 2 - 76);
        }

        if (shouldCenter) {
          return {
            ...current,
            x: current.x + (0 - current.x) * 0.1,
            y: current.y + (0 - current.y) * 0.1,
          };
        }

        let { x, y, vx, vy, dir } = current;

        if (["food", "sleep", "hygiene"].includes(currentNeed)) {
          const targetX =
            currentNeed === "sleep" ? -maxX * 0.45 : currentNeed === "food" ? -maxX * 0.18 : maxX * 0.18;
          const targetY = currentNeed === "sleep" ? maxY * 0.16 : -maxY * 0.08;
          x += vx * 0.45 + (targetX - x) * 0.03;
          y += vy * 0.18 + (targetY - y) * 0.04;
          dir = targetX < x ? -1 : 1;
        } else if (currentNeed === "learning") {
          const targetX = maxX * 0.24;
          const targetY = -maxY * 0.1;
          x += vx * 0.3 + (targetX - x) * 0.03;
          y += vy * 0.16 + (targetY - y) * 0.035;
          dir = targetX < x ? -1 : 1;
        } else {
          x += vx * 0.92;
          y += vy * 0.82 + Math.sin(frameRef.current * 0.04) * 0.24;

          if (x >= maxX) {
            x = maxX;
            vx = -Math.abs(vx);
          }
          if (x <= -maxX) {
            x = -maxX;
            vx = Math.abs(vx);
          }
          if (y >= maxY) {
            y = maxY;
            vy = -Math.abs(vy);
          }
          if (y <= -maxY) {
            y = -maxY;
            vy = Math.abs(vy);
          }
          dir = vx >= 0 ? 1 : -1;
        }

        return { x, y, vx, vy, dir };
      });
    }, FRAME_MS);

    return () => window.clearInterval(loop);
  }, [petHeight, petWidth, speech]);

  function handleDragOver(event: DragEvent<HTMLDivElement>) {
    if (!onDropItem) {
      return;
    }
    event.preventDefault();
    event.dataTransfer.dropEffect = "copy";
  }

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    if (!onDropItem) {
      return;
    }
    event.preventDefault();
    const itemId = event.dataTransfer.getData("application/x-byteling-item") || event.dataTransfer.getData("text/plain");
    if (itemId) {
      onDropItem(itemId);
    }
  }

  const bubbleShift = clamp(pos.x * 0.72, -Math.min(180, containerSize.width * 0.24 || 180), Math.min(180, containerSize.width * 0.24 || 180));
  const speechText = speech ? speech.slice(0, speechIndex) : "";
  const stageSpeechText = speechText.length > 84 ? `${speechText.slice(0, 81).trimEnd()}...` : speechText;
  const inventoryThought = inventoryLabels.length ? inventoryLabels[frame % inventoryLabels.length] : "";
  const thoughtText = stageSpeechText ? "" : thoughtBubbleText(mood, dominantNeed, state, frame, inventoryThought);
  const costumePulse = isCostumeFlashing ? "stage-costume-flash" : "";
  const showConsumable = visualAnimation === "eat" || visualAnimation === "drink" || visualAnimation === "drink_milk";
  const propClass = propPositionClass(visualAnimation, rendererMode);
  const evolveAuraOpacity = mood === "evolving" ? 0.85 + Math.sin(frame * 0.35) * 0.12 : 0;
  const bubbleYShift = clamp(pos.y * 0.3 - petHeight * 0.48, -(containerSize.height * 0.28 || 180), -60);
  const bubbleMaxWidth = Math.min(360, Math.max(180, containerSize.width - 110));

  return (
    <div
      ref={containerRef}
      className={`relative h-full min-h-[540px] w-full overflow-hidden rounded-[34px] border border-white/8 bg-slate-950/80 sm:min-h-[600px] lg:min-h-[660px] ${isDragActive ? "ring-4 ring-cyan-300/55 ring-offset-4 ring-offset-slate-950" : ""}`}
      onClick={onClick}
      onDoubleClick={onDoubleClick}
      onDragOver={handleDragOver}
      onDrop={handleDrop}
      role="button"
      tabIndex={0}
      style={{ backgroundImage: sceneGlow(careStatus, dominantNeed) }}
    >
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top,_rgba(255,255,255,0.03),_transparent_36%),linear-gradient(180deg,_rgba(15,23,42,0.14),_rgba(2,6,23,0.58))]" />
      <div
        className="pointer-events-none absolute inset-0 opacity-15"
        style={{
          backgroundImage: "linear-gradient(rgba(148,163,184,0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.12) 1px, transparent 1px)",
          backgroundSize: "32px 32px",
        }}
      />
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_50%_100%,_rgba(34,211,238,0.08),_transparent_40%)]" />
      <div className="pointer-events-none absolute left-1/2 top-1/2 h-[52%] w-[48%] -translate-x-1/2 -translate-y-[42%] rounded-full bg-[radial-gradient(circle,_rgba(125,211,252,0.22),_rgba(99,102,241,0.12)_38%,_transparent_74%)] blur-3xl" />
      {mood === "evolving" ? (
        <>
          <div
            className="pointer-events-none absolute left-1/2 top-[48%] h-[56%] w-[44%] -translate-x-1/2 -translate-y-1/2 rounded-full border border-cyan-300/35 blur-[1px]"
            style={{ opacity: evolveAuraOpacity, boxShadow: "0 0 48px rgba(103,232,249,0.3), 0 0 90px rgba(129,140,248,0.18)" }}
          />
          <div
            className="pointer-events-none absolute left-1/2 top-[48%] h-[66%] w-[54%] -translate-x-1/2 -translate-y-1/2 rounded-full"
            style={{
              opacity: 0.4 + Math.sin(frame * 0.22) * 0.12,
              background:
                "radial-gradient(circle, rgba(255,255,255,0.18) 0%, rgba(125,211,252,0.24) 28%, rgba(99,102,241,0.18) 52%, transparent 74%)",
              filter: "blur(16px)",
            }}
          />
        </>
      ) : null}

      <div className="pointer-events-none absolute inset-x-5 top-5 flex items-start justify-between gap-4">
        <div className="rounded-full border border-white/10 bg-slate-950/65 px-4 py-2 text-[11px] uppercase tracking-[0.32em] text-cyan-200/80 shadow-[0_16px_32px_rgba(2,6,23,0.28)]">
          {state.current_room}
        </div>
        <div className="flex flex-wrap justify-end gap-2 text-[11px] uppercase tracking-[0.24em] text-slate-300">
          <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-2">{state.growth_stage}</span>
          <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-2">{rendererMode === "bio" ? "Avatar V2" : "Pixel fallback"}</span>
          <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-2">{costumeLabel(costume)}</span>
        </div>
      </div>

      {mood !== "idle" && mood !== "evolving" ? (
        <div className="pointer-events-none absolute left-1/2 top-[20%] -translate-x-1/2 text-5xl font-black italic uppercase tracking-tight text-white/6 lg:text-6xl">
          {mood}
        </div>
      ) : null}

      {(token || stageSpeechText || thoughtText) && (
        <div
          className="pointer-events-none absolute left-1/2 top-[10%] z-20 flex max-w-[min(72vw,520px)] -translate-x-1/2 flex-col items-center"
          style={{ transform: `translate(calc(-50% + ${bubbleShift}px), ${bubbleYShift}px)` }}
        >
          <div
            className="absolute left-1/2 top-full z-[-1] w-px bg-white/20"
            style={{ height: clamp(petHeight * 0.34, 36, 140), transform: "translateX(-50%)" }}
          />
          {token ? (
            <div className="mb-2 rounded-full border border-cyan-200/20 bg-slate-950/78 px-4 py-1 text-[10px] font-black uppercase tracking-[0.34em] text-cyan-200 shadow-[0_12px_24px_rgba(2,6,23,0.32)]">
              {token}
            </div>
          ) : null}
          {stageSpeechText ? (
            <div
              className="relative min-w-[180px] rounded-[24px] border border-slate-300/15 bg-white px-4 py-2.5 text-center text-[12px] font-semibold leading-5 text-slate-950 shadow-[0_20px_50px_rgba(2,6,23,0.55)]"
              style={{ maxWidth: bubbleMaxWidth }}
            >
              {stageSpeechText}
              <div className="absolute -bottom-2 left-1/2 h-4 w-4 -translate-x-1/2 rotate-45 border-b border-r border-slate-200 bg-white" />
            </div>
          ) : thoughtText ? (
            <div
              className="relative min-w-[160px] rounded-[28px] border border-slate-200/20 bg-white/92 px-5 py-3 text-center text-[21px] leading-none shadow-[0_20px_50px_rgba(2,6,23,0.45)]"
              style={{ maxWidth: bubbleMaxWidth }}
            >
              {thoughtText}
              <div className="absolute -bottom-2 left-[46%] h-5 w-5 rounded-full bg-white/92" />
              <div className="absolute -bottom-5 left-[41%] h-3 w-3 rounded-full bg-white/80" />
            </div>
          ) : null}
        </div>
      )}

      <div
        className="absolute left-1/2 top-[46%] z-10"
        style={{
          width: petWidth,
          height: petHeight,
          transform: `translate(calc(-50% + ${pos.x}px), calc(-50% + ${pos.y}px))`,
        }}
      >
        <div className={`relative h-full w-full ${costumePulse}`} style={{ transform: pos.dir === -1 ? "scaleX(-1)" : "none" }}>
          <div className="pointer-events-none absolute bottom-[8%] left-1/2 h-16 w-[62%] -translate-x-1/2 rounded-[999px] bg-black/40 blur-xl" />
          {rendererMode === "bio" ? (
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="relative flex h-full w-full items-center justify-center">
                <div className="pointer-events-none absolute inset-[10%] rounded-full bg-[radial-gradient(circle,_rgba(99,102,241,0.2),_rgba(34,211,238,0.08)_42%,_transparent_64%)] blur-2xl" />
                <div className="relative z-10 flex w-full items-center justify-center">
                  <AvatarV2 mood={avatarMoodFor(mood)} age={state.level} animation={visualAnimation} isDead={careStatus === "dead"} petName={state.pet_name} />
                </div>
                <BioCostumeOverlay costume={costume} />
              </div>
            </div>
          ) : (
            <PixelCreature mood={mood} animation={visualAnimation} frame={frame} focusTarget={focusTarget} state={state} costume={costume} />
          )}

          {showConsumable ? (
            <div
              className={`pointer-events-none absolute h-16 w-16 rounded-[22px] border border-cyan-200/20 bg-slate-950/65 p-2 shadow-[0_18px_30px_rgba(2,6,23,0.34)] ${propClass}`}
            >
              <ConsumableProp animation={visualAnimation} itemId={activeItemId} frame={frame} />
            </div>
          ) : IconComponent ? (
            <div
              className={`pointer-events-none absolute h-16 w-16 rounded-[22px] border border-cyan-200/20 bg-slate-950/65 p-2 shadow-[0_18px_30px_rgba(2,6,23,0.34)] ${propClass}`}
            >
              <IconComponent className="h-full w-full" />
            </div>
          ) : null}
        </div>
      </div>

      <div className="pointer-events-none absolute inset-x-5 bottom-5 flex items-end justify-between gap-4">
        <div className="rounded-full border border-white/10 bg-slate-950/65 px-4 py-2 text-[11px] uppercase tracking-[0.3em] text-indigo-200/80">
          {careStatus === "steady" ? "SIMULATION STABLE" : careStatus}
        </div>
        <div className="rounded-full border border-white/10 bg-slate-950/65 px-4 py-2 text-[11px] uppercase tracking-[0.3em] text-slate-300">
          {dominantNeed === "none" ? "no dominant need" : dominantNeed}
        </div>
      </div>
    </div>
  );
}
