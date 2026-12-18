# Read-only: finds the open part of each gallery window (SM_Wall_Window_4m on y -600) by tracing from the courtyard side towards -y.
# A ray that passes the window wall (hit beyond y -640) is in the opening. ARGS: none.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def through(x, z):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, -450, z), unreal.Vector(x, -1100, z), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    if not h: return True
    return h.to_tuple()[4].y < -640   # impact point beyond the wall
for cx in (-400, 0, 400):
    zs = [z for z in range(800, 1200, 5) if through(cx, z)]
    if not zs: log('window x %d: no opening found' % cx); continue
    zm = (zs[0] + zs[-1]) / 2.0; xs = [x for x in range(cx - 190, cx + 190, 5) if through(x, zm)]
    log('window x %d: open z %d..%d, x %d..%d' % (cx, zs[0], zs[-1], xs[0], xs[-1]))
