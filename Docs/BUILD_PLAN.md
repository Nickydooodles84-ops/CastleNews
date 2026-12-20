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
- Checkpoints show no message; a small candle on the floor lights up (its light is off since 2026-12-20, see the chapel entry). They can be reused after 20 s.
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
  - **Speeds per clip set** (`ZombieVariant`, random at BeginPlay): set 0 walks 12 and runs 170 cm/s, set 1 walks 15 and runs 115, the speeds the clips were made at (walks replaced 2026-12-18: now 27 and 40, see "New zombie walks"). `ABP_Zombie` sets the mesh's `GlobalAnimRateScale` to ground speed / clip speed (0.75-1.5; Python cannot show a sequence player's PlayRate pin). Idle/Walk at 3/2 cm/s, Walk/Run at 60/50, 0.2 s blends. Movement: orient to movement, yaw 120, braking 400. Mesh: update-rate optimisation, pose ticks only when rendered, no overlap events.
  - **Home and leash.** Each zombie's home is where it spawned. Unaware: wait 3-8 s, then shuffle at walk speed to a random reachable point within 250 cm of home; beyond 300 cm it walks home first. Patrol paths are no longer used (the `BP_PatrolPath` actors are still in the level).
  - **Alert** (a noise, or the hero seen beyond 600 cm): stop, face it 1.5 s, shuffle to it. **Hunt** only when seen within 600 cm: runs, attacks at 120 cm. Gives up after 4 s unseen or 1500 cm from home and walks home.
  - **Perception:** sight 900 / lose 1100 / 60 degrees, still scaled by the torch (normal torch about 350-550 cm, raised about 750-900). Hearing 700. Unreal scales both the hearing range and the noise's MaxRange by loudness, so `EmitNoise` multiplies loudness by 1200/700 and passes MaxRange 700. All noises keep their old reach: walk 300 cm, run 1200, sneak silent, and doors, shoves, landing and hiding unchanged.
  - **Sneak key:** Left Ctrl (and pad) as before. C was not added: it is already Lower torch.
  - **`BP_ZombieSpawner`**: Count, BoxSize, Threat, KeepClear point and radius, MinSpacing (180 cm, measured against every zombie). Spawns at random navmesh points in its box at BeginPlay. Each zombie applies its own threat dormancy if the run has already started. Placed: Courtyard A 8 (threat 0) + B 4 (threat 1), Kitchen 6, Chapel 6, Cellar A 4 (threat 1) + B 4 (threat 2) = 32, none in the throne room. Each keeps clear of its room's respawn door. The 7 hand-placed Shamblers are gone.
  - Tested (`t_horde`): 32 spawn, 12 dormant until tasks; wander speed matches the clips (anim rate 0.75-1.0); furthest from home 195 cm; seen at 680 cm = alert and walk; seen at 400 cm = run at 170; sneaking 220 cm behind a zombie is not heard, walking is. Photos `hd_overhead`, `hd_runner`.
