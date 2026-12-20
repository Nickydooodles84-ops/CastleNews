# Outside near pitch black (user, 2026-12-20): lower the two lights that light the open air.
#  - Moonlight (plain DirectionalLight, see the storm-pack-sky notes): 0.4 lux -> MOON. It also made the moon beams through the gallery
#    windows; the chapel windows have their own BP_WindowMoon light and are not touched.
#  - Ultra_Dynamic_Sky SkyLightIntensity (drives its 'Cubemap Sky Light' and 'Captured Scene Sky Light', both 1.0 in play) 1.0 -> SKY.
# Sconces, fires, braziers, the torch and lightning flashes are unchanged. Measured with t_outdark + mean.ps1 (torch out, courtyard).
# ARGS: [moon lux] [sky light] (default 0.03 0.03; were 0.4 1.0). Needs L_Greybox_Slice open (g_openslice).
MOON = float(ARGS[0]) if ARGS else 0.03; SKY = float(ARGS[1]) if len(ARGS) > 1 else 0.03
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n = 0
for a in EA.get_all_level_actors():
    if a.get_actor_label() == 'Moonlight':
        c = a.get_component_by_class(unreal.DirectionalLightComponent); a.modify(); c.modify()
        log('Moonlight %.3f -> %.3f lux' % (c.intensity, MOON)); c.set_editor_property('intensity', MOON); n += 1
    if a.get_class().get_name().startswith('Ultra_Dynamic_Sky'):
        a.modify(); log('UDS SkyLightIntensity %.3f -> %.3f' % (a.get_editor_property('SkyLightIntensity'), SKY)); a.set_editor_property('SkyLightIntensity', SKY)
        n += 1
        log('UDS sky light components now %s' % [round(c.intensity, 3) for c in a.get_components_by_class(unreal.SkyLightComponent)])
assert n == 2, 'Moonlight or Ultra_Dynamic_Sky missing (open L_Greybox_Slice: g_openslice)'
log('level saved %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
