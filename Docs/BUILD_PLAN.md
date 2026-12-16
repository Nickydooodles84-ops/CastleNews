# Resident Medieval (project: CastleNews) - grey-box vertical slice build plan

**New session? Read this first, then `Tools/Build/README.md`.**
Level: `/Game/CastleNews/Maps/L_Greybox_Slice`. Player: `BP_ThirdPersonCharacter` (the brief calls it BP_Hero).

## Status
- Current phase: **CHECKPOINT B reached** (all 8 phases built; waiting for review)
- Last commit: Greybox v2 rebuild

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
- [x] BP_Zombie_Shambler (Manny, green-grey) with AI Perception sight + hearing
- [x] Sight scaled by GetTorchVisibility()
- [x] Unaware / Suspicious / Hunting
- [x] Distinct sound loop per state
- [x] Lunge attack, 1 hit, cooldown
- [x] 2-3 Shamblers placed with patrol routes
- [x] Done when: sneak past in dark, noticed when running/raised torch, escape a hunt, get hit

## Phase 4 - Interaction, hiding, defence
- [x] BPI_Interactable + one interact input (E / A): task item, doors, hide
- [x] Hide spots: cupboard, under table, tapestry; camera change; exit
- [x] Shove (Q / X): cone, knockback, ~1.5 s stun, cooldown
- [x] Throwables: pick up, aim, throw, loud impact
- [x] Close-range glint on interactables
- [x] Done when: all work against the zombies

## Phase 5 - Health, death, checkpoints
- [x] 2 hits = down; limp, dark edges, heavy breathing; slow recovery; full at checkpoints
- [x] Death sting, fade, restart at checkpoint, world reset
- [x] Checkpoint volumes + throne-room autosave (task, doors, fuel)
- [x] Done when: hit, limp, die, respawn, quit and continue

## Phase 6 - Task loop
- [x] DA_Task data assets (name, scroll text, hint, requirement, target, reward, doors)
- [x] King placeholder on throne: gives tasks, reacts to return
- [x] Task scroll, no markers or HUD
- [x] Throne room safe, warm, autosaves
- [x] Task 1 end to end; Tasks 2 and 3 as data
- [x] Each task raises threat and unlocks next area
- [x] Done when: full Task 1 loop incl. reward and save

## CHECKPOINT A - stop and report

## Phase 7 - Atmosphere
- [x] Lumen, volumetric fog, dark interiors, dust + embers
- [x] Ambience per area, surface footsteps, torch crackle, stings
- [x] Perf: fps in PIE at 1080p, shadow-casting light cost
- [x] Done when: tense, torch is main light, stable fps

## Phase 8 - Shell
- [x] Main menu, pause, settings, controller navigation
- [x] Done when: boots to menu, plays, pauses, saves, continues

## CHECKPOINT B - final report
- **Working:** boot to menu, new game, king's task, scroll, sneaking and torch, zombies, hiding, hurt/death/respawn, saving, task hand-in, pause, settings, continue.
- **Final (systems, in grey-box):** movement and camera, torch, zombie senses and AI, interaction and hiding, health, saves, task flow, settings, menus.
- **Placeholder:** every character, prop and effect (`SM_PH_*`, `MI_PH_*`, `NS_PH_*`), every sound (`SFX_PH_*`), the king's voice, fonts and menu backdrop, the text of tasks 2 and 3. Full list under "art and audio needed".
- **Left for the vertical slice:** 1) art swaps, hero and zombie animations first; 2) write the real tasks 1-3; 3) record the king; 4) real sound; 5) physical materials for footsteps once surfaces exist; 6) a packaged build, and a frame-rate check on a weaker PC; 7) play it with a real controller; 8) key rebinding if wanted.

