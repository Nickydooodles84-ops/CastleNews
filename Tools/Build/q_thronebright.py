# Read-only measurement helper for the throne room's brightness, run DURING PIE (changes only the running game, never the level).
# ARG mode: report = log every throne-room light as it runs in game (intensity, visible), the hero torch and the exposure settings in play;
#           base = put back every light this script has switched off; or switch these off (after restoring the rest):
#           brazier00 (PL_Brazier_00 + the flame light of Fire_Throne_00 beside the spawn), braziers (all four PL_Brazier_* + Fire_Throne_*),
#           torch (the hero's torch light), all (braziers + torch).
import json, os
MODE = ARGS[0] if ARGS else 'report'
W = unreal.UnrealEditorSubsystem().get_game_world(); assert W, 'start PIE first'
F = unreal.Paths.project_saved_dir() + 'thronebright_base.json'
def inroom(l): return -900 < l.x < 900 and -2700 < l.y < -950 and 600 < l.z < 2600
L = {}
for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor):
    for c in a.get_components_by_class(unreal.LocalLightComponent):
        if inroom(c.get_world_location()) or a.get_class().get_name().startswith('BP_ThirdPerson'):
            L['%s.%s' % (a.get_actor_label(), c.get_name())] = c
base = json.load(open(F)) if os.path.exists(F) else {}
for k, c in L.items():
    if k not in base: base[k] = c.intensity
json.dump(base, open(F, 'w'))
def off(pred):
    for k, c in L.items():
        c.set_intensity(0.0 if pred(k) else base[k])
if MODE == 'report':
    for k, c in sorted(L.items()):
        log('%s: %.1f %s visible %s r %d' % (k, c.intensity, str(c.get_editor_property('intensity_units')).split('.')[-1].split(':')[0], c.is_visible(), c.attenuation_radius))
    for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.PostProcessVolume):
        s = a.settings; log('PPV %s priority %.1f unbound %s exposure override min %s %.2f max %s %.2f bias %s %.2f method %s' % (a.get_actor_label(), a.priority, a.unbound,
            s.override_auto_exposure_min_brightness, s.auto_exposure_min_brightness, s.override_auto_exposure_max_brightness, s.auto_exposure_max_brightness,
            s.override_auto_exposure_bias, s.auto_exposure_bias, s.auto_exposure_method))
    for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor):
        for p in a.get_components_by_class(unreal.PostProcessComponent):
            s = p.settings; log('PP component %s.%s priority %.1f unbound %s weight %.2f exposure min %s %.2f max %s %.2f bias %s %.2f' % (a.get_actor_label(), p.get_name(), p.priority, p.unbound, p.blend_weight,
                s.override_auto_exposure_min_brightness, s.auto_exposure_min_brightness, s.override_auto_exposure_max_brightness, s.auto_exposure_max_brightness, s.override_auto_exposure_bias, s.auto_exposure_bias))
elif MODE == 'base': off(lambda k: False); log('all restored')
elif MODE.startswith('brazier='):   # preview: every PL_Brazier_* at this many lumens (and radius, if given as lm/cm), the rest as at start
    v = MODE.split('=')[1].split('/'); off(lambda k: False)
    for k, c in L.items():
        if k.startswith('PL_Brazier_'):
            c.set_intensity(float(v[0]))
            if len(v) > 1: c.set_attenuation_radius(float(v[1]))
    log('preview braziers %s' % v)
else:
    sets = {'brazier00': lambda k: k.startswith(('PL_Brazier_00.', 'Fire_Throne_00.')),
            'braziers': lambda k: k.startswith(('PL_Brazier_', 'Fire_Throne_')),
            'torch': lambda k: k.startswith('BP_ThirdPerson') or 'Torch' in k,
            'all': lambda k: k.startswith(('PL_Brazier_', 'Fire_Throne_', 'BP_ThirdPerson')) or 'Torch' in k}
    off(sets[MODE]); log('off: %s' % [k for k in L if sets[MODE](k)])
