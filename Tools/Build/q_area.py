# Read-only: every actor whose bounds touch a box. ARGS: x0 x1 y0 y1 z0 z1 (cm). Prints label, class/mesh, centre, half size, folder.
import sys
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
x0, x1, y0, y1, z0, z1 = [float(v) for v in sys.argv[-6:]]
for a in sorted(EA.get_all_level_actors(), key=lambda a: a.get_actor_label()):
    o, e = a.get_actor_bounds(False)
    if e.x > 3000 or e.y > 3000 or o.x + e.x < x0 or o.x - e.x > x1 or o.y + e.y < y0 or o.y - e.y > y1 or o.z + e.z < z0 or o.z - e.z > z1: continue
    m = a.static_mesh_component.static_mesh.get_name() if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh else a.get_class().get_name()
    log('%-32s %-24s c(%5d,%5d,%5d) e(%4d,%4d,%4d) %s' % (a.get_actor_label(), m, o.x, o.y, o.z, e.x, e.y, e.z, a.get_folder_path()))
