# Query: fog in the level, the pack's fog post-process material parameters and BP_StylizedSky's variables.
SS='/Game/SoStylized/'
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    c=a.get_class().get_name()
    if 'Fog' in c or 'Fog' in a.get_actor_label() or 'Sky' in c or 'PostProcess' in c:
        log('actor %s %s %s hidden=%s'%(a.get_actor_label(),c,a.get_actor_location(),a.is_hidden_ed()))
        if isinstance(a,unreal.ExponentialHeightFog):
            f=a.component
            for p in ('fog_density','fog_height_falloff','fog_max_opacity','start_distance','fog_inscattering_luminance','directional_inscattering_luminance','enable_volumetric_fog','volumetric_fog_distance','volumetric_fog_extinction_scale','volumetric_fog_albedo','volumetric_fog_emissive','second_fog_data'):
                try: log('  %s=%s'%(p,f.get_editor_property(p)))
                except Exception as e: log('  %s ?'%p)
mi=load(SS+'Environment/Sky/Materials/Presets/MI_StylizedFogPP_Classic')
MEL=unreal.MaterialEditingLibrary
for k,g in (('scalar',MEL.get_scalar_parameter_names),('vector',MEL.get_vector_parameter_names),('tex',MEL.get_texture_parameter_names)):
    try: log('fogpp %s: %s'%(k,', '.join(str(n) for n in g(mi))))
    except Exception as e: log('fogpp %s ? %s'%(k,e))
b=load(SS+'Environment/Sky/BP_StylizedSky')
try:
    vs=[str(v.get_editor_property('var_name')) for v in b.get_editor_property('new_variables')]
    log('sky vars (%d): %s'%(len(vs),', '.join(vs)))
except Exception as e: log('vars ? %s'%e)
try: log('lfv class %s'%unreal.LocalFogVolume)
except Exception as e: log('no LocalFogVolume %s'%e)
