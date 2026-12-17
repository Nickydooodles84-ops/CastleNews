# Greybox update 16 Dec (1: throne room upstairs, gallery, spiral tower; 2: dungeon) applied to L_Greybox_Slice by name:
# layout pieces that exist are moved / re-meshed / re-scaled, new ones are spawned, greybox pieces no longer in the layout are removed.
# Only StaticMeshActors with a /Greybox/ mesh are touched, and KEEP (user-placed pieces that use a greybox mesh) is never removed.
# Then the throne room's gameplay goes up 800 cm with its floor, Door_Throne moves to the gallery door, and the new markers are added.
# ARGS: 'dry' = log only. Open L_Greybox_Slice first.
import json, collections
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); V=unreal.Vector; GB=G+'/Greybox/'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice'
DRY='dry' in ARGS; KEEP={'Prop_ThrowTable'}; UP=800.0
J=json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json')); L={m['name']:m for m in J['meshes']}; assert len(L)==len(J['meshes'])
M={m['mesh']:load(GB+('Props/' if m['mesh'].startswith('SM_Prop_') else 'Kit/')+m['mesh']) for m in J['meshes']}
acts=EA.get_all_level_actors(); have={a.get_actor_label():a for a in acts}
isgb=lambda a: isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_path_name().startswith(GB)
gb={a.get_actor_label():a for a in acts if isgb(a)}
# ---- the throne room's gameplay: everything in its footprint below the new floor that is not a layout piece (decided before anything moves)
def in_throne(a):
    l=a.get_actor_location(); return -640<l.x<640 and -2240<l.y<-1001 and l.z<500
lift=[a for a in acts if in_throne(a) and not (isgb(a) and a.get_actor_label() in L) and a.get_class().get_name() not in('RecastNavMesh','NavMeshBoundsVolume')]
log('lift %d: %s'%(len(lift),' '.join(a.get_actor_label() for a in lift)))
def room(n,o):
    for k,f in (('Tower_Base','ThroneRoom'),('Tower_','Towers'),('Stair_','Towers'),('Prop_','Props'),('Dungeon','Dungeon'),('Gallery','Gallery'),('Throne','ThroneRoom'),('Kitchen','Kitchen'),('Chapel','Chapel'),('Cellar','Cellar')):
        if n.startswith(k): return f
    if o.y>1030 or (o.z<0 and o.y>600): return 'Cellar'
    return 'ThroneRoom' if o.y<-1030 else 'Kitchen' if o.x<-1030 else 'Chapel' if o.x>1030 else 'Courtyard'
NOCOL=('SM_Banner','SM_Carpet_Runner','SM_Rood_Cross')
c=collections.Counter(); moved=[]
for n in [n for n in gb if n not in L and n not in KEEP]:
    c['removed']+=1; log('remove %s %s %s'%(n,gb[n].static_mesh_component.static_mesh.get_name(),[round(v) for v in gb[n].get_actor_location().to_tuple()]))
    if not DRY: EA.destroy_actor(gb.pop(n))
for n,m in L.items():
    a=gb.get(n); loc=V(*m['location_cm']); rot=unreal.Rotator(roll=0,pitch=0,yaw=m['yaw_deg']); sc=V(*m['scale']); mesh=M[m['mesh']]
    if a is None:
        c['added']+=1
        if DRY: continue
        a=EA.spawn_actor_from_class(unreal.StaticMeshActor,loc,rot); a.set_actor_label(n,False); a.static_mesh_component.set_static_mesh(mesh); a.set_actor_scale3d(sc)
        if m['mesh'] in NOCOL: a.static_mesh_component.set_collision_profile_name('NoCollision')
        a.set_folder_path('Greybox/'+room(n,a.get_actor_bounds(False)[0])); continue
    p=a.get_actor_location(); d=[round(x-y) for x,y in zip(m['location_cm'],p.to_tuple())]
    same=max(abs(x) for x in d)<=.6 and abs((a.get_actor_rotation().yaw-m['yaw_deg']+180)%360-180)<=.1 and max(abs(x-y) for x,y in zip(a.get_actor_scale3d().to_tuple(),m['scale']))<=.001 and a.static_mesh_component.static_mesh==mesh
    if same: continue
    c['changed']+=1; moved.append('%s d%s'%(n,d))
    if DRY: continue
    a.set_actor_location_and_rotation(loc,rot,False,True); a.set_actor_scale3d(sc)
    if a.static_mesh_component.static_mesh!=mesh: a.static_mesh_component.set_static_mesh(mesh)
    a.set_folder_path('Greybox/'+room(n,a.get_actor_bounds(False)[0]))
log('changed: '+', '.join(moved)); log(dict(c))
if DRY: raise SystemExit('dry run')
# ---- gameplay up with the floor
for a in lift:
    p=a.get_actor_location(); a.set_actor_location(V(p.x,p.y,p.z+UP),False,True)
# the ground-floor door is now a wall: the throne room's door is the gallery door at the west end of its south wall (z 800)
d=have['Door_Throne']; log('Door_Throne %s -> (-400,-1000,800)'%[round(v) for v in d.get_actor_location().to_tuple()]); d.set_actor_location(V(-400,-1000,UP),False,True)
# ---- new markers, as the other markers (TargetPoints)
for m in J['markers']:
    n=m['name']
    if n in have: continue
    a=EA.spawn_actor_from_class(unreal.TargetPoint,V(*m['location_cm'])); a.set_actor_label(n,False); a.set_folder_path('Markers/ZombieSpawns' if n.startswith('ZombieSpawn') else 'Markers'); log('marker %s %s'%(n,m['location_cm']))
log('saved %s'%LES.save_current_level())
