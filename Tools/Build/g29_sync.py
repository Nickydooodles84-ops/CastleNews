# Mesh-only sync of L_Greybox_Slice to layout.json (greybox update 18 Dec b): greybox StaticMeshActors (mesh under /Greybox/) are matched by
# label to layout entries; where the layout names another mesh, the mesh is swapped (override materials cleared so the asset's slots show).
# Transforms are only compared and reported, never changed; actors not in the layout are left alone. ARGS: 'dry' = log only.
import json
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); GB = G + '/Greybox/'; DRY = 'dry' in ARGS
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice'
L = {m['name']: m for m in json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json'))['meshes']}
gb = {a.get_actor_label(): a for a in EA.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and '/Greybox/' in a.static_mesh_component.static_mesh.get_path_name()}
swapped = []; moved = []
for n, m in L.items():
    a = gb.get(n)
    if not a: continue
    c = a.static_mesh_component; cur = c.static_mesh.get_name()
    if cur != m['mesh']:
        new = load(GB + ('Props/' if m['mesh'].startswith('SM_Prop_') else 'Kit/') + m['mesh'])
        if not DRY:
            c.set_static_mesh(new); c.set_editor_property('override_materials', [])
        swapped.append('%s: %s -> %s' % (n, cur, m['mesh']))
    l = a.get_actor_location().to_tuple(); s = a.get_actor_scale3d().to_tuple()
    if max(abs(x - y) for x, y in zip(l, m['location_cm'])) > .6 or abs((a.get_actor_rotation().yaw - m['yaw_deg'] + 180) % 360 - 180) > .1 or max(abs(x - y) for x, y in zip(s, m['scale'])) > .001:
        moved.append(n)
log('%s %d mesh swaps:' % ('DRY' if DRY else 'applied', len(swapped))); [log('  ' + x) for x in swapped]
log('transform differences (not changed): %s' % (moved or 'none'))
