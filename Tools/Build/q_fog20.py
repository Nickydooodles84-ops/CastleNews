# Read-only: height fog components in the level, and Ultra Dynamic Sky variables that mention fog.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EA.get_all_level_actors():
    for c in a.get_components_by_class(unreal.ExponentialHeightFogComponent):
        g = c.get_editor_property
        log('FOG %s.%s vol=%s scatter=%s albedo=%s ext=%s dist=%s start=%s density=%s falloff=%s' % (a.get_actor_label(), c.get_name(), g('enable_volumetric_fog'), g('volumetric_fog_scattering_distribution'), g('volumetric_fog_albedo'), g('volumetric_fog_extinction_scale'), g('volumetric_fog_distance'), g('volumetric_fog_start_distance'), g('fog_density'), g('fog_height_falloff')))
    if 'Ultra_Dynamic_Sky' in a.get_class().get_name():
        for p in ['volumetric_fog', 'use_volumetric_fog', 'volumetric_fog_active', 'volumetric_fog_distance', 'volumetric_fog_extinction', 'volumetric_fog_albedo_night', 'volumetric_fog_cvar', 'global_volumetric_fog', 'VolumetricFog', 'UseVolumetricFog']:
            try: log('UDS %s = %s' % (p, a.get_editor_property(p)))
            except Exception as e: pass
