# Static checks on the rebuilt level: names, stair profile, doorways, nav paths, things off the floor, overlaps, z-fighting.
import json,collections,math
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); acts=EA.get_all_level_actors(); have={a.get_actor_label():a for a in acts}
L=json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json')); bad=0
for m in L['meshes']:
    a=have.get(m['name']); l=a.get_actor_location() if a else None
    if not a or max(abs(x-y) for x,y in zip(l.to_tuple(),m['location_cm']))>.6 or abs((a.get_actor_rotation().yaw-m['yaw_deg']+180)%360-180)>.1 or a.static_mesh_component.static_mesh.get_name()!=m['mesh']: bad+=1; log('MISMATCH '+m['name'])
log('layout pieces %d, wrong %d'%(len(L['meshes']),bad))
TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
def down(x,y,z0,z1,ign=()):
    h=SL.line_trace_single(w,V(x,y,z0),V(x,y,z1),TQ,False,list(ign),unreal.DrawDebugTrace.NONE,True)
    if not h: return None
    t=h.to_tuple(); return round(t[5].z,1),(t[9].get_actor_label() if t[9] else None)
prof=[(y,down(0,y,60,-400)) for y in range(560,1080,10)]; log('stairs x=0 '+' '.join('%d:%s'%(y,p[0] if p else None) for y,p in prof)); log('stair pieces %s'%sorted({p[1] for y,p in prof if p}))
for y in (620,700,800,900,1010):
    log('across y=%d '%y+' '.join('%d:%s'%(x,(down(x,y,130,-400) or [None])[0]) for x in range(-260,261,20)))
def opening(n,x,y,z,ax):
    ig=[a for a in acts if a.get_class().get_name().startswith(('BP_Door','BP_Checkpoint'))]; r=[]
    for s in (-1,1):
        e=V(x+(300*s if ax=='x' else 0),y+(300*s if ax=='y' else 0),z+100); h=SL.line_trace_single(w,V(x,y,z+100),e,TQ,False,ig,unreal.DrawDebugTrace.NONE,True); r.append(round(h.to_tuple()[3],1) if h else None)
    h=SL.line_trace_single(w,V(x,y,z+50),V(x,y,z+900),TQ,False,ig,unreal.DrawDebugTrace.NONE,True); log('opening %s half widths %s, headroom %s'%(n,r,round(h.to_tuple()[3]+50,1) if h else None))
opening('throne',0,-1000,0,'x'); opening('cellar',0,1000,-300,'x'); opening('kitchen',-1000,0,0,'y'); opening('chapel',1000,0,0,'y')
NS=unreal.NavigationSystemV1
P=dict(yard=(0,0,0),kitchen=(-1300,-300,0),kitchen_table_back=(-1850,400,0),chapel=(1750,0,0),altar=(1950,250,30),chapel_side=(1900,-480,0),stairtop=(0,560,0),cellar=(0,1600,-300),cellar_se=(380,1850,-300),shoe=(0,1980,-300),throne=(0,-1100,0),hide_yard=(400,780,0))
for n,p in P.items():
    q=NS.find_path_to_location_synchronously(w,V(0,0,10),V(p[0],p[1],p[2]+10)); pr=NS.project_point_to_navigation(w,V(p[0],p[1],p[2]+10),None,None,V(40,40,60)); 
    log('nav yard->%s valid=%s partial=%s len=%s end=%s onnav=%s'%(n,q.is_valid() if q else None,q.is_partial() if q else None,round(q.get_path_length()) if q else None,[round(v) for v in q.path_points[-1].to_tuple()] if q and len(q.path_points) else None,[round(v) for v in pr.to_tuple()] if pr else None))
for a in acts:
    c=a.get_class().get_name()
    if c=='BP_PatrolPath_C':
        s=a.get_component_by_class(unreal.SplineComponent); o=[]
        for i in range(s.get_number_of_spline_points()):
            p=s.get_location_at_spline_point(i,unreal.SplineCoordinateSpace.WORLD); pr=NS.project_point_to_navigation(w,p,None,None,V(30,30,60)); o.append(bool(pr) and (pr-p).length()<45)
        log('patrol %s on nav %s'%(a.get_actor_label(),o))
    if c in('BP_HideSpot_C','BP_Throwable_C','BP_TaskItem_C','BP_Door_C','BP_Checkpoint_C','BP_Zombie_Shambler_C','BP_King_C','PlayerStart'):
        l=a.get_actor_location(); g=down(l.x,l.y,l.z+30,l.z-400,[a]); e='' 
        if c=='BP_HideSpot_C':
            xp=[q for q in a.get_components_by_class(unreal.SceneComponent) if q.get_name()=='ExitPoint'][0].get_world_location(); hit=SL.capsule_overlap_actors(w,xp,34,86,[],None,[a]); e='exit %s hits %s'%([round(v) for v in xp.to_tuple()],[x.get_actor_label() for x in (hit or [])])
        log('%s z=%d ground=%s %s'%(a.get_actor_label(),l.z,g,e))
log('nav building %s'%unreal.NavigationSystemV1.is_navigation_being_built(w))
if 'nav' in ARGS: raise SystemExit('done')
# boxes: how deep do props cut into other pieces, and which faces lie in the same plane
B=[(a.get_actor_label(),a.static_mesh_component.static_mesh.get_name(),*a.get_actor_bounds(False)) for a in acts if isinstance(a,unreal.StaticMeshActor) and '/Greybox/' in a.static_mesh_component.static_mesh.get_path_name()]
BOX=('SM_Wall_4m','SM_Wall_Course','SM_Floor','SM_Ceil','SM_Beam','SM_Dais','SM_Pillar','SM_Carpet','SM_Prop','SM_Wall_Door','SM_Wall_Win','SM_Wall_Lan')
B=[b for b in B if b[1].startswith(BOX)]; zf=collections.Counter(); ex={}; pen=[]
for i,(n,m,o,e) in enumerate(B):
    for n2,m2,o2,e2 in B[i+1:]:
        a=o.to_tuple(); ae=e.to_tuple(); b=o2.to_tuple(); be=e2.to_tuple(); ov=[min(a[k]+ae[k],b[k]+be[k])-max(a[k]-ae[k],b[k]-be[k]) for k in range(3)]
        if min(ov)<-.5: continue
        for k in range(3):
            o1=[ov[j] for j in range(3) if j!=k]
            for s in (-1,1):
                if abs((a[k]+s*ae[k])-(b[k]+s*be[k]))<.3 and min(o1)>4: q=(m[3:],m2[3:],'xyz'[k]+('+' if s>0 else '-')); zf[q]+=1; ex.setdefault(q,(n,n2,round(o1[0]),round(o1[1])))
        if min(ov)>5 and (m.startswith('SM_Prop') or m2.startswith('SM_Prop')): pen.append((n,n2,[round(v) for v in ov]))
for q,c in zf.most_common(): log('coplanar %dx %s e.g. %s'%(c,q,ex[q]))
for p in pen: log('cut %s'%(p,))
