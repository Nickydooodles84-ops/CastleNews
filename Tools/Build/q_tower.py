# Read-only: NE stair tower openings (rays from the centre outwards) and the stair surface (rays down at radius 150).
import math
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
C=(1000,-1000)
def hit(a,b):
    h=SL.line_trace_single(w,a,b,TQ,False,[],unreal.DrawDebugTrace.NONE,True)
    if not h: return None
    t=h.to_tuple(); return t[4],(t[9].get_actor_label() if t[9] else None)
for z in [float(x) for x in (ARGS or ['-700','-600','100','200','900','1000'])]:
    o=[]
    for d in range(0,360,6):
        r=math.radians(d); best=None
        for rr in (260,200,120,60):    # start inside but clear of the stairs core
            s=V(C[0]+rr*math.cos(r)*0,C[1],z)
        a=V(C[0]+270*math.cos(r),C[1]+270*math.sin(r),z); b=V(C[0]+420*math.cos(r),C[1]+420*math.sin(r),z); h=hit(a,b)
        o.append('%d:%s'%(d,'-' if not h else round((h[0]-V(C[0],C[1],z)).length())))
    log('z%d ring '%z+' '.join(o))
for d in range(0,360,10):
    r=math.radians(d); x=C[0]+150*math.cos(r); y=C[1]+150*math.sin(r); zs=[]; top=1300.0
    for i in range(8):
        h=hit(V(x,y,top),V(x,y,-1000))
        if not h: break
        zs.append(round(h[0].z)); top=h[0].z-60
    log('stair a%d r150: %s'%(d,zs))
