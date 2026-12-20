# Query: where WindowMoon_Chapel's rays through the chapel window land (traces from each spot through points of the opening).
import math
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V = unreal.Vector
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
a = [x for x in EA.get_all_level_actors() if x.get_actor_label() == 'WindowMoon_Chapel'][0]
for c in a.get_components_by_class(unreal.SpotLightComponent):
    p = c.get_world_location(); f = c.get_forward_vector()
    log('%s at (%.0f,%.0f,%.0f) fwd (%.2f,%.2f,%.2f) I=%.0f' % (c.get_name(), p.x, p.y, p.z, f.x, f.y, f.z, c.get_editor_property('intensity')))
    if c.get_name() != 'Moon': continue
    for wx in (1880, 2000, 2120):
        for wz in (200, 450, 700, 950):
            d = V(wx, 600, wz) - p; d = d * (1.0 / d.length())
            h = unreal.SystemLibrary.line_trace_single(W, p, p + d * 6000, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [a] + [x for x in EA.get_all_level_actors() if x.get_actor_label() == 'Chapel_StainedGlass_18_S'], unreal.DrawDebugTrace.NONE, True)
            t = h.to_tuple()
            log('  via (%d,600,%d) -> %s (%.0f,%.0f,%.0f) angle off axis %.1f' % (wx, wz, t[9].get_actor_label() if t[0] else 'none', t[4].x, t[4].y, t[4].z,
                math.degrees(math.acos(max(-1, min(1, d.x * f.x + d.y * f.y + d.z * f.z))))))
