# Frontend Animation and Pet Visuals Onboarding

## Mission

You are the frontend AI responsible for:

- pet appearance
- growth-stage visual evolution
- activity animation polish
- prop placement near hands and mouth
- responsive layout polish for the pet experience

This project is a local-first Tamagotchi-style AI pet. The pet's personality comes from Ollama, but the engine owns state, growth, unlocks, and allowed animation names.

Read this doc before changing the frontend visual system.

## Non-negotiable rules

1. The backend owns simulation state.
2. Do not invent new animation names only in the frontend.
3. Do not invent new growth stages only in the frontend.
4. If you add or rename animation states, update backend enums, frontend types, schemas, and any mapping logic together.
5. Preserve the current playable flow while improving visuals.
6. The user wants the interface to use the full screen width and keep all important UI on screen without page scrolling.

## Architecture in one pass

Runtime flow:

1. Frontend sends an action.
2. Backend validates it and updates deterministic state.
3. Backend derives visual emotion, visual animation, growth stage, body traits, and care status.
4. Ollama returns structured speech and reaction.
5. Frontend maps the payload into avatar motion, props, particles, notifications, and layout.

Core rule from the project docs:

> The LLM never owns XP, stats, unlocks, or save state.

That means visual work can be expressive, but state and contracts still come from the engine.

## Quick start

Backend:

