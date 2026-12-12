EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
m=load(G+'/Placeholder/SM_PH_Bucket'); log(m.get_bounds().box_extent)
for a in EA.get_all_level_actors():
    if a.get_actor_label()=='Shambler_Courtyard':
        for c in a.get_components_by_class(unreal.StaticMeshComponent): log('%s mesh=%s par=%s sock=%s rel=%s rs=%s world=%s ws=%s vis=%s'%(c.get_name(),c.static_mesh,c.get_attach_parent().get_name() if c.get_attach_parent() else None,c.get_attach_socket_name(),c.relative_location,c.relative_scale3d,c.get_world_location(),c.get_world_scale(),c.is_visible()))
        log(a.mesh.get_socket_location('head'))
