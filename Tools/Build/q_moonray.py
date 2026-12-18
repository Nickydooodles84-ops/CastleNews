# Read-only: traces from spots on the gallery floor towards the moon and reports what blocks each ray. ARGS: [dx dy dz] direction to the moon
# (default: Ultra_Dynamic_Sky's manual Moon Target set 18 Dec, -8.4 47.8 28).
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
d = unreal.Vector(*[float(a) for a in ARGS[:3]]) if len(ARGS) >= 3 else unreal.Vector(-8.4, 47.8, 28.0); d = d / d.length()
for x in (-400, 0, 400):
    for y in (-700, -800, -900):
        s = unreal.Vector(x, y, 805); h = unreal.SystemLibrary.line_trace_single(w, s, s + d * 20000, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        t = h.to_tuple() if h else None
        log('(%d, %d): %s' % (x, y, 'open to the moon' if not t or not t[0] else 'blocked by %s at %s' % (t[9].get_actor_label() if t[9] else '?', [round(v) for v in t[4].to_tuple()])))
