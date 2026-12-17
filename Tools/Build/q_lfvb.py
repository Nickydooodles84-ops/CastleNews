# Query: Fog_Ground bounds.
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label()=='Fog_Ground':
        o,e=a.get_actor_bounds(False,True); log('bounds origin %s extent %s'%(o,e))
        c=a.get_component_by_class(unreal.LocalFogVolumeComponent); b=c.bounds; log('comp bounds %s r %s'%(b.box_extent,b.sphere_radius))
