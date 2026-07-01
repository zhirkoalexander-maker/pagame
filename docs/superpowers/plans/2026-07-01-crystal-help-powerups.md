# Crystal Types, Power-Up Clarity, and Help Overlay Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add meaningful crystal variants with distinct rewards, make `Double Damage` and `Time Slow` visually distinguishable in play, and redesign the `How to Play` overlay so it explains the systems clearly without reading like a generic generated list.

**Architecture:** Keep the current single-file gameplay structure in `main.py`, but move the new crystal/help definitions into shared top-level data tables so gameplay logic and help text read from the same source of truth. Add a small `unittest` regression suite under `tests/` for crystal reward behavior and help-section data, then validate the visual pieces with a focused manual run.

**Tech Stack:** Python 3, Pygame, built-in `unittest`

## Global Constraints

- Preserve current crystal movement, spawn cadence, collision size, and base silhouette.
- Keep direct crystal pickup less profitable than shooting a crystal first.
- Clamp all crystal healing to `player.max_health`.
- Keep `Double Damage` as damage amplification only.
- Keep `Time Slow` as enemy and enemy-bullet slowdown only.
- Do not add new third-party dependencies.
- Keep the help overlay readable on both desktop and web-sized layouts.
- Reuse shared data for gameplay and help copy to avoid drift.

---

### Task 1: Add Shared Crystal And Help Data Contracts

**Files:**
- Create: `tests/test_crystal_help_data.py`
- Modify: `main.py`

**Interfaces:**
- Consumes: existing color constants in `main.py`
- Produces: `CRYSTAL_TYPES`, `HELP_POWERUP_COPY`, `build_help_sections()`

- [ ] **Step 1: Write the failing tests**

```python
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

pygame.init()
pygame.display.set_mode((1, 1))

import main


class CrystalHelpDataTests(unittest.TestCase):
    def test_crystal_types_define_all_expected_variants(self):
        expected_ids = {"pink", "yellow", "blue", "mint", "peach", "lavender"}

        self.assertEqual(set(main.CRYSTAL_TYPES.keys()), expected_ids)
        for crystal_id, crystal_data in main.CRYSTAL_TYPES.items():
            self.assertIn("name", crystal_data)
            self.assertIn("color", crystal_data)
            self.assertIn("pickup", crystal_data)
            self.assertIn("shot", crystal_data)
            self.assertIn("help_lines", crystal_data)

    def test_help_sections_include_crystal_guide(self):
        sections = main.build_help_sections()
        titles = [title for title, _ in sections]

        self.assertIn("CRYSTAL GUIDE", titles)

    def test_help_copy_keeps_double_damage_distinct_from_time_slow(self):
        sections = dict(main.build_help_sections())
        powerup_lines = " ".join(sections["POWER-UPS"])

        self.assertIn("Double Damage", powerup_lines)
        self.assertIn("Time Slow", powerup_lines)
        self.assertIn("x2 damage", powerup_lines)
        self.assertIn("slow", powerup_lines.lower())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: FAIL with `AttributeError` for missing `CRYSTAL_TYPES` or `build_help_sections`

- [ ] **Step 3: Write minimal implementation**

```python
CRYSTAL_TYPES = {
    "pink": {
        "name": "Pink Crystal",
        "color": SOFT_PINK,
        "pickup": {"score": 6, "coins": 1, "heal": 0},
        "shot": {"score": 15, "coins": 1, "heal": 0, "combo_bonus": 0},
        "help_lines": ["Bright pink glow", "Balanced score + 1 coin"],
    },
    "yellow": {
        "name": "Yellow Crystal",
        "color": SOFT_YELLOW,
        "pickup": {"score": 5, "coins": 2, "heal": 0},
        "shot": {"score": 13, "coins": 3, "heal": 0, "combo_bonus": 0},
        "help_lines": ["Warm gold glow", "Best for coins"],
    },
    "blue": {
        "name": "Blue Crystal",
        "color": LIGHT_BLUE,
        "pickup": {"score": 10, "coins": 1, "heal": 0},
        "shot": {"score": 20, "coins": 1, "heal": 0, "combo_bonus": 0},
        "help_lines": ["Cool blue glow", "Best for score"],
    },
    "mint": {
        "name": "Mint Crystal",
        "color": MINT,
        "pickup": {"score": 4, "coins": 1, "heal": 10},
        "shot": {"score": 10, "coins": 1, "heal": 0, "combo_bonus": 0},
        "help_lines": ["Soft green glow", "Restores a little HP"],
    },
    "peach": {
        "name": "Peach Crystal",
        "color": PEACH,
        "pickup": {"score": 6, "coins": 1, "heal": 0},
        "shot": {"score": 14, "coins": 1, "heal": 0, "combo_bonus": 4},
        "help_lines": ["Peach-orange glow", "Best for combo play"],
    },
    "lavender": {
        "name": "Lavender Crystal",
        "color": LAVENDER,
        "pickup": {"score": 8, "coins": 2, "heal": 5},
        "shot": {"score": 18, "coins": 2, "heal": 0, "combo_bonus": 2},
        "help_lines": ["Pale violet glow", "A little of everything"],
    },
}

