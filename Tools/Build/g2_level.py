# Greybox v2 geometry: swaps every StaticMeshActor that uses a /Greybox/ mesh for the pieces in layout.json. Gameplay actors are not touched here.
import json
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); V=unreal.Vector; GB=G+'/Greybox/'
W=lambda: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()
assert EAL.does_asset_exist(G+'/Maps/L_Greybox_Slice_v1_backup')
if W()!='L_Greybox_Slice':   # a mesh re-import marks the open level as changed, so only check when switching
    assert not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'unsaved level changes'
    assert LES.load_level(G+'/Maps/L_Greybox_Slice')
L=json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json'))['meshes']
assert len({m['name'] for m in L})==len(L),'duplicate names'
M={m['mesh']:load(GB+('Props/' if m['mesh'].startswith('SM_Prop_') else 'Kit/')+m['mesh']) for m in L}
old=[a for a in EA.get_all_level_actors() if a.get_class().get_name()=='StaticMeshActor' and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_path_name().startswith(GB)]
log('removing %d'%len(old)); EA.destroy_actors(old); old=None
def room(m,o):
    n=m['name']
    if n.startswith('Tower_'): return 'Towers'
    if n.startswith('Prop_'): return 'Props'
    for k in ('Throne','Kitchen','Chapel','Cellar'):
        if n.startswith(k): return {'Throne':'ThroneRoom'}.get(k,k)
    if o.y>1030 or (o.z<0 and o.y>600): return 'Cellar'
    return 'ThroneRoom' if o.y<-1030 else 'Kitchen' if o.x<-1030 else 'Chapel' if o.x>1030 else 'Courtyard'
import collections; c=collections.Counter()
for m in L:
    a=EA.spawn_actor_from_class(unreal.StaticMeshActor,V(*m['location_cm']),unreal.Rotator(roll=0,pitch=0,yaw=m['yaw_deg'])); a.set_actor_label(m['name'],False); a.static_mesh_component.set_static_mesh(M[m['mesh']]); a.set_actor_scale3d(V(*m['scale']))
    if m['mesh'] in ('SM_Banner','SM_Carpet_Runner','SM_Rood_Cross'): a.static_mesh_component.set_collision_profile_name('NoCollision')
    f=room(m,a.get_actor_bounds(False)[0]); a.set_folder_path('Greybox/'+f); c[f]+=1
log(dict(c)); log('spawned %d of %d'%(sum(c.values()),len(L))); log('saved %s'%LES.save_current_level())
