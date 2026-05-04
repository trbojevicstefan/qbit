import type { NeedHint } from "../types";

export type ItemCategory = "care" | "feed" | "play" | "clean" | "rest" | "learn" | "focus" | "ritual" | "bond";

export interface ItemMeta {
  itemId: string;
  label: string;
  detail: string;
  category: ItemCategory;
  needs: NeedHint[];
}

export const ITEM_CATALOG: Record<string, ItemMeta> = {
  shell_warmth: {
    itemId: "shell_warmth",
    label: "Shell Warmth",
    detail: "Warm the egg and keep the hatchling settled.",
    category: "care",
    needs: ["food", "affection", "none"],
  },
  milk_bottle: {
    itemId: "milk_bottle",
    label: "Milk Bottle",
    detail: "A gentle infant feed with a comfort bonus.",
    category: "feed",
    needs: ["food"],
  },
  soft_food_bowl: {
    itemId: "soft_food_bowl",
    label: "Soft Food Bowl",
    detail: "A proper meal once the pet grows past infancy.",
    category: "feed",
    needs: ["food"],
  },
  fruit_snack: {
    itemId: "fruit_snack",
    label: "Fruit Snack",
    detail: "A lighter bite for a fast hunger dip.",
    category: "feed",
    needs: ["food", "play"],
  },
  water_cup: {
    itemId: "water_cup",
    label: "Water Cup",
    detail: "Steadies focus without stimulants.",
    category: "feed",
    needs: ["food", "learning"],
  },
  blanket: {
    itemId: "blanket",
    label: "Blanket",
    detail: "Basic rest and comfort for early growth.",
    category: "rest",
    needs: ["sleep", "affection"],
  },
  weighted_blanket: {
    itemId: "weighted_blanket",
    label: "Weighted Blanket",
    detail: "Deep rest for older forms.",
    category: "rest",
    needs: ["sleep", "craving"],
  },
  sleeping_moss: {
    itemId: "sleeping_moss",
    label: "Sleeping Moss",
    detail: "Late-stage rest aid with a calmer vibe.",
    category: "rest",
    needs: ["sleep"],
  },
  toy_block: {
    itemId: "toy_block",
    label: "Toy Block",
    detail: "Fast play and curiosity gain.",
    category: "play",
    needs: ["play", "affection"],
  },
  rubber_duck: {
    itemId: "rubber_duck",
    label: "Rubber Duck",
    detail: "Turns cleanup into playful care.",
    category: "play",
    needs: ["play", "hygiene"],
  },
  rattle: {
    itemId: "rattle",
    label: "Rattle",
    detail: "Early sensory play for infant stages.",
    category: "play",
    needs: ["play"],
  },
  music_box: {
    itemId: "music_box",
    label: "Music Box",
    detail: "Soothing sound with a small mood lift.",
    category: "play",
    needs: ["play", "sleep", "affection"],
  },
  quiet_comet: {
    itemId: "quiet_comet",
    label: "Quiet Comet",
    detail: "Cosmic late-game play with low chaos.",
    category: "play",
    needs: ["play"],
  },
  soap_bubble: {
    itemId: "soap_bubble",
    label: "Soap Bubble",
    detail: "Quick clean with a playful feel.",
    category: "clean",
    needs: ["hygiene"],
  },
  bubble_bath: {
    itemId: "bubble_bath",
    label: "Bubble Bath",
    detail: "Strong hygiene reset plus mood recovery.",
    category: "clean",
    needs: ["hygiene"],
  },
  soft_towel: {
    itemId: "soft_towel",
    label: "Soft Towel",
    detail: "Gentle cleanup without a full bath.",
    category: "clean",
    needs: ["hygiene"],
  },
  flash_card: {
    itemId: "flash_card",
    label: "Flash Card",
    detail: "Simple structured study for learner stages.",
    category: "learn",
    needs: ["learning"],
  },
  story_book: {
    itemId: "story_book",
    label: "Story Book",
    detail: "Narrative learning with a softer tone.",
    category: "learn",
    needs: ["learning", "affection"],
  },
  puzzle_piece: {
    itemId: "puzzle_piece",
    label: "Puzzle Piece",
    detail: "Pattern-solving that boosts focus.",
    category: "learn",
    needs: ["learning"],
  },
  idea_seed: {
    itemId: "idea_seed",
    label: "Idea Seed",
    detail: "Plants a new thought for the pet to grow.",
    category: "learn",
    needs: ["learning"],
  },
  memory_journal: {
    itemId: "memory_journal",
    label: "Memory Journal",
    detail: "Connects learning with shared history.",
    category: "learn",
    needs: ["learning", "affection"],
  },
  study_desk: {
    itemId: "study_desk",
    label: "Study Desk",
    detail: "Focused work mode for companion stages.",
    category: "learn",
    needs: ["learning"],
  },
  focus_timer: {
    itemId: "focus_timer",
    label: "Focus Timer",
    detail: "A clean work interval with a strong focus bump.",
    category: "focus",
    needs: ["learning"],
  },
  mentor_scroll: {
    itemId: "mentor_scroll",
    label: "Mentor Scroll",
    detail: "Turns memory into something teachable.",
    category: "learn",
    needs: ["learning"],
  },
  crystal_seed: {
    itemId: "crystal_seed",
    label: "Crystal Seed",
    detail: "Ancient growth catalyst with a brighter edge.",
    category: "learn",
    needs: ["learning"],
  },
  constellation_map: {
    itemId: "constellation_map",
    label: "Constellation Map",
    detail: "Links distant patterns across later stages.",
    category: "learn",
    needs: ["learning"],
  },
  orbit_glass: {
    itemId: "orbit_glass",
    label: "Orbit Glass",
    detail: "Sharper late-stage thought routing.",
    category: "learn",
    needs: ["learning"],
  },
  skill_chime: {
    itemId: "skill_chime",
    label: "Skill Chime",
    detail: "A ritual marker for higher-order growth.",
    category: "learn",
    needs: ["learning"],
  },
  aura_lantern: {
    itemId: "aura_lantern",
    label: "Aura Lantern",
    detail: "Steadies older forms during focus work.",
    category: "focus",
    needs: ["learning"],
  },
  star_chime: {
    itemId: "star_chime",
    label: "Star Chime",
    detail: "Cosmic resonance for very late stages.",
    category: "learn",
    needs: ["learning"],
  },
  tea_cup: {
    itemId: "tea_cup",
    label: "Tea Cup",
    detail: "Warm focus without the hard edge of coffee.",
    category: "focus",
    needs: ["learning", "craving"],
  },
  coffee_cup: {
    itemId: "coffee_cup",
    label: "Coffee Cup",
    detail: "Bigger focus lift with tolerance cost.",
    category: "focus",
    needs: ["learning"],
  },
  espresso_shot: {
    itemId: "espresso_shot",
    label: "Espresso Shot",
    detail: "Sharp burst of work energy for companions.",
    category: "focus",
    needs: ["learning"],
  },
  deep_tea: {
    itemId: "deep_tea",
    label: "Deep Tea",
    detail: "Late-stage focus warmth without espresso strain.",
    category: "focus",
    needs: ["learning", "craving"],
  },
  smoke_break: {
    itemId: "smoke_break",
    label: "Smoke Break",
    detail: "Relieves tension but deepens the habit.",
    category: "ritual",
    needs: ["craving"],
  },
  cigar_break: {
    itemId: "cigar_break",
    label: "Cigar Break",
    detail: "A heavier ritual with a stronger downside.",
    category: "ritual",
    needs: ["craving"],
  },
  breathing_break: {
    itemId: "breathing_break",
    label: "Breathing Break",
    detail: "A healthier way to ride out cravings.",
    category: "ritual",
    needs: ["craving", "sleep"],
  },
  heart_pat: {
    itemId: "heart_pat",
    label: "Heart Pat",
    detail: "Pure affection and trust-building.",
    category: "bond",
    needs: ["affection", "play", "none"],
  },
};

export const BASE_ITEM_IDS = ["heart_pat"] as const;
export const EGG_ITEM_IDS = ["shell_warmth"] as const;
export const PRD_ITEM_IDS = [
  "shell_warmth",
  "heart_pat",
  "milk_bottle",
  "blanket",
  "rattle",
  "music_box",
  "soft_food_bowl",
  "water_cup",
  "toy_block",
  "soap_bubble",
  "soft_towel",
  "flash_card",
  "story_book",
  "puzzle_piece",
  "memory_journal",
  "study_desk",
  "weighted_blanket",
] as const;

export function getItemMeta(itemId: string): ItemMeta {
  return (
    ITEM_CATALOG[itemId] ?? {
      itemId,
      label: itemId.replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase()),
      detail: "Unlocked item ready for use.",
      category: "care",
      needs: ["none"],
    }
  );
}