HELP_POWERUP_COPY = {
    "shield": "Shield - Block all damage for a short time",
    "rapid_fire": "Rapid Fire - Fire much faster",
    "double_damage": "Double Damage - Your shots deal x2 damage",
    "speed": "Speed Boost - Move faster",
    "magnet": "Magnet - Pull in crystals and coins",
    "time_slow": "Time Slow - Slow enemies and enemy bullets",
    "multi_shot": "Multi Shot - Add side bullets",
}


def build_help_sections():
    crystal_lines = []
    for crystal_data in CRYSTAL_TYPES.values():
        look_line, reward_line = crystal_data["help_lines"]
        crystal_lines.append(f"{crystal_data['name']} - {look_line}; {reward_line}")

    return [
        ("CONTROLS", ["Move with A D or arrow keys", "Hold SPACE to fire", "P pauses", "ESC closes menus"]),
        ("POWER-UPS", list(HELP_POWERUP_COPY.values())),
        ("CRYSTAL GUIDE", crystal_lines),
    ]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "test: add crystal help data contract coverage"
```

### Task 2: Implement Typed Crystal Instances And Reward Application

**Files:**
- Modify: `main.py`
- Modify: `tests/test_crystal_help_data.py`

**Interfaces:**
- Consumes: `CRYSTAL_TYPES`
- Produces: `Crystal.__init__(self, crystal_type_id=None)`, `Game.apply_direct_crystal_reward(self, crystal)`, `Game.apply_shot_crystal_reward(self, crystal)`

- [ ] **Step 1: Write the failing tests**

```python
class CrystalRewardTests(unittest.TestCase):
    def test_crystal_can_be_created_with_explicit_type(self):
        crystal = main.Crystal("mint")

        self.assertEqual(crystal.crystal_type_id, "mint")
        self.assertEqual(crystal.color, main.CRYSTAL_TYPES["mint"]["color"])

    def test_direct_pickup_reward_clamps_heal(self):
        game = main.Game()
        game.player.health = game.player.max_health - 3
        crystal = main.Crystal("mint")

        game.apply_direct_crystal_reward(crystal)

        self.assertEqual(game.player.health, game.player.max_health)

    def test_shot_reward_adds_type_specific_bonus(self):
        game = main.Game()
        game.combo = 2
        game.max_combo = 2
        crystal = main.Crystal("peach")
        start_score = game.score
        start_coins = game.coins_earned

        game.apply_shot_crystal_reward(crystal)

        self.assertGreater(game.score, start_score)
        self.assertGreaterEqual(game.coins_earned, start_coins + 1)
        self.assertEqual(game.crystals_collected, 1)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: FAIL because `Crystal` does not accept a type id and `Game` has no crystal reward helpers

- [ ] **Step 3: Write minimal implementation**

```python
class Crystal(pygame.sprite.Sprite):
    def __init__(self, crystal_type_id=None):
        super().__init__()
        if crystal_type_id is None:
            crystal_type_id = random.choice(list(CRYSTAL_TYPES.keys()))
        self.crystal_type_id = crystal_type_id
        self.crystal_data = CRYSTAL_TYPES[crystal_type_id]
        self.color = self.crystal_data["color"]
        ...
```

```python
def apply_reward_to_player(player, reward_data):
    if reward_data.get("heal", 0) > 0:
        player.health = min(player.max_health, player.health + reward_data["heal"])
```

