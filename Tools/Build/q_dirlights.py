# Read-only: open level, unsaved packages, every directional/sky light and sky actor with the settings that clash.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
log('level %s dirty %s'%(w.get_name(),[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]))
def gp(o,k):
    try: return o.get_editor_property(k)
    except Exception: return '?'
for a in EA.get_all_level_actors():
    for c in a.get_components_by_class(unreal.DirectionalLightComponent):
        log('DIR %s [%s] folder=%s hidden=%s rot=%s | %s int=%.3f col=%s temp=%s/%s world=%s vis=%s mob=%s shadows=%s atmoSun=%s idx=%s dynShadowDist=%s cascades=%s forwardPri=%s vol=%.2f lumenIndirect=%s'%(
            a.get_actor_label(),a.get_class().get_name(),a.get_folder_path(),a.is_hidden_ed(),[round(v) for v in a.get_actor_rotation().to_tuple()],c.get_name(),c.intensity,gp(c,'light_color'),gp(c,'use_temperature'),gp(c,'temperature'),
            gp(c,'affects_world'),gp(c,'visible'),str(c.mobility).split('.')[-1],gp(c,'cast_shadows'),gp(c,'atmosphere_sun_light'),gp(c,'atmosphere_sun_light_index'),gp(c,'dynamic_shadow_distance_movable_light'),gp(c,'dynamic_shadow_cascades'),gp(c,'forward_shading_priority'),gp(c,'volumetric_scattering_intensity'),gp(c,'indirect_lighting_intensity')))
    for c in a.get_components_by_class(unreal.SkyLightComponent):
        log('SKYLIGHT %s %s int=%.2f world=%s vis=%s real=%s'%(a.get_actor_label(),c.get_name(),c.intensity,gp(c,'affects_world'),gp(c,'visible'),gp(c,'real_time_capture')))
    n=a.get_class().get_name()
    if any(k in n for k in ('SkyAtmosphere','Sky','Weather','Fog','Cloud')) or a.get_actor_label().startswith(('Sky','Weather')):
        log('ACTOR %s [%s] hidden=%s'%(a.get_actor_label(),n,a.is_hidden_ed()))
