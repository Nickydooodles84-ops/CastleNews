# Sync L_Greybox_Slice to E:/BLEM/CastleNews/EXPORT/Greybox/layout.json by actor label: location, yaw, scale and mesh of greybox StaticMeshActors
# that are in the layout. Never adds, removes or touches anything else (g15_level also lifted the throne room: do not re-run that).
# ARGS: none = dry run, lists every difference;  'apply' [names] = apply only the named pieces (all differences if no names), then save.
import json
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); V = unreal.Vector; GB = G + '/Greybox/'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice', 'open L_Greybox_Slice (g_openslice)'
J = json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json')); L = {m['name']: m for m in J['meshes']}
APPLY = 'apply' in ARGS; ONLY = set(a for a in ARGS if a != 'apply')
gb = {a.get_actor_label(): a for a in EA.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh
      and a.static_mesh_component.static_mesh.get_path_name().startswith(GB)}
diffs = []; missing = [n for n in L if n not in gb]
for n, m in L.items():
    a = gb.get(n)
    if not a: continue
    p = a.get_actor_location().to_tuple(); y = a.get_actor_rotation().yaw; s = a.get_actor_scale3d().to_tuple(); mesh = a.static_mesh_component.static_mesh.get_name()
    dl = max(abs(u - v) for u, v in zip(m['location_cm'], p)); dy = abs((y - m['yaw_deg'] + 180) % 360 - 180); ds = max(abs(u - v) for u, v in zip(m['scale'], s))
    if dl > 0.6 or dy > 0.1 or ds > 0.001 or mesh != m['mesh']:
        diffs.append(n); log('DIFF %s: loc %s -> %s, yaw %.1f -> %.1f, scale %s -> %s%s' % (n, [round(v, 2) for v in p], m['location_cm'], y, m['yaw_deg'],
            [round(v, 4) for v in s], m['scale'], '' if mesh == m['mesh'] else ', mesh %s -> %s' % (mesh, m['mesh'])))
log('%d layout pieces, %d in level, %d differ, missing in level: %s' % (len(L), len(L) - len(missing), len(diffs), missing))
if APPLY:
    todo = [n for n in diffs if not ONLY or n in ONLY]; log('applying %s' % todo)
    for n in todo:
        a = gb[n]; m = L[n]; a.modify()
        a.set_actor_location_and_rotation(V(*m['location_cm']), unreal.Rotator(roll=0, pitch=0, yaw=m['yaw_deg']), False, True); a.set_actor_scale3d(V(*m['scale']))
        if a.static_mesh_component.static_mesh.get_name() != m['mesh']: a.static_mesh_component.set_static_mesh(load(GB + 'Kit/' + m['mesh']))
    log('saved %s' % LES.save_current_level())