```python
class Game:
    def apply_direct_crystal_reward(self, crystal):
        reward = crystal.crystal_data["pickup"]
        self.score += reward.get("score", 0)
        self.coins_earned += reward.get("coins", 0)
        apply_reward_to_player(self.player, reward)
        self.crystals_collected += 1

    def apply_shot_crystal_reward(self, crystal):
        self.combo += 1
        self.max_combo = max(self.max_combo, self.combo)
        self.combo_timer = 120
        self.crystals_collected += 1

        reward = crystal.crystal_data["shot"]
        combo_bonus = self.combo * 2 + reward.get("combo_bonus", 0)
        self.score += reward.get("score", 0) + combo_bonus
        self.coins_earned += reward.get("coins", 0)
        apply_reward_to_player(self.player, reward)
```

```python
# in bullet-vs-crystal collision
if crystal.hit():
    self.apply_shot_crystal_reward(crystal)
    self.create_particles(crystal.rect.centerx, crystal.rect.centery, crystal.color)
    crystal.kill()

# in player pickup loop
for crystal in player_hits:
    self.apply_direct_crystal_reward(crystal)
    self.create_particles(crystal.rect.centerx, crystal.rect.centery, crystal.color)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "feat: add typed crystal rewards"
```

### Task 3: Make Power Stars Visually Distinguishable

**Files:**
- Modify: `main.py`
- Modify: `tests/test_crystal_help_data.py`

**Interfaces:**
- Consumes: `PowerStar.POWER_TYPES`
- Produces: `PowerStar.draw_star()`, `PowerStar.get_badge_text()`

- [ ] **Step 1: Write the failing tests**

```python
class PowerStarClarityTests(unittest.TestCase):
    def test_double_damage_and_time_slow_have_distinct_badges(self):
        damage_star = main.PowerStar()
        damage_star.power_type = "double_damage"
        damage_star.power_data = damage_star.POWER_TYPES[damage_star.power_type]

        slow_star = main.PowerStar()
        slow_star.power_type = "time_slow"
        slow_star.power_data = slow_star.POWER_TYPES[slow_star.power_type]

        self.assertEqual(damage_star.get_badge_text(), "💥")
        self.assertEqual(slow_star.get_badge_text(), "⏱️")
        self.assertNotEqual(damage_star.get_badge_text(), slow_star.get_badge_text())
```

- [ ] **Step 2: Run test to verify it fails**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: FAIL because `PowerStar.get_badge_text()` does not exist

- [ ] **Step 3: Write minimal implementation**

```python
class PowerStar(pygame.sprite.Sprite):
    def get_badge_text(self):
        return self.power_data["icon"]

    def draw_star(self):
        self.image.fill((0, 0, 0, 0))
        center = self.size // 2
        ...
        pygame.draw.polygon(self.image, self.power_data['color'], points)
        pygame.draw.polygon(self.image, WHITE, points, 2)

        badge_font = pygame.font.Font(None, max(18, self.size - 8))
        badge = badge_font.render(self.get_badge_text(), True, WHITE)
        badge_rect = badge.get_rect(center=(center, center + 1))
        shadow = badge_font.render(self.get_badge_text(), True, (20, 20, 40))
        shadow_rect = shadow.get_rect(center=(center + 1, center + 2))
        self.image.blit(shadow, shadow_rect)
        self.image.blit(badge, badge_rect)
```

- [ ] **Step 4: Run test and a focused manual check**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS

Run: `python main.py`
Expected: In play, `Double Damage` and `Time Slow` stars show visibly different center badges and are easy to tell apart while falling

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "feat: clarify power star visuals"
```

### Task 4: Rebuild Help Content Around Shared Data And Better Layout Rhythm

**Files:**
- Modify: `main.py`
- Modify: `tests/test_crystal_help_data.py`

**Interfaces:**
- Consumes: `build_help_sections()`, `CRYSTAL_TYPES`, `HELP_POWERUP_COPY`
- Produces: `draw_help_overlay()` rendering section cards with crystal swatches and tighter copy

- [ ] **Step 1: Write the failing tests**

```python
class HelpOverlayContentTests(unittest.TestCase):
    def test_help_sections_cover_crystals_collecting_threats_and_ships(self):
        sections = dict(main.build_help_sections())

        self.assertIn("COLLECT", sections)
        self.assertIn("THREATS", sections)
        self.assertIn("SHIPS", sections)
        self.assertIn("CRYSTAL GUIDE", sections)

    def test_crystal_guide_mentions_all_visual_variants(self):
        sections = dict(main.build_help_sections())
        crystal_text = " ".join(sections["CRYSTAL GUIDE"])

        for crystal_name in [
            "Pink Crystal",
            "Yellow Crystal",
            "Blue Crystal",
            "Mint Crystal",
            "Peach Crystal",
            "Lavender Crystal",
        ]:
            self.assertIn(crystal_name, crystal_text)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: FAIL because `build_help_sections()` does not yet return the full redesigned content structure

