from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.models import ActionType, GrowthStage, InteractionRequest, LifeState
from app.services.simulation import apply_tick, create_default_record, simulate_interaction, wake_pet


def test_default_state_starts_in_prd_egg_loop() -> None:
    record = create_default_record("Byteling", "Stefan")

    assert record.state.growth_stage == GrowthStage.egg
    assert record.state.level == 1
    assert record.session_id.startswith("session_")
    assert record.state.profile_completed is False


def test_infant_milk_feed_uses_prd_animation_and_improves_hunger() -> None:
    record = create_default_record("Byteling", "Stefan")
    record.state.growth_stage = GrowthStage.infant
    record.state.level = 2
    record.state.hunger = 60

    result = simulate_interaction(
        record,
        InteractionRequest(action_type=ActionType.feed, item_id="milk_bottle", item_label="Milk Bottle"),
    )

    assert result.state.hunger < 60
    assert result.response.safe_state_comment.value == "feeding_success"
    assert result.response.animation.value == "drink_milk"


def test_tick_applies_offline_decay() -> None:
    record = create_default_record("Byteling", "Stefan")
    record.state.energy = 80
    record.state.hunger = 20

    result = apply_tick(record, minutes_elapsed=120)

    assert result.state.energy < 80
    assert result.state.hunger > 20


def test_tick_marks_attention_after_thirty_minutes() -> None:
    record = create_default_record("Byteling", "Stefan")
    now = datetime.now(timezone.utc)
    record.state.last_care_at = now - timedelta(minutes=31)
    record.state.last_seen_at = now - timedelta(minutes=31)

    result = apply_tick(record, minutes_elapsed=31, now=now)

    assert result.derived.needs_attention is True
    assert record.state.attention_prompt_level == 1
    assert record.events[-1].kind == "proactive_attention"


def test_egg_neglect_is_recoverable_in_strict_prd_mode() -> None:
    record = create_default_record("Byteling", "Stefan")
    now = datetime.now(timezone.utc)
    record.state.last_care_at = now - timedelta(hours=24, minutes=1)
    record.state.last_seen_at = now - timedelta(hours=24, minutes=1)

    result = apply_tick(record, minutes_elapsed=24 * 60 + 1, now=now)

    assert result.state.life_state == LifeState.alive
    assert result.state.health > 0
    assert result.derived.care_status == "critical"
    assert all(event.kind != "egg_lost" for event in record.events)


def test_level_one_talk_stays_short() -> None:
    record = create_default_record("Byteling", "Stefan")

    result = simulate_interaction(
        record,
        InteractionRequest(action_type=ActionType.talk, interaction_text="Please remember bright apples and quiet moonlight."),
    )

    assert result.response.speech == "Please remember bright"
    assert len(result.response.speech.split()) == 3


def test_level_two_talk_expands_but_stays_stage_appropriate() -> None:
    record = create_default_record("Byteling", "Stefan")
    record.state.level = 2
    record.state.growth_stage = GrowthStage.infant

    result = simulate_interaction(
        record,
        InteractionRequest(action_type=ActionType.talk, interaction_text="Please remember bright apples and quiet moonlight near rivers."),
    )

    assert result.response.speech == "Please remember bright apples quiet moonlight"
    assert len(result.response.speech.split()) == 6


def test_learning_need_maps_to_curious_thinking_visuals() -> None:
    record = create_default_record("Byteling", "Stefan")
    record.state.growth_stage = GrowthStage.toddler
    record.state.level = 7
    record.state.curiosity = 100

    view = apply_tick(record, minutes_elapsed=0)

    assert view.derived.dominant_need.value == "learning"
    assert view.derived.visual_emotion.value == "curious"
    assert view.derived.visual_animation.value == "thinking"


def test_level_eight_normalizes_to_learner_with_only_prd_unlocks() -> None:
    record = create_default_record("Byteling", "Stefan")
    record.state.level = 8
    record.state.growth_stage = GrowthStage.toddler

    view = apply_tick(record, minutes_elapsed=0)

    assert view.state.growth_stage == GrowthStage.learner
    assert view.derived.next_growth_stage == GrowthStage.companion
    assert sorted(view.state.unlocked_items) == ["flash_card", "puzzle_piece", "story_book"]
    assert "coffee_cup" not in view.state.unlocked_items


def test_hidden_legacy_items_are_refused_without_crashing() -> None:
    record = create_default_record("Byteling", "Stefan")

    result = simulate_interaction(record, InteractionRequest(action_type=ActionType.use_item, item_id="smoke_break"))

    assert result.response.safe_state_comment.value == "invalid_stage_item"
    assert result.response.animation.value == "refuse"
    assert result.response.intent.value == "refuse_action"
    assert result.primary_event is not None
    assert result.primary_event.kind == "legacy_item_hidden"


def test_clean_action_keeps_bathe_animation_for_active_prd_items() -> None:
    record = create_default_record("Byteling", "Stefan")
    record.state.level = 7
    record.state.growth_stage = GrowthStage.learner
    record.state.hygiene = 20

    result = simulate_interaction(record, InteractionRequest(action_type=ActionType.clean, item_id="soap_bubble"))

    assert result.response.animation.value == "bathe"
    assert result.response.safe_state_comment.value == "cleaning_success"
    assert result.state.hygiene > 20


def test_wake_pet_returns_boot_ready_view_and_intro_response() -> None:
    record = create_default_record("Byteling", "Stefan")

    view, wake_response, offline_minutes, first_run = wake_pet(record)

    assert first_run is True
    assert offline_minutes == 0
    assert view.state.current_room == "Nursery"
    assert wake_response is not None
    assert wake_response.animation.value == "responding"
    assert wake_response.speech == "Tiny glow."
