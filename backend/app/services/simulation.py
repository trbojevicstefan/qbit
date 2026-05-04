from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Iterable

from ..models import (
    ActionType,
    Animation,
    Emotion,
    GrowthStage,
    Intent,
    InteractionRequest,
    InteractionResult,
    LifeState,
    NeedHint,
    PetDerivedState,
    PetEvent,
    PetRecord,
    PetResponse,
    PetState,
    PetView,
    SafeStateComment,
)


STAGE_MIN_LEVELS: list[tuple[int, GrowthStage]] = [
    (1, GrowthStage.egg),
    (2, GrowthStage.infant),
    (4, GrowthStage.toddler),
    (7, GrowthStage.learner),
    (12, GrowthStage.companion),
    (20, GrowthStage.sage_companion),
]

STAGE_REWARDS: dict[GrowthStage, dict[str, list[str]]] = {
    GrowthStage.infant: {"items": ["milk_bottle", "blanket", "rattle", "music_box"], "skills": ["soothe", "bond"]},
    GrowthStage.toddler: {
        "items": ["soft_food_bowl", "water_cup", "toy_block", "soap_bubble", "soft_towel"],
        "skills": ["play", "copy"],
    },
    GrowthStage.learner: {"items": ["flash_card", "story_book", "puzzle_piece"], "skills": ["learn", "reflect", "gesture"]},
    GrowthStage.companion: {
        "items": ["memory_journal", "study_desk", "weighted_blanket"],
        "skills": ["remember"],
    },
    GrowthStage.sage_companion: {"items": [], "skills": []},
}

STRICT_UNLOCKED_ITEMS = {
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
}

STRICT_UNLOCKED_SKILLS = {
    "soothe",
    "bond",
    "play",
    "copy",
    "learn",
    "reflect",
    "gesture",
    "remember",
}

HIDDEN_LEGACY_ITEMS = {
    "fruit_snack",
    "rubber_duck",
    "bubble_bath",
    "idea_seed",
    "focus_timer",
    "tea_cup",
    "coffee_cup",
    "espresso_shot",
    "smoke_break",
    "cigar_break",
    "breathing_break",
    "skill_chime",
    "aura_lantern",
    "mentor_scroll",
    "sleeping_moss",
    "crystal_seed",
    "constellation_map",
    "deep_tea",
    "star_chime",
    "orbit_glass",
    "quiet_comet",
}

