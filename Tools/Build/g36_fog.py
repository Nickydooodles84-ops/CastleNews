# 20 Dec 2026 (user: "Turn on fog"): volumetric fog on, through Ultra Dynamic Sky's own toggle (Use Volumetric Fog), so its
# construction script keeps it on and sets up the height fog component itself. ARGS: off = turn it back off.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
on = 'off' not in ARGS
uds = [a for a in EA.get_all_level_actors() if 'Ultra_Dynamic_Sky' in a.get_class().get_name()][0]
uds.modify(); uds.set_editor_property('UseVolumetricFog', on)
f = uds.get_components_by_class(unreal.ExponentialHeightFogComponent)[0]
log('UDS UseVolumetricFog = %s' % uds.get_editor_property('UseVolumetricFog'))
g = f.get_editor_property
log('HeightFog vol=%s dist=%.0f ext=%.2f scatter=%.2f albedo=%s' % (g('enable_volumetric_fog'), g('volumetric_fog_distance'), g('volumetric_fog_extinction_scale'), g('volumetric_fog_scattering_distribution'), g('volumetric_fog_albedo')))
# beam=<v>: the window moon's volumetric scattering (BP_WindowMoon 'Moon' template + the placed WindowMoon_Chapel). g35_chapel moon writes the same value.
for a in ARGS:
    if a.startswith('beam='):
        v = float(a[5:]); b = load('/Game/CastleNews/Env/BP_WindowMoon')
        comp(b, unreal.SpotLightComponent, 'Moon').set_editor_property('volumetric_scattering_intensity', v); done(b)
        for x in EA.get_all_level_actors():
            if x.get_actor_label() == 'WindowMoon_Chapel':
                for c in x.get_components_by_class(unreal.SpotLightComponent):
                    if c.get_name() == 'Moon': c.set_editor_property('volumetric_scattering_intensity', v); log('WindowMoon_Chapel Moon scattering %.2f' % c.get_editor_property('volumetric_scattering_intensity'))
