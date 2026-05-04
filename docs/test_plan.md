# Test Plan

## Unit tests

- hunger decay
- energy decay
- item and stage legality
- XP gain math
- unlock thresholds
- save and load round trip
- schema validation

## Integration tests

- create pet
- feed infant with bottle
- put pet to sleep
- load after offline gap
- malformed LLM response fallback
- Ollama unavailable fallback

## Golden fixtures

- hungry_infant.json
- sleepy_toddler.json
- dirty_learner.json
- evolve_ready_companion.json
