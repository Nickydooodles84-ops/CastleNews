# How these build scripts work
Editor-Python scripts that author the Blueprints. `cnlib.py` is the helper library; `pN_*.py` build each phase and can be re-run.
Run one from the editor console: `py "D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/run.py" p1_player`. Output lines start with `CN| ` in the log.
Graph text uses the Unreal MCP graph DSL plus shortcuts: `$Var` get, `(set Var x)` set, `(call Fn ..)` call own function.
Re-running a script rewrites its graphs, so hand edits to those graphs are lost.
Rebuild order matters where a later phase replaces an earlier function: after `p5_core` always run `p6_all2` (it rewrites StartRun, SyncItems, Enter, Activate). `compile_all` checks every Blueprint.
Tests (`t_*.py`) run inside PIE and log `PT| ` lines. `cnui.py` builds widgets; `T.uishot` photographs one without needing window focus.
Phase 7: `p7_all` = `p7_mat` + `p7_audio` + `p7_level`. After re-running `p1_player`, run `p7_audio` again (it replaces MoveTick and LandNoise).
Perf: `p7_win 1920 1080`, start PIE in a floating window, run `t_perf`, then `csvperf.py <log> <csv>` with any Python; put the window back with `p7_win 1280 720`.
Photos: `t_tour <prefix> normal,snuffed`, then `sheet.ps1 <prefix> <out.png>`.
Setting variables on a placed actor re-runs its construction and resets component edits, so edit components last.
Phase 8: `p8_shell`, then `p8_menu` (`p8_all` runs both), then `p8_level` (switches level and comes back; refuses if the level has unsaved changes).
`t_p8` logs menu state while you press keys. `t_vol` records the output at several volumes. `t_boot.py` runs in a standalone game: `UnrealEditor.exe <project> -game -windowed -ExecCmds="py <path>/t_boot.py"`.
Tests overwrite `Saved/SaveGames/CastleSlot.sav`: back it up first and put it back after. Check no play session is already running before starting one.
A focused button swallows arrow keys, so a widget that wants left/right must use OnPreviewKeyDown.
`res.sh` is `out.sh` without repeated compiler noise.
Greybox v2: `g2_import` (meshes), `g2_level` (geometry from layout.json), `g2_gameplay` (markers, gameplay, stair ramp, overhead camera lists), `g2_nav` (reload + nav rebuild; wait about 15 s), `g2_check`, `g2_save`. After re-running p3_level, p4_level, p5_level, p7_level or p8_readable run `g2_gameplay` and `g2_nav` again: those scripts hold the v1 positions.
Walk test: `t_walk` (every room, the stairs, a zombie on the stairs). `t_photos` = unlit photos for gaps. `t_over` = overhead camera (press V while it waits).
Lighting: `g3_torch` (torch levels), `g3_shafts [candelas] [fog]` (window shafts; open L_Greybox_Slice first). Photos: `t_shaft <prefix> [quick]`.
Courtyard patrols: `g4_zombie` adds the third Shambler; `t_yard` measures how much of the yard the awake ones watch.
Torch life: `g5_torch` (life, messages, BP_Fireplace), `g5_level` (places fires, checkpoint refill), `g2_nav`, `g5_controls`, `g2_save`. Tests: `t_fire [photo prefix]`, `t_controls`, `g5_navcheck`; `t_hold hud|controls <s>` holds a screen for photos. Re-running p6_body, p6_all2 or p8_menu undoes parts of this: run the g5 scripts again after them.
`g6_torch` (indicator, sconces): run it after `g5_torch`, `g5_level` and `g5_controls`, which undo parts of it. Tests: `t_life`, `t_yardlight <prefix>`.
Night sky: `g7_sky [lux] [elevation] [yaw]` (stars, moon, moonlight; open L_Greybox_Slice first). `t_sky <prefix>` = courtyard photos from the player camera. `t_float` logs the hero's height and the sky sphere's collision (it must be NoCollision, or the hero spawns on the roof). Re-running `p7_level` switches the moon off again: run `g7_sky` after it.
Player camera: `cam [arm length] [side offset] [fov]` sets only CameraBoom/FollowCamera on the hero (now 200, 42, 82). `p1_player` line 99-100 holds the same values: keep them in step. `t_cam` logs the live values in PIE.
Zombie character: `g8_import [anims]` (SK_Zombie and six clips from E:/BLEM/CastleNews/EXPORT/Zombie), then `g8_zombie [wander] [chase]` (ABP_Zombie state machine, Shambler mesh, placed zombies; open L_Greybox_Slice first). Needs the `CNGraphTools` editor plugin for states and transitions; inside state and transition graphs create nodes with `mk()`, not `BT.create_node` (it fails there). Test: `t_zombie <prefix>`.
Zombie eyes: `g9_eyes [forward] [up] [side] [size] [glow] [lumens] [radius]` (glowing dots EyeGlowL/R, wisps EyeWispL/R from `NS_ZombieEyeWisp`, face light EyeLight; run after `g8_zombie`, which does not remove them). Test: `t_eyes <prefix> [front cm] [side cm]` (close-ups); `t_eyes <prefix> 90 130 scan p15_16_5 ...` moves the eye parts on one zombie (forward_up_side cm from the eye bones) to place them.
Zombie horde v2: `g10_zombie_ai [nolevel]` (speeds per clip set, home/leash/alert/chase brain, hearing 700 with hero noise rescaled, `BP_ZombieSpawner`; without `nolevel` it replaces the placed zombies and spawners in L_Greybox_Slice). Order: `g8_zombie` (rewrites ApplyVariant), `g9_eyes`, then `g10_zombie_ai`. New variables' defaults do not always stick, so the script sets them on the class defaults explicitly. Tests: `t_horde <prefix>` (spawn spread, overhead photo, slide/leash sampling, walk vs run by distance, runner photo, sneak vs walk); `t_sense` (perception probe: noise reach, sight with normal and raised torch).
