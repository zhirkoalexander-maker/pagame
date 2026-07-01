# Crystal Types And Help Overlay Design

## Summary

Introduce typed crystals so their visual appearance maps to gameplay rewards, and update the `How to Play` overlay to explain what each crystal looks like and what it gives the player.

## Goals

- Make crystal colors meaningful instead of purely cosmetic.
- Preserve the current arcade flow and low-complexity spawn logic.
- Keep the existing crystal silhouette, movement, and glow style.
- Explain crystal types clearly inside the in-game `How to Play` screen.
- Fix the confusing power-up behavior where `Double Damage` appears to act like `Time Slow` from the player's perspective.

## Non-Goals

- No changes to crystal movement, spawn rate, collision size, or base drawing shape.
- No inventory system or persistent crystal upgrades.
- No new pickup UI outside the existing overlay and normal particle feedback.
- No rebalance of existing power-up durations unless needed for clarity or correctness.

## Current State

- `Crystal` currently chooses a random color only.
- All crystals behave the same when shot or collected.
- `How to Play` mentions crystals in general but does not explain any variants.
- `Double Damage` and `Time Slow` are wired to different gameplay effects, but power stars are drawn as plain colored stars without a visible icon or label, which can make pickups easy to misidentify during play.

## Proposed Design

### Crystal Data Model

Each crystal instance will receive a `crystal_type` entry chosen from a shared crystal type table. Each type defines:

- internal id
- display name
- color
- short help text
- direct pickup reward
- shot-destruction reward
- optional heal amount
- optional combo bonus
- optional rarity weight

This keeps crystal behavior data-driven and avoids branching on raw colors throughout the game loop.

### Crystal Types

Six crystal types will be introduced.

1. Pink crystal
- Look: bright pink glow
- Role: balanced default crystal
- Direct pickup: small score bonus and 1 coin
- Shot destruction: better score than direct pickup and standard combo progression

2. Yellow crystal
- Look: warm gold/yellow glow
- Role: money crystal
- Direct pickup: extra coins
- Shot destruction: extra coins plus normal score reward

3. Blue crystal
- Look: cool light-blue glow
- Role: score crystal
- Direct pickup: higher score reward
- Shot destruction: highest score-focused reward of the common set

4. Mint crystal
- Look: soft green/mint glow
- Role: recovery crystal
- Direct pickup: restores a small amount of health if missing, plus a light score reward
- Shot destruction: modest score and coin reward, lower than pure offensive crystals

5. Peach crystal
- Look: peach/orange glow
- Role: combo crystal
- Direct pickup: normal score and coin reward
- Shot destruction: grants an extra combo-oriented score boost to reward aggressive play

6. Lavender crystal
- Look: pale purple glow
- Role: rare hybrid crystal
- Direct pickup: moderate score, coins, and a tiny heal if needed
- Shot destruction: all-round bonus, slightly better than the default crystal

## Reward Rules

- Direct pickup should remain simpler and a bit less profitable than shooting a crystal first.
- Shooting a crystal should preserve the existing combo loop and remain the best path for score optimization.
- Healing from mint or lavender crystals must clamp to `player.max_health`.
- Crystal collection count should continue incrementing for every crystal regardless of type.
- Existing particles should reuse the crystal's type color.

## Help Overlay Changes

The `How to Play` overlay will gain a dedicated crystal section that lists:

- crystal color/name
- what it looks like in plain language
- what it gives on pickup or when destroyed

The text should be concise enough to fit the existing scrolling layout without creating unreadable density.

## Implementation Shape

Expected implementation areas:

- `Crystal` class: choose type data instead of raw random color
- game reward handling for bullet-vs-crystal collisions
- game reward handling for player crystal pickups
- `How to Play` content block
- `PowerStar` drawing: render a visible identifier for each power-up so `Double Damage` and `Time Slow` are distinguishable in motion

The preferred code structure is a shared crystal type constant near other game configuration data so both gameplay logic and help text can reuse the same definitions.

## Power-Up Clarity Fix

- Keep `Double Damage` behavior as true damage amplification only.
- Keep `Time Slow` behavior as enemy and enemy-bullet slowdown only.
- Do not merge or blur those effects.
- Update the power-up visual so the player can reliably tell which star they are collecting, ideally by drawing the configured icon or another strong identifier directly on the pickup.
- Update `How to Play` copy if needed so the distinction between these two powers is explicit.

## Balancing Constraints

- Keep rewards readable and modest; avoid power creep that makes other pickups obsolete.
- Mint and lavender healing should be intentionally small.
- Yellow should be best for coins, blue for score, peach for combo-driven value.
- Pink should remain the baseline against which the others are tuned.

## Testing Expectations

- Verify that crystals still spawn, animate, and render correctly.
- Verify each crystal type can be created and carries the expected color and reward data.
- Verify direct pickup applies the intended reward and respects max health.
- Verify shot destruction applies combo flow plus type-specific reward.
- Verify `How to Play` includes the crystal explanation section.
- Verify `Double Damage` still only increases bullet damage.
- Verify `Time Slow` still only slows enemies and enemy bullets.
- Verify power-up pickups are visually distinguishable enough that the two effects cannot be easily confused in normal play.

## Risks

- Over-rewarding crystal variants could distort the economy and reduce the value of stars, coins, or health pickups.
- Too much overlay text could make the help screen harder to scan.
- Branching logic in multiple places could drift unless rewards are centralized.

## Recommendation

Implement crystal rewards from a shared data table and reuse that table to generate or back the `How to Play` crystal descriptions. This minimizes drift between gameplay and documentation and keeps the change localized.