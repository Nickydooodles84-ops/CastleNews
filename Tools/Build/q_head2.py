# Read-only: lower flight surface (first hit down from z -30) and ceiling above it, every 2.5 degrees at three radii.
import math
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; C=(1000,-1000)
a0,a1=[float(x) for x in (ARGS or ['240','310'])]; d=a0
while d<=a1:
    o=[]
    for r in (80,150,220):
        a=math.radians(d); x=C[0]+r*math.cos(a); y=C[1]+r*math.sin(a)
        dn=SL.line_trace_single(w,V(x,y,-30),V(x,y,-900),TQ,False,[],unreal.DrawDebugTrace.NONE,True)
        if not dn: o.append('r%d:-'%r); continue
        s=dn.to_tuple()[4].z; up=SL.line_trace_single(w,V(x,y,s+2),V(x,y,s+600),TQ,False,[],unreal.DrawDebugTrace.NONE,True)
        o.append('r%d:%d^%s'%(r,s,round(up.to_tuple()[4].z-s) if up else '-'))
    log('a%.1f %s'%(d,' '.join(o))); d+=2.5
