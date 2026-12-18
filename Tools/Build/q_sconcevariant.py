# Check: spawns one BP_Sconce_Interior far below the level, reads its SconceLight (default values, then after setting LightLumens 3.5 /
# LightRadius 250, which re-runs its construction script), destroys it, plus any test copy left below z -10000. ARGS: none.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for o in EA.get_all_level_actors():
    if o.get_class().get_name().startswith('BP_Sconce_Interior') and o.get_actor_location().z < -10000: log('removed leftover test sconce %s' % EA.destroy_actor(o))
a = EA.spawn_actor_from_class(load(G + '/Interact/BP_Sconce_Interior').generated_class(), unreal.Vector(0, 0, -20000))
try:
    c = a.get_component_by_class(unreal.PointLightComponent); log('default: %s %.1f lm r %d' % (c.get_name(), c.intensity, c.attenuation_radius))
    a.set_editor_property('LightLumens', 3.5); a.set_editor_property('LightRadius', 250.0)
    c = a.get_component_by_class(unreal.PointLightComponent); log('instance edit 3.5 / 250: %.1f lm r %d' % (c.intensity, c.attenuation_radius))
    p = comp(load(G + '/Interact/BP_Sconce'), unreal.PointLightComponent, 'SconceLight'); log('parent BP_Sconce: %.1f lm r %d' % (p.intensity, p.attenuation_radius))
finally:
    log('test sconce removed %s' % EA.destroy_actor(a))