```powershell
cd D:\projects\Qbit\backend
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd D:\projects\Qbit\frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Verification:

```powershell
cd D:\projects\Qbit\frontend
npm run check
npm run build
```

```powershell
cd D:\projects\Qbit\backend
python -m pytest
```

## Files that matter first

### Frontend

- `frontend/src/App.tsx`
  - UI orchestration.
  - Activity scene selection.
  - Pending-animation mapping while requests are in flight.
  - Item-to-prop placement mapping.
  - Notification assembly.
  - Main page layout composition.
- `frontend/src/styles.css`
  - Full-screen layout.
  - Hero/sidebar sizing.
  - Activity layer positioning.
  - Avatar animation keyframes.
  - Notification motion.
- `frontend/src/components/AvatarV2.tsx`
  - Current bio-style SVG avatar.
  - Age-based geometry changes.
  - Blink logic.
  - Mood and animation class hooks.
- `frontend/src/components/ItemIcons.tsx`
  - Visual prop assets used in the activity layer and inventory.
- `frontend/src/types.ts`
  - Frontend contract for growth stages, emotions, animation names, and view payloads.

### Backend and contracts

- `backend/app/models.py`
  - Canonical enums for growth stages, emotions, animations, needs, and response shape.
- `backend/app/services/simulation.py`
  - Stage thresholds.
  - Growth variants.
  - Body traits unlocked by level.
  - Derived `visual_animation`, `visual_emotion`, `dominant_need`, and `care_status`.
  - Item unlocks and item-stage compatibility.
- `schemas/pet_response.schema.json`
  - Allowed LLM response structure.
- `schemas/pet_state.schema.json`
  - Stored state contract.
- `prompts/system_prompt.md`
- `prompts/developer_rules.md`
- `ollama/Modelfile`
  - Relevant only if a new visual state needs prompt awareness.

### Project guidance

- `docs/architecture.md`
- `docs/art_direction.md`

## Current visual contract

### Growth stages

Current stage progression is backend-defined:

1. Egg at level 1
2. Infant at level 2
3. Toddler at level 4
4. Learner at level 7
5. Companion at level 12
6. Sage Companion at level 20
7. Elder Companion at level 28
8. Ancient Companion at level 36
9. Cosmic Companion at level 48

### Current animation names

The canonical animation set is:

- `idle`
- `blink`
- `hop`
- `talk`
- `nod`
- `gesture`
- `happy_bounce`
- `drink_milk`
- `drink`
- `eat`
- `sleep`
- `clean`
- `bathe`
- `study`
- `focus`
- `play`
- `smoke`
- `cigar`
- `breathe`
- `thinking`
- `responding`
- `crave`
- `evolve`
- `cuddle`
- `refuse`

### Current body-trait progression

Derived visual traits are also backend-defined and appear as the pet levels up. Examples include:

- hands
- feet
- cheek-spots
- hair
- long-arms
- freckles
- crest
- branching-crown
- wisdom-lines
- sage-bloom
- ancient-aura
- memory-aura
- crystal-leaves
- orbit-ring
- star-crown
- cosmic-dust

If you want stronger visual differentiation between stages, start by using these existing trait signals more clearly before adding new contract surface.

## How the current frontend visual system works

### 1. Two avatar modes exist

- Classic avatar:
  - built from layered HTML spans and CSS classes
  - stage and trait heavy
  - more flexible for surface styling
- Bio avatar (`AvatarV2`):
  - SVG-driven
  - more organic and scalable
  - currently has its own mood mapping and animation classes

Do not assume only one avatar exists. Changes should either support both, or deliberately choose one as the long-term path and leave a migration note.

### 2. App.tsx maps state to scene

Important frontend functions:

- `avatarV2MoodFor(...)`
- `pendingAnimationForInteraction(...)`
- `activitySceneFor(...)`
- `activityItemIdForScene(...)`
- `activityPropPlacementFor(...)`
- `ActivityEffects(...)`

This is the core translation layer from backend state to visible activity.

### 3. Props are placed by heuristic class names

The activity layer currently uses generic placements:

- `mouth`
- `hand-right`
- `hand-left`
- `center`
- `floor`

This is simple and works for many items, but it is not yet avatar-anchor-driven. That is the main reason item placement can look off.

### 4. Motion is CSS-first

Most motion is currently class-based CSS animation in `frontend/src/styles.css`, including:

- pet breathing and idle motion
- play / focus / respond loops
- bath / think / restless states
- care-notification pulses

This means animation polish can move quickly, but only if the anchor system and layout constraints are stable first.

## Known problems to solve

These are the main issues the user already cares about:

1. Prop placement is not precise enough.
   Items that should read as "held in hand" or "at mouth" can drift and feel detached from the pet.
2. Breathing animation needs polish.
   The user explicitly called this out.
3. Full-width layout still needs stronger screen usage.
   The experience should feel like it owns the viewport rather than floating inside it.
4. Important UI should remain on screen without scrolling.
   This especially affects shorter desktop viewports and dense states.
5. Notification motion and need-state visuals should feel intentional.
   Hygiene and craving states matter and should be readable at a glance.
6. Growth stages can be pushed further visually.
   The backend now supports late stages, but the frontend can make those forms feel more distinct.
7. Classic and bio avatar parity is uneven.
   Some states feel better in one renderer than the other.

## Recommended plan for the next frontend AI

### Phase 1: Audit and freeze the visual contract

Goal: understand what already exists before creating new motion.

Do this:

1. Inventory all animation names used by:
   - backend enums
   - frontend `PetAnimation`
   - `activitySceneFor`
   - CSS animation selectors
2. Inventory all item ids that can appear in:
   - inventory
   - action presets
   - activity layer
3. Make a table of:
   - scene
   - item id
   - desired placement
   - current renderer support

Deliverable:

- a short contract table or comment block documenting scene-to-prop expectations

### Phase 2: Solve viewport ownership before heavy animation polish

Goal: full-width, no-scroll primary experience.

Do this:

1. Treat the app as a full-viewport dashboard.
2. Budget vertical space for:
   - top bar
   - notification area
   - hero / pet stage
   - sidebar
   - inventory
   - speech / chat
3. Ensure the main desktop target fits without page scroll at common laptop sizes.
4. Keep all primary elements visible at once.
5. Preserve mobile usability separately instead of forcing the desktop stack onto small screens.

Suggested target viewports:

- 1280x720
- 1440x900
- 1536x864
- 390x844

Deliverable:

- layout refactor that uses the screen more completely and avoids clipping or page scroll in the main experience

### Phase 3: Replace heuristic prop placement with anchor-based placement

Goal: make items feel attached to the creature.

Do this:

1. Define explicit anchor points for each avatar mode:
   - mouth
   - left hand
   - right hand
   - chest / center
   - floor
2. Keep anchor data close to the avatar renderer instead of only in the activity layer.
3. Allow stage-sensitive offsets.
   Egg, infant, learner, elder, and cosmic forms should not all share the same coordinates.
4. Treat long props differently from round props.
   A bottle, towel, cigar, desk, and bubble bath should not share the same transform recipe.

Deliverable:

- a reusable anchor model that keeps props visually attached across growth stages

### Phase 4: Polish motion per activity

Goal: make the pet feel alive without rewriting the simulation contract.

Priority order:

1. `breathe`
2. `drink` and `drink_milk`
3. `eat`
4. `bathe`
5. `responding`
6. `thinking`
7. `play`
8. `crave`
9. `cuddle`
10. `sleep`

Guidelines:

- prefer layered subtle motion over big translation jumps
- avoid jitter that breaks the pet silhouette
- match prop motion to body motion
- keep loops readable at a glance in under one second
- keep "needs help" states visually distinct from "happy action" states

Deliverable:

- smoother loops with activity-specific timing and prop sync

### Phase 5: Strengthen stage identity

Goal: make growth feel visible even when idle.

Do this:

1. Improve silhouette changes across stages.
2. Make late stages feel more deliberate, not just recolored.
3. Use existing backend trait names as design anchors.
4. Keep the pet recognizable as the same character.

Good questions to answer:

- What changes about posture at each stage?
- What changes about facial language?
- What changes about appendages, crown, orbit, aura, or surface detail?
- What stays constant so the creature still reads as Byteling?

Deliverable:

- clearer stage-to-stage form progression for both idle and active states

### Phase 6: Tight verification pass

Goal: avoid shipping pretty motion with broken layout.

Do this:

1. Verify no horizontal overflow.
2. Verify the desktop experience fits without page scroll for the target viewport set.
3. Verify every supported item lands in a believable place.
4. Verify hygiene and craving states are readable without reading text.
5. Verify classic and bio avatar modes both remain functional.
6. Run:
   - `npm run check`
   - `npm run build`
   - `python -m pytest` if contracts changed

Deliverable:

- screenshot-based verification notes plus passing checks

## Practical implementation advice

### Start here

Best first milestone:

1. full-viewport layout pass
2. anchor system for props
3. breathing / eating / drinking / bathing polish

That order gives the biggest visual payoff with the least contract risk.

### Avoid this trap

Do not start by adding more raw CSS keyframes everywhere.

If layout and anchors are still unstable, extra animation polish will just make the broken parts move more.

### When backend changes are actually needed

You only need backend work if you want to:

- add a brand-new animation name
- add a brand-new growth stage
- add new derived body traits
- change stage thresholds
- change item unlock rules
- change dominant-need logic

If you do that, update these together:

- `backend/app/models.py`
- `backend/app/services/simulation.py`
- `frontend/src/types.ts`
- relevant schemas
- tests

## Art direction reminder

The current docs describe the visual identity as:

- cozy premium pixel art feel
- expressive creature animation
- readable modern UI typography

The implementation is not literally pixel art right now, but the mood target still matters:

- warm
- tactile
- expressive
- premium
- slightly magical

## Definition of done

This handoff is successful when the next frontend AI can deliver:

1. a full-width primary experience
2. no-scroll desktop presentation for target laptop viewports
3. believable hand and mouth prop placement
4. smoother activity loops for the important care states
5. clearer stage identity from egg through cosmic companion
6. preserved backend/frontend contract consistency

## Suggested first work log entry

If you want a clean starting point, begin your own task log like this:

1. Audit animation and prop contracts.
2. Lock desktop viewport strategy.
3. Add anchor points for classic and bio avatars.
4. Refactor activity-layer placement to use anchors.
5. Polish breathing, drink, eat, bathe.
6. Tighten growth-stage silhouettes.
7. Verify with screenshots and checks.

