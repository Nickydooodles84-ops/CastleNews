# Resident Medieval (project: CastleNews) - grey-box vertical slice build plan

**New session? Read this first, then `Tools/Build/README.md`.**
Level: `/Game/CastleNews/Maps/L_Greybox_Slice`. Player: `BP_ThirdPersonCharacter` (the brief calls it BP_Hero).

## Status
- Current phase: **3**
- Last commit: Phase 2

## Phase 1 - Player feel
- [x] Tight, low over-the-shoulder camera; right-shoulder offset; slight lag; no wall clipping in corridors
- [x] Sneak ~45 cm/s (hold Ctrl / left-stick click toggle), slowed walk as placeholder
- [x] Noise events: sneak 0, walk small, run large, landing medium; loudness exposed
- [x] Done when: cramped but readable, three speeds work, noise at the right loudness (debug spheres in PIE)

## Phase 2 - Torch
- [x] Verify states, flicker, fuel, GetTorchVisibility()
- [x] Raise RMB/LT, lower C/B toggle, hold F/Y snuff/relight, fuel only through flame, RefuelTorch()
- [x] Done when: smooth blends, fuel visibly shrinks the flame

## Phase 3 - Shambler AI
- [ ] BP_Zombie_Shambler (Manny, green-grey) with AI Perception sight + hearing
- [ ] Sight scaled by GetTorchVisibility()
- [ ] Unaware / Suspicious / Hunting
- [ ] Distinct sound loop per state
- [ ] Lunge attack, 1 hit, cooldown
- [ ] 2-3 Shamblers placed with patrol routes
- [ ] Done when: sneak past in dark, noticed when running/raised torch, escape a hunt, get hit

## Phase 4 - Interaction, hiding, defence
- [ ] BPI_Interactable + one interact input (E / A): task item, doors, hide
- [ ] Hide spots: cupboard, under table, tapestry; camera change; exit
- [ ] Shove (Q / X): cone, knockback, ~1.5 s stun, cooldown
- [ ] Throwables: pick up, aim, throw, loud impact
- [ ] Close-range glint on interactables
- [ ] Done when: all work against the zombies

## Phase 5 - Health, death, checkpoints
- [ ] 2 hits = down; limp, dark edges, heavy breathing; slow recovery; full at checkpoints
- [ ] Death sting, fade, restart at checkpoint, world reset
- [ ] Checkpoint volumes + throne-room autosave (task, doors, fuel)
- [ ] Done when: hit, limp, die, respawn, quit and continue

## Phase 6 - Task loop
- [ ] DA_Task data assets (name, scroll text, hint, requirement, target, reward, doors)
- [ ] King placeholder on throne: gives tasks, reacts to return
- [ ] Task scroll, no markers or HUD
- [ ] Throne room safe, warm, autosaves
- [ ] Task 1 end to end; Tasks 2 and 3 as data
- [ ] Each task raises threat and unlocks next area
- [ ] Done when: full Task 1 loop incl. reward and save

## CHECKPOINT A - stop and report

## Phase 7 - Atmosphere
- [ ] Lumen, volumetric fog, dark interiors, dust + embers
- [ ] Ambience per area, surface footsteps, torch crackle, stings
- [ ] Perf: fps in PIE at 1080p, shadow-casting light cost
- [ ] Done when: tense, torch is main light, stable fps

## Phase 8 - Shell
- [ ] Main menu, pause, settings, controller navigation
- [ ] Done when: boots to menu, plays, pauses, saves, continues

## CHECKPOINT B - final report

## Decisions
- **Source control:** the project was in neither git nor Perforce, and the Perforce server set on this PC did not respond. Made a local git repo (LFS for binaries, no remote).
- **BP_Hero = BP_ThirdPersonCharacter.** Kept the existing Blueprint rather than renaming or duplicating it.
- **Blueprint only.** The project has no C++ module, so none was added.
- **Two cameras kept.** V still swaps to the overhead view. The over-the-shoulder camera from this brief is now the starting view.

- **Run on gamepad moved to LB**, because left-stick click is now sneak.
- **Noise radius = loudness x 1200 cm** (`NoiseRange` on BPC_HeroMovement): walk 300, landing 600, run 1200.
- **Sneak beats run** if both are held.
- **Body hides when the camera is under 70 cm away** (hero backed into a corner).

- **Torch needed no new work in Phase 2.** Every state, the fuel-driven flame and RefuelTorch() passed as built.

## Asset names
- `/Game/CastleNews/Player/BPC_HeroMovement`: speeds, sneak, noise, close-camera hiding. Tick `DebugNoise` to see noise spheres.
- `/Game/CastleNews/Player/Torch/BPC_TorchController`: torch (already existed, verified in Phase 2).
- Inputs: `IA_Sneak` (hold), `IA_SneakToggle` (pad) in `IMC_Default`.

## Art/Audio needed
- [ ] Hero sneak cycle (now the walk at 0.6x rate)

## Known issues