## Greybox v2 rebuild (done 2026-12-13)
Source: `E:/BLEM/CastleNews/EXPORT/Greybox` (README_import.md, layout.json). Old level kept as `Maps/L_Greybox_Slice_v1_backup`.
- [x] Import / reimport kit and props, materials, collision
- [x] Rebuild geometry from layout.json
- [x] Move markers and gameplay; cellar 3 m down
- [x] NavMesh, lighting
- [x] PIE walk-through and Task 1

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
- **Zombie brain = StateTree** (`ST_Shambler`) choosing between three states; the controller does the sensing on a 0.2 s timer, not Tick.
- **Noise uses the perception tag "Noise"**, not gameplay tags (adding project gameplay tags needs the owner's OK).
- **Throne room has no navmesh**, so zombies cannot path into it.
- **Threat level:** Shamblers above the current threat start `Dormant` (hidden, no brain). Tasks wake them.
- **Sight range = 150 cm (torch out) to 1000 cm (raised)**, 84 degree cone; hunting speed 100 is faster than the hero's walk (75) and slower than the run (200).
- **Noise radii corrected in Phase 4:** the engine multiplies a noise's range by loudness itself, so Phase 1 had applied it twice (walking only carried 75 cm). Measured now: walk 300, landing 600, run 1200.
- **Hiding is not foolproof:** the hero breathes every 2.5 s; a zombie close enough to hear two breaths within 4 s drags them out.
- **Doors stop zombies only for about 2 s** when hunting; they never cut the navmesh. Throne room door is zombie-proof. Chapel and Cellar doors start locked.
- **Torch is snuffed while hiding** and relit on leaving.
- **Gamepad jump moved to D-pad up**, because A is now interact.
- **Hide spots moved off the courtyard TargetPoints to the walls** (same corners of the yard) so they do not block the doorway paths.
- Pots and bones both shatter on impact (single use).
- **One load path:** death, quit-and-continue and (later) the menu all reload the level and let `BP_CastleGameMode` apply the save. The world therefore always resets (zombies, pots, doors shut); only checkpoint state survives.
- **Starting the level continues from the save if there is one.** F9 starts a new game (temporary, until the Phase 8 menu).
- **Items picked up after the last checkpoint go back to where they were** when you die.
- **Torch comes back with at least 35% fuel** after a respawn, so a bad save cannot leave you stuck in the dark.
- **Chapel and cellar zombies start further from the doors**, because you respawn at those doors.
- Checkpoints show no message; a small candle on the floor lights up. They can be reused after 20 s.
- **Task flow lives in `BP_CastleGameMode`**: `TaskIndex` + `TaskStage` (0 = king has not asked yet, 1 = task active). Adding a task = make a `BP_TaskData` asset and add it to `Tasks`.
- **A task item only exists in the world while its task is active.**
- **Entering the throne room saves, heals and refills the torch.** The king calls you over if a task is waiting, and notices if you carry the item.
- **The scroll does not pause the game** and does not stop you moving.
- **Picking up the goose makes it honk** (loudness 0.5), so the return trip is hotter than the way out.
- **Task order:** goose (kitchen) > chapel key, slower pitch, threat 1; candle (chapel) > cellar key, threat 2; left shoe (cellar) > end.
- **Dark, not black.** The torch is the main light, but each room has one faint landmark (hearth, altar candle, cellar grate, moonlit windows) so sneaking with the torch out is readable.
- **Torch light raised from 55 to 170 lumens, reach 600 to 950 cm.** Only the look changed; zombie sight still uses `GetTorchVisibility()`.
- **Dust is a lit material**, so motes only show where light falls. It follows the hero, so one component covers every room.
- **Footstep surface comes from the room's ambience zone**, not physical materials (the whole grey-box shares one material). Revisit when real materials arrive.
- **Plain sound waves, no MetaSounds.** The placeholders did not need them.
- **One menu widget for the main menu and pause** (`WBP_Menu`), built from one row widget (`WBP_MenuRow`) that works with mouse, keyboard and controller.
- **Pause is P or Start, also Esc.** In the editor Esc stops play, so use P there.
- **New Game asks first** if a save exists, and the answer starts on "No". The old save is only replaced at the next save point.
- **Settings are separate from the game save** (slot `Settings`); graphics, display and resolution use Unreal's own GameUserSettings.
- **Brightness is a gamma change** on `BP_SettingsRig`, one of which must be in every level. It also loads and applies all settings when a level starts.
- **Key rebinding was left out.** It needs Enhanced Input's user-settings system on every mapping plus its own screen, so it is not the "simple" case the brief allowed for.
- **The game boots to `L_MainMenu`.** Pressing Play in the editor still starts whichever level is open. The temporary F9 key is gone.
- **Pitch black outside (replaces "Dark, not black").** Moon, sky light, sky, fog colour, the room accent lights and the kitchen hearth fire are off. The torch is the only light outside the throne room, whose braziers stay lit as the safe room. `DARK` in `p7_level.py` controls it.
- **Torch raised again: 170 to 320 lumens, reach 950 to 1300 cm**, since nothing else helps it. Zombie sight is unchanged.
- **Pause menu has "Restart from Last Save"**, next to New Game (start over).
- **The editor now opens on `L_MainMenu`**, so Play starts at the menu. Open `L_Greybox_Slice` to play the level directly.
- **Locked doors show two iron bars and a padlock** (placeholder cubes in `BP_Door`, shown while `Locked`). The rattle sound alone did not explain why a door would not open. No text or HUD added.
- **Tapestries have a rod and gold trim** (`Deco_Tapestry_*`, `p8_readable.py`) because plain red panels next to doors looked like doors.
- **Greybox v2: the layout is followed exactly** (334 pieces, checked by `g2_check`). Only `PlayerStart` was not moved: its layout spot (0,-1200) is 68 cm from the banquet table, and the level already had it beside the table at (-300,-1200).
- **Invisible ramp on the cellar stairs** (`Ramp_CellarStairs`, blocks characters only) and navmesh climb limit 35 to 45 cm. The 25 cm steps on 29 cm treads are too steep for the navmesh on their own.
- **Navmesh bounds are -350 to 400 cm, not up to the roofs.** Every floor is below 60 cm, so higher bounds would only bake wall tops and the kitchen roof. The throne room still has none, on purpose.
- **Moved because v2 props or the stairwell covered them:** courtyard hide table (400,900), kitchen cupboard (-1480,525), cellar cupboard (-530,1395), chapel tapestry (1760,-568), three pots, and patrols Courtyard_B, Chapel, Cellar_A and Cellar_B.
- **No fill lights added.** Torch and braziers were enough in all rooms.
- **GB_Wall, GB_Floor, GB_Trim and GB_Prop do not exist as materials** (only as slot names), so those slots keep the default grid. `GB_Banner` and `GB_Roof` are in `Greybox/Materials`.
- **Torch levels shifted down one step** (`g3_torch.py`, variables on `BPC_TorchController`): default = the old lowered look (about 128 lm, 650 cm), raised = the old default (320 lm, 1300 cm), lowered = almost out (about 19 lm, 325 cm). Fuel use and zombie sight per level are unchanged.
- **Four faint moon shafts through real windows** (`Shaft_*`, `g3_shafts.py`): the king, the throne room door, the chapel altar, the chapel tapestry. Narrow shadowed spot lights, not a level-wide moon, so the sky, courtyard, kitchen and cellar stay black. Softens the earlier "torch is the only light" rule in those two rooms only.
- **Third courtyard Shambler, awake from the start** (`Shambler_Courtyard3` on `Patrol_Courtyard_C`, `g4_zombie.py`). It sweeps east and south while the first does the north-west. Measured over 130 s: together they watch 97% of the yard (69% for the first alone), about 10 m apart on average. `Shambler_Courtyard2` still wakes after Task 1, making three.
- **Torch life (2026-12-14):** 1 min at normal strength, 30 s strengthened, 2 min turned down (user's numbers; first build was 4 / 2 / 10 min), nothing while snuffed (`LIFE` in `g5_torch.py`, variables on `BPC_TorchController`). The light shrinks with it, flickers and warns at 20%, and goes out at zero. A burnt-out torch can only be relit at a fire.
- **Fireplaces (`BP_Fireplace`, use with E):** the four throne room braziers, the kitchen hearth, and new braziers in the chapel and cellar (`g5_level.py`). They stay lit, so outside the throne room the torch is no longer the only light.
- **The throne room no longer refills the torch by itself.** Use a brazier. `AutoRefill` on `Checkpoint_Throne` brings it back.
- **Controls are shown in the game:** Controls page in the main and pause menus, a key line for the first 20 s of a run, and a prompt when something can be used (`g5_controls.py`). This softens the earlier no-HUD rule. Prompts show keyboard keys only; the page lists controller buttons too.
- **Torch life indicator (user's request after playing):** bar at the bottom left = life left, words = how fast it burns. Red under 20%. It overrides the no-HUD rule for this one element.
- **No central courtyard fire (user's request).** First dimmed, then removed: it lit too much of the yard. The four wall sconces light the edges instead, so the courtyard has no full refill.
- **Seven wall sconces beside doors** (`BP_Sconce`, 40 lm, 300 cm). One lights the torch up to half its life (30 s at normal strength; user's choice, first 25%), so the seven big fires still matter. `FillTo` per sconce: 0 = light only, 1 = full. About 0.1-0.4 ms per frame for all new lights together.
- **Night sky with stars and a moon (user's request, 2026-12-15).** Replaces the black sky and the moon part of "Pitch black outside". `SkySphere_Night` (1 km sphere, no collision or shadows) uses `Env/M_NightSky`: procedural twinkling stars, a moon disc with halo, dark blue gradient. `DirectionalLight` is back as the moon: 0.01 lux, barely there (first 0.5, then 0.15, 0.1, 0.051; user wanted the courtyard very dark), blue, elevation 52 degrees, yaw 160, aimed from the drawn moon. The sky itself is kept dim but a little brighter than the walls, with a wide glow around the moon, so the battlements read as a black silhouette. Sky light, sky atmosphere and fog colour stay off. Zombie sight is unchanged (torch only). `g7_sky.py [lux] [elevation] [yaw]`.
- **Zombie character (2026-12-15):** all Shamblers use `SK_Zombie` (about 160 cm) instead of the mannequin, driven by `ABP_Zombie`: Idle / Walk / Run state machine (walk above 10 cm/s, run above 250, back under 230; 0.25 s blends) and two clip sets picked per zombie (`ZombieVariant`, -1 = random at BeginPlay). Wander 150 cm/s, chase 350. The mannequin attack and stun clips and the bucket hat are off for now (they do not fit this skeleton). `g8_import`, `g8_zombie`.
- **Green glowing zombie eyes (user's request, 2026-12-15).** Two small unlit green dots (`M_ZombieEyeGlow`) sit on the painted pupils behind the helmet's eye slit, with faint green wisps rising from them (`FX/NS_ZombieEyeWisp`: 22 a second per eye, 0.5-1 s life, curl noise, world space so they trail behind a walking zombie). One faint green face light per zombie (3 lm, 60 cm, no shadows) catches the slit edges. The eye bones are deep inside the box helmet, so everything is offset 15 cm forward, 16 cm up and 5 cm apart from them. Zombie sight is unchanged. `g9_eyes`.
- **Zombie horde v2: no foot sliding, homes, spawners (user's spec, 2026-12-15).** Kept the Phase 3 brain (StateTree + `BP_ShamblerController`, torch-scaled sight, hiding and breathing, doors, task waking) and changed its behaviour. `g10_zombie_ai`, after `g8_zombie` (which rewrites ApplyVariant) and `g9_eyes`.
  - **Speeds per clip set** (`ZombieVariant`, random at BeginPlay): set 0 walks 12 and runs 170 cm/s, set 1 walks 15 and runs 115, the speeds the clips were made at. `ABP_Zombie` sets the mesh's `GlobalAnimRateScale` to ground speed / clip speed (0.75-1.5; Python cannot show a sequence player's PlayRate pin). Idle/Walk at 3/2 cm/s, Walk/Run at 60/50, 0.2 s blends. Movement: orient to movement, yaw 120, braking 400. Mesh: update-rate optimisation, pose ticks only when rendered, no overlap events.
  - **Home and leash.** Each zombie's home is where it spawned. Unaware: wait 3-8 s, then shuffle at walk speed to a random reachable point within 250 cm of home; beyond 300 cm it walks home first. Patrol paths are no longer used (the `BP_PatrolPath` actors are still in the level).
  - **Alert** (a noise, or the hero seen beyond 600 cm): stop, face it 1.5 s, shuffle to it. **Hunt** only when seen within 600 cm: runs, attacks at 120 cm. Gives up after 4 s unseen or 1500 cm from home and walks home.
  - **Perception:** sight 900 / lose 1100 / 60 degrees, still scaled by the torch (normal torch about 350-550 cm, raised about 750-900). Hearing 700. Unreal scales both the hearing range and the noise's MaxRange by loudness, so `EmitNoise` multiplies loudness by 1200/700 and passes MaxRange 700. All noises keep their old reach: walk 300 cm, run 1200, sneak silent, and doors, shoves, landing and hiding unchanged.
  - **Sneak key:** Left Ctrl (and pad) as before. C was not added: it is already Lower torch.
  - **`BP_ZombieSpawner`**: Count, BoxSize, Threat, KeepClear point and radius, MinSpacing (180 cm, measured against every zombie). Spawns at random navmesh points in its box at BeginPlay. Each zombie applies its own threat dormancy if the run has already started. Placed: Courtyard A 8 (threat 0) + B 4 (threat 1), Kitchen 6, Chapel 6, Cellar A 4 (threat 1) + B 4 (threat 2) = 32, none in the throne room. Each keeps clear of its room's respawn door. The 7 hand-placed Shamblers are gone.
  - Tested (`t_horde`): 32 spawn, 12 dormant until tasks; wander speed matches the clips (anim rate 0.75-1.0); furthest from home 195 cm; seen at 680 cm = alert and walk; seen at 400 cm = run at 170; sneaking 220 cm behind a zombie is not heard, walking is. Photos `hd_overhead`, `hd_runner`.

## Asset names
- `/Game/CastleNews/Player/BPC_HeroMovement`: speeds, sneak, noise, close-camera hiding. Tick `DebugNoise` to see noise spheres.
- `/Game/CastleNews/Player/Torch/BPC_TorchController`: torch (already existed, verified in Phase 2).
- Inputs: `IA_Sneak` (hold), `IA_SneakToggle` (pad) in `IMC_Default`.
- `/Game/CastleNews/AI/BP_Zombie_Shambler`: mesh, anim Blueprint, sounds and all tunables in one place. Swap the character here. `DebugText` shows its state over its head.
- `/Game/CastleNews/AI/BP_ShamblerController`, `ST_Shambler`, `STT_ShamblerState`, `STC_ShamblerWants`: the brain.
- `/Game/CastleNews/AI/ABP_Shambler`, `BS_Shambler`: slowed Manny walk with a hunch and raised arms.
- `/Game/CastleNews/AI/BP_PatrolPath`: edit `Points` (local space) on the placed actor.
- Placed: `BP_ZombieSpawner` x6 (Spawner_Courtyard_A/B, _Kitchen, _Chapel, _Cellar_A/B; folder Gameplay/Zombies). The zombies are spawned at runtime.
- `/Game/CastleNews/Audio/SFX_PH_*` (42 generated placeholders, sources in `SourceArt/Audio`); `/Game/CastleNews/Placeholder/` for meshes and materials.
- `/Game/CastleNews/Interact/BPI_Interactable` (CanInteract, Interact), `BP_InteractBase` (implements it; has the glint), children `BP_TaskItem`, `BP_HideSpot`, `BP_Throwable`, `BP_Door`.
- `/Game/CastleNews/Player/BPC_Interaction`: focus, hiding, shove, aim/throw, carried items, all tunables.
- Inputs: `IA_Interact` (E / A), `IA_Shove` (Q / X), `IA_Throw` (hold LMB / RT to aim, release to throw).
- Level: `Door_*` (4), `Hide_*` (8), `Throw_*` (10), `Item_Goose`, `Item_Candle`, `Item_Shoe`. Placement script: `Tools/Build/p4_level.py`.
- `/Game/CastleNews/Core/`: `BP_CastleGameMode` (task, threat, doors, save/load), `BP_CastleGameInstance` (StartFresh flag), `BP_CastleSave`, `BP_Checkpoint` (tick `SafeZone` for the throne room).
- `/Game/CastleNews/Player/BPC_HeroHealth`: hits, limp, edges, breathing, recovery (45 s), death, NewGame. Hero also has `HurtPP` and `HurtBreath`.
- Level: `Checkpoint_Throne`, `_Kitchen`, `_Chapel`, `_Cellar`.
- `/Game/CastleNews/Tasks/`: `BP_TaskData` (class), `DA_Task_1_Goose`, `DA_Task_2_Candle`, `DA_Task_3_LeftShoe`. King lines are split with `|`.
- `/Game/CastleNews/NPC/BP_King` (mesh, anim Blueprint, crown in one place), `ABP_King` (sitting pose, talking nod).
- `/Game/CastleNews/Player/BPC_HeroUI` (subtitles, scroll), `/Game/CastleNews/UI/WBP_Subtitle`, `WBP_Scroll`. Input `IA_Scroll` (Tab / View).
- Level: `King`, `Prop_Throne_Seat_PH` and two arms (the grey-box throne is a solid block with no seat).
- Tests: `Tools/Build/t_route.py` plays Task 1 on foot with real inputs; `t_p6.py` checks every step. Delete `Saved/SaveGames/CastleSlot.sav` before either.
- `/Game/CastleNews/Player/BPC_HeroAudio`: footsteps by surface, landing, torch crackle (volume follows the flame), light/snuff sounds. All volumes are variables.
- `/Game/CastleNews/Core/BP_AmbienceZone`: one per room (`Ambience_*`): loop, random one-shots, footstep surface (0 stone, 1 wood, 2 dirt).
- `/Game/CastleNews/Placeholder/NS_PH_Dust`, `NS_PH_Embers`, `NS_PH_Fire`, `M_PH_Dust`.
- Level folder `Atmosphere`: `PL_Accent_*`, `FX_Brazier_*`, `FX_Hearth_*`, `Ambience_*`. Tuning lives in `Tools/Build/p7_level.py`.
- `/Game/CastleNews/Maps/L_MainMenu`, `Core/BP_MenuGameMode`, `UI/WBP_Menu`, `UI/WBP_MenuRow`, `/Game/Input/Actions/IA_Pause`
- `Core/BP_SettingsRig`, `Core/BP_SettingsSave`; settings logic is in `Core/BP_CastleGameInstance`
- `Audio/SC_Ambience`, `SC_Effects`, `SC_Voice`, `SMX_Settings`. **Give every new sound one of these classes**, or the volume settings will not affect it.

## Art/Audio needed
- [ ] Hero sneak cycle (now the walk at 0.6x rate)
- [ ] Shambler character + shamble, idle, look-around, lunge and stagger anims (now tinted SKM_Manny with a bucket on its head)
- [ ] Shambler voice loops: unaware, suspicious, hunting, stunned, plus attack (SFX_PH_Zombie_*)
- [ ] Every other SFX_PH_* sound is a generated stand-in
- [ ] Hero anims: shove, pick up, aim, throw, get in/out of hiding (none play now; the hero only lunges)
- [ ] Door, cupboard, tapestry, trestle table, pot, bone, goose, candle, left shoe models (SM_PH_* shapes now)
- [ ] Hero limp walk, hit reaction and death anims (now a pulsing walk speed and a ragdoll)
- [ ] Death sting, hurt grunt, heavy breathing (SFX_PH_Death_Sting, _Hurt, _Breath_Heavy)
- [ ] King character, crown, sit + talk anims, and a throne with a seat (now gold SKM_Manny, cylinder crown, cubes)
- [ ] King's voice (SFX_PH_King_Mumble1-3)
- [ ] Handwriting font and parchment texture for the scroll (now Roboto Italic on a flat colour)
- [ ] **Final tasks 1-3 need writing** (task 1 is a draft; 2 and 3 are marked [PLACEHOLDER] in the text)
- [ ] Dust, ember and brazier fire effects (NS_PH_*)
- [ ] Room ambience loops, one-shots and footsteps per surface (SFX_PH_Amb_*, _Step_*, _Creak, _Drip, _Distant_Groan)
- [ ] Main menu background, logo and fonts (now grey boxes and Roboto)

## Known issues
- StateTree setup traps (both hit in Phase 3): a null class in the tree's schema crashes the editor on StartLogic; condition nodes must read the controller from a "Context" category variable, not GetOuter.
- Placeholder sounds have been generated and wired but never judged by ear.
- StateTree/Slate tooling cannot add an interface to a Blueprint from script; `BPI_Interactable` was added to `BP_InteractBase` through the editor's Class Settings. Children inherit it.
- Tasks 2 and 3 use the same tested logic but have not been played on foot.
- The first interact press while the king is calling you over only skips that line; press again to get the task.
- Courtyard zombie wait times are random, so the Task 1 walk varies from run to run.
- **Performance (PIE, 1920x1080, RTX 3090 Ti, Ryzen 5950X, editor open):** about 100 fps in every room (84-105). GPU 7.5-9.2 ms. Shadow-casting lights cost 0.5-1.2 ms per room, 2.0 ms in the throne room (4 braziers); the torch's own shadow is 0.2-0.4 ms. Volumetric fog 0.6 ms. Not tested on a weaker GPU.
- The editor crashed twice in Phase 7 inside python311.dll during garbage collection. `run.py` now clears its Python references after each script; it has not happened since, but the cause is inferred, not proven.
- The three NS_PH_* systems were made through the Unreal MCP Niagara tools, so there is no script that rebuilds them.
- "Graphics" shows "Custom" until you pick a preset, if the engine's quality groups do not all match.
- `compile_all` used to report 0 errors even when a Blueprint was broken, because the compile call does not raise. It now checks each Blueprint's status; all 36 pass.
- No packaged build has been made. The shell was checked in a standalone game process run from the editor build.
- Controller input was checked with simulated gamepad events, not a physical pad.
- `Prop_Banquet_Table` is sunk 67 cm into the floor in layout.json and cuts into the dais step, so it reads as a low slab. Looks like an accident in Blender; placed as exported.
- Chapel carpet is 240 cm wide but the aisle is 180 cm, so it runs 30 cm under the pews on each side.
- `HideSpot_2` marker (0,600) is now at the top of the cellar stairs. Nothing uses it.
- The v1 backup level shares the re-imported meshes, so it shows v2 versions of them.
