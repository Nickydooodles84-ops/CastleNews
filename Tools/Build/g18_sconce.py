# Sconce lights (user's request, 2026-12-18): intensity and reach for every sconce, in BP_Sconce's SconceLight default and on each placed
# Sconce_* in the open level (placed instances can override the Blueprint, as g11_dark found). ARGS: [lumens] [radius_cm], default 5 400.
LM = float(ARGS[0]) if len(ARGS) > 0 else 5.0; R = float(ARGS[1]) if len(ARGS) > 1 else 400.0
b = load(G + '/Interact/BP_Sconce'); c = comp(b, unreal.PointLightComponent, 'SconceLight')
log('BP_Sconce SconceLight %s %.1f r %d -> %.1f r %d' % (str(c.intensity_units).split('.')[-1], c.intensity, c.attenuation_radius, LM, R))
setprops(c, intensity=LM, attenuation_radius=R); done(b)
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n = 0
for a in EA.get_all_level_actors():
    if not a.get_class().get_name().startswith('BP_Sconce'): continue
    for l in a.get_components_by_class(unreal.PointLightComponent):
        log('%s %s %.1f r %d -> %.1f r %d' % (a.get_actor_label(), l.get_name(), l.intensity, l.attenuation_radius, LM, R))
        l.set_editor_property('intensity', LM); l.set_editor_property('attenuation_radius', R); n += 1
log('%d placed sconce lights set; level saved %s' % (n, unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()))
