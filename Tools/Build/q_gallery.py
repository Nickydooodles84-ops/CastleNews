# Read-only: the gallery (first corridor after the throne room): every piece whose label starts with Gallery, with mesh and bounds; plus lights near it.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sorted(EA.get_all_level_actors(), key=lambda a: a.get_actor_label()):
    n = a.get_actor_label(); o, e = a.get_actor_bounds(False)
    near = -1500 < o.x < 1500 and -1450 < o.y < -500 and 600 < o.z < 1600
    if n.startswith(('Gallery', 'Door_Throne')) or (near and isinstance(a, (unreal.Light,)) ) or (near and a.get_components_by_class(unreal.LightComponent)):
        m = a.static_mesh_component.static_mesh.get_name() if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh else a.get_class().get_name()
        log('%s [%s] min (%d, %d, %d) max (%d, %d, %d) yaw %d' % (n, m, o.x - e.x, o.y - e.y, o.z - e.z, o.x + e.x, o.y + e.y, o.z + e.z, a.get_actor_rotation().yaw))
