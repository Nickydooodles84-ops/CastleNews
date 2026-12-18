# The pack's sky actor runs the whole storm in L_Greybox_Slice (user's choice, 2026-12-18, replacing g13's BP_Weather approach):
# SUPERSEDED 2026-12-18: Ultra Dynamic Sky/Weather replaced StylizedSky the same day (see Docs/BUILD_PLAN.md). Do not re-run.
# BP_StylizedSky ("StylizedSky") draws sky, clouds, overcast, moon light, sky light, height fog, post-process, rain, lightning and
# storm sounds, all from one weather preset. Edit the preset (DA_Weather_CastleStorm, a copy of the pack's thunderstorm so the pack
# stays untouched) or the StylizedSky actor's details to change the storm.
#   weather: copies DA_Weather_Thunderstorm to Env/DA_Weather_CastleStorm (kept if it exists, so your edits survive a rerun).
#   level:   places StylizedSky at the origin with that preset as static weather, day cycle off, held at night; removes what it replaces
#            (DirectionalLight2, SkyLight, ExponentialHeightFog, SkySphere_Night, Weather) and places the pack's weather kill volumes
#            over the roofed rooms (the boxes g13 gave BP_Weather's rain), so it stays dry indoors. Saves the level.
# ARGS: any of weather, level (default both).
DO = set(a for a in ARGS if '=' not in a) or {'weather', 'level'}
SKY = '/Game/SoStylized/Environment/Sky/'; DA = G + '/Env/DA_Weather_CastleStorm'
NIGHT = 840.0   # start Time: the cycle runs day 0..600 then night 600..1080 (day Length 600, night Length 480); 840 = midnight
REPLACED = ('DirectionalLight2', 'DirectionalLight', 'SkyLight', 'ExponentialHeightFog', 'SkySphere_Night', 'Weather')
ROOMS = {'Throne': (0, -1600, 1250, 1250), 'Kitchen': (-1600, 0, 1080, 1080), 'Chapel': (1600, 0, 1080, 1080), 'Cellar': (0, 1600, 1080, 1080),
         'NorthEast': (367.5, -980, 1985, 760)}   # centre x, y, full width x, y (g13_weather ROOMS)
BOX_Z, BOX_H = 750.0, 3500.0

if 'weather' in DO:
    if EAL.does_asset_exist(DA): log('kept %s' % DA)
    else: log('copied preset %s' % bool(EAL.duplicate_asset(SKY + 'Weather/DA_Weather_Thunderstorm', DA))); EAL.save_asset(DA)

if 'level' in DO:
    LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert w.get_name() == 'L_Greybox_Slice', 'open L_Greybox_Slice first (open: %s)' % w.get_name()
    have = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
    for n in REPLACED:
        if n in have: log('removed %s %s' % (n, EA.destroy_actor(have.pop(n))))
    s = have.get('StylizedSky')
    if not s:
        s = EA.spawn_actor_from_class(load(SKY + 'BP_StylizedSky').generated_class(), unreal.Vector(0, 0, 0))
        s.set_actor_label('StylizedSky'); s.set_folder_path('Atmosphere/Sky'); log('placed StylizedSky')
    sets = {'static Weather': load(DA), 'dayCycleEnabled?': False, 'start Time': NIGHT, 'planetaryRing?': False}
    for k, v in sets.items():
        try: s.set_editor_property(k, v); log('StylizedSky %s = %s' % (k, v))
        except Exception as e: log('StylizedSky %s FAILED %s' % (k, e))
    for n, (x, y, bw, bd) in ROOMS.items():
        lab = 'WeatherKill_' + n; k = have.get(lab)
        if not k:
            k = EA.spawn_actor_from_class(load(SKY + 'BP_WeatherKillVolume').generated_class(), unreal.Vector(x, y, BOX_Z))
            k.set_actor_label(lab); k.set_folder_path('Atmosphere/Sky')
        k.set_actor_location(unreal.Vector(x, y, BOX_Z), False, True); k.set_actor_scale3d(unreal.Vector(1, 1, 1))
        b = k.get_component_by_class(unreal.BoxComponent); b.set_editor_property('box_extent', unreal.Vector(bw / 2, bd / 2, BOX_H / 2))
        log('%s at (%d, %d, %d) extent %s' % (lab, x, y, BOX_Z, [round(c) for c in b.get_editor_property('box_extent').to_tuple()]))
    # The sky's own post-process is unbound with the same priority as PPV_NightExposure, and sets bloom 6 (size scale 15) and a fixed
    # exposure of 1 for a daytime outdoor scene: every torch and fire bloomed into an orange wash. Keep its storm fog post material, colour
    # and AO; drop its bloom and exposure, and let PPV_NightExposure (now priority 1) keep the castle's locked night exposure.
    pp = s.get_component_by_class(unreal.PostProcessComponent); st = pp.settings
    for k in ('bloom_intensity', 'bloom_threshold', 'bloom_size_scale', 'bloom1_size', 'bloom2_size', 'bloom3_size', 'bloom4_size', 'bloom5_size',
              'bloom6_size', 'auto_exposure_min_brightness', 'auto_exposure_max_brightness'):
        st.set_editor_property('override_' + k, False)
    pp.settings = st; log('StylizedSky post-process: bloom and exposure overrides off')
    if 'PPV_NightExposure' in have: have['PPV_NightExposure'].set_editor_property('priority', 1.0); log('PPV_NightExposure priority 1')
    log('level saved %s' % LES.save_current_level())
