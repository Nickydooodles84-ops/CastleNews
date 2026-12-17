# Real recordings from E:/BLEM/CastleNews/AUDIO (user's purchases, 2026-12-16): cut, loop and level them into SourceArt/Audio/Real,
# import them into /Game/CastleNews/Audio as SFX_<Name>, and swap them in for the generated placeholders they match.
# Swapping = consolidate (Unreal's Replace References): every Blueprint, level actor and map that used SFX_PH_X now uses the real
# sound. The generated original is copied first to Audio/Generated/SFX_PH_X so it can still be compared. cnlib.AUDIO_REAL holds the
# same map, so older scripts that load a placeholder by name get the real sound. Re-runnable: existing WAVs are reused unless ARGS has
# 'force'; already swapped placeholders are skipped. Open L_Greybox_Slice first (it adds horde moans to two ambience zones).
import os, sys, importlib
sys.path.insert(0, 'D:/UnrealProjects/CastleNews/CastleNews/Tools/Build'); import wavlib as W; importlib.reload(W)
SRC = 'E:/BLEM/CastleNews/AUDIO/'; OUT = 'D:/UnrealProjects/CastleNews/CastleNews/SourceArt/Audio/Real/'; PHW = 'D:/UnrealProjects/CastleNews/CastleNews/SourceArt/Audio/'
AU = G + '/Audio/'; GEN = AU + 'Generated/'; FORCE = 'force' in ARGS
os.makedirs(OUT, exist_ok=True)
F = dict(
    near='lightning-close-rippling-strike-2026-11-24-03-24-45-utc/Lightning03CloseR SIG011101.wav',
    roll='lightning-strike-followed-by-rolling-thunder-2026-11-24-04-02-52-utc/Lightning Strike01.wav',
    rain='heavy-rain-2026-11-24-04-00-24-utc/Heavy Rain.wav',
    dungeon='dungeon-ambience-2026-11-24-08-17-40-utc/Dungeon_Ambience_ODC-0024-165.wav',
    drone='eerily-dreaming-cinematic-castle-ambience-loops-in-2026-11-24-04-05-54-utc/Musical, Drone, Paper Castle, Creaks, Eerie, Otherworldly Ambiences, VADI.wav',
    tone='metallic-castle-room-tone-2026-11-24-09-04-19-utc/MetallicDungeonTo SDT039901.wav',
    torch='object-fire-torch-small-loop-01-2026-11-24-03-22-12-utc/OBJECT_FIRE_Torch_Small_Loop_01.wav',
    crackly='torch-constant-fire-burning-crackly-2026-11-24-07-29-16-utc/Torch_Constant_Fire_Burning_Crackly_ODC-0018-547.wav',
    horde='group-of-zombies-moaning-2026-11-24-03-48-35-utc/Zombie BSZ01_99_2.wav')
for i in range(1, 13): F['g%d' % i] = 'zombie-growls-pack-2026-11-24-07-21-32-utc/Zombie Attack And Growl Pack/Zombie Attack And Growl Pack %d.wav' % i
_cache = {}
def wav(k):
    if k not in _cache: _cache[k] = W.to_ch(W.read(SRC + F[k]), 2)
    return _cache[k]
def silence(sec): return [0.0] * (int(sec * 44100) * 2)
def seq(parts):
    """('g3', a, b, gain) growls and float seconds of silence, joined"""
    out = []
    for p in parts: out += silence(p) if isinstance(p, float) else W.cut(wav(p[0]), p[1], p[2], 0.02, 0.15, p[3])
    return out
