# Read-only: furniture and props per area (label, mesh, centre, half size, top height) to choose pickup spots, plus each area's floor
# box from its Floor_* pieces, and where the existing interactables and zombies' homes are. ARGS: none.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
KEYS = ('prop', 'table', 'barrel', 'crate', 'sack', 'shelf', 'bench', 'cart', 'well', 'altar', 'pew', 'chest', 'rack', 'stool', 'hearth', 'counter', 'cask', 'bed', 'cupboard')
floors = {}
for a in sorted(EA.get_all_level_actors(), key=lambda a: a.get_actor_label()):
    l = a.get_actor_label(); low = l.lower(); o, e = a.get_actor_bounds(False)
    if l.startswith('Floor_') or '_Floor' in l:
        k = l.split('_')[1] if l.startswith('Floor_') else l.split('_')[0]; f = floors.setdefault(k, [9e9, 9e9, -9e9, -9e9, o.z + e.z])
        f[0] = min(f[0], o.x - e.x); f[1] = min(f[1], o.y - e.y); f[2] = max(f[2], o.x + e.x); f[3] = max(f[3], o.y + e.y)
    elif isinstance(a, unreal.StaticMeshActor) and any(k in low for k in KEYS) or a.get_class().get_name() in ('BP_HideSpot_C', 'BP_Fireplace_C', 'BP_Brazier_C', 'BP_Checkpoint_C', 'BP_TaskItem_C'):
        m = a.static_mesh_component.static_mesh.get_name() if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh else a.get_class().get_name()
        log('PROP %-30s %-26s c(%5d,%5d,%5d) e(%3d,%3d,%3d) top %4d %s' % (l, m, o.x, o.y, o.z, e.x, e.y, e.z, o.z + e.z, a.get_folder_path()))
for k, f in sorted(floors.items()): log('FLOOR %-14s x %5d..%5d  y %5d..%5d  z %d' % (k, f[0], f[2], f[1], f[3], f[4]))
