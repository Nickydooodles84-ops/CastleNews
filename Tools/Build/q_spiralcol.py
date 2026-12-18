# Read-only: for the spiral tower, what blocks the outward ray at the given angles (ARGS, degrees) for heights z 760..1200 every 20 cm.
import math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V = unreal.Vector; SL = unreal.SystemLibrary; TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); ign = [a for a in acts if a.get_actor_label().startswith('Door_')]
for k in map(float, ARGS):
    r = math.radians(k); row = []
    for z in range(760, 1201, 20):
        h = SL.line_trace_single(w, V(1000 + 150 * math.cos(r), -1000 + 150 * math.sin(r), z), V(1000 + 450 * math.cos(r), -1000 + 450 * math.sin(r), z), TQ, True, ign, unreal.DrawDebugTrace.NONE, True)
        if not h: row.append('%d:open' % z); continue
        t = h.to_tuple(); row.append('%d:%s@r%.0f' % (z, t[9].get_actor_label()[:10] if t[9] else '?', math.hypot(t[4].x - 1000, t[4].y + 1000)))
    log('a%-4.0f %s' % (k, ' '.join(row)))