- **Darker night (user's request, 2026-12-16).** `g11_dark [radius scale]` (default 0.6), with L_Greybox_Slice open:
  - **No zombie eye glow.** The glow dots, wisps and face light are removed from `BP_Zombie_Shambler` (its construction script is now empty). They made zombies easy to spot in the dark. Do not run `g9_eyes` again. `M_ZombieEyeGlow` and `NS_ZombieEyeWisp` are no longer used.
  - **Pitch black outside.** The moon light, sky light, night sky sphere and the four moonlit window shafts are switched off (hidden, not deleted). The sky renders black. This undoes the visible part of `g7_sky` and `g3_shafts`: re-running either brings them back.
  - **Shorter light reach (x0.6 of each original):** torch base 1300 -> 780 cm (normal torch about 376 cm in play, raised 780), sconces 300 -> 180, fireplaces 700 -> 420 (Kitchen 800 -> 480), checkpoint candles 260 -> 156, throne braziers 1400 -> 840. Brightness is unchanged. Zombie sight is unchanged (it does not use the light radius).
  - **Matte zombie helmet.** `Helmet` material: metallic = packed texture B x `HelmetMetal` (0.1), roughness = lerp(`HelmetRoughMin` 0.7, 1.0, texture G), specular `HelmetSpecular` 0.25. Re-importing SK_Zombie would undo this.
  - **Less Lumen bounce:** every placed or Blueprint point light (torch, sconces, fireplaces, candles, braziers) has indirect lighting intensity 0.25 (was 1.0), so torchlight makes harder pools.
  - **Exposure locked at EV100 1.5** on `PPV_NightExposure` (min = max; was auto 1.0-3.0, which in the dark sat at 1.0). About a third darker than before and the same everywhere: the camera no longer adapts. `g11_dark 0.6 auto` puts auto back; `t_ev <prefix> [EVs]` photographs a torchlit and a dark view at several values (1.0 = the old look in the dark).
  - Tested: `t_dark` (live torch reach, courtyard lit/snuffed/sky photos `dk_*`), `t_zlook` (zombie 220 cm ahead in torchlight and with the torch snuffed, photos `zl_*`; no Eye parts left).
- **Real audio (user's purchases, 2026-12-16).** `g12_audio` cuts, loops and levels the recordings in E:/BLEM/CastleNews/AUDIO and swaps them in for the generated placeholders they match (Replace References; originals kept in `Audio/Generated`). Room tones: Cellar dungeon loop, Chapel castle drone, Throne and Kitchen room tone. Torch loop and whooshes, fire crackle on the fireplaces, a group moan in two halves (one replaces the distant groan, the other joins the courtyard and cellar one-shots). Zombie voice loops also use the real moans. Rain and thunder were imported for `g13_weather`.
- **Thunderstorm (user's request, 2026-12-16), from the SoStylized "Stylized Dynamic Weather and Sky" pack.** A first home-made rain (NS_Rain) was too busy and has been deleted. `g13_weather`:
  - **Not the pack's sky actor.** `BP_StylizedSky` brings its own sun, moon, skylight, fog and post-process material, which would undo the pitch-black night. `BP_Weather` (placed as `Weather` at the origin) drives the pack's pieces instead.
  - **Rain:** `NS_RainAndFog` with the pack's thunderstorm preset values (rate 400, intensity 0.66, rain fog 0.5, wind 4). It sits at the courtyard centre; its kill boxes cover the Throne room, Kitchen, Chapel and Cellar (1080 x 1080 cm columns), so no rain falls indoors. The pack rain is sparse and catches torchlight.
  - **Lightning:** every 20-50 s (first at 10 s). A `Flash` directional light (pale blue, shadowed, pitch -62) flickers three times in 0.4 s and fades by 1.2 s. **Near** strikes (40%) peak at 12 lux, spawn the pack bolt `NS_LightningStrike` 25-45 m away and play `S_Lightning_Close01-03` 0.25-0.6 s later. **Far** ones flash at 35% and play `S_Lightning_Far01-03` 1.2-2.5 s later. The courtyard lights up with hard battlement shadows; indoors the flash only comes through doors and windows.
  - **Sound:** `MS_Rain` (pack MetaSound, Heavy Rain 0.2) and `S_Ambience_Lightning_Distant` (distant rumbles, 0.15) loop. Rain, storm bed and thunder are turned down and low-passed per room as before: Courtyard 1.0 / open, Throne 0.3 / 900 Hz, Kitchen 0.35 / 1100, Chapel 0.3 / 900, Cellar 0.12 / 500.
  - The purchased rain and thunder recordings (`SFX_Rain_Loop`, `SFX_Thunder_*`) are no longer used.
  - Tested (`t_weather`): rain FX active, rain and storm loops playing, flash at 4-5 lux 0.08 s in and off by 1.6 s, thunder playing after it, no rain inside the throne room, levels and cutoffs right in all five rooms. Photos `st1_rain/flash/room`.
- **Throwables table in the throne room (user's request, 2026-12-16).** `g14_throwtable`:
  - `Prop_ThrowTable` (kitchen table mesh, 150 x 300 cm, top at 81 cm) at (190, -1235), just right of the player start, clear of the door path and the brazier. On it: two pots and a bone (break, as before), a goblet (does not break), an **oil pot** and two **oily rag** bundles (lightable).
  - **Lighting:** pick a lightable item up (a message says how), then press E with the torch lit, or standing within 260 cm of a brazier or fireplace (so it works with the torch out). The prompt shows "E   Light it". It burns 25 s, held or thrown (flame, 90 lm warm shadowed light reaching 420 cm, crackle loop), dims over the last 4 s and is then spent.
  - **Throwing lit things:** rags keep burning where they land and roll with physics. The oil pot shatters like a pot and leaves a slightly bigger fire on the floor under where it broke (it traces down, so a pot that hits a pillar burns at the pillar's foot). Impacts still make the usual noise for the zombies. Fire does not yet scare or hurt zombies.
  - Tested (`t_throwtable`): rags lit by the torch and thrown (burning on the floor 6 m away), oil pot lit and thrown into a pillar (fire on the floor at its foot), torch out: cannot light away from fire, can at a brazier; both burn out after 25 s. Photos `tt2_table/held/rags/oil/brazier`.
- **Greybox update 16 Dec: throne room upstairs, gallery, NE spiral tower, dungeon (applied 2026-12-17).** The first 16 Dec update had never been applied, so both went in together (`g15_*`, see Tools/Build/README.md). Level backup before it: `Saved/LevelBackups/L_Greybox_Slice_2026-12-17_pre_dungeon.umap`.
  - Sync by name: 108 pieces added, 35 changed, 13 removed (Tower_NE, the old ground-floor throne door, old kitchen/cellar walls now windows/grates). `Prop_ThrowTable` kept.
  - **Throne room is at z 800.** Its 28 gameplay actors went up 800 cm with it (PlayerStart, King, braziers + lights + flames, fireplaces, checkpoint, ambience zone, camera, throw table and items). `Door_Throne` is now the gallery door (-400, -1000, 800). Route: throne room -> gallery -> NE tower -> spiral down -> courtyard door at about (730, -810).
  - **Dungeon** (z -800): `Spawner_Dungeon` 5 zombies, threat 0, `Leash` 200 (ShuffleRadius 120), main hall only, clear of the tunnel door. `BP_ZombieSpawner.Leash` is new (0 = zombie defaults). Three `BP_Sconce` wall torches (`Sconce_Dungeon_W/E/S`); nothing else lights it. The three cells are closed rooms: `SM_Wall_Grate_4m` is a wall with a small barred window, not open bars. `ZombieSpawn_7` (300, -2000) is inside one.
  - **Sound and storm:** `Ambience_Dungeon` (SFX_Amb_Dungeon + drips + distant groan; rain 0.03 / 300 Hz), `Ambience_Tunnel` (tunnel and tower foot, 0.06 / 350), `Ambience_StairTower` (0.3 / 800), `Ambience_Gallery` (0.45 / 1500). The courtyard zone now stops at z 780. No chain sound exists in the audio set. Rain kill boxes: the Throne one now also covers the dungeon walls, and the fifth slot covers the NE tower, tunnel and gallery strip (the pack's blue rain fog was showing underground).
  - **Earth:** `Earth_*` (SM_PH_Cube, `GB_Earth`, no navigation) closes the ground round the dungeon, tunnel and tower foot: floor slab, four sides, caps outside the castle and round the tower.
  - **Nav:** `Nav_Underground` (x -650..1380, y -2250..-640, z -850..400). Tower and dungeon are on the navmesh. The lower flight connects since the stair fix, but the tower foot does not link to the tunnel (Known issues).
  - Tested (`t_dungeon`, `t_zones`, `t_ug`): yard -> tower door -> ground floor works; the lower flight from -250 down, bottom door, tunnel, dungeon loop and back to the stair work; upper flight -> gallery landing -> gallery -> throne door -> throne room works. Storm levels per zone as above. Photos `dg4_*`, `dl1_*`, `dl2_*`, `ug4_*`.
- **Update 17 Dec 2026 (Nicholas's tweaks, applied 2026-12-17).** `g16_import` (all Kit/*.fbx re-imported in place; each mesh keeps its collision setup and slot materials), `g16_level` (only the by-name sync from `g15_level`, run `dry` first), `g2_nav`.
  - Level: `Gallery_Arcade_*` pillars moved about 25 cm (now y -624/-626, the west pair at x -575); `Throne_Wall12_S_0` (plain wall) replaced by `Throne_Wall12_S_1.001` (SM_Wall_Window_4m, x -598.6, z 1200). Nothing else was touched.
  - **SM_Wall_4m came back reshaped** (484 cm long, x -24..459.5, with a wedge out to y -165, 28 tris, so every plain wall and its box collision changed). Taken as an accidental edit of the shared mesh: the committed asset (7e5e544) was put back with `g16_wall`. **Fix the wall mesh in the .blend before the next export**, or the next re-import brings it back.
  - Tested (`t_tweaks`, `t_tweakshot` unlit, `q_gap`, `q_slit`): courtyard under the arcade and the throne room under the new window walk clean. One pinch: between `Gallery_Arcade_0_0` and `Prop_Crate_2` (-700,-700) there are only 35-50 cm, so the hero cannot squeeze past the west pillar there; it was already blocked before the move, and the way round the crate is open. The new window wall's west end is covered by `Throne_Clerestory_W_0` (no slit); its east end overlaps `Throne_Wall12_S_1` by 1.4 cm (possible thin z-fight; snap it to x -600 in Blender).
- **Sky, storm and moonlight: Ultra Dynamic Sky + Ultra Dynamic Weather (user's choice, 2026-12-18).** Replaces the 16 Dec thunderstorm (`BP_Weather`), the night sky of `g7_sky`/`g21_moon` and the window shafts. The user placed and set up `Ultra_Dynamic_Sky` and `Ultra_Dynamic_Weather` (pack in `/Game/UltraDynamicSky`) and picked them over the SoStylized `BP_StylizedSky`, which was tried the same day (`g17_stylizedsky`) and removed as less realistic.
  - **Removed from L_Greybox_Slice:** `DirectionalLight2` (old moon), `SkyLight`, `ExponentialHeightFog`, `SkySphere_Night`, `Weather` (`BP_Weather`), the trial `StylizedSky` and its `WeatherKill_*` volumes. Ultra Dynamic Weather keeps rain out of interiors with its own interior detection. `PPV_NightExposure` has priority 1.
  - **Moonlight is one plain directional light, `Moonlight`** (folder Lighting): pitch -30, yaw -80, 0.4 lux, colour (0.59, 0.71, 1.0), movable, casts shadows, not the atmosphere sun. It lights the courtyard and throws a window-shaped patch through each of the gallery's three courtyard windows onto the gallery floor. `Ultra_Dynamic_Sky` has Manually Position Moon Target on (Moon Target -8.4, 47.8, 28), so the drawn moon sits where the light comes from, and Render Moon Directional Light off. Its own moon light is not used because UDS recalculates its brightness from cloud cover and moon phase, and it fell to 0 at this storm's 8/10 cloud cover. Set by hand in the editor; there is no script for it. Checks: `q_winopen` (window openings), `q_moonray` (floor spots to the moon).
  - A first try with three spot lights outside the gallery windows (`g19_galleryshafts`) was removed: the user did not like how they lit the outside of the wall.
  - **Sconces dimmer and wider:** `SconceLight` 5 lm, attenuation 400 cm, on `BP_Sconce` and all 10 placed sconces (`g18_sconce`; was 40 lm, 180 cm).
  - **Do not re-run** `g3_shafts`, `g7_sky`, `g11_dark`, `g13_weather level`, `g17_stylizedsky`, `g19_galleryshafts`, `g21_moon` or `p7_level`, or the tests `t_weather`, `t_zones`, `t_fog`: they expect removed actors or put back what was replaced.
- **Throne room brightness, measured (2026-12-18; user: "too bright").** Measured in PIE from the game camera at the spawn (`q_thronebright`), comparing the average brightness of the viewport. Exposure is locked at 1.5 by `PPV_NightExposure`; Ultra Dynamic Sky's own exposure post-process ties with it at priority 1 but switching it off changed nothing.

  | Test | Mean brightness (0-255) | Linear light |
  |---|---|---|
  | As built | 116 | 0.258 |
  | `PL_Brazier_00` off (1.6 m from the spawn) | 75 | 0.120 |
  | All four braziers off | 31 | 0.037 |
  | Hero torch off | 116 | 0.258 |
  | Sky exposure override off | 116 | 0.259 |
  | Braziers at 600 lm / 700 cm | 100 | 0.207 |
  | Braziers at 250 lm / 600 cm | 87 | 0.169 |

  - The braziers (`PL_Brazier_00/01/10/11`, plain point lights, 1500 lm, 840 cm) are about 85% of the light at the spawn; the near one alone is about half. The torch is unlit at the spawn and makes no difference. The fireplace flame lights (`Fire_Throne_*`) are off in play.
  - **No sconces are inside the throne room.** The ten `Sconce_*` are in the courtyard (4), the kitchen, chapel and cellar (one each) and the dungeon (3). `Sconce_Yard_Throne` stands by the old throne door in the courtyard, about 9 m below the room.
  - The bright walls sit in the tonemapper's highlight compression, so cutting the braziers to a sixth darkens the view only by about a quarter.
  - **`BP_Sconce_Interior`** (`/Game/CastleNews/Interact/`, `g20_interior sconce`): a child of `BP_Sconce` with instance-editable `LightLumens` / `LightRadius` (default 2 lm / 300 cm). Not placed anywhere yet: there was nothing in the throne room to swap. Outdoor and corridor sconces stay `BP_Sconce`, 5 lm / 400 cm.
  - **Braziers dimmed (applied 2026-12-18, user confirmed):** all four `PL_Brazier_*` 250 lm / 600 cm (were 1500 / 840), `g20_interior brazier` (or `brazier=<lm>/<cm>`). Checked in PIE: view at the spawn 88 (was 116), matching the preview.
- **Shove a bit stronger (2026-12-18; user: "only a small bump").** `g22_shove`; all tuning on `BPC_Interaction` (see `Tools/Build/README.md`).

  | Value | Was | Now |
  |---|---|---|
  | `ShovePush` (sideways launch, cm/s) | 430 | 530 (+23%) |
  | `ShoveLift` (upward launch, cm/s; new variable, was typed into the `ShoveOne` graph) | 130 | 160 (+23%) |
  | `ShoveRange` (cm) | 175 | 190 (+8.6%) |
  | `ShoveCone`, `ShoveCooldown`, zombie `StunSeconds`, hero lunge 220 cm/s | 0.45, 2.0 s, 1.5 s | unchanged |

  - Measured with `t_shove` (PIE, zombie 120 cm in front): knocked back +126 cm before, +190 cm after (lifted 8 → 13 cm); stun about 1.37 s both times. The distance grows about with the square of the push, so +23% force gives about +50% distance. If that is more than a small bump, `g22_shove 475 145 190` (+10% force) gives about +23% distance.
- **More throwables in the courtyard (2026-12-18).** `g23_yardthrow`: 12 more `BP_Throwable` (same class and behaviour), `Throw_Yard_*`, Outliner folder `Props/Throwables`. Courtyard now has 16 (the 4 older `Throw_Pot_00/01/03`, `Throw_Bone_02` stay in `Gameplay/Throwable`). There are no barrels in the courtyard, so they sit by the crates, cart, well, arcade pillars and walls. Meshes do not affect navigation: no nav rebuild.

  | Type | Look | Breaks | Heard out to | Placed |
  |---|---|---|---|---|
  | Bottle (new) | thin cylinder, `MI_PH_Metal` | yes | 1500 cm | `Bottle_01` (-790, -640), `Bottle_02` (-520, 825), `Bottle_03` (700, 880) |
  | Rock (new) | flat sphere, `MI_PH_MenuStone`, stone thud | no | 900 cm (`LureRange` 1800) | `Rock_01` (-610, -790), `Rock_02` (680, -580), `Rock_03` (-940, -215) |
  | Turnip (new) | sphere, `MI_PH_Bone`, dirt thud | no | 450 cm (`LureRange` 900) | `Turnip_01` (765, -425), `Turnip_02` (-765, 470), `Turnip_03` (610, 860) |
  | Pot | as before | yes | 1500 cm | `Pot_01` (-245, -695), `Pot_02` (550, 550) |
  | Bone | as before | yes | 1500 cm | `Bone_01` (245, -695) |

  - Checked in PIE (`t_yardthrow`): rock, turnip and bottle pick up with E and their own prompt, throw, and lure zombies; rock and turnip stay at floor height, bottle smashes.
- **Player health in points (2026-12-18).** `g25_health`, built onto Phase 5's `BPC_HeroHealth` (user's choices: 100 health, 20 per bite so 5 bites kill, wound effects at 40 or below, checkpoints heal to full, no 45 s self-heal).
  - Already there and kept: hurt sound, 1.2 s invulnerability after a hit, no hits while hidden or down, wound effects (limp, red vignette, heavy breathing), death (input and movement off, ragdoll, death sting, 1.6 s fade, level reload after 2.8 s, back at the last checkpoint with the save), checkpoints clearing wounds.
  - New: `Health` / `MaxHealth`, `DamageHero` / `HealHero` (clamped), `OnHealthChanged` / `OnDied` dispatchers, the hero passing the real damage amount, zombie `AttackDamage` 20 (was 1 and ignored), `WBP_HealthBar` (placeholder: brass frame, dark well, red fill, bottom-left above the torch gauge, updated by `OnHealthChanged` only), debug keys F7 hurt 20 / F8 heal 20.
  - Checked in PIE (`t_health`): bar follows every change (1.00 / 0.80 / 0.40 ...); two hits in the same instant count once; wound effects on at 40, off at 60; a zombie's own attack takes 20; checkpoint `Recover` back to 100; at 0 the hero goes down and `Deaths` +1.
  - Death/restart is the Phase 5 flow, unchanged. Its look is placeholder (fade to black, no death screen).
  - Before shipping: remove the F7/F8 debug keys (`IA_DebugHurt`, `IA_DebugHeal`).
  - `t_p5` is out of date (expects death after two hits); seven older tests now use `Invincible` instead of `MaxHits` 999.
- **Health pickups: apples (2026-12-18).** `g26_apple`: `BP_Pickup_Apple` heals 25 (`HealHero`), auto on overlap, never at full health (taken as soon as the hero, still standing in it, is hurt). Bob/turn, gold glint, faint red glow; `SFX_PH_Pickup`; disappears. Placeholder mesh; swap with `AppleMesh` + `AppleScale` + `UseAppleMesh`. 8 placed, Outliner `Gameplay/Pickups`, none in the throne room:

  | Apple | Position (x, y, z) | Sits on |
  |---|---|---|
  | `Apple_Kitchen_Table` | (-1525, 160, 90) | east edge of the kitchen table |
  | `Apple_Kitchen_Barrel` | (-1980, 492, 110) | barrel K1, north-east kitchen corner |
  | `Apple_Yard_Crate0` | (668, -500, 100) | crate 0, south-east courtyard |
  | `Apple_Yard_Crate3` | (615, 715, 100) | crate 3, north-east courtyard |
  | `Apple_Cellar_Barrels` | (-392, 1484, -189) | front barrel of the west barrel stack |
  | `Apple_Cellar_Corner` | (432, 2032, -189) | barrel 3, north-east cellar corner |
  | `Apple_Gallery_Corner` | (-545, -660, 800) | floor, gallery west end by the window wall |
  | `Apple_Dungeon_Corner` | (-548, -1742, -800) | floor, dungeon west wall by the cell bars |

  - Checked in PIE (`t_apple`): all 8 reachable by the hero's capsule and heal 50 -> 75; at full health the kitchen apple stays, then is eaten within 0.3 s of a hit. Crate 2 was tried first and dropped: an arcade pillar leaves a 40 cm gap in front of it.
  - Eaten apples stay eaten (user, 2026-12-18), through death, and through Continue once a checkpoint has saved; New Game brings them all back. The list is in the game instance (`EatenApples`), copied into checkpoint saves. Apples eaten after the last checkpoint stay eaten after a death, but come back if the game is quit and continued. Checked in PIE (`t_appledeath`): 2 eaten → die → reload → 6 apples; New Game → 8; checkpoint save → new session → that apple still gone.
  - Placeholder pickup sound (`SFX_PH_Pickup`); a crunch would suit it better.
- **Brick kit walls (2026-12-18).** The four kit walls were reimported as baked bricks (doorway now 280 cm high, window opening z 80-280, lancet 80 cm wide with its sill at 80 cm). Layout unchanged (429 actors match by name, transform and mesh). Nav rebuilt; every zombie patrol leg and room route is complete; the hero walks through all 5 `SM_Wall_Door_4m` doorways both ways, `Throne_Door_Gallery` included.
  - Open (Blender bake): the bricks leave small see-through pockets where brick courses cross, about 5 x 5 cm, at the same spots on every copy (plain wall: x ~40/160/280/400 at z ~80, 117, 282, 317; about 0.7 % of its face), and hairline vertical joints. At 26 outside corners the pockets of the two walls line up at z ~117, so light can pass through the corner. Floors and wall bases are closed. A backing core inside the bricks, or closing the cross joints, would fix it.
- **More thunder and lightning (2026-12-18).** `Ultra_Dynamic_Weather` Lightning Flash Frequency 14 -> 28 (`g30_lightning [freq]`). Measured in PIE (`t_flashcount <seconds> [freq]`): 16 flashes a minute before, about 32 now (one every ~2 s; 42 gave 46 a minute, too strobe-like). Thunder comes with each flash; the torch's lightning boost fires on each one too.
- **Towers re-exported with Nicholas's edits (2026-12-18 c).** `castlenews_import_towers_20261218c.py`: Crenel 14800 tris, Cone 16692, Spiral 37416, Bell tower 11352 (one `GB_Wall` slot, complex-as-simple, sizes unchanged). Level unchanged (0 layout differences). Nav rebuilt; patrols and routes ok.
  - **Fixed in (e), 18 Dec: the gallery doorway now opens at 144-171 degrees.** Was: in the new `SM_Tower_Spiral` the gallery-level doorway (z 800-1080) faces about 210 degrees (towards the throne room's east wall) instead of about 150 degrees, where the gallery meets the tower; that side is solid now. Throne room <-> gallery <-> spiral stair is cut. Courtyard door (132-153 degrees) and dungeon door (207-219 degrees) are fine, and the stair itself walks. Check with `q_spiraldoors` / `q_spiralcol <angles>`.
- **Brick towers and slatted gallery roof (2026-12-18 b).** Reimported the 4 brick walls (hand-edited), `SM_Tower_Round_Crenel` (4080 tris), `_Cone` (4596), `SM_Tower_Spiral` (10282), `SM_BellTower_Chapel` (3096), all one `GB_Wall` slot; new `SM_Roof_Planks_4x4` (1056 tris, `GB_Wood`, new placeholder material). `Gallery_Ceiling_-6/-2/2/End` now use the plank roof. Nav rebuilt; both routes walked with real input, no stuck spots (courtyard -> spiral -> dungeon -> back up -> gallery -> throne room; throne room -> gallery -> spiral -> courtyard).
  - The towers have no `GB_Floor` slot (the FBX files contain only `GB_Wall`); their floors at z 0 are there and use the wall material.
  - Hollow towers now show what solid ones hid: the courtyard walls run on to each round tower's centre, so about 2 m of every joining wall stands inside the shell (seen through the slits). Trim them in Blender if that matters.
  - Seams: `Gallery_Wall_End` (780, -600, z 800) ends in open air short of the stair tower (nothing solid along its line for 3 m; same layout as before); light passes at 120-280 cm. Leaks at the spiral tower join (1000, -720) at z 200 are probably a slit or brick pocket next to the joint. The NE stairwell opening (205-310 deg) now reaches the shell (the old tower had a ledge at r 250, z -50).
- **Three-state torch (2026-12-18).** `g28_torch3`. Default = Normal, Raised = Raised, Snuffed = Lowered; Out stays (no flame). State and `OnTorchStateChanged(NewState, OldState)` live on the hero's `TorchController` component; all values in its class defaults.

  | | Light (full fuel) | Flame | Zombie sight (x) | Lose target |
  |---|---|---|---|---|
  | Default | 128 lm / 390 cm (unchanged) | 0.5 | 600 cm (1.0) | 4 s |
  | Raised | 320 lm / 780 cm (2.5x / 2x Default, unchanged), lifted 25 cm | 1.0 | 900 cm (1.5) | 4 s |
  | Snuffed, indoors | 11 lm / 195 cm (was 19 lm) | 0.12 (was 0.2) | 300 cm (0.5) | 2 s (0.5) |
  | Snuffed, under open sky | 34 lm / 390 cm | 0.12 | 300 cm | 2 s |
  | Out | none | 0 | 150 cm (0.25) | 2 s |

  - Controls unchanged: hold right mouse / LT = Raised (release = Default); C / B = Snuffed toggle (again = Default); hold F / Y = put out / relight (Out). Raising while Snuffed goes to Raised; releasing goes to Default.
  - Lightning (UDW `Lightning Flash Started`): while Snuffed the glow jumps to 6x light / 2x radius and fades over 1.2 s. Heavy rain (UDW `Get Rain Amount` >= 6 of 10) with the hero under open sky: Raised drops to Default ("The rain beats the raised torch down.") and cannot be raised there; indoors it can. The storm preset is at rain 10, so the courtyard currently never allows Raised.
  - Zombie hearing (700 cm, footstep noise) is not scaled by torch state. The perception sight cap stays 900 (= Raised at full fuel).
  - `ABP_Hero`: Raise layer from `CC_Base_L_Clavicle`, Snuff layer from `CC_Base_Spine01`, 0.2 s blend; placeholder evaluators (`A_Hero_Idle`) with weights held at 0 until the clips are in (README: Three-state torch).
  - Checked in PIE (`t_torch3`): broadcast follows each change; ABP alphas reach 1 in 0.2 s; zombie sight 594 / 884 / 292 cm, lose time 4 / 4 / 2 s; forced and real flashes boost Snuffed (4 real flashes in 15 s); courtyard raise refused (rain 10, outdoors), throne room raise allowed.
  - Look: the storm leaves the courtyard dark even with the Default torch (viewport mean 19 Default vs 13 Snuffed of 255); the cupped torch only lights the ground near the hero. Making the yard readable needs more moon/sky light (UDW night brightness or `Moonlight`), not done.
- **New zombie walks (2026-12-18).** `A_Zombie_Walk1` / `A_Zombie_Walk2` reimported over the existing assets from the new FBX (README_import "Update 2026-12-18"; same settings as `g8_import`: no mesh, `SK_Zombie_Skeleton`, exported time, scale 1.0). Now 184 / 166 frames at 30 fps (Unreal lists 183 / 165 frame intervals; 6.10 / 5.50 s), loop on, root motion off; `ABP_Zombie` still points at the same assets. `g31_zombiewalk [walk1] [walk2] [noimport]`.
  - **Speeds:** Walk1 (clip set 0) **27 cm/s**, Walk2 (set 1) **40 cm/s** (were 12 / 15; the README estimated about 20 / 40). Set in `BP_Zombie_Shambler` `WalkSpeedA/B` (ApplyVariant copies them to MaxWalkSpeed, PatrolSpeed and SearchSpeed) and in `ABP_Zombie`'s play-rate literals (rate = ground speed / clip speed, 0.75-1.5). Runs unchanged (170 / 115). There is no zombie BlendSpace (Idle/Walk/Run state machine), and the Walk/Run switch at 60/50 cm/s stays above both walks. `g8_zombie` and `g10_zombie_ai` now carry the new numbers, so re-running them keeps them.
  - **Foot sliding** (`t_footslide`: world speed of a planted foot along the walk; 37 zombies, 40 s): at 20, Walk1's planted feet slipped back 7 cm/s, so it went up to 27: median -0.8 cm/s. Walk2 at 40: median +1.8 cm/s, but with a wide spread (20-80% -12 to +26 cm/s) because the clip's own contact-foot speed varies through the step (`q_footspeed`: 35-59 cm/s). No single speed pins it; if it shows, fix it in the clip.
  - **Regression** (`t_horde zw`): 35 spawn from 7 spawners, 10 dormant, both clip sets in use; wander 6-40 cm/s at anim rate 0.75-1.0; furthest from home 235 cm; seen at 400 cm = alert, then run at 115; sneaking behind is not heard. Two checks differ from 2026-12-15 and do not involve the walk speeds: the zombie 680 cm away with the torch raised did not see the hero (sight/torch/dark night), and the walking hero passed at 50 cm/s (wounded limp, from the save slot) and was not heard. Not investigated further.
- **Harder, a notch (2026-12-19; user: "perhaps too easy", chose chases, getting spotted, taking hits and healing, about +20-30% each).** `g34_difficulty` (`old` puts the values back, but not the apples; `cone=<deg>`). Read back with `q_difficulty`. Re-run it after `g10_zombie_ai`, `g25_health`, `g26_apple`, `g28_torch3` or `p1_player`: they write the old numbers.

  | Value | Was | Now |
  |---|---|---|
  | Zombie run, clip set 0 / 1 (`RunSpeedA/B`; hero runs 200) | 170 / 115 | 210 / 165 (anim rate 1.24 / 1.43) |
  | Hunt keeps going unseen (`LoseSightSeconds`; x0.5 Snuffed/Out) | 4 s | 5.5 s |
  | Search last known spot (`GiveUpSeconds`) / chase leash (`GiveUpDistance`) | 9 s / 1500 | 12 s / 1900 |
  | Seen within this = hunt and run (`ChaseRange`) | 600 | 750 |
  | Sight: `SightMax`, perception radius / lose, half-angle | 900, 900 / 1100, 60 | 1050, 1050 / 1250, 72 |
  | Torch `SightAlphaDefault` (sight Default / Raised / Snuffed / Out) | 0.6 (600 / 900 / 300 / 150) | 0.7 (780 / 1050 / 390 / 195) |
  | Walking noise (`NoiseWalk`, heard about) | 0.25 (300 cm) | 0.33 (about 400 cm) |
  | Bite (`AttackDamage`, bites to die), `AttackCooldown`, `AttackRange` | 20 (5), 2.5 s, 120 | 25 (4), 2.0 s, 135 |
  | Apples: heal, count | 25, 8 | 15, 5 (removed `Apple_Kitchen_Barrel`, `Apple_Yard_Crate3`, `Apple_Cellar_Corner`) |

  - Checked in PIE (`t_horde hdx`): run speeds 210 / 165 in play; raised torch at 680 cm is now spotted and chased at 165 (before: not seen); at 400 cm runs at 210. Sneaking 220 cm behind a zombie gets spotted in this test with the old values too, so it is not from this pass. Not investigated.
- **Torch out means dark; only a fire relights it (2026-12-20, user).** `g37_torchout [head] [ctrl] [menu]`. Re-run after `g5_torch`, `g28_torch3 torch` or `g5_controls`.
  - The light and flame already went off when Out; the yellow was `M_Torch_Head`'s constant emissive. Emissive is now x scalar parameter `Glow`, base colour fades to charcoal at 0. `BPC_TorchController.ApplyHeadGlow` (from `TorchUpdate`) sets Glow = CurFlame x fuel scale x `HeadGlowPerFlame` (2): Default 1, Raised 1.9, Snuffed 0.23, Out 0.
  - Hold F (`ToggleSnuff`) only puts the torch out; when Out it says "The torch is out. Relight it at a fire." E at a fire or sconce (`RelightAtFire`) relights it. Hiding still puts it out and relights it on leaving: `OutByHide` remembers that the hero was hidden when it went out. Controls page row: "Put out torch (relight at a fire)".
  - Checked in PIE (`t_torchoff`): head dark when Out; F again stays Out; fire relights; hide / unhide relights; burnt out and F stays Out.
- **Outside near pitch black (2026-12-20, user).** `g38_outdark [moon lux] [sky light]`: `Moonlight` 0.4 -> 0.03 lux, Ultra Dynamic Sky `SkyLightIntensity` 1.0 -> 0.03 (its 'Captured Scene Sky Light'; the cubemap one stays 1.0 in play but changing it made no visible difference). Sconces, fires, the torch and lightning are unchanged. The gallery's moon beams through the windows are now very faint; the chapel's `BP_WindowMoon` is separate and unchanged.
  - Measured (`t_outdark`, torch Out, mean brightness 0-255 via `mean.ps1`): courtyard looking north 8.2 -> 4.2, looking east (sconces and a fire in view) 26.8 -> 16.4.
- **Real torch in the hand (2026-12-20, user).** `g39_torchmesh [off] [flame]` (default 12 25; `old` puts `SM_Torch` back). The user's import `/Game/Props/Torch/Torch` (from `FBX EXPORTS/Torch.fbx`, material `Props/Torch/TEX/TORCH1` with BaseColor / Normal / ORM; saved by the script) replaces `SM_Torch` on the hero's `Torch` component. The new mesh is centred (z -27..27, head z 15..27), so the component moves 12 cm along its own up axis (grip kept in `Saved/torch_grip.json`); `TorchFlame` z 46 -> 25, `TorchLight` z 70 -> 49 (same gaps as before). `TORCH1` has no emissive (the Substance emissive map is black), so the head is dark when Out and `M_Torch_Head`'s Glow no longer shows. Checked with `t_torchmesh` close-ups.
  - Wall sconces too: `g40_sconcetorch` (`old` = back). `BP_Sconce`'s `Stick` gets the same mesh, moved 12 cm along its 20 degree lean (to (20.1, 0, 11.3)); `Flame` and `SconceLight` move 9 cm down that line (to (28.9, 0, 34.5) and (40.9, 0, 53.5)); originals in `Saved/sconce_torch.json`. `BP_Sconce_Interior` follows; every placed sconce shows it. Checked with `t_sconcelook` (Sconce_Dungeon_S, Sconce_Yard_Throne). Re-running `g6_torch` puts `SM_Torch` back: run `g40_sconcetorch` after it. Nothing uses `SM_Torch` now.
- **Voxel torch flame (2026-12-20, user: "more voxel like").** `NS_TorchFlameVoxel` (`/Game/CastleNews/Player/Torch/`) is a copy of `NS_TorchFlame`, edited with the Niagara toolset (no script rebuilds it). In it, `Flame`, `Core` and `Embers` draw `/Engine/BasicShapes/Cube` (mesh renderer, no shadows) with `M_VoxelFire` instead of sprites. `M_VoxelFire` (`g41_voxelmat [emit]`, now 0.4) is unlit and opaque, with emissive = particle RGB x `Emit`; alpha is ignored, so dying cubes don't turn into black boxes. `Smoke`'s renderer is off.
  - **Cube size:** `InitializeParticle` Mesh Uniform Scale (Flame 0.05-0.10, Core 0.05-0.08, Embers 0.012-0.022) x `Engine.Owner.Scale.z`, so the torch states still size it: Raised bigger, Snuffed small, Out none. `ScaleMeshSize` shrinks the cubes in four steps over their life.
  - **Colour:** `ScaleColor` Scale RGB steps from the spawn colour toward dark red over life. Spawn colours: Flame orange 3.0/0.7/0.06 - 3.4/1.15/0.12; Core yellow 3/2/0.6 - 3.4/2.4/0.8. Flame `ShapeLocation` sphere radius 3 -> 5.
  - **Taller, not wider, when raised (user).** The controller scales the `TorchFlame` component (X = intensity mult, Y = radius mult, Z = CurFlame, all x fuel; Normal Z 0.5, Raised 1.0), so on the torch system:
    - cube size = base x `min(Scale.z, 0.6)`
    - `ShapeLocation` radius = R x `min(Scale.z, 0.6)` / average(Scale.x, Scale.y), so the spread stays the same width
    - lifetime x (0.6 + 0.8 Scale.z) (Flame) / (0.8 + 0.4 Scale.z) (Core): Raised lives about 1.4x as long, so it is taller
    - Sconces (fixed 0.6) are unchanged.
  - **Hookup:** `g41_voxelflame` (`old` = back to `NS_TorchFlame`) saves the system and sets the hero's `TorchFlame` and `BP_Sconce`'s `Flame` to it. The thrown burning objects (`BP_Throwable`) use `NS_FireVoxel` (`g42_firevoxel`, below). Checked with `t_torchmesh` (lit / raised / out) and `t_sconcelook`.
- **All other fires voxel (2026-12-20, user).** `g42_firevoxel` (`old` = back) saves the systems and swaps them in.
  - `Interact/NS_FireVoxel` is a copy of the voxel torch flame before its torch-only tweaks. Cube size follows the plain `Scale.z`, because fires are placed at 2.2/2.2/1.6 etc. Flame lifetime is 0.5-0.9 and Core 0.32-0.55, so the fires stand taller.
  - `Interact/NS_EmbersVoxel` is `NS_PH_Embers` with cube embers.
  - Swapped on `BP_Fireplace` and `BP_Brazier` (Fire, Embers), `BP_Throwable` (Fire), and the level's `FX_Brazier_00`, `FX_Hearth_Fire` and `FX_Hearth_Embers`. Level saved. Checked with `t_firelook`.
  - **The user deleted 3 of the 4 throne-room fires (too bright); `Fire_Throne_00` is left.** Leftovers deleted (`g43_firecleanup`): `FX_Brazier_00` (a light-less Niagara fire stacked on `Fire_Throne_00`), `FX_Hearth_Fire` (overlapping `Fire_Kitchen`) and a stray `BP_Brazier` under the map at z -5000.
- **Brick textures (18 Dec 2026 d).** `g32_bricks` is a project copy of the export's `castlenews_bricks_material_20261218d.py`. It differs in four ways, to match `g15_import`: Interchange FBX off, `convert_scene_unit` on, front X off, and the old simple collision removed before Use Complex Collision As Simple.
  - Textures in `Greybox/Textures/Bricks`: `T_CN_Brick_BaseColor` / `_Emissive` (sRGB, Default), `_ORM` (Masks, linear), `_Normal` (Normalmap, no green flip), all 2048. `Greybox/Materials/M_CN_Brick`: ORM R -> AO, G -> Roughness, B -> Metallic, plus normal and emissive.
  - The 8 kit meshes were reimported over their assets (same triangle counts and bounds). Slots on each: `GB_Wall` (WorldGridMaterial, as before: there is no GB_Wall material asset) and `M_CN_Brick`. No level actor overrides them, and the level was not touched.
  - Warnings: near-zero tangents/binormals on `SM_Tower_Round_Crenel` and `_Cone`; "no material for slot GB_Wall" on all 8. The README says lightmap UVs go to channel 1, but every mesh still has one UV channel (and the walls point their lightmap index at 1). Lumen does not use them.
  - Checked (`t_bricks`, unlit plus a point light above-left; `br_*` shots): `SM_Wall_4m_000`, the `Throne_Door_Gallery` lintel, `Throne_Lancet_E_0` (the bricks follow the arch) and `Stair_Tower_Spiral` (the courses wrap the curve) are upright and not stretched. Stones are lit on top and shaded underneath, so the normal map reads raised and needs no flip.
- **Nicholas's geometry tweaks (18 Dec 2026 e).** `g33_spiral` (project copy of `castlenews_reimport_spiral_20261218e.py`, with the same changes as `g32_bricks`) reimported `SM_Tower_Spiral` over its asset: 37416 tris, same bounds, slots `GB_Wall` (WorldGridMaterial) + `M_CN_Brick`, complex as simple. The only warning is "no material for slot GB_Wall".
  - `g33_sync` (by label, greybox actors in layout.json only; dry run unless `apply`): 429 of 429 pieces found and exactly 3 differed, all applied: `Court_Crenel_N_4` scale X 0.3 -> 0.9259; `Court_Crenel_E_4` (1000,-600,1200) -> (1000,-504.61,1200), scale X 0.3 -> 0.6956; `Gallery_Wall_End` scale X 0.45 -> 0.9474. Nothing else changed. `g2_nav` rebuild, `g2_save`; `g2_check`: layout pieces 429, wrong 0.
  - Nav (`q_navroutes`): yard -> spiral stair foot is a full path. Yard -> tunnel / dungeon / cells still stops at (817,-1140,-790), the known tunnel-floor gap (Known issues). The upstairs (z 800) has no navmesh by design (the nav volumes stop at z 400; `Nav_NoThroneRoom`), so yard -> gallery was checked by walking.
  - Walk (`t_dungeon se`, real input): courtyard -> spiral down to the dungeon (z -708) -> loop -> back up past the yard -> gallery landing -> gallery -> Throne door -> throne room (z 892). Stuck 0 times, blocked nowhere.
  - `q_hole` (now takes `z=800`): ground-floor stairwell open 210-310 degrees with treads -25 to -275 under it, as on 17 Dec. Gallery level: landing at 780 from 100-160 degrees (top tread 775/750 at 170/180), stairwell open elsewhere. `q_spiraldoors`: dungeon 207-219, courtyard 132-153, gallery 144-171.
  - Gallery end (`q_galleryend`, rays across y -750 -> -450): sealed from `Gallery_Window_2` along `Gallery_Wall_End` to the tower at z 830-1180. Single 20 cm rays pass at z 1000 (x 600, 660, 920) and at the Court/Chapel wall seam (x 1060-1080): narrow see-through joints between the brick-wall pieces, not walkable gaps.

- **Chapel stained glass, stray lights and pickups (20 Dec 2026; prompt `CLAUDE_CODE_PROMPT_chapel_20261220.md`, after the two Blender scripts).** `g35_chapel [lights] [layout] [import] [window] [moon] [pickups] [glass]`, plus `g35_fix` and `g35_kapple` (one-off moves, already applied). Level backup before any change: `Saved/LevelBackups/L_Greybox_Slice_2026-12-20_pre_chapel.umap`.
  - **Floor lights (within 100 cm of the floor, `q_chapel20`).** The only ones that were not a torch, brazier, sconce or the hero's torch were the 4 checkpoint candles: `BP_Checkpoint` component `CandleLight` (36 cm up), placed as `Checkpoint_Throne` (0,-1600,800), `_Kitchen` (-1160,0,0), `_Chapel` (1160,0,0), `_Cellar` (0,1160,-300). Disabled in the BP (hidden, affects world off, intensity 0, no shadows), compiled; the placed four were set the same. The checkpoint still works, but its candle no longer lights (line "a small candle on the floor lights up" under Decisions is now out of date). Kept: `BP_Pickup_Apple` `Glow` (3 lm, 25 cm up; the apple's own glow), `BP_Throwable` `FireLight` (0 until lit), `Fire_Kitchen` (`BP_Fireplace`, a hearth), the hidden `PL_Accent_*`. No loose floor lights.
  - **Biggest chapel light:** `Fire_Chapel` (`BP_Fireplace`, `FireLight` 500 lm, radius 420, at (1950,450,0), folder Gameplay/Fireplace). The user chose to delete the whole actor. Left alone: `Sconce_Chapel` (5 lm), the chapel checkpoint candle (now off, see above), hidden `PL_Accent_Altar` and the hidden `Shaft_Chapel_*` spots.
  - **Layout delta** (`layout_delta_20261220.json`): removed `SM_Wall_4m_043` (SM_Wall_4m, 1800,600,0), `Chapel_Lancet_18_S` (SM_Wall_Lancet_4m, z 400), `Chapel_Wall8_S_2` (SM_Wall_4m, z 800), `Prop_Pew_6` (1640,290), `Prop_Pew_7` (1640,-290). Pews 0-5 now at x 1190 / 1455 / 1720, y ±275, yaw -90, scale (0.875,1,1): centre aisle 200 cm, side aisles about 125 cm, row gaps 185 cm, front pew to the altar step 80 cm.
  - **Window mesh:** `Greybox/Kit/SM_Wall_StainedGlass_4x12m` imported with the kit settings (as `g33`): 1017 tris, 400 x 50 x 1200 cm, 1 UV channel, complex as simple. Slots: `GB_Wall` -> **`M_CN_Brick`** (there is no GB_Wall asset; the kit walls show M_CN_Brick), `GB_Lead` -> new `Greybox/Materials/GB_Lead` (base 0.03, metallic 0.6, roughness 0.5), `M_CN_StainedGlass` -> new `Greybox/Materials/M_CN_StainedGlass`. Placed as `Chapel_StainedGlass_18_S` (1800,600,0), folder Greybox/Chapel, static. Note: the glass pane is part of the complex collision, so traces and thrown items hit it.
  - **`M_CN_StainedGlass`:** translucent, two-sided, surface lighting, does not cast shadows. A Custom HLSL node gives each lead diamond its own colour by rebuilding the Blender lattice from the UVs (lines at 60/120 degrees, 30 cm apart; UV 0..1 = the opening, x 0.6..3.4 m, z 1.5..10.6 m): about 30% red, 25% blue, 17% green, 16% amber, 12% pale, brightness cubed so most panes are dark. Parameters `GlassRed/Blue/Green/Amber`, `GlowStrength` 0.03 (emissive), `Opacity` 0.6. If the Blender lattice spacing or opening changes, change the HLSL constants in `g35_chapel` and run `g35_chapel glass`.
  - **Moonlight through the window: `/Game/CastleNews/Env/BP_WindowMoon`**, placed as `WindowMoon_Chapel` (folder Lighting/Chapel) at (1905,2360,2382), 25 m out on the line window centre (2000,610,600) -> altar (2030,60,40); pitch -45.5, yaw -86.9. `Moon` spot: 2500 cd, attenuation 5000, cones 7/10, colour (150,181,255), source radius 0 (sharp lead shadows), shadows on, volumetric scattering 4, indirect 0.25. **Coloured light is faked:** three child spots `TintRed`, `TintBlue`, `TintAmber` (450 cd each, cones 6/9, shadowed) offset 40-170 cm from the moon spot, so each throws the lead pattern slightly shifted in its colour. UE 5.8 here cannot tint shadows natively: shadows are Virtual Shadow Maps (opaque only), ray-traced translucent shadows (`r.RayTracing.Shadows.Translucency`) are greyscale opacity only and RT shadows are off, and MegaLights is off. Lightning: `HookWeather` (BeginPlay) binds UDW's Lightning Flash Started to `OnLightningFlash`, which spikes all four lights to `FlashBoost` (5x) and fades over `FlashSeconds` (0.9 s, quadratic). PIE (`t_windowmoon`): 10 flashes in 20 s, each to about 11,700 cd. Tuning vars on the BP: `MoonCandela`, `TintCandela`, `FlashBoost`, `FlashSeconds`.
  - **Volumetric fog: on since 20 Dec 2026 (user: "Turn on fog").** `g36_fog` sets `Ultra_Dynamic_Sky` > Use Volumetric Fog (the UDS toggle, so its construction script keeps the height fog's volumetric fog on; `g36_fog off` undoes it). At the old moon scattering of 4 the chapel filled with milky haze, so `Moon` volumetric scattering is now **0.5** (`g36_fog beam=<v>`; `g35_chapel moon` uses 0.5 too); the tint spots scatter 0. Result: a visible shaft from the window to the altar with the lead pattern still sharp (`chapel20/ch_door_fog2.jpg`); the courtyard is not washed out (`yard_fog.jpg`). Frame cost not measured this time (the 17 Dec numbers had volumetric fog at 0.6 ms).
  - **Chapel nav** (`g2_nav`, then `q_chapelnav`; agent and hero capsule r 35, half-height 90): centre aisle, both side aisles, both back cross aisles, the gaps between rows 0-1 and 1-2, and row 2 to the altar step on both sides all path at straight-line length, and a hero-capsule sweep along each is clear. No gap is blocked.
  - **Pickups** (existing classes only: `BP_Throwable` looks from `g23_yardthrow`, and `BP_Pickup_Apple` with `PickupId` = label). Labels `Pickup_<Room>_<Kind>_1`, Outliner `Pickups/<Room>`; each traced down onto its surface. All ground-floor ones path from the room on the navmesh (`q_chapelnav`); upstairs (throne, gallery: no navmesh by design) each is against a wall with room for the hero's capsule beside it. Apples now 11 (5 + one per room, none in the throne room).

    | Room | Type | Location | Where |
    |---|---|---|---|
    | Courtyard | Apple | (-430,520,0) | east end of the cart |
    | Courtyard | Rock | (300,535,6) | south foot of the well |
    | Courtyard | Bone | (870,-620,22) | east side of crate 1 |
    | Courtyard | Bottle | (-935,420,16) | west wall |
    | Throne | Pot | (-540,-1450,816) | wall |
    | Throne | Bone | (540,-1450,822) | wall |
    | Throne | Bottle | (-540,-2120,816) | wall |
    | Gallery | Pot | (100,-965,816) | wall |
    | Gallery | Bottle | (420,-965,816) | wall |
    | Gallery | Turnip | (-80,-650,809) | wall |
    | Kitchen | Apple | (-1165,490,10) | floor, south side of the butcher block |
    | Kitchen | Bottle | (-1660,70,106) | on the table |
    | Kitchen | Turnip | (-1150,-480,9) | by the sacks |
    | Kitchen | Pot | (-2010,-480,16) | by barrel K2 |
    | Chapel | Apple | (2140,-240,30) | altar step |
    | Chapel | Bone | (2140,250,52) | altar step |
    | Chapel | Bottle | (2160,545,16) | SE corner under the window |
    | Chapel | Pot | (1045,555,16) | SW corner by the door |
    | Cellar | Apple | (450,1200,-190) | on barrel 4 |
    | Cellar | Bottle | (-450,2050,-174) | on barrel 0 |
    | Cellar | Pot | (370,2060,-284) | floor |
    | Cellar | Turnip | (420,1460,-291) | floor |
    | Dungeon | Apple | (285,-1400,-800) | east pillar |
    | Dungeon | Bone | (-285,-1400,-778) | west pillar |
    | Dungeon | Rock | (520,-1750,-794) | SE corner |
    | Dungeon | Pot | (-540,-1090,-784) | NW corner |

  - Screenshots: `Saved/Screenshots/chapel20/` `ch_door_final`, `ch_altar_final`, `ch_glass3` (editor view, no game exposure, so the floor patch reads hotter than in play), `Saved/Screenshots/WindowsEditor/wm_calm.png` (PIE).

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
- Level: `Door_*` (4), `Hide_*` (8), `Throw_*` (10, plus `Throw_Table_*` (6) on `Prop_ThrowTable` from g14), `Item_Goose`, `Item_Candle`, `Item_Shoe`. Placement script: `Tools/Build/p4_level.py`.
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
- **Spiral stair headroom: fixed 2026-12-17.** The stairwell hole in the NE tower's ground floor (the floor disc inside `SM_Spiral_Stairs`) ended at 280 degrees, leaving 180 cm of headroom over the -200 step, exactly the hero's height. Re-exported from Blender ("Fix 17 Dec 2026" in the export README), re-imported with `g15_import SM_Spiral_Stairs`, navmesh rebuilt with `g2_nav`. `q_hole` now reads open from 205 to about 315 degrees, so the step under the edge is -275 (255 cm headroom). `q_coinc`: the stair's floor and `Floor_Courtyard_024` only meet along the seams at 90 and 180 degrees and no longer overlap. `t_dungeon`: hero down the whole lower flight and back up with no teleport, stuck 0 times. Navmesh: yard to stair foot is a full path. `t_zstair`: a zombie walks down to the last treads and back up.
- **No navmesh link between the NE tower's foot and the tunnel (found 2026-12-17, not caused by the stair fix).** The stair's floor disc is round (r 252 round 1000,-1000), but `Dungeon_Tunnel_Floor` ends square at x 800. In the south half of the bottom doorway that leaves a strip about 30 cm wide with no floor, just `Earth_Floor` 40 cm below. Where the two floors do meet, the overlap is only about 18 cm wide (y -1135 to -1153 at x 800), narrower than a zombie. The hero can walk through, but paths from the tower to the tunnel or dungeon stop at (817,-1140) (`q_navlink`, `q_navmap`). A zombie sent there walks down, finds no way on and re-paths back up the stair. Fix: extend the tunnel floor about 50 cm east under the doorway (to x 850) in Blender, or give the stair's floor disc a square tongue out to the tunnel. `g15_level` syncs greybox pieces to layout.json by name, so change it in Blender, not only in the level.
- **Thrown items falling through the floor: fixed 2026-12-18 (`g24_settle`).** A thrown turnip once fell through the courtyard floor (1 of 7 throws of non-breaking items; never reproduced, so the exact trigger is unproven). Testing also showed that landed rocks and turnips rolled on at throw speed into the walls, and that the actor stayed at the throw point while its mesh flew off. Now a non-breaking item, once it lands, ignores pawns, is heavily damped (linear 4, angular 8), and within about 1 s turns its physics off and moves the actor to where it lies. Checked in PIE (`t_yardthrow`): items skid 8-54 cm and stop, physics off, actor on the item, a zombie dropped right on top leaves it at floor height; bottles still smash and lure. Each throwable is still one throw only (picking it up disables it for good, by design).
- Zombie home distance is flat: `DistFromHome` uses `VectorLengthXY`, so in the spiral tower a zombie on one turn counts as home on any other turn. Their shuffle can send them up or down the whole stair.
- In the NE tower's ground floor, the hero is in both `Ambience_StairTower` and `Ambience_Courtyard` (the courtyard box is square); the courtyard's full storm wins there.
- StateTree setup traps (both hit in Phase 3): a null class in the tree's schema crashes the editor on StartLogic; condition nodes must read the controller from a "Context" category variable, not GetOuter.
- Placeholder sounds have been generated and wired but never judged by ear.
- StateTree/Slate tooling cannot add an interface to a Blueprint from script; `BPI_Interactable` was added to `BP_InteractBase` through the editor's Class Settings. Children inherit it.
- Tasks 2 and 3 use the same tested logic but have not been played on foot.
- The first interact press while the king is calling you over only skips that line; press again to get the task.
- Courtyard zombie wait times are random, so the Task 1 walk varies from run to run.
- **Performance (PIE, 1920x1080, RTX 3090 Ti, Ryzen 5950X, editor open):** about 100 fps in every room (84-105). GPU 7.5-9.2 ms. Shadow-casting lights cost 0.5-1.2 ms per room, 2.0 ms in the throne room (4 braziers); the torch's own shadow is 0.2-0.4 ms. Volumetric fog 0.6 ms. Not tested on a weaker GPU.
- The editor crashed twice in Phase 7 inside python311.dll during garbage collection. `run.py` now clears its Python references after each script; it has not happened since, but the cause is inferred, not proven.
- The three NS_PH_* systems were made through the Unreal MCP Niagara tools, so there is no script that rebuilds them.
- Toolset-built Niagara systems only run in game after the Niagara editor has compiled them; `nslib.save_when_compiled` does that. `GetSystemSummary` crashes the editor on some systems (see Tools/Build/README.md).
- **Since the Ultra Dynamic switch (2026-12-18), not yet checked in play:** rain and thunder are no longer quieter or muffled per room (the `RainLevel`/`RainCutoff` values on the `BP_AmbienceZone`s are now unused); Ultra Dynamic Weather's own interior detection has not been tested in the four rooms, the gallery or underground; and the throne room around the player start looked strongly orange, probably the brazier with exposure locked, but it was never compared with the earlier look. `/Game/CastleNews/Env/DA_Weather_CastleStorm` and the SoStylized sky are left over and unused.
- (Before 2026-12-18, `BP_Weather`) The pack lightning bolt (`NS_LightningStrike`) lands in a random direction 25-45 m out and has not been caught in a test photo yet. The lightning light casts whole-scene shadows for about 1.2 s per strike; its frame cost has not been measured.
- "Graphics" shows "Custom" until you pick a preset, if the engine's quality groups do not all match.
- `compile_all` used to report 0 errors even when a Blueprint was broken, because the compile call does not raise. It now checks each Blueprint's status; all 36 pass.
- No packaged build has been made. The shell was checked in a standalone game process run from the editor build.
- Controller input was checked with simulated gamepad events, not a physical pad.
- `Prop_Banquet_Table` is sunk 67 cm into the floor in layout.json and cuts into the dais step, so it reads as a low slab. Looks like an accident in Blender; placed as exported.
- Chapel carpet is 240 cm wide but the aisle is 200 cm (since 2026-12-20), so it runs 20 cm under the pews on each side.
- A `BP_Brazier` actor sits at (0,0,-4850) with no Outliner folder and 1500 lm, far below the castle (found 2026-12-20, not touched).
- Chapel: the front pews are 80 cm from the altar step (the hero fits, r 35); the window's glass pane is in its collision.
- `HideSpot_2` marker (0,600) is now at the top of the cellar stairs. Nothing uses it.
- The v1 backup level shares the re-imported meshes, so it shows v2 versions of them.
