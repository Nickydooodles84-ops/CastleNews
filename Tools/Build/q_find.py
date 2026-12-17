# Read-only: open level, and actors whose label contains any of ARGS (default Spiral, Stair, Tower), with location, mesh and bounds.
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); log('world %s'%w.get_path_name())
keys=ARGS or ['Spiral','Stair','Tower']
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    l=a.get_actor_label()
    if any(k.lower() in l.lower() for k in keys):
        o,e=a.get_actor_bounds(False); m=''
        if isinstance(a,unreal.StaticMeshActor): sm=a.static_mesh_component.static_mesh; m=sm.get_name() if sm else None
        log('%s %s loc=%s yaw=%d scale=%s bounds o=%s e=%s'%(l,m,[round(v) for v in a.get_actor_location().to_tuple()],round(a.get_actor_rotation().yaw),[round(v,2) for v in a.get_actor_scale3d().to_tuple()],[round(v) for v in o.to_tuple()],[round(v) for v in e.to_tuple()]))
