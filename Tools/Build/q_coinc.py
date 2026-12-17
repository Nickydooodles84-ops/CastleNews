# Read-only: inside the NE tower (centre 1000,-1000), traces each of the stair mesh and Floor_Courtyard_024 on its own (component traces) at the
# ground floor (z +30 down to -40) on a grid, and reports points where both have a surface within 2 cm of each other (coincident = z-fighting).
import math
V=unreal.Vector; C=(1000,-1000); comps={}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    l=a.get_actor_label()
    if l in ('Stair_Spiral_Stairs','Stair_Tower_Spiral','Floor_Courtyard_024') or l.startswith('Floor_Courtyard'): comps[l]=a.static_mesh_component
def tz(c,x,y,z0,z1):
    r=c.line_trace_component(V(x,y,z0),V(x,y,z1),True,False,False)
    if not r: return None
    if isinstance(r,tuple): return round(r[0].z,1) if isinstance(r[0],unreal.Vector) else (round(r[1].z,1) if r[0] else None)
    return None
both=0; only={}; pts=0; near=[]
for rr in range(20,300,20):
    for d in range(0,360,5):
        x=C[0]+rr*math.cos(math.radians(d)); y=C[1]+rr*math.sin(math.radians(d)); pts+=1
        hs={l:z for l,c in comps.items() for z in [tz(c,x,y,30,-40)] if z is not None}
        for l in hs: only[l]=only.get(l,0)+1
        st=[z for l,z in hs.items() if l.startswith('Stair_')]; fl=[(l,z) for l,z in hs.items() if l.startswith('Floor_')]
        for s in st:
            for l,f in fl:
                if abs(s-f)<2: both+=1; near.append('a%d r%d %s'%(d,rr,l))
log('points %d, surfaces at the ground floor per actor %s'%(pts,only)); log('coincident stair/courtyard-floor points %d %s'%(both,near[:20]))