ITEM_RULES: dict[str, dict[str, object]] = {
    "shell_warmth": {
        "allowed": {GrowthStage.egg},
        "animation": Animation.cuddle,
        "emotion": Emotion.content,
        "intent": Intent.seek_affection,
        "speech": {
            GrowthStage.egg: "Warm shell.",
        },
        "effect": {"hunger": -8, "energy": 5, "mood": 6, "trust": 4, "xp": 3},
        "comment": SafeStateComment.ok,
    },
    "milk_bottle": {
        "allowed": {GrowthStage.infant},
        "animation": Animation.drink_milk,
        "emotion": Emotion.content,
        "intent": Intent.consume_item,
        "speech": {
            GrowthStage.egg: "I am too small for this.",
            GrowthStage.infant: "Mmm. Warm milk.",
            GrowthStage.toddler: "I still like milk.",
            GrowthStage.learner: "That was comforting.",
            GrowthStage.companion: "You still know what I need.",
            GrowthStage.sage_companion: "A familiar kindness.",
        },
        "effect": {"hunger": -35, "energy": 6, "mood": 8, "trust": 6, "xp": 8},
        "comment": SafeStateComment.feeding_success,
    },
    "soft_food_bowl": {
        "allowed": {GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.eat,
        "emotion": Emotion.content,
        "intent": Intent.consume_item,
        "speech": {
            GrowthStage.toddler: "Yum. More please.",
            GrowthStage.learner: "That tastes good.",
            GrowthStage.companion: "This hits the spot.",
            GrowthStage.sage_companion: "A proper meal. Thank you.",
        },
        "effect": {"hunger": -30, "energy": 4, "mood": 6, "trust": 4, "xp": 6},
        "comment": SafeStateComment.feeding_success,
    },
    "blanket": {
        "allowed": {GrowthStage.egg, GrowthStage.infant, GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.sleep,
        "emotion": Emotion.sleepy,
        "intent": Intent.sleep,
        "speech": {
            GrowthStage.egg: "Warm...",
            GrowthStage.infant: "Snug.",
            GrowthStage.toddler: "Cozy now.",
            GrowthStage.learner: "I can rest here.",
            GrowthStage.companion: "This still feels like home.",
            GrowthStage.sage_companion: "Rest is part of growth.",
        },
        "effect": {"energy": 18, "mood": 5, "trust": 3, "xp": 4},
        "comment": SafeStateComment.sleeping_success,
    },
    "soap_bubble": {
        "allowed": {GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.bathe,
        "emotion": Emotion.happy,
        "intent": Intent.clean,
        "speech": {
            GrowthStage.toddler: "Shiny!",
            GrowthStage.learner: "I feel fresh.",
            GrowthStage.companion: "That was nice.",
            GrowthStage.sage_companion: "A clean room helps a clear mind.",
        },
        "effect": {"hygiene": 25, "mood": 3, "xp": 4},
        "comment": SafeStateComment.cleaning_success,
    },
    "soft_towel": {
        "allowed": {GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.bathe,
        "emotion": Emotion.content,
        "intent": Intent.clean,
        "speech": {
            GrowthStage.toddler: "Soft.",
            GrowthStage.learner: "Gentle clean.",
            GrowthStage.companion: "That helped.",
            GrowthStage.sage_companion: "Small care matters.",
        },
        "effect": {"hygiene": 14, "mood": 2, "trust": 2, "xp": 3},
        "comment": SafeStateComment.cleaning_success,
    },
    "bubble_bath": {
        "allowed": {GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.bathe,
        "emotion": Emotion.happy,
        "intent": Intent.clean,
        "speech": {
            GrowthStage.toddler: "Bubbles!",
            GrowthStage.learner: "Bath sparkle.",
            GrowthStage.companion: "I feel reset.",
            GrowthStage.sage_companion: "A clearer shell.",
        },
        "effect": {"hygiene": 36, "mood": 8, "energy": -2, "hunger": 3, "xp": 5},
        "comment": SafeStateComment.cleaning_success,
    },
    "water_cup": {
        "allowed": {GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.drink,
        "emotion": Emotion.content,
        "intent": Intent.consume_item,
        "speech": {
            GrowthStage.toddler: "Cool water.",
            GrowthStage.learner: "Hydrated.",
            GrowthStage.companion: "That steadied me.",
            GrowthStage.sage_companion: "Simple and good.",
        },
        "effect": {"hunger": -8, "energy": 3, "focus": 2, "xp": 2},
        "comment": SafeStateComment.ok,
    },
    "fruit_snack": {
        "allowed": {GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.eat,
        "emotion": Emotion.happy,
        "intent": Intent.consume_item,
        "speech": {
            GrowthStage.toddler: "Sweet bite.",
            GrowthStage.learner: "Crunchy.",
            GrowthStage.companion: "Light snack.",
            GrowthStage.sage_companion: "A bright little bite.",
        },
        "effect": {"hunger": -18, "energy": 4, "mood": 4, "xp": 4},
        "comment": SafeStateComment.feeding_success,
    },
    "rubber_duck": {
        "allowed": {GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.play,
        "emotion": Emotion.excited,
        "intent": Intent.play,
        "speech": {
            GrowthStage.toddler: "Quack!",
            GrowthStage.learner: "Bath toy.",
            GrowthStage.companion: "Tiny ridiculous duck.",
            GrowthStage.sage_companion: "Play keeps the roots soft.",
        },
        "effect": {"mood": 10, "hygiene": 4, "energy": -3, "xp": 4},
        "comment": SafeStateComment.ok,
    },
    "music_box": {
        "allowed": {GrowthStage.infant, GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.happy_bounce,
        "emotion": Emotion.content,
        "intent": Intent.play,
        "speech": {
            GrowthStage.infant: "La.",
            GrowthStage.toddler: "Again song.",
            GrowthStage.learner: "I know that tune.",
            GrowthStage.companion: "That song is familiar.",
            GrowthStage.sage_companion: "Old melody, new leaf.",
        },
        "effect": {"mood": 9, "trust": 4, "energy": -2, "xp": 3},
        "comment": SafeStateComment.ok,
    },
    "flash_card": {
        "allowed": {GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.study,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.learner: "I learned something.",
            GrowthStage.companion: "That clicked in my head.",
            GrowthStage.sage_companion: "I can carry this forward.",
        },
        "effect": {"curiosity": 10, "vocabulary_level": 1, "knowledge_level": 1, "focus": -8, "xp": 6},
        "comment": SafeStateComment.learning_success,
    },
    "toy_block": {
        "allowed": {GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.play,
        "emotion": Emotion.excited,
        "intent": Intent.play,
        "speech": {
            GrowthStage.toddler: "Again!",
            GrowthStage.learner: "That was fun.",
            GrowthStage.companion: "Let's keep building.",
            GrowthStage.sage_companion: "Play helps ideas stick.",
        },
        "effect": {"mood": 12, "curiosity": 5, "energy": -6, "xp": 5},
        "comment": SafeStateComment.ok,
    },
    "heart_pat": {
        "allowed": {GrowthStage.egg, GrowthStage.infant, GrowthStage.toddler, GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.cuddle,
        "emotion": Emotion.happy,
        "intent": Intent.seek_affection,
        "speech": {
            GrowthStage.egg: "wiggle...",
            GrowthStage.infant: "Hap.",
            GrowthStage.toddler: "I like that.",
            GrowthStage.learner: "That helps me settle.",
            GrowthStage.companion: "I needed that.",
            GrowthStage.sage_companion: "A steady kind of love.",
        },
        "effect": {"mood": 10, "trust": 8, "bond_level": 1, "xp": 3},
        "comment": SafeStateComment.ok,
    },
    "rattle": {
        "allowed": {GrowthStage.infant, GrowthStage.toddler},
        "animation": Animation.hop,
        "emotion": Emotion.excited,
        "intent": Intent.play,
        "speech": {
            GrowthStage.infant: "Brrr!",
            GrowthStage.toddler: "That makes a nice sound.",
        },
        "effect": {"mood": 8, "curiosity": 4, "energy": -2, "xp": 3},
        "comment": SafeStateComment.ok,
    },
    "story_book": {
        "allowed": {GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.study,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.learner: "Read it again.",
            GrowthStage.companion: "I like this story.",
            GrowthStage.sage_companion: "Stories are memory with shape.",
        },
        "effect": {"curiosity": 8, "knowledge_level": 1, "focus": 4, "xp": 5},
        "comment": SafeStateComment.learning_success,
    },
    "puzzle_piece": {
        "allowed": {GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.study,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.learner: "Piece fits.",
            GrowthStage.companion: "I see the pattern.",
            GrowthStage.sage_companion: "Small pieces, big map.",
        },
        "effect": {"curiosity": 6, "knowledge_level": 1, "focus": 8, "energy": -3, "hunger": 4, "xp": 5},
        "comment": SafeStateComment.learning_success,
    },
    "idea_seed": {
        "allowed": {GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.thinking,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.learner: "Idea seed.",
            GrowthStage.companion: "I can grow this.",
            GrowthStage.sage_companion: "A thought took root.",
        },
        "effect": {"curiosity": 8, "knowledge_level": 1, "focus": 6, "energy": -2, "xp": 5},
        "comment": SafeStateComment.learning_success,
    },
    "memory_journal": {
        "allowed": {GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.study,
        "emotion": Emotion.proud,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.companion: "I remember us.",
            GrowthStage.sage_companion: "Memory has roots.",
        },
        "effect": {"knowledge_level": 1, "bond_level": 1, "focus": 10, "energy": -4, "hunger": 5, "xp": 6},
        "comment": SafeStateComment.learning_success,
    },
    "study_desk": {
        "allowed": {GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.focus,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.companion: "Work mode.",
            GrowthStage.sage_companion: "Let us refine this.",
        },
        "effect": {"curiosity": 4, "knowledge_level": 1, "focus": 18, "energy": -6, "hunger": 7, "xp": 7},
        "comment": SafeStateComment.learning_success,
    },
    "focus_timer": {
        "allowed": {GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.focus,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.companion: "Focus window.",
            GrowthStage.sage_companion: "A clean interval.",
        },
        "effect": {"curiosity": 3, "knowledge_level": 1, "focus": 22, "energy": -5, "hunger": 6, "xp": 6},
        "comment": SafeStateComment.learning_success,
    },
    "weighted_blanket": {
        "allowed": {GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.sleep,
        "emotion": Emotion.sleepy,
        "intent": Intent.sleep,
        "speech": {
            GrowthStage.companion: "Heavy cozy.",
            GrowthStage.sage_companion: "Weight, then rest.",
        },
        "effect": {"energy": 26, "mood": 6, "trust": 3, "hunger": 4, "xp": 4},
        "comment": SafeStateComment.sleeping_success,
    },
    "tea_cup": {
        "allowed": {GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.drink,
        "emotion": Emotion.content,
        "intent": Intent.consume_item,
        "speech": {
            GrowthStage.learner: "Warm tea.",
            GrowthStage.companion: "Gentle focus.",
            GrowthStage.sage_companion: "Steady warmth.",
        },
        "effect": {"energy": 3, "focus": 9, "mood": 5, "hunger": 2, "xp": 3},
        "comment": SafeStateComment.ok,
    },
    "coffee_cup": {
        "allowed": {GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.drink,
        "emotion": Emotion.curious,
        "intent": Intent.consume_item,
        "speech": {
            GrowthStage.learner: "Bitter focus.",
            GrowthStage.companion: "Coffee helps.",
            GrowthStage.sage_companion: "A measured cup.",
        },
        "effect": {"energy": 10, "focus": 16, "mood": 3, "hunger": 4, "coffee_tolerance": 8, "xp": 4},
        "comment": SafeStateComment.ok,
    },
    "espresso_shot": {
        "allowed": {GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.drink,
        "emotion": Emotion.excited,
        "intent": Intent.consume_item,
        "speech": {
            GrowthStage.companion: "Fast ideas.",
            GrowthStage.sage_companion: "Sharp, then steady.",
        },
        "effect": {"energy": 16, "focus": 20, "mood": 2, "hunger": 6, "health": -2, "coffee_tolerance": 12, "xp": 5},
        "comment": SafeStateComment.ok,
    },
    "smoke_break": {
        "allowed": {GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.smoke,
        "emotion": Emotion.shy,
        "intent": Intent.seek_affection,
        "speech": {
            GrowthStage.learner: "Quiet break.",
            GrowthStage.companion: "I needed air.",
            GrowthStage.sage_companion: "A risky ritual.",
        },
        "effect": {"mood": 12, "focus": 5, "energy": -4, "hygiene": -8, "health": -3, "hunger": 4, "smoke_dependency": 18, "xp": 2},
        "comment": SafeStateComment.ok,
    },
    "cigar_break": {
        "allowed": {GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.cigar,
        "emotion": Emotion.content,
        "intent": Intent.seek_affection,
        "speech": {
            GrowthStage.companion: "Long break.",
            GrowthStage.sage_companion: "Heavy ritual.",
        },
        "effect": {"mood": 16, "focus": 6, "energy": -6, "hygiene": -10, "health": -4, "hunger": 5, "smoke_dependency": 22, "xp": 2},
        "comment": SafeStateComment.ok,
    },
    "breathing_break": {
        "allowed": {GrowthStage.learner, GrowthStage.companion, GrowthStage.sage_companion},
        "animation": Animation.breathe,
        "emotion": Emotion.content,
        "intent": Intent.seek_affection,
        "speech": {
            GrowthStage.learner: "Slow breath.",
            GrowthStage.companion: "That helped.",
            GrowthStage.sage_companion: "Craving passed.",
        },
        "effect": {"mood": 7, "focus": 4, "energy": 3, "health": 1, "smoke_dependency": -12, "xp": 3},
        "comment": SafeStateComment.ok,
    },
    "skill_chime": {
        "allowed": {GrowthStage.sage_companion, GrowthStage.elder_companion, GrowthStage.ancient_companion, GrowthStage.cosmic_companion},
        "animation": Animation.evolve,
        "emotion": Emotion.proud,
        "intent": Intent.celebrate,
        "speech": {
            GrowthStage.sage_companion: "I can teach back.",
        },
        "effect": {"curiosity": 5, "knowledge_level": 2, "bond_level": 1, "focus": 10, "xp": 8},
        "comment": SafeStateComment.learning_success,
    },
    "aura_lantern": {
        "allowed": {GrowthStage.elder_companion, GrowthStage.ancient_companion, GrowthStage.cosmic_companion},
        "animation": Animation.focus,
        "emotion": Emotion.proud,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.elder_companion: "Aura steady.",
            GrowthStage.ancient_companion: "Old light.",
            GrowthStage.cosmic_companion: "Signal held.",
        },
        "effect": {"focus": 18, "knowledge_level": 1, "bond_level": 1, "mood": 4, "xp": 8},
        "comment": SafeStateComment.learning_success,
    },
    "mentor_scroll": {
        "allowed": {GrowthStage.elder_companion, GrowthStage.ancient_companion, GrowthStage.cosmic_companion},
        "animation": Animation.thinking,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.elder_companion: "Teach forward.",
            GrowthStage.ancient_companion: "Pattern saved.",
            GrowthStage.cosmic_companion: "Lesson becomes orbit.",
        },
        "effect": {"curiosity": 6, "knowledge_level": 2, "focus": 8, "energy": -4, "hunger": 5, "xp": 9},
        "comment": SafeStateComment.learning_success,
    },
    "sleeping_moss": {
        "allowed": {GrowthStage.elder_companion, GrowthStage.ancient_companion, GrowthStage.cosmic_companion},
        "animation": Animation.breathe,
        "emotion": Emotion.sleepy,
        "intent": Intent.sleep,
        "speech": {
            GrowthStage.elder_companion: "Moss quiet.",
            GrowthStage.ancient_companion: "Deep rest.",
            GrowthStage.cosmic_companion: "Orbit slows.",
        },
        "effect": {"energy": 30, "mood": 7, "health": 1, "trust": 4, "hunger": 5, "xp": 6},
        "comment": SafeStateComment.sleeping_success,
    },
    "crystal_seed": {
        "allowed": {GrowthStage.ancient_companion, GrowthStage.cosmic_companion},
        "animation": Animation.evolve,
        "emotion": Emotion.proud,
        "intent": Intent.celebrate,
        "speech": {
            GrowthStage.ancient_companion: "Crystal root.",
            GrowthStage.cosmic_companion: "Rooted star.",
        },
        "effect": {"curiosity": 8, "knowledge_level": 2, "bond_level": 1, "focus": 12, "xp": 10},
        "comment": SafeStateComment.learning_success,
    },
    "constellation_map": {
        "allowed": {GrowthStage.ancient_companion, GrowthStage.cosmic_companion},
        "animation": Animation.focus,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.ancient_companion: "Stars line up.",
            GrowthStage.cosmic_companion: "I see the route.",
        },
        "effect": {"curiosity": 10, "knowledge_level": 2, "focus": 16, "energy": -5, "xp": 9},
        "comment": SafeStateComment.learning_success,
    },
    "deep_tea": {
        "allowed": {GrowthStage.ancient_companion, GrowthStage.cosmic_companion},
        "animation": Animation.drink,
        "emotion": Emotion.content,
        "intent": Intent.consume_item,
        "speech": {
            GrowthStage.ancient_companion: "Deep tea.",
            GrowthStage.cosmic_companion: "Warm comet.",
        },
        "effect": {"energy": 6, "focus": 14, "mood": 8, "hunger": 2, "xp": 5},
        "comment": SafeStateComment.ok,
    },
    "star_chime": {
        "allowed": {GrowthStage.cosmic_companion},
        "animation": Animation.evolve,
        "emotion": Emotion.proud,
        "intent": Intent.celebrate,
        "speech": {
            GrowthStage.cosmic_companion: "Star chime.",
        },
        "effect": {"curiosity": 8, "knowledge_level": 3, "bond_level": 2, "focus": 16, "xp": 12},
        "comment": SafeStateComment.learning_success,
    },
    "orbit_glass": {
        "allowed": {GrowthStage.cosmic_companion},
        "animation": Animation.focus,
        "emotion": Emotion.curious,
        "intent": Intent.learn,
        "speech": {
            GrowthStage.cosmic_companion: "Orbit clear.",
        },
        "effect": {"curiosity": 10, "knowledge_level": 2, "focus": 20, "energy": -6, "xp": 10},
        "comment": SafeStateComment.learning_success,
    },
    "quiet_comet": {
        "allowed": {GrowthStage.cosmic_companion},
        "animation": Animation.play,
        "emotion": Emotion.excited,
        "intent": Intent.play,
        "speech": {
            GrowthStage.cosmic_companion: "Comet play.",
        },
        "effect": {"mood": 14, "curiosity": 6, "energy": -5, "hunger": 5, "xp": 8},
        "comment": SafeStateComment.ok,
    },
}

MAX_OFFLINE_MINUTES = 12 * 60
EGG_DEATH_MINUTES = 24 * 60
ATTENTION_THRESHOLDS: tuple[tuple[int, int], ...] = ((30, 1), (60, 2), (120, 3), (180, 4))
ANNOYING_ITEMS = {"tickle_giggle", "excuse_loop", "tease_name"}
FILLING_ITEMS = {"shell_warmth", "milk_bottle", "soft_food_bowl", "fruit_snack"}
WORD_RE = re.compile(r"[A-Za-z0-9']+")
STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "from",
    "how",
    "i",
    "if",
    "in",
    "is",
    "it",
    "me",
    "my",
    "of",
    "on",
    "or",
    "our",
    "so",
    "than",
    "that",
    "the",
    "their",
    "them",
    "then",
    "there",
    "these",
    "they",
    "this",
    "to",
    "us",
    "we",
    "what",
    "when",
    "where",
    "who",
    "why",
    "with",
    "you",
    "your",
}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _clamp(value: int, lower: int = 0, upper: int = 100) -> int:
    return max(lower, min(upper, value))


def _resolve_growth_stage(level: int) -> GrowthStage:
    stage = GrowthStage.egg
    for minimum_level, candidate in STAGE_MIN_LEVELS:
        if level >= minimum_level:
            stage = candidate
    return stage


def _next_distinct_growth_stage(level: int) -> GrowthStage:
    current = _resolve_growth_stage(level)
    for minimum_level, candidate in STAGE_MIN_LEVELS:
        if minimum_level > level and candidate != current:
            return candidate
    return current


def xp_to_next_level(level: int) -> int:
    return 18 + max(0, level - 1) * 8


def _stage_min_level(stage: GrowthStage) -> int:
    for minimum_level, candidate in STAGE_MIN_LEVELS:
        if candidate == stage:
            return minimum_level
    return 1


def _sync_growth_stage(state: PetState) -> bool:
    expected_stage = _resolve_growth_stage(state.level)
    if expected_stage == state.growth_stage:
        return False
    state.growth_stage = expected_stage
    _unlock_for_stage(state)
    return True


def create_default_state(
    pet_name: str = "Byteling",
    player_name: str = "Player",
    *,
    player_role: str = "caregiver",
    business_role: str = "CEO",
    company_name: str = "Qbit",
    project_name: str = "Project Hatchling",
    body_color: str = "#ffc857",
    eye_shape: str = "round",
    profile_completed: bool = False,
) -> PetState:
    now = _utcnow()
    return PetState(
        pet_name=pet_name,
        player_name=player_name,
        player_role=player_role,
        business_role=business_role,
        company_name=company_name,
        project_name=project_name,
        body_color=body_color,
        eye_shape=eye_shape,  # type: ignore[arg-type]
        profile_completed=profile_completed,
        growth_stage=GrowthStage.egg,
        level=1,
        xp=0,
        hunger=20,
        energy=80,
        hygiene=100,
        curiosity=20,
        mood=70,
        trust=0,
        health=95,
        focus=20,
        coffee_tolerance=0,
        smoke_dependency=0,
        vocabulary_level=0,
        knowledge_level=0,
        bond_level=0,
        current_room="Nursery",
        unlocked_skills=[],
        unlocked_items=[],
        memory_summary="A new hatchling is waiting to meet its person.",
        last_seen_at=now,
        last_care_at=now,
        last_smoke_break_at=None,
        attention_prompt_level=0,
        life_state=LifeState.alive,
        died_at=None,
        death_reason=None,
    )


def create_default_record(
    pet_name: str = "Byteling",
    player_name: str = "Player",
    *,
    player_role: str = "caregiver",
    business_role: str = "CEO",
    company_name: str = "Qbit",
    project_name: str = "Project Hatchling",
    body_color: str = "#ffc857",
    eye_shape: str = "round",
    profile_completed: bool = False,
) -> PetRecord:
    return PetRecord(
        state=create_default_state(
            pet_name,
            player_name,
            player_role=player_role,
            business_role=business_role,
            company_name=company_name,
            project_name=project_name,
            body_color=body_color,
            eye_shape=eye_shape,
            profile_completed=profile_completed,
        ),
        events=[],
    )


def normalize_state_for_prd(state: PetState) -> PetState:
    state.current_room = "Nursery"
    state.growth_stage = _resolve_growth_stage(state.level)
    state.unlocked_items = [item for item in state.unlocked_items if item in STRICT_UNLOCKED_ITEMS]
    state.unlocked_skills = [skill for skill in state.unlocked_skills if skill in STRICT_UNLOCKED_SKILLS]
    _unlock_for_stage(state)
    state.attention_prompt_level = _clamp(state.attention_prompt_level, 0, 4)
    if state.life_state == LifeState.alive:
        state.died_at = None
        if state.health <= 0:
            state.health = 1
    return state


def normalize_record_for_prd(record: PetRecord) -> PetRecord:
    normalize_state_for_prd(record.state)
    record.updated_at = max(record.updated_at, record.state.last_seen_at)
    return record


def _dominant_need(state: PetState) -> NeedHint:
    if state.life_state == LifeState.dead:
        return NeedHint.none
    if state.energy <= 25:
        return NeedHint.sleep
    if state.hunger >= 70:
        return NeedHint.food
    if state.hygiene <= 30:
        return NeedHint.hygiene
    if state.curiosity >= 70 and state.growth_stage != GrowthStage.egg:
        return NeedHint.learning
    if state.mood <= 35:
        return NeedHint.affection if state.trust < 25 else NeedHint.play
    if state.curiosity >= 55:
        return NeedHint.play
    return NeedHint.none


def _craving_minutes(state: PetState) -> int:
    return 0


def derive_state(state: PetState) -> PetDerivedState:
    now = _utcnow()
    threshold = xp_to_next_level(state.level)
    next_stage = _next_distinct_growth_stage(state.level)
    stage_progress = 0.0 if threshold <= 0 else min(1.0, state.xp / threshold)
    ready_to_evolve = next_stage != state.growth_stage and state.xp >= max(0, threshold - 1)
    dominant_need = _dominant_need(state)
    craving_minutes = _craving_minutes(state)
    attention_minutes = max(0, int((now - state.last_care_at).total_seconds() // 60))
    stage_offset = max(1, state.level - _stage_min_level(state.growth_stage) + 1)
    growth_variant = f"{state.growth_stage.value.lower().replace(' ', '-')}-{min(8, stage_offset)}"
    visual_scale = round(min(1.62, 0.96 + min(28, state.level - 1) * 0.035), 3)

    if state.life_state == LifeState.dead:
        care_status = "dead"
    elif attention_minutes >= 180 or state.health <= 25:
        care_status = "critical"
    elif attention_minutes >= 120 or dominant_need in {NeedHint.food, NeedHint.sleep, NeedHint.hygiene}:
        care_status = "urgent"
    elif attention_minutes >= 30 or dominant_need != NeedHint.none:
        care_status = "calling"
    else:
        care_status = "steady"

    if dominant_need == NeedHint.sleep:
        temperament = "sleepy"
    elif dominant_need == NeedHint.food:
        temperament = "hungry"
    elif dominant_need == NeedHint.hygiene:
        temperament = "messy"
    elif dominant_need == NeedHint.learning:
        temperament = "curious"
    elif dominant_need == NeedHint.play:
        temperament = "playful"
    elif dominant_need == NeedHint.affection:
        temperament = "clingy"
    else:
        temperament = "balanced"

    body_traits: list[str] = []
    if state.level >= 4:
        body_traits.append("hands")
    if state.level >= 7:
        body_traits.append("feet")
    if state.level >= 8:
        body_traits.append("cheek-spots")
    if state.level >= 9:
        body_traits.append("hair")
    if state.level >= 10:
        body_traits.append("long-arms")
    if state.level >= 11:
        body_traits.append("freckles")
    if state.level >= 12:
        body_traits.append("crest")
    if state.level >= 14:
        body_traits.append("branching-crown")
    if state.level >= 16:
        body_traits.append("wisdom-lines")
    if state.level >= 20:
        body_traits.append("sage-bloom")
    if state.level >= 24:
        body_traits.append("ancient-aura")
    if state.level >= 28:
        body_traits.append("memory-aura")
    if state.level >= 32:
        body_traits.append("crystal-leaves")
    if state.level >= 36:
        body_traits.append("orbit-ring")
    if state.level >= 44:
        body_traits.append("star-crown")
    if state.level >= 48:
        body_traits.append("cosmic-dust")

    if state.life_state == LifeState.dead:
        visual_emotion = Emotion.sad
        visual_animation = Animation.refuse
    elif state.health <= 20:
        visual_emotion = Emotion.sick
        visual_animation = Animation.refuse
    elif state.energy <= 5:
        visual_emotion = Emotion.sleepy
        visual_animation = Animation.sleep
    elif state.hunger >= 90:
        visual_emotion = Emotion.sad
        visual_animation = Animation.blink
    elif state.mood <= 20:
        visual_emotion = Emotion.upset
        visual_animation = Animation.refuse
    elif state.hygiene <= 15:
        visual_emotion = Emotion.shy
        visual_animation = Animation.bathe
    elif attention_minutes >= 180:
        visual_emotion = Emotion.sad
        visual_animation = Animation.refuse
    elif attention_minutes >= 120:
        visual_emotion = Emotion.sad
        visual_animation = Animation.blink
    elif attention_minutes >= 30:
        visual_emotion = Emotion.shy
        visual_animation = Animation.blink
    elif dominant_need == NeedHint.sleep:
        visual_emotion = Emotion.sleepy
        visual_animation = Animation.sleep
    elif dominant_need == NeedHint.food:
        visual_emotion = Emotion.sad
        visual_animation = Animation.blink
    elif dominant_need == NeedHint.hygiene:
        visual_emotion = Emotion.shy
        visual_animation = Animation.bathe
    elif dominant_need == NeedHint.learning:
        visual_emotion = Emotion.curious
        visual_animation = Animation.thinking
    elif dominant_need == NeedHint.play:
        visual_emotion = Emotion.excited
        visual_animation = Animation.play
    elif dominant_need == NeedHint.affection:
        visual_emotion = Emotion.shy
        visual_animation = Animation.cuddle
    else:
        visual_emotion = Emotion.neutral
        visual_animation = Animation.idle

    return PetDerivedState(
        dominant_need=dominant_need,
        is_sleepy=state.energy < 35,
        is_hungry=state.hunger >= 65,
        is_dirty=state.hygiene < 35,
        is_ready_to_evolve=ready_to_evolve,
        temperament=temperament,
        xp_to_next_level=threshold,
        next_growth_stage=next_stage,
        stage_progress=stage_progress,
        is_dead=state.life_state == LifeState.dead,
        needs_attention=care_status in {"calling", "urgent", "critical"},
        attention_minutes=attention_minutes,
        care_status=care_status,
        growth_variant=growth_variant,
        visual_scale=visual_scale,
        visual_emotion=visual_emotion,
        visual_animation=visual_animation,
        body_traits=body_traits,
        craving_minutes=0,
        is_hooked=False,
    )


def _shorten(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[: max(0, limit - 3)].rstrip() + "..."


def _level_word_limit(level: int) -> int:
    return max(3, level * 3)


def _limit_speech_words(text: str, limit: int) -> str:
    words = text.split()
    if len(words) <= limit:
        return text
    return " ".join(words[:limit]).rstrip(" ,.;:!?")


def _extract_salient_words(text: str, limit: int) -> list[str]:
    words = WORD_RE.findall(text)
    if not words:
        return []

    filtered = [word for word in words if word.lower() not in STOP_WORDS]
    source = filtered if filtered else words

    selected: list[str] = []
    seen: set[str] = set()
    for word in source:
        key = word.lower()
        if key in seen:
            continue
        seen.add(key)
        selected.append(word)
        if len(selected) >= limit:
            break
    return selected


def _speech_for(
    stage: GrowthStage,
    action: ActionType,
    item_id: str | None,
    *,
    interaction_text: str | None = None,
    level: int = 1,
) -> str:
    if action in {ActionType.talk, ActionType.learn} and interaction_text:
        salient_words = _extract_salient_words(interaction_text, _level_word_limit(level))
        if salient_words:
            return " ".join(salient_words)

    if item_id and item_id in ITEM_RULES:
        speech_map = ITEM_RULES[item_id]["speech"]  # type: ignore[index]
        if isinstance(speech_map, dict) and stage in speech_map:
            return str(speech_map[stage])

    fallback = {
        GrowthStage.egg: {
            ActionType.feed: "...",
            ActionType.sleep: "warm...",
            ActionType.clean: "...",
            ActionType.learn: "...",
            ActionType.play: "wiggle",
            ActionType.pat: "hmm...",
            ActionType.talk: "...",
            ActionType.use_item: "...",
        },
        GrowthStage.infant: {
            ActionType.feed: "Mmm.",
            ActionType.sleep: "Sleepy...",
            ActionType.clean: "Fresh.",
            ActionType.learn: "Tiny thought.",
            ActionType.play: "More.",
            ActionType.pat: "Hap.",
            ActionType.talk: "Hi.",
            ActionType.use_item: "Oh!",
        },
        GrowthStage.toddler: {
            ActionType.feed: "Yum.",
            ActionType.sleep: "I am sleepy.",
            ActionType.clean: "I feel clean.",
            ActionType.learn: "I learned something.",
            ActionType.play: "That was fun!",
            ActionType.pat: "I like that.",
            ActionType.talk: "Hello!",
            ActionType.use_item: "Neat.",
        },
    }

    stage_fallback = fallback.get(stage)
    if stage_fallback:
        return stage_fallback.get(action, "I am here.")

    return {
        ActionType.feed: "That helped.",
        ActionType.sleep: "I can rest now.",
        ActionType.clean: "I feel fresher.",
        ActionType.learn: "I got that.",
        ActionType.play: "Let's do that again.",
        ActionType.pat: "That feels nice.",
        ActionType.talk: "I am listening.",
        ActionType.use_item: "I felt that.",
    }.get(action, "I am here.")


def _talk_animation_for_level(level: int) -> Animation:
    if level >= 10:
        return Animation.gesture
    if level >= 6:
        return Animation.nod
    if level >= 3:
        return Animation.talk
    return Animation.blink


def _talk_emotion_for_text(interaction_text: str | None, level: int) -> Emotion:
    text = (interaction_text or "").lower()
    if any(word in text for word in ["love", "proud", "great", "good", "nice"]):
        return Emotion.happy
    if any(word in text for word in ["why", "how", "what", "teach", "learn", "?"]):
        return Emotion.curious
    if any(word in text for word in ["sad", "sorry", "tired", "hurt"]):
        return Emotion.shy
    return Emotion.curious if level >= 7 else Emotion.neutral


def _talk_event_detail_for_level(level: int) -> str:
    if level >= 10:
        return "The hatchling nodded, moved its mouth, and gestured with both hands."
    if level >= 6:
        return "The hatchling nodded along and tried a tiny hand gesture."
    if level >= 3:
        return "The hatchling mouthed a small reply while paying attention."
    return "The hatchling paid attention to the conversation."


def _response_for(
    state: PetState,
    action: ActionType,
    item_id: str | None,
    safe_comment: SafeStateComment,
    *,
    stage_changed: bool = False,
    forced_emotion: Emotion | None = None,
    forced_animation: Animation | None = None,
    forced_intent: Intent | None = None,
    interaction_text: str | None = None,
    memory_note: str,
) -> PetResponse:
    derived = derive_state(state)
    if stage_changed:
        animation = Animation.evolve
        emotion = Emotion.proud
        intent = Intent.celebrate
        speech = f"I grew into {state.growth_stage.value}."
    else:
        animation = forced_animation or {
            ActionType.feed: Animation.drink_milk if item_id == "milk_bottle" else Animation.eat,
            ActionType.sleep: Animation.sleep,
            ActionType.clean: Animation.bathe,
            ActionType.learn: Animation.thinking,
            ActionType.play: Animation.play,
            ActionType.pat: Animation.cuddle,
            ActionType.talk: Animation.responding if state.level >= 3 else _talk_animation_for_level(state.level),
            ActionType.use_item: Animation.happy_bounce,
        }.get(action, Animation.idle)
        emotion = forced_emotion or {
            ActionType.feed: Emotion.content,
            ActionType.sleep: Emotion.sleepy,
            ActionType.clean: Emotion.happy,
            ActionType.learn: Emotion.curious,
            ActionType.play: Emotion.excited,
            ActionType.pat: Emotion.happy,
            ActionType.talk: _talk_emotion_for_text(interaction_text, state.level),
            ActionType.use_item: Emotion.content,
        }.get(action, Emotion.neutral)
        intent = forced_intent or {
            ActionType.feed: Intent.consume_item,
            ActionType.sleep: Intent.sleep,
            ActionType.clean: Intent.clean,
            ActionType.learn: Intent.learn,
            ActionType.play: Intent.play,
            ActionType.pat: Intent.seek_affection,
            ActionType.talk: Intent.idle,
            ActionType.use_item: Intent.consume_item,
        }.get(action, Intent.idle)
        speech = _speech_for(
            state.growth_stage,
            action,
            item_id,
            interaction_text=interaction_text,
            level=state.level,
        )

    return PetResponse(
        speech=_limit_speech_words(_shorten(speech, 160), _level_word_limit(state.level)),
        emotion=emotion,
        animation=animation,
        intent=intent,
        need_hint=derived.dominant_need,
        memory_note=_shorten(memory_note, 120),
        safe_state_comment=safe_comment,
    )


def _apply_delta(state: PetState, delta: dict[str, int]) -> None:
    for key, amount in delta.items():
        if key == "xp":
            state.xp += amount
            continue
        if hasattr(state, key):
            current = getattr(state, key)
            if isinstance(current, int):
                setattr(state, key, _clamp(current + amount))


def _level_up_if_needed(state: PetState) -> bool:
    leveled = False
    while state.xp >= xp_to_next_level(state.level):
        state.xp -= xp_to_next_level(state.level)
        state.level += 1
        leveled = True
    new_stage = _resolve_growth_stage(state.level)
    if new_stage != state.growth_stage:
        state.growth_stage = new_stage
        leveled = True
    return leveled


def _unlock_for_stage(state: PetState) -> None:
    rewards = STAGE_REWARDS.get(state.growth_stage)
    if not rewards:
        return

    for item in rewards.get("items", []):
        if item not in state.unlocked_items:
            state.unlocked_items.append(item)
    for skill in rewards.get("skills", []):
        if skill not in state.unlocked_skills:
            state.unlocked_skills.append(skill)


def _append_event(events: list[PetEvent], kind: str, title: str, detail: str) -> PetEvent:
    event = PetEvent(kind=kind, title=title, detail=detail)
    events.append(event)
    return event


def _summarize_memory(existing: str, events: Iterable[PetEvent]) -> str:
    fragments = [part.strip() for part in existing.split(". ") if part.strip()]
    for event in events:
        detail = event.detail.strip().rstrip(".")
        if not detail:
            continue
        if detail not in fragments:
            fragments.append(detail)
    if not fragments:
        return "A new hatchling is waiting in the nursery for its first bit of care."
    latest = fragments[-3:]
    if len(latest) == 1:
        return f"Recent memory: {latest[0]}."
    return f"Recent memories: {'; '.join(latest)}."


def _attention_prompt_level(attention_minutes: int) -> int:
    level = 0
    for threshold, prompt_level in ATTENTION_THRESHOLDS:
        if attention_minutes >= threshold:
            level = prompt_level
    return level


def _attention_request(state: PetState, attention_minutes: int) -> tuple[str, str]:
    need = _dominant_need(state)
    if need == NeedHint.food:
        return "Meal check", f"{state.pet_name} has been waiting {attention_minutes} minutes and needs food before mood drops."
    if need == NeedHint.sleep:
        return "Rest window", f"{state.pet_name} has been waiting {attention_minutes} minutes and needs a proper sleep action."
    if need == NeedHint.hygiene:
        return "Cleanup needed", f"{state.pet_name} has been waiting {attention_minutes} minutes and needs cleaning before health is affected."
    if need == NeedHint.learning:
        return "Lesson spark", f"{state.pet_name} has been waiting {attention_minutes} minutes and wants a lesson or a project note."
    if need == NeedHint.play:
        return "Play loop", f"{state.pet_name} has been waiting {attention_minutes} minutes and wants a short play action."
    if need == NeedHint.affection:
        return "Bond check", f"{state.pet_name} has been waiting {attention_minutes} minutes and wants reassurance."
    if attention_minutes >= 180:
        return "Critical check-in", f"{state.pet_name} has gone {attention_minutes} minutes without care. Do one stabilizing action now."
    if attention_minutes >= 60:
        return "Still waiting", f"{state.pet_name} has been waiting {attention_minutes} minutes. A quick check-in will prevent a worse state."
    return "Still here", f"{state.pet_name} has been waiting {attention_minutes} minutes for attention."


def _mark_care(state: PetState, now: datetime) -> None:
    state.last_care_at = now
    state.attention_prompt_level = 0


def _maybe_mark_egg_death(record: PetRecord, attention_minutes: int, now: datetime) -> PetEvent | None:
    return None


def _maybe_append_attention_event(record: PetRecord, attention_minutes: int) -> PetEvent | None:
    state = record.state
    if state.life_state == LifeState.dead:
        return None

    prompt_level = _attention_prompt_level(attention_minutes)
    if prompt_level <= state.attention_prompt_level:
        return None

    title, detail = _attention_request(state, attention_minutes)
    state.attention_prompt_level = prompt_level
    event = _append_event(record.events, "proactive_attention", title, detail)
    state.memory_summary = _summarize_memory(state.memory_summary, [event])
    return event


def apply_offline_decay(record: PetRecord, minutes_elapsed: int, now: datetime | None = None) -> tuple[PetRecord, PetEvent | None]:
    now = now or _utcnow()
    raw_minutes = max(0, minutes_elapsed)
    attention_minutes = max(0, int((now - record.state.last_care_at).total_seconds() // 60))
    death_event = _maybe_mark_egg_death(record, attention_minutes, now)
    if death_event is not None:
        record.state.last_seen_at = now
        record.updated_at = now
        return record, death_event

    minutes = min(raw_minutes, MAX_OFFLINE_MINUTES)
    if minutes == 0:
        record.state.last_seen_at = now
        attention_event = _maybe_append_attention_event(record, attention_minutes)
        if attention_event is not None:
            record.updated_at = now
            return record, attention_event
        record.updated_at = now
        return record, None

    hours = minutes / 60.0
    state = record.state
    if state.life_state == LifeState.alive:
        state.hunger = _clamp(state.hunger + round(6 * hours))
        state.energy = _clamp(state.energy - round(4 * hours))
        state.hygiene = _clamp(state.hygiene - round(3 * hours))

        if state.hunger > 60 or state.energy < 40:
            state.mood = _clamp(state.mood - max(1, round(2 * hours)))

        critical_needs = int(state.hunger > 85) + int(state.energy < 20) + int(state.hygiene < 20)
        if critical_needs >= 2:
            state.health = _clamp(state.health - max(1, round(hours)))

    state.last_seen_at = now
    decay_event = None
    if minutes >= 15:
        decay_event = _append_event(
            record.events,
            "offline_decay",
            f"Time passed for {minutes} minutes",
            "Needs drifted a little while the app was closed.",
        )
        state.memory_summary = _summarize_memory(state.memory_summary, [decay_event])
    attention_event = _maybe_append_attention_event(record, attention_minutes)
    record.updated_at = now
    return record, attention_event or decay_event


def _apply_action_effects(
    state: PetState,
    action: ActionType,
    item_id: str | None,
    interaction_text: str | None = None,
) -> tuple[PetResponse, list[PetEvent]]:
    events: list[PetEvent] = []
    if item_id in HIDDEN_LEGACY_ITEMS:
        event = _append_event(
            events,
            "legacy_item_hidden",
            "That item is sleeping",
            "This build is focused on the core care loop, so that item is hidden for now.",
        )
        response = _response_for(
            state,
            action,
            item_id,
            SafeStateComment.invalid_stage_item,
            memory_note=event.detail,
            forced_emotion=Emotion.shy,
            forced_animation=Animation.refuse,
            forced_intent=Intent.refuse_action,
        )
        return response, events

    if item_id in ANNOYING_ITEMS:
        _apply_delta(state, {"mood": -14, "trust": -5, "energy": -10, "hunger": 8, "xp": 1})
        event = _append_event(events, "annoyed", "Got annoyed", "The hatchling felt teased and spent extra energy pushing back.")
        response = PetResponse(
            speech=_limit_speech_words("No. Tired.", _level_word_limit(state.level)),
            emotion=Emotion.upset,
            animation=Animation.refuse,
            intent=Intent.refuse_action,
            need_hint=derive_state(state).dominant_need,
            memory_note=_shorten(event.detail, 120),
            safe_state_comment=SafeStateComment.fallback,
        )
        return response, events

    item_rule_action = action in {ActionType.feed, ActionType.sleep, ActionType.clean, ActionType.learn, ActionType.play, ActionType.pat, ActionType.use_item}
    should_use_item_rule = item_rule_action and (item_id in ITEM_RULES or action in {ActionType.feed, ActionType.use_item})
    if should_use_item_rule:
        chosen_item = item_id or (
            "shell_warmth"
            if state.growth_stage == GrowthStage.egg
            else "milk_bottle"
            if state.growth_stage == GrowthStage.infant
            else "soft_food_bowl"
        )
        rule = ITEM_RULES.get(chosen_item)
        if not rule:
            event = _append_event(events, "invalid_item", "Unknown item used", f"Item '{chosen_item}' is not recognized.")
            response = _response_for(
                state,
                action,
                chosen_item,
                SafeStateComment.invalid_stage_item,
                memory_note=event.title,
                forced_emotion=Emotion.upset,
                forced_animation=Animation.refuse,
                forced_intent=Intent.refuse_action,
            )
            return response, events

        allowed = rule["allowed"]
        if isinstance(allowed, set) and state.growth_stage not in allowed:
            event = _append_event(
                events,
                "invalid_stage_item",
                f"{chosen_item} is not allowed yet",
                f"{state.growth_stage.value} stage cannot use {chosen_item} yet.",
            )
            response = _response_for(
                state,
                action,
                chosen_item,
                SafeStateComment.invalid_stage_item,
                memory_note=event.title,
                forced_emotion=Emotion.upset,
                forced_animation=Animation.refuse,
                forced_intent=Intent.refuse_action,
            )
            return response, events

        if chosen_item in FILLING_ITEMS and state.hunger <= 8:
            event = _append_event(events, "overfed", "Not hungry yet", "The hatchling is already settled and does not want food right now.")
            response = _response_for(
                state,
                action,
                chosen_item,
                SafeStateComment.overfed,
                memory_note=event.title,
                forced_emotion=Emotion.shy,
                forced_animation=Animation.refuse,
                forced_intent=Intent.refuse_action,
            )
            return response, events

        if action == ActionType.sleep and state.energy >= 95:
            event = _append_event(events, "too_restful", "Already rested", "The hatchling did not need sleep yet.")
            response = _response_for(
                state,
                action,
                chosen_item,
                SafeStateComment.too_tired,
                memory_note=event.title,
                forced_emotion=Emotion.shy,
                forced_animation=Animation.refuse,
                forced_intent=Intent.refuse_action,
            )
            return response, events

        delta = rule["effect"]
        if isinstance(delta, dict):
            _apply_delta(state, {key: int(amount) for key, amount in delta.items()})
        if chosen_item in {"smoke_break", "cigar_break", "breathing_break"}:
            state.last_smoke_break_at = _utcnow()
        if chosen_item in {"coffee_cup", "espresso_shot"} and state.coffee_tolerance >= 70:
            _apply_delta(state, {"mood": -4, "energy": -5, "health": -1})
        item_details = {
            "puzzle_piece": "The puzzle piece gave the hatchling a pattern to solve.",
            "memory_journal": "The memory journal helped the hatchling connect old moments.",
            "study_desk": "The study desk turned curiosity into focused work.",
            "focus_timer": "The focus timer gave the hatchling a clean work window.",
            "weighted_blanket": "The weighted blanket helped the hatchling settle into deep rest.",
            "tea_cup": "Tea gave a gentler focus lift.",
            "coffee_cup": "Coffee raised focus but increased stimulant tolerance.",
            "espresso_shot": "Espresso gave a sharp focus spike with a health cost.",
            "smoke_break": "The smoke break calmed the craving but deepened the dependency.",
            "cigar_break": "The cigar break felt like a ritual but made dependency heavier.",
            "breathing_break": "The breathing break reduced smoke dependency without feeding the habit.",
            "skill_chime": "The skill chime marked a higher-order learning ritual.",
            "soft_towel": "The soft towel cleaned gently without much fuss.",
            "bubble_bath": "The bubble bath reset the hatchling's hygiene and mood.",
            "water_cup": "Water steadied the hatchling without adding stimulant tolerance.",
            "fruit_snack": "The fruit snack handled a small hunger dip.",
            "rubber_duck": "The rubber duck made bath care playful.",
            "music_box": "The music box gave the hatchling a familiar song to follow.",
            "idea_seed": "The idea seed gave the hatchling a new thought to grow.",
            "aura_lantern": "The aura lantern steadied the hatchling's higher focus.",
            "mentor_scroll": "The mentor scroll turned memory into something teachable.",
            "sleeping_moss": "The sleeping moss slowed the hatchling into deep rest.",
            "crystal_seed": "The crystal seed pushed ancient growth into a brighter shape.",
            "constellation_map": "The constellation map helped the hatchling connect distant patterns.",
            "deep_tea": "Deep tea warmed focus without the hard edge of espresso.",
            "star_chime": "The star chime rang through the hatchling's cosmic body.",
            "orbit_glass": "The orbit glass gave the hatchling a clear path for thought.",
            "quiet_comet": "The quiet comet turned late-stage play into a small orbit.",
        }
        rule_animation = rule.get("animation")
        rule_emotion = rule.get("emotion")
        rule_intent = rule.get("intent")
        event = _append_event(
            events,
            action.value,
            f"Used {chosen_item.replace('_', ' ')}",
            item_details.get(chosen_item, f"{state.pet_name} responded to {chosen_item.replace('_', ' ')}."),
        )
        response = _response_for(
            state,
            action,
            chosen_item,
            rule["comment"],  # type: ignore[arg-type]
            memory_note=event.detail,
            forced_animation=rule_animation if isinstance(rule_animation, Animation) else None,
            forced_emotion=rule_emotion if isinstance(rule_emotion, Emotion) else None,
            forced_intent=rule_intent if isinstance(rule_intent, Intent) else None,
        )
        return response, events

    if action == ActionType.sleep:
        if state.energy >= 95:
            event = _append_event(events, "too_restful", "Already rested", "The hatchling did not need sleep yet.")
            response = _response_for(
                state,
                action,
                None,
                SafeStateComment.too_tired,
                memory_note=event.title,
                forced_emotion=Emotion.shy,
                forced_animation=Animation.refuse,
                forced_intent=Intent.refuse_action,
            )
            return response, events

        _apply_delta(state, {"energy": 24, "hunger": 5, "mood": 5, "xp": 4})
        event = _append_event(events, "sleep", "Rested for a while", "The hatchling settled down and recovered energy.")
        response = _response_for(
            state,
            action,
            None,
            SafeStateComment.sleeping_success,
            memory_note=event.detail,
        )
        return response, events

    if action == ActionType.clean:
        _apply_delta(state, {"hygiene": 25, "mood": 3, "energy": -1, "hunger": 2, "xp": 4})
        event = _append_event(events, "clean", "Had a bath", "The hatchling is clean again.")
        response = _response_for(
            state,
            action,
            None,
            SafeStateComment.cleaning_success,
            memory_note=event.detail,
        )
        return response, events

    if action == ActionType.learn:
        if item_id in {"identity_lesson", "business_lesson", "project_lesson"}:
            _apply_delta(state, {"curiosity": 4, "vocabulary_level": 1, "knowledge_level": 1, "focus": -4, "energy": -3, "hunger": 6, "xp": 5})
            event = _append_event(events, "learn_profile", "Learned about the player", interaction_text or "A small lesson connected the hatchling to its person.")
            response = _response_for(
                state,
                action,
                None,
                SafeStateComment.learning_success,
                memory_note=event.detail,
                interaction_text=interaction_text,
            )
            return response, events

        if state.growth_stage in {GrowthStage.egg, GrowthStage.infant}:
            event = _append_event(events, "too_early_to_learn", "Learning was too hard right now", "The hatchling is not ready for lessons yet.")
            response = _response_for(
                state,
                action,
                None,
                SafeStateComment.invalid_stage_item,
                memory_note=event.title,
                forced_emotion=Emotion.upset,
                forced_animation=Animation.refuse,
                forced_intent=Intent.refuse_action,
            )
            return response, events

        _apply_delta(state, {"curiosity": 8, "vocabulary_level": 1, "knowledge_level": 1, "focus": -6, "energy": -4, "hunger": 8, "xp": 6})
        event = _append_event(events, "learn", "Learned something new", "A lesson nudged the hatchling forward.")
        response = _response_for(
            state,
            action,
            None,
            SafeStateComment.learning_success,
            memory_note=event.detail,
        )
        return response, events

    if action == ActionType.play:
        if state.energy <= 10:
            event = _append_event(events, "too_tired_to_play", "Too tired to play", "The hatchling wanted to rest instead.")
            response = _response_for(
                state,
                action,
                None,
                SafeStateComment.too_tired,
                memory_note=event.title,
                forced_emotion=Emotion.sleepy,
                forced_animation=Animation.refuse,
                forced_intent=Intent.refuse_action,
            )
            return response, events

        _apply_delta(state, {"mood": 12, "curiosity": 5, "energy": -8, "hunger": 8, "xp": 5})
        event = _append_event(events, "play", "Played together", "The hatchling had a burst of energy.")
        response = _response_for(
            state,
            action,
            None,
            SafeStateComment.ok,
            memory_note=event.detail,
            interaction_text=interaction_text,
        )
        return response, events

    if action == ActionType.pat:
        _apply_delta(state, {"mood": 8, "trust": 6, "bond_level": 1, "hunger": 2, "xp": 3})
        event = _append_event(events, "pat", "Shared a comforting pat", "The hatchling settled into the attention.")
        response = _response_for(
            state,
            action,
            "heart_pat",
            SafeStateComment.ok,
            memory_note=event.detail,
        )
        return response, events

    if action == ActionType.talk:
        expressive_bonus = state.level >= 6
        _apply_delta(
            state,
            {
                "mood": 3 if expressive_bonus else 2,
                "trust": 3 if expressive_bonus else 2,
                "curiosity": 1,
                "energy": -1,
                "hunger": 3,
                "xp": 2 if expressive_bonus else 1,
            },
        )
        event_detail = _talk_event_detail_for_level(state.level)
        event = _append_event(events, "talk", "Listened to the player", event_detail)
        response = _response_for(
            state,
            action,
            None,
            SafeStateComment.ok,
            memory_note=event.detail,
            interaction_text=interaction_text,
            forced_animation=_talk_animation_for_level(state.level),
            forced_emotion=_talk_emotion_for_text(interaction_text, state.level),
        )
        return response, events

    event = _append_event(events, "idle", "Paused for a moment", "No deterministic action was taken.")
    response = _response_for(
        state,
        action,
        None,
        SafeStateComment.fallback,
        memory_note=event.detail,
        forced_emotion=Emotion.neutral,
        forced_animation=Animation.idle,
        forced_intent=Intent.idle,
    )
    return response, events


def simulate_interaction(record: PetRecord, request: InteractionRequest, now: datetime | None = None) -> InteractionResult:
    now = now or _utcnow()
    normalize_record_for_prd(record)
    state = record.state
    if _sync_growth_stage(state):
        stage_event = _append_event(
            record.events,
            "growth",
            f"Reached {state.growth_stage.value}",
            f"{state.pet_name} caught up to the {state.growth_stage.value.lower()} stage.",
        )
        state.memory_summary = _summarize_memory(state.memory_summary, [stage_event])

    if state.life_state == LifeState.dead:
        state.last_seen_at = now
        record.updated_at = now
        response = PetResponse(
            speech="The shell is quiet.",
            emotion=Emotion.sad,
            animation=Animation.refuse,
            intent=Intent.idle,
            need_hint=NeedHint.none,
            memory_note=_shorten(state.death_reason or "This session has ended.", 120),
            safe_state_comment=SafeStateComment.fallback,
        )
        return InteractionResult(
            session_id=record.session_id,
            session_started_at=record.session_started_at,
            state=state,
            derived=derive_state(state),
            recent_events=record.events[-12:],
            response=cap_response_to_level(response, state.level),
            primary_event=record.events[-1] if record.events else None,
        )

    _mark_care(state, now)
    state.last_seen_at = now

    response, events = _apply_action_effects(state, request.action_type, request.item_id, request.interaction_text)
    leveled_up = _level_up_if_needed(state)
    if leveled_up:
        _unlock_for_stage(state)

    primary_event = events[-1] if events else None
    if leveled_up:
        stage_event = _append_event(
            events,
            "growth",
            f"Reached level {state.level}",
            f"The hatchling became a {state.growth_stage.value.lower()}.",
        )
        primary_event = stage_event
        response = PetResponse(
            speech=f"I am now a {state.growth_stage.value.lower()}.",
            emotion=Emotion.proud,
            animation=Animation.evolve,
            intent=Intent.celebrate,
            need_hint=derive_state(state).dominant_need,
            memory_note=_shorten(stage_event.detail, 120),
            safe_state_comment=SafeStateComment.ok,
        )

    state.memory_summary = _summarize_memory(state.memory_summary, events)
    state.growth_stage = _resolve_growth_stage(state.level)
    state.last_seen_at = now
    record.events.extend(events)
    record.updated_at = now
    derived = derive_state(state)
    return InteractionResult(
        session_id=record.session_id,
        session_started_at=record.session_started_at,
        state=state,
        derived=derived,
        recent_events=record.events[-12:],
        response=response,
        primary_event=primary_event,
    )


def cap_response_to_level(response: PetResponse, level: int) -> PetResponse:
    return PetResponse(
        speech=_limit_speech_words(_shorten(response.speech, 160), _level_word_limit(level)),
        emotion=response.emotion,
        animation=response.animation,
        intent=response.intent,
        need_hint=response.need_hint,
        memory_note=_shorten(response.memory_note, 120),
        safe_state_comment=response.safe_state_comment,
    )


def _wake_animation_for(derived: PetDerivedState) -> Animation:
    if derived.is_ready_to_evolve:
        return Animation.evolve
    if derived.dominant_need == NeedHint.sleep:
        return Animation.sleep
    if derived.dominant_need == NeedHint.food:
        return Animation.blink
    if derived.dominant_need == NeedHint.hygiene:
        return Animation.bathe
    if derived.dominant_need == NeedHint.learning:
        return Animation.thinking
    if derived.dominant_need == NeedHint.play:
        return Animation.play
    if derived.dominant_need == NeedHint.affection:
        return Animation.cuddle
    return Animation.responding


def _wake_emotion_for(derived: PetDerivedState) -> Emotion:
    if derived.care_status == "critical":
        return Emotion.sad
    if derived.dominant_need == NeedHint.sleep:
        return Emotion.sleepy
    if derived.dominant_need == NeedHint.food:
        return Emotion.shy
    if derived.dominant_need == NeedHint.hygiene:
        return Emotion.shy
    if derived.dominant_need == NeedHint.learning:
        return Emotion.curious
    if derived.dominant_need == NeedHint.play:
        return Emotion.excited
    if derived.dominant_need == NeedHint.affection:
        return Emotion.content
    return Emotion.content


def _wake_speech_for(state: PetState, derived: PetDerivedState, offline_minutes: int, first_run: bool) -> str:
    if first_run:
        if state.growth_stage == GrowthStage.egg:
            return "Tiny glow."
        return "Hello there."

    if derived.care_status == "critical":
        return "You came back. I need help."
    if derived.dominant_need == NeedHint.food:
        return "You came back. I need food."
    if derived.dominant_need == NeedHint.sleep:
        return "Back now. I need rest."
    if derived.dominant_need == NeedHint.hygiene:
        return "Back. I need a clean reset."
    if derived.dominant_need == NeedHint.learning:
        return "You are back. I saved a thought for you."
    if offline_minutes >= 12 * 60:
        return "You came back. I stayed in the nursery and waited."
    if offline_minutes >= 60:
        return "You are back. I missed our routine."
    if offline_minutes > 0:
        return "Back already. I am ready."
    return "I am here in the nursery."


def build_wake_response(record: PetRecord, offline_minutes: int, *, first_run: bool = False) -> PetResponse:
    state = record.state
    derived = derive_state(state)
    return cap_response_to_level(
        PetResponse(
            speech=_wake_speech_for(state, derived, offline_minutes, first_run),
            emotion=_wake_emotion_for(derived),
            animation=_wake_animation_for(derived),
            intent=Intent.seek_affection if derived.dominant_need == NeedHint.affection else Intent.idle,
            need_hint=derived.dominant_need,
            memory_note=_shorten(state.memory_summary, 120),
            safe_state_comment=SafeStateComment.ok,
        ),
        state.level,
    )


def wake_pet(record: PetRecord, now: datetime | None = None) -> tuple[PetView, PetResponse | None, int, bool]:
    now = now or _utcnow()
    normalize_record_for_prd(record)
    first_run = not record.state.profile_completed and not record.events
    elapsed = max(0, int((now - record.state.last_seen_at).total_seconds() // 60))
    updated_record, _ = apply_offline_decay(record, elapsed, now=now)
    updated_record = normalize_record_for_prd(updated_record)
    wake_response = build_wake_response(updated_record, elapsed, first_run=first_run)
    return build_state_view(updated_record), wake_response, elapsed, first_run


def build_state_view(record: PetRecord) -> PetView:
    normalize_record_for_prd(record)
    _sync_growth_stage(record.state)
    derived = derive_state(record.state)
    return PetView(session_id=record.session_id, session_started_at=record.session_started_at, state=record.state, derived=derived, recent_events=record.events[-12:])


def apply_tick(record: PetRecord, minutes_elapsed: int | None = None, now: datetime | None = None) -> PetView:
    now = now or _utcnow()
    normalize_record_for_prd(record)
    elapsed = minutes_elapsed
    if elapsed is None:
        delta = now - record.state.last_seen_at
        elapsed = max(0, int(delta.total_seconds() // 60))
    updated_record, _ = apply_offline_decay(record, elapsed, now=now)
    normalize_record_for_prd(updated_record)
    if _sync_growth_stage(updated_record.state):
        stage_event = _append_event(
            updated_record.events,
            "growth",
            f"Reached {updated_record.state.growth_stage.value}",
            f"{updated_record.state.pet_name} caught up to the {updated_record.state.growth_stage.value.lower()} stage.",
        )
        updated_record.state.memory_summary = _summarize_memory(updated_record.state.memory_summary, [stage_event])
        updated_record.updated_at = now
    return PetView(
        session_id=updated_record.session_id,
        session_started_at=updated_record.session_started_at,
        state=updated_record.state,
        derived=derive_state(updated_record.state),
        recent_events=updated_record.events[-12:],
    )
