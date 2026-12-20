# Read-only: the torch head material (class, parameters, emissive input) and the outdoor light setup (Moonlight, UDS/UDW, sky light, exposure).
MEL = unreal.MaterialEditingLibrary
m = load(G + '/Player/Torch/M_Torch_Head'); log('HEAD %s %s' % (m.get_class().get_name(), m.get_path_name()))
for f, k in ((MEL.get_scalar_parameter_names, 'scalar'), (MEL.get_vector_parameter_names, 'vector'), (MEL.get_texture_parameter_names, 'texture')):
    try: log('HEAD %s params %s' % (k, [str(x) for x in f(m)]))
    except Exception as e: log('HEAD %s ERR %s' % (k, e))
try:
    base = m if isinstance(m, unreal.Material) else m.get_base_material()
    log('HEAD base %s shading %s blend %s' % (base.get_path_name(), base.get_editor_property('shading_model'), base.get_editor_property('blend_mode')))
    for p in (unreal.MaterialProperty.MP_EMISSIVE_COLOR, unreal.MaterialProperty.MP_BASE_COLOR):
        n = MEL.get_material_property_input_node(base, p); log('HEAD %s <- %s' % (p, n.get_class().get_name() if n else None))
        if n:
            for e in MEL.get_inputs_for_material_expression(base, n): log('HEAD   input %s' % (e.get_class().get_name() if e else None))
except Exception as e: log('HEAD base ERR %s' % e)
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EA.get_all_level_actors():
    cn = a.get_class().get_name(); lab = a.get_actor_label()
    if cn in ('DirectionalLight', 'SkyLight', 'ExponentialHeightFog', 'PostProcessVolume', 'SkyAtmosphere') or 'Ultra_Dynamic' in cn or 'Moon' in lab:
        s = '%s %s' % (lab, cn)
        for c in a.get_components_by_class(unreal.LightComponent): s += ' | %s int=%s vis=%s' % (c.get_name(), c.intensity, c.is_visible())
        for c in a.get_components_by_class(unreal.SkyLightComponent): s += ' | sky int=%s' % c.intensity
        log('OUT ' + s)
u = next((a for a in EA.get_all_level_actors() if a.get_class().get_name().startswith('Ultra_Dynamic_Sky')), None)
if u:
    for k in ('Time of Day', 'Night Brightness', 'Moon Light Intensity', 'Sky Light Intensity', 'Cloud Coverage', 'Exposure Bias', 'Night Exposure', 'Sky Light Mode',
              'Moonlight Intensity', 'Night Sky Light Intensity', 'Sky Light Intensity Multiplier', 'Directional Inscattering Multiplier', 'Fog Density'):
        try: log('UDS %s = %s' % (k, u.get_editor_property(k)))
        except Exception: pass