# name: (samples builder, loops, sound class, placeholder it replaces or None). Cut points come from q_audio / q_env (loudness per 0.2-0.25 s).
SPEC = {
    # thunder: the close strike as one sharp crack + ripple; the three-strike roll cut at its two quietest dips (no true silence inside it)
    'SFX_Thunder_Near1': (lambda: W.cut(wav('near'), 3.9, 26.0, 0.005, 2.0), False, 'SC_Ambience', None),
    'SFX_Thunder_Near2': (lambda: W.cut(wav('roll'), 0.1, 5.9, 0.005, 0.4), False, 'SC_Ambience', None),
    'SFX_Thunder_Near3': (lambda: W.cut(wav('roll'), 11.6, 16.2, 0.3, 0.4), False, 'SC_Ambience', None),
    'SFX_Thunder_Far1': (lambda: W.cut(wav('roll'), 5.9, 11.6, 0.4, 0.6), False, 'SC_Ambience', None),
    'SFX_Thunder_Far2': (lambda: W.cut(wav('roll'), 16.2, 31.0, 0.4, 3.0), False, 'SC_Ambience', None),
    'SFX_Rain_Loop': (lambda: W.loop(wav('rain'), 0.2, 58.8, 3.0), True, 'SC_Ambience', None),
    # castle and dungeon ambience (the dungeon file is 235 s: its first 100 s make the loop)
    'SFX_Amb_Dungeon': (lambda: W.loop(wav('dungeon'), 0.0, 100.0, 4.0), True, 'SC_Ambience', 'Amb_Cellar'),
    'SFX_Amb_CastleDrone': (lambda: W.loop(wav('drone'), 0.0, 52.0, 4.0), True, 'SC_Ambience', 'Amb_Chapel'),
    'SFX_Amb_RoomTone': (lambda: W.loop(wav('tone'), 0.0, 57.5, 4.0), True, 'SC_Ambience', 'Amb_Throne,Amb_Kitchen'),
    # horde: the group moan in two halves, split at its quietest stretch
    'SFX_Zombie_HordeMoan1': (lambda: W.cut(wav('horde'), 0.0, 10.5, 0.3, 1.0), False, 'SC_Ambience', 'Distant_Groan'),
    'SFX_Zombie_HordeMoan2': (lambda: W.cut(wav('horde'), 10.5, 20.5, 1.0, 1.5), False, 'SC_Ambience', None),
    # fire
    'SFX_Torch_Loop': (lambda: W.loop(wav('torch'), 0.1, 60.0, 3.0), True, 'SC_Effects', 'Torch_Loop'),
    'SFX_Fire_Crackle_Loop': (lambda: W.loop(wav('crackly'), 0.1, 62.5, 3.0), True, 'SC_Effects', None),
    # torch whooshes: short swells cut from the crackly fire recording (no whoosh recording in the folder)
    'SFX_Torch_Whoosh1': (lambda: W.cut(wav('crackly'), 12.0, 12.55, 0.18, 0.35, 1.4), False, 'SC_Effects', None),
    'SFX_Torch_Whoosh2': (lambda: W.cut(wav('crackly'), 31.4, 32.0, 0.2, 0.38, 1.4), False, 'SC_Effects', None),
    'SFX_Torch_Whoosh3': (lambda: W.cut(wav('crackly'), 47.8, 48.3, 0.15, 0.32, 1.4), False, 'SC_Effects', None),
    # zombie voices: the state sounds are loops on each zombie's Voice component, so they are built as growl sequences with gaps
    'SFX_Zombie_Attack': (lambda: W.cut(wav('g8'), 0.15, 2.2, 0.01, 0.2), False, 'SC_Effects', 'Zombie_Attack'),
    'SFX_Zombie_Stunned': (lambda: W.cut(wav('g5'), 0.15, 2.3, 0.01, 0.4), False, 'SC_Effects', 'Zombie_Stunned'),
    'SFX_Zombie_Unaware': (lambda: seq([('g1', .35, 3.4, .45), 7.0, ('g6', .35, 3.6, .4), 9.0, ('g9', .1, 4.4, .4), 6.5, ('g7', .35, 2.4, .4), 8.0]), True, 'SC_Effects', 'Zombie_Unaware'),
    'SFX_Zombie_Suspicious': (lambda: seq([('g3', .15, 3.9, .7), 3.0, ('g10', .35, 2.4, .7), 4.0, ('g11', .35, 2.3, .7), 2.5, ('g4', .0, 2.7, .7), 3.5]), True, 'SC_Effects', 'Zombie_Suspicious'),
    'SFX_Zombie_Hunting': (lambda: seq([('g12', .3, 5.3, .9), .4, ('g2', .3, 9.4, .9), .5, ('g12', 5.4, 12.8, .9), .3, ('g2', 9.8, 15.2, .9), .6, ('g12', 13.1, 19.6, .9), .4]), True, 'SC_Effects', 'Zombie_Hunting'),
}
LEVEL = {   # absolute SoundWave volume where there is no placeholder to match
    'SFX_Thunder_Near1': 1.0, 'SFX_Thunder_Near2': 0.9, 'SFX_Thunder_Near3': 0.9, 'SFX_Thunder_Far1': 0.7, 'SFX_Thunder_Far2': 0.7,
    'SFX_Rain_Loop': 0.8, 'SFX_Zombie_HordeMoan2': 0.6, 'SFX_Fire_Crackle_Loop': 0.5, 'SFX_Torch_Whoosh1': 0.6, 'SFX_Torch_Whoosh2': 0.6, 'SFX_Torch_Whoosh3': 0.6}
