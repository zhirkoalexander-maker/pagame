# Early And Midgame Difficulty Tuning Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the game slightly harder in the opening minute and more noticeably denser through waves 2-5 by tightening spawn pacing and wave scaling without creating a harsh late-game spike.

**Architecture:** Keep the change inside `Game.__init__()` and `Game._update_internal()` in `main.py`, and add a narrow `unittest` slice that asserts the tuned difficulty thresholds and base pacing values. Preserve the existing gameplay structure and web/performance branches.

**Tech Stack:** Python 3, Pygame, built-in `unittest`

## Global Constraints

- Do not change player ship stats, bullet damage, crystal rewards, or enemy health as part of this tuning.
- Favor spawn pacing and wave scaling over stat inflation.
- Keep late-game difficulty close to the current curve.
- Preserve web-safe spawn behavior and performance-oriented branches.
- Keep the tuning incremental rather than punitive.

---

### Task 1: Add Difficulty Balance Contract Tests

**Files:**
- Modify: `tests/test_crystal_help_data.py`
- Modify: `main.py`

**Interfaces:**
- Consumes: `Game.__init__()`, `Game._update_internal()`
- Produces: `DifficultyTuningTests`

- [ ] **Step 1: Write the failing tests**

```python
class DifficultyTuningTests(unittest.TestCase):
    def test_non_web_base_spawn_rates_are_tighter(self):
        game = main.Game()

        self.assertEqual(game.asteroid_spawn_rate, 75)
        self.assertEqual(game.meteor_spawn_rate, 140)
        self.assertEqual(game.difficulty_multiplier, 1.0)

    def test_wave_scaling_increases_midgame_pressure(self):
        game = main.Game()
        game.countdown = 0
        game.wave_timer = 1799
        game.wave = 2
        game.asteroid_spawn_rate = 75
        game.meteor_spawn_rate = 140
        game.difficulty_multiplier = 1.0

        game._update_internal()

        self.assertEqual(game.wave, 3)
        self.assertEqual(game.asteroid_spawn_rate, 69)
        self.assertEqual(game.meteor_spawn_rate, 128)
        self.assertEqual(game.difficulty_multiplier, 1.12)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./.venv/bin/python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: FAIL because current base rates and wave scaling are lower-pressure than the new targets

- [ ] **Step 3: Write minimal implementation placeholder values**

```python
# non-web branch in Game.__init__
self.asteroid_spawn_rate = 75
self.meteor_spawn_rate = 140
```

```python
# wave update in Game._update_internal()
self.asteroid_spawn_rate = max(58, self.asteroid_spawn_rate - 6)
if self.wave >= 3:
    self.meteor_spawn_rate = max(92, self.meteor_spawn_rate - 12)
self.difficulty_multiplier += 0.12
```

- [ ] **Step 4: Run test to verify it passes**

Run: `./.venv/bin/python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS for the new difficulty tests

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "test: add difficulty tuning coverage"
```

### Task 2: Tighten Early Asteroid Pressure

**Files:**
- Modify: `main.py`
- Modify: `tests/test_crystal_help_data.py`

**Interfaces:**
- Consumes: base spawn-rate setup in `Game.__init__()`
- Produces: slightly faster early asteroid pacing for web and non-web modes

- [ ] **Step 1: Write the failing tests**

```python
    def test_web_base_spawn_rates_are_also_tighter(self):
        original_is_web = main.IS_WEB
        try:
            main.IS_WEB = True
            game = main.Game()
        finally:
            main.IS_WEB = original_is_web

        self.assertEqual(game.asteroid_spawn_rate, 110)
        self.assertEqual(game.meteor_spawn_rate, 230)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./.venv/bin/python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: FAIL because web mode still uses the looser starting values

- [ ] **Step 3: Write minimal implementation**

```python
if IS_WEB:
    self.asteroid_spawn_rate = 110
    self.meteor_spawn_rate = 230
else:
    self.asteroid_spawn_rate = 75
    self.meteor_spawn_rate = 140
```

- [ ] **Step 4: Run test to verify it passes**

Run: `./.venv/bin/python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "feat: tighten early difficulty pacing"
```

### Task 3: Increase Midgame Asteroid And Meteor Pressure

**Files:**
- Modify: `main.py`
- Modify: `tests/test_crystal_help_data.py`

**Interfaces:**
- Consumes: wave-scaling block and extra-spawn branches in `Game._update_internal()`
- Produces: denser waves 2-5 without changing late-game rules dramatically

- [ ] **Step 1: Write the failing tests**

```python
    def test_midgame_extra_pressure_starts_earlier(self):
        sections = []
        original_random = main.random.random
        try:
            main.random.random = lambda: 0.8
            game = main.Game()
            game.countdown = 0
            game.time_played = 279
            game.wave = 4
            game.asteroid_spawn_rate = 70
            game.meteor_spawn_rate = 120
            game.sprite_limit = 9999
            game.all_sprites.empty()
            game.asteroids.empty()
            game.meteors.empty()

            game._update_internal()

            self.assertGreaterEqual(len(game.asteroids), 2)
            self.assertGreaterEqual(len(game.meteors), 2)
        finally:
            main.random.random = original_random
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./.venv/bin/python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: FAIL because current wave thresholds and probability checks do not yet produce the denser midgame pattern

- [ ] **Step 3: Write minimal implementation**

```python
if self.time_played % self.asteroid_spawn_rate == 0:
    ...
    if self.wave >= 2 and random.random() > 0.2:
        self.spawn_asteroid()
    if self.wave >= 4 and random.random() > 0.45:
        self.spawn_asteroid()
```

```python
if self.time_played % self.meteor_spawn_rate == 0:
    ...
    if self.wave >= 4 and random.random() > 0.55:
        self.spawn_meteor()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `./.venv/bin/python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "feat: increase midgame wave pressure"
```

### Task 4: Final Validation

**Files:**
- Modify: `main.py` (only if regressions are found)
- Modify: `tests/test_crystal_help_data.py` (only if regressions are found)

**Interfaces:**
- Consumes: all previous tasks
- Produces: validated final difficulty tuning

- [ ] **Step 1: Run the targeted automated suite**

Run: `./.venv/bin/python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS

- [ ] **Step 2: Run the game for a manual balance smoke test**

Run: `./.venv/bin/python main.py`
Expected: the first minute feels a bit busier, waves 2-5 feel denser, and the late game does not spike wildly beyond the current feel

- [ ] **Step 3: Adjust only if the observed pressure overshoots**

```python
# Example fix shape only if needed:
# - raise asteroid_spawn_rate by 2-3 frames
# - lower extra-spawn probability slightly
# - reduce difficulty_multiplier growth from 0.12 back toward 0.11
```

- [ ] **Step 4: Re-run the same checks**

Run: `./.venv/bin/python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v && ./.venv/bin/python main.py`
Expected: PASS, then successful game startup and a stable manual test

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "tune: increase early and midgame difficulty"
```
