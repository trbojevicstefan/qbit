# Architecture Notes

## Runtime pattern

1. The frontend sends an action to the backend.
2. The backend validates the action and computes deterministic state changes.
3. The backend builds a compact session payload from canonical state and memory.
4. The backend calls Ollama with strict JSON expectations.
5. The backend validates the response against `schemas/pet_response.schema.json`.
6. The backend commits state changes and stores notable memory.
7. The frontend renders animation, dialogue, and state changes.

## Core rule

The LLM never owns XP, stats, unlocks, or save state.