- [ ] **Step 3: Write minimal implementation**

```python
def build_help_sections():
    crystal_lines = []
    for crystal_data in CRYSTAL_TYPES.values():
        look_line, reward_line = crystal_data["help_lines"]
        crystal_lines.append(f"{crystal_data['name']} - {look_line}; {reward_line}")

    return [
        ("CONTROLS", [
            "A D or arrow keys to drift",
            "Hold SPACE to keep firing",
            "P pauses the run",
            "ESC backs out",
        ]),
        ("COLLECT", [
            "Crystals feed score, coins, or healing depending on color",
            "Coins fund new ships",
            "Health packs patch mistakes",
            "Mega bombs clear the screen",
        ]),
        ("THREATS", [
            "Asteroids are the baseline hazard",
            "Meteors hit harder and move faster",
            "UFOs shoot back and drop coins",
            "Barrels can wipe clustered enemies",
        ]),
        ("POWER-UPS", list(HELP_POWERUP_COPY.values())),
        ("CRYSTAL GUIDE", crystal_lines),
        ("SHIPS", [
            "Basic - steady and forgiving",
            "Rapid - faster fire, lower HP",
            "Power - triple shot pressure",
            "Tank - slower but tougher",
            "Laser / Plasma / Ninja - specialist weapons",
        ]),
    ]
```

```python
# inside draw_help_overlay()
sections = build_help_sections()
section_card_rect = pygame.Rect(card_x, current_y, card_width, card_height)
pygame.draw.rect(screen, (24, 26, 54, 220), section_card_rect, border_radius=16)
pygame.draw.rect(screen, (*LIGHT_BLUE, 120), section_card_rect, 2, border_radius=16)
```

```python
# for crystal guide rows
swatch_rect = pygame.Rect(card_x + int(24 * scale), line_y + int(6 * scale), int(16 * scale), int(16 * scale))
pygame.draw.circle(screen, crystal_color, swatch_rect.center, swatch_rect.width // 2)
pygame.draw.circle(screen, WHITE, swatch_rect.center, swatch_rect.width // 2, 1)
```

```python
# copy cleanup example
hint = self.font_small.render("Wheel to scroll • ESC or ✕ closes", True, LAVENDER)
```

- [ ] **Step 4: Run tests and manual validation**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS

Run: `python main.py`
Expected: `How to Play` shows clearer section cards, shorter copy, crystal color markers, and a less repetitive visual rhythm

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "feat: redesign help overlay"
```

### Task 5: Final Regression Check

**Files:**
- Modify: `main.py` (only if regressions are found)
- Modify: `tests/test_crystal_help_data.py` (only if regressions are found)

**Interfaces:**
- Consumes: all previous tasks
- Produces: validated final state

- [ ] **Step 1: Run the targeted automated suite**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v`
Expected: PASS

- [ ] **Step 2: Run the game for an integrated visual check**

Run: `python main.py`
Expected: crystals spawn in multiple types, rewards differ by type, power stars are easy to distinguish, and the help overlay feels more curated than the previous list

- [ ] **Step 3: Fix only the discovered slice if something fails**

```python
# Example fix shape only if needed:
# - adjust reward values in CRYSTAL_TYPES
# - tighten badge font size in PowerStar.draw_star()
# - reduce help card padding or line spacing in draw_help_overlay()
```

- [ ] **Step 4: Re-run the same checks**

Run: `SDL_VIDEODRIVER=dummy python -m unittest discover -s tests -p 'test_crystal_help_data.py' -v && python main.py`
Expected: PASS, then the game window opens without regressions

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_crystal_help_data.py
git commit -m "chore: verify crystal and help overhaul"
```
