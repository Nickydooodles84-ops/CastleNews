# Read-only: headroom over the lower flight under the tower's ground floor (step surface and ceiling above it), every 5 degrees.
import math
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; C=(1000,-1000)
hc=unreal.get_default_object(load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter').generated_class()).capsule_component
log('hero capsule r %.0f half %.0f'%(hc.get_unscaled_capsule_radius(),hc.get_unscaled_capsule_half_height()))
for d in list(range(250,361,5))+list(range(5,40,5)):
    o=[]
    for r in (80,150,220):
        a=math.radians(d); x=C[0]+r*math.cos(a); y=C[1]+r*math.sin(a); zs=-25*(d-180)/10 if d>=180 else -25*(d+180)/10
        dn=SL.line_trace_single(w,V(x,y,zs+60),V(x,y,zs-120),TQ,False,[],unreal.DrawDebugTrace.NONE,True)
        if not dn: o.append('r%d:-'%r); continue
        s=dn.to_tuple()[4].z; up=SL.line_trace_single(w,V(x,y,s+5),V(x,y,s+600),TQ,False,[],unreal.DrawDebugTrace.NONE,True)
        o.append('r%d:%d^%s'%(r,s,round(up.to_tuple()[4].z-s) if up else '-'))
    log('a%d %s'%(d,' '.join(o)))
