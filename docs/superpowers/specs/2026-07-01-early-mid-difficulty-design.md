# Early And Midgame Difficulty Tuning Design

## Summary

Increase difficulty slightly in the first part of a run and more noticeably through the middle portion by adjusting spawn pacing and wave scaling, without making the late game dramatically harsher than it already is.

## Goals

- Make the first 60-90 seconds feel a bit more active.
- Make waves 2-5 apply more pressure than they do now.
- Keep the change incremental rather than punitive.
- Preserve the current game feel and player ship balance.

## Non-Goals

- No enemy redesigns.
- No player health nerfs.
- No major changes to bullet power, crystal rewards, or ship stats.
- No separate late-game difficulty spike beyond the normal curve.

## Current State

- Early difficulty is driven mostly by base asteroid spawn cadence.
- Midgame pressure ramps through wave-based reductions to asteroid and meteor spawn rates.
- Additional asteroid and meteor spawns are already gated by wave thresholds and probability checks.
- Damage scaling relies on `difficulty_multiplier`, which currently grows gradually over time.

## Proposed Changes

### Early Pressure

- Slightly lower the starting asteroid spawn interval.
- Keep early play readable; the goal is more motion on screen, not instant clutter.

### Midgame Pressure

- Make meteor pressure arrive a little earlier and scale a little faster.
- Increase the chance of extra asteroid spawns in waves 2-4.
- Consider enabling one of the extra meteor pressure checks one wave earlier than today.

### Scaling

- Increase `difficulty_multiplier` a little faster per wave so collisions matter more in the middle of a run.
- Keep the increment small enough that late-game damage does not jump too hard.

## Constraints

- Do not make the late game substantially harder than the current build.
- Favor spawn pacing over raw stat inflation.
- Avoid changes that make failures feel unfair or random.
- Keep web-safe performance behavior intact.

## Implementation Areas

- `Game.__init__()` base spawn-rate setup
- `Game._update_internal()` wave scaling rules
- Optional narrow regression tests for the tuned thresholds if extracted into checkable constants or helper behavior

## Testing Expectations

- Verify the game still starts and runs normally.
- Verify the early game becomes more active without immediate overwhelm.
- Verify waves 2-5 feel denser than before.
- Verify late-game pressure is not dramatically worse than the current baseline.
- Verify no regressions in existing automated tests.

## Risks

- Too much spawn pressure early can make the game feel unfair before the player gets momentum.
- Slight changes in wave scaling can compound more than expected over a longer run.
- Web mode may feel more crowded sooner if values are pushed too far.

## Recommendation

Use small pacing changes first: lower base asteroid spawn intervals a bit, tighten meteor scaling in the middle, and slightly increase mid-run difficulty growth. This is the least disruptive way to make the game feel harder while preserving the current identity.