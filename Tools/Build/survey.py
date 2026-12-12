import unreal
def log(s): print('CN| '+str(s))
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
log(w.get_path_name())
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    n=a.get_actor_label(); l=a.get_actor_location(); c=a.get_class().get_name()
    if c=='StaticMeshActor':
        m=a.static_mesh_component.static_mesh.get_name()
        if m.startswith(('SM_Wall_4','SM_Floor','SM_Ceil','SM_Wall_Win')): continue
        o,e=a.get_actor_bounds(False)
        log('%s [%s] (%d,%d,%d) ext(%d,%d,%d) yaw%d'%(n,m,o.x,o.y,o.z,e.x,e.y,e.z,a.get_actor_rotation().yaw))
    else: log('%s <%s> (%d,%d,%d)'%(n,c,l.x,l.y,l.z))
