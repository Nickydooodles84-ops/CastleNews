# Read-only: fine stair-surface probe near the stairwell edge and nav legs.
import math
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NS=unreal.NavigationSystemV1
C=(1000,-1000)
def first(x,y,z0,z1):
    h=SL.line_trace_single(w,V(x,y,z0),V(x,y,z1),TQ,False,[],unreal.DrawDebugTrace.NONE,True)
    return round(h.to_tuple()[4].z) if h else None
a0,a1,st=[int(x) for x in (ARGS[:3] if ARGS else ('90','300','5'))]; zt=float(ARGS[3]) if len(ARGS)>3 else 300.0
for d in range(a0,a1+1,st):
    r=math.radians(d); log('a%d %s'%(d,' '.join('%d:%s'%(rr,first(C[0]+rr*math.cos(r),C[1]+rr*math.sin(r),zt,-900)) for rr in (40,70,100,130,160,190,220,250,280))))
legs=[((790,-790,0),(1000,-850,0)),((1000,-850,0),(1150,-850,-450)),((1150,-850,-450),(850,-1100,-800)),((850,-1100,-800),(700,-1200,-800)),((700,-1200,-800),(0,-1400,-800)),((1000,-850,0),(1180,-1000,400))]
for a,b in legs:
    q=NS.find_path_to_location_synchronously(w,V(a[0],a[1],a[2]+10),V(b[0],b[1],b[2]+10))
    log('leg %s->%s valid=%s partial=%s end=%s'%(a,b,q.is_valid() if q else None,q.is_partial() if q else None,[round(v) for v in q.path_points[-1].to_tuple()] if q and len(q.path_points) else None))