# ---- 1. build the WAVs --------------------------------------------------
tasks = []
for name, (build, lp, sc, ph) in SPEC.items():
    p = OUT + name + '.wav'
    if FORCE or not os.path.exists(p): W.save(p, 2, 44100, build()); log('wrote %s' % name)
    t = unreal.AssetImportTask()
    for k, v in dict(filename=p, destination_path=G + '/Audio', destination_name=name, automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
    tasks.append(t)
AT.import_asset_tasks(tasks)
# ---- 2. settings: loop, sound class, volume matched to the placeholder's loudness ----
for name, (build, lp, sc, ph) in SPEC.items():
    a = load(AU + name); a.modify(); a.set_editor_property('looping', lp); a.set_editor_property('sound_class_object', load(AU + sc))
    if ph:
        first = ph.split(',')[0]; pw = W.read(PHW + 'SFX_PH_%s.wav' % first); rw = W.read(OUT + name + '.wav')
        vol = max(0.2, min(2.0, W.rms(pw['s']) / max(1e-6, W.rms(rw['s']))))
    else: vol = LEVEL[name]
    a.set_editor_property('volume', round(vol, 2)); EAL.save_loaded_asset(a, False)
    log('%s %.1fs loop=%s %s volume %.2f%s' % (name, a.get_editor_property('duration'), lp, sc, vol, ' (matched to SFX_PH_%s)' % ph if ph else ''))
# ---- 3. swap the placeholders (keep a copy of each generated original) ----
for name, (build, lp, sc, ph) in SPEC.items():
    for k in (ph.split(',') if ph else []):
        src = AU + 'SFX_PH_' + k
        if not EAL.does_asset_exist(src): log('already swapped %s' % k); continue
        if not EAL.does_asset_exist(GEN + 'SFX_PH_' + k): EAL.duplicate_asset(src, GEN + 'SFX_PH_' + k); EAL.save_asset(GEN + 'SFX_PH_' + k, False)
        ok = EAL.consolidate_assets(load(AU + name), [unreal.load_asset(src)])
        log('swap SFX_PH_%s -> %s: %s (original kept in Generated)' % (k, name, ok))
# ---- 4. fireplaces get the crackly fire; horde moans join the courtyard and cellar one-shots ----
fp = load(G + '/Interact/BP_Fireplace'); c = comp(fp, unreal.AudioComponent, 'Crackle', 'Root'); c.set_editor_property('sound', load(AU + 'SFX_Fire_Crackle_Loop')); done(fp)
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice':
    for a in EA.get_all_level_actors():
        if a.get_actor_label() in ('Ambience_Courtyard', 'Ambience_Cellar'):
            shots = list(a.get_editor_property('OneShots')); h = load(AU + 'SFX_Zombie_HordeMoan2')
            if h not in shots: shots.append(h); a.set_editor_property('OneShots', shots)
            log('%s one-shots %s' % (a.get_actor_label(), [s.get_name() for s in shots]))
    log('level saved %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
log('audio assets %s' % sorted(p.split('.')[-1] for p in EAL.list_assets(AU, False, False) if '/SFX_' in p))
