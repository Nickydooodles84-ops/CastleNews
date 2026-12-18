# Read-only (editor world): the hollow towers' floors. For every placed SM_Tower_* / SM_BellTower_Chapel: traces straight down from 150 cm
# above the actor's base inside the shell (centre and rings at r 60/120/180, 8 directions) and reports what is hit and at what height.
# Bell tower: points around its bounds centre. Floors should be found at the base (z 0 relative), with no holes.
import math, collections
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V = unreal.Vector; SL = unreal.SystemLibrary; TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor): continue
    m = a.static_mesh_component.static_mesh; n = m.get_name() if m else ''
    if not (n.startswith('SM_Tower_') or n == 'SM_BellTower_Chapel'): continue
    o, e = a.get_actor_bounds(False); base = a.get_actor_location()
    if n == 'SM_BellTower_Chapel': cx, cy, z0 = o.x, o.y, base.z; rings = (0, 60, 120)
    else: cx, cy, z0 = base.x, base.y, base.z; rings = (0, 60, 120, 180)
    if n == 'SM_Tower_Spiral': z0 = 0.0   # the spiral tower's ground floor (its base is at -800)
    hits = collections.Counter(); miss = []
    for r in rings:
        for k in (range(8) if r else (0,)):
            x = cx + r * math.cos(k * math.pi / 4); y = cy + r * math.sin(k * math.pi / 4)
            h = SL.line_trace_single(w, V(x, y, z0 + 150), V(x, y, z0 - 300), TQ, True, [], unreal.DrawDebugTrace.NONE, True)
            if not h: miss.append((round(x), round(y))); continue
            t = h.to_tuple(); hits['%s @ z %.0f' % (t[9].get_actor_label() if t[9] else '?', t[4].z - z0)] += 1
    log('%-22s %-22s base (%5.0f %5.0f %5.0f): %s%s' % (a.get_actor_label()[:22], n, cx, cy, z0, dict(hits), ('  NO FLOOR at %s' % miss) if miss else ''))
