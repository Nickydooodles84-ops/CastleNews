# Read-only: every actor in the open level whose label has Brazier or Fire_Throne, with each component's key settings.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def r(v): return [round(x,1) for x in v.to_tuple()]
for a in EA.get_all_level_actors():
    l=a.get_actor_label()
    if not any(k in l for k in ('Brazier','Fire_Throne')): continue
    log('%s class=%s folder=%s loc=%s rot=%s scale=%s hidden=%s'%(l,a.get_class().get_name(),a.get_folder_path(),r(a.get_actor_location()),r(a.get_actor_rotation()),r(a.get_actor_scale3d()),a.get_editor_property('hidden')))
    for c in a.get_components_by_class(unreal.ActorComponent):
        s='  %s %s'%(c.get_name(),c.get_class().get_name())
        if isinstance(c,unreal.SceneComponent): s+=' rel=%s scale=%s vis=%s'%(r(c.get_editor_property('relative_location')),r(c.get_editor_property('relative_scale3d')),c.get_editor_property('visible'))
        if isinstance(c,unreal.StaticMeshComponent): s+=' mesh=%s mats=%s coll=%s'%(c.static_mesh.get_path_name() if c.static_mesh else None,[m.get_name() if m else None for m in c.get_materials()],c.get_collision_profile_name())
        if isinstance(c,unreal.NiagaraComponent): s+=' asset=%s auto=%s'%(c.get_asset().get_path_name() if c.get_asset() else None,c.get_editor_property('auto_activate'))
        if isinstance(c,unreal.PointLightComponent):
            s+=' units=%s int=%.2f rad=%.0f col=%s shadows=%s src=%.1f vol=%.2f mob=%s'%(c.get_editor_property('intensity_units'),c.intensity,c.attenuation_radius,c.get_editor_property('light_color'),c.get_editor_property('cast_shadows'),c.get_editor_property('source_radius'),c.get_editor_property('volumetric_scattering_intensity'),c.mobility)
        if isinstance(c,unreal.AudioComponent): s+=' sound=%s vol=%.2f auto=%s'%(c.sound.get_name() if c.sound else None,c.volume_multiplier,c.get_editor_property('auto_activate'))
        log(s)
f=load(G+'/Interact/BP_Fireplace'); log('BP_Fireplace vars: %s'%[str(v) for v in unreal.BlueprintEditorLibrary.get_blueprint_variables(f)] if hasattr(unreal.BlueprintEditorLibrary,'get_blueprint_variables') else 'n/a')
d=unreal.get_default_object(f.generated_class())
for p in ('RelightAmount','Prompt','ExtraReach','Enabled'):
    try: log('CDO %s=%s'%(p,d.get_editor_property(p)))
    except Exception as e: log('CDO %s ?'%p)
