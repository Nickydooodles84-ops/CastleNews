# Update 17 Dec (Nicholas's tweaks): only the by-name sync of g15_level. Layout pieces that exist are moved / re-meshed / re-scaled, new ones
# are spawned, greybox pieces no longer in the layout are removed. Only StaticMeshActors with a /Greybox/ mesh are touched; KEEP is never removed.
# Nothing else moves: g15_level also lifted the throne room's gameplay and moved Door_Throne, which must not run again.
# ARGS: 'dry' = log only (and does not save). Open L_Greybox_Slice first.
import json, collections
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); V=unreal.Vector; GB=G+'/Greybox/'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice'
DRY='dry' in ARGS; KEEP={'Prop_ThrowTable'}
J=json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json')); L={m['name']:m for m in J['meshes']}; assert len(L)==len(J['meshes'])
M={m['mesh']:load(GB+('Props/' if m['mesh'].startswith('SM_Prop_') else 'Kit/')+m['mesh']) for m in J['meshes']}
acts=EA.get_all_level_actors()
isgb=lambda a: isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_path_name().startswith(GB)
gb={a.get_actor_label():a for a in acts if isgb(a)}
def room(n,o):
    for k,f in (('Tower_Base','ThroneRoom'),('Tower_','Towers'),('Stair_','Towers'),('Prop_','Props'),('Dungeon','Dungeon'),('Gallery','Gallery'),('Throne','ThroneRoom'),('Kitchen','Kitchen'),('Chapel','Chapel'),('Cellar','Cellar')):
        if n.startswith(k): return f
    if o.y>1030 or (o.z<0 and o.y>600): return 'Cellar'
    return 'ThroneRoom' if o.y<-1030 else 'Kitchen' if o.x<-1030 else 'Chapel' if o.x>1030 else 'Courtyard'
NOCOL=('SM_Banner','SM_Carpet_Runner','SM_Rood_Cross')
c=collections.Counter(); moved=[]
log('layout %d pieces, level greybox actors %d; markers in layout %d'%(len(L),len(gb),len(J.get('markers',[]))))
for n in [n for n in gb if n not in L and n not in KEEP]:
    c['removed']+=1; log('remove %s %s %s'%(n,gb[n].static_mesh_component.static_mesh.get_name(),[round(v) for v in gb[n].get_actor_location().to_tuple()]))
    if not DRY: EA.destroy_actor(gb.pop(n))
for n,m in L.items():
    a=gb.get(n); loc=V(*m['location_cm']); rot=unreal.Rotator(roll=0,pitch=0,yaw=m['yaw_deg']); sc=V(*m['scale']); mesh=M[m['mesh']]
    if a is None:
        c['added']+=1; log('add %s %s %s yaw %s scale %s'%(n,m['mesh'],m['location_cm'],m['yaw_deg'],m['scale']))
        if DRY: continue
        a=EA.spawn_actor_from_class(unreal.StaticMeshActor,loc,rot); a.set_actor_label(n,False); a.static_mesh_component.set_static_mesh(mesh); a.set_actor_scale3d(sc)
        if m['mesh'] in NOCOL: a.static_mesh_component.set_collision_profile_name('NoCollision')
        a.set_folder_path('Greybox/'+room(n,a.get_actor_bounds(False)[0])); continue
    p=a.get_actor_location(); d=[round(x-y) for x,y in zip(m['location_cm'],p.to_tuple())]
    same=max(abs(x) for x in d)<=.6 and abs((a.get_actor_rotation().yaw-m['yaw_deg']+180)%360-180)<=.1 and max(abs(x-y) for x,y in zip(a.get_actor_scale3d().to_tuple(),m['scale']))<=.001 and a.static_mesh_component.static_mesh==mesh
    if same: continue
    c['changed']+=1; moved.append('%s d%s yaw %d->%s mesh %s->%s'%(n,d,round(a.get_actor_rotation().yaw),m['yaw_deg'],a.static_mesh_component.static_mesh.get_name(),m['mesh']))
    if DRY: continue
    a.set_actor_location_and_rotation(loc,rot,False,True); a.set_actor_scale3d(sc)
    if a.static_mesh_component.static_mesh!=mesh: a.static_mesh_component.set_static_mesh(mesh)
    a.set_folder_path('Greybox/'+room(n,a.get_actor_bounds(False)[0]))
for s in moved: log('change '+s)
log(dict(c))
if not DRY: log('saved %s'%LES.save_current_level())
