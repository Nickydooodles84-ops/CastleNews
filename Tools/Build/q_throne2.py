# Read-only: non-greybox actors in the throne room footprint (y < -1000), and the layout's rooms.
import json
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); c=[]
for a in EA.get_all_level_actors():
    l=a.get_actor_location()
    if l.y<-1000 and abs(l.x)<700 and not (isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and '/Greybox/' in a.static_mesh_component.static_mesh.get_path_name() and a.get_actor_label()!='Prop_ThrowTable'):
        c.append('%s(%s z%d)'%(a.get_actor_label(),a.get_class().get_name(),l.z))
log('throne area %d: %s'%(len(c),' '.join(c)))
J=json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json')); log('rooms %s'%json.dumps(J['rooms'])[:1500])
