# Read-only: NE tower stairwell opening vs the spiral flight under it. Per angle: is the ground-floor slab there (ray up from under it) at
# several radii, and the stair tread heights below z 0 at radius 150. Args: [a0 a1 step] [z=floor height, default 0]
import math
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
C=(1000,-1000)
def ray(a,b):
    h=SL.line_trace_single(w,a,b,TQ,False,[],unreal.DrawDebugTrace.NONE,True)
    if not h: return None
    t=h.to_tuple(); return round(t[4].z),(t[9].get_actor_label() if t[9] else None)
Z=float(([x[2:] for x in ARGS if x.startswith('z=')] or ['0'])[0]); ARGS=[x for x in ARGS if not x.startswith('z=')]   # z=800: the gallery-level floor
a0,a1,st=[int(x) for x in (ARGS[:3] if ARGS else ('0','355','5'))]
for d in range(a0,a1+1,st):
    r=math.radians(d); row=[]
    for rr in (60,100,150,200,250):
        x=C[0]+rr*math.cos(r); y=C[1]+rr*math.sin(r)
        up=ray(V(x,y,Z-60),V(x,y,Z+60))                     # slab underside if the slab is there
        row.append('%d:%s'%(rr,('%d/%s'%(up[0],up[1]) if up else 'open')))
    x=C[0]+150*math.cos(r); y=C[1]+150*math.sin(r); zs=[]; top=Z-21.0
    for i in range(6):
        h=ray(V(x,y,top),V(x,y,Z-900))
        if not h: break
        zs.append('%d%s'%(h[0],'' if 'Stair' in (h[1] or '') else '('+str(h[1])+')')); top=h[0]-40
    log('a%d %s | below-slab hits r150: %s'%(d,' '.join(row),zs))
