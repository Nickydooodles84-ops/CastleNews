# Read-only: compares L_Greybox_Slice greybox StaticMeshActors and markers with layout.json.
import json
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
log('world %s dirty %s'%(W.get_name(),[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]))
J=json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json')); L={m['name']:m for m in J['meshes']}
acts=EA.get_all_level_actors(); have={a.get_actor_label():a for a in acts}
gb={a.get_actor_label():a for a in acts if isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and '/Greybox/' in a.static_mesh_component.static_mesh.get_path_name()}
new=[n for n in L if n not in gb]; gone=[n for n in gb if n not in L]; ch=[]
for n,m in L.items():
    a=gb.get(n)
    if not a: continue
    l=a.get_actor_location().to_tuple(); s=a.get_actor_scale3d().to_tuple()
    if max(abs(x-y) for x,y in zip(l,m['location_cm']))>.6 or abs((a.get_actor_rotation().yaw-m['yaw_deg']+180)%360-180)>.1 or max(abs(x-y) for x,y in zip(s,m['scale']))>.001 or a.static_mesh_component.static_mesh.get_name()!=m['mesh']: ch.append(n)
log('layout %d level greybox %d new %d gone %d changed %d'%(len(L),len(gb),len(new),len(gone),len(ch)))
log('NEW '+' '.join(new)); log('GONE '+' '.join(gone)); log('CHANGED '+' '.join(ch))
log('markers: '+' '.join('%s%s'%(m['name'],'' if m['name'] in have else '(MISSING)') for m in J['markers']))
log('mesh assets missing: %s'%sorted({m['mesh'] for m in J['meshes'] if not EAL.does_asset_exist(G+'/Greybox/'+('Props/' if m['mesh'].startswith('SM_Prop_') else 'Kit/')+m['mesh'])}))
log('other keys %s'%[k for k in J if k not in('meshes','markers')])
for m in J['markers']: log('marker %s %s'%(m['name'],m.get('location_cm')))
for n in ('Throne_Wall12_S_1.001',):
    a = gb.get(n) or have.get(n)
    log('%s: level mesh %s, layout mesh %s' % (n, a.static_mesh_component.static_mesh.get_name() if a else 'MISSING', L.get(n, {}).get('mesh')))
