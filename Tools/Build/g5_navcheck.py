# Every patrol leg and door-to-door route still has a complete path, and nothing walks through a fireplace.
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); N=unreal.NavigationSystemV1; V=unreal.Vector; EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); A=EA.get_all_level_actors()
F=[a.get_actor_location() for a in A if a.get_actor_label() in('Fire_Chapel','Fire_Cellar')]
def chk(n,a,b):
    p=N.find_path_to_location_synchronously(w,a,b); ok=p and p.is_valid() and not p.is_partial(); near=9e9
    if ok:
        q=list(p.path_points)
        for s,e in zip(q,q[1:]):
            for i in range(21):
                x=s+(e-s)*(i/20)
                for f in F:
                    if abs(x.z-f.z)<150: near=min(near,(x-f).length2d() if hasattr(x,'length2d') else ((x.x-f.x)**2+(x.y-f.y)**2)**.5)
    log('%-24s %s nearest fire %.0f'%(n,'ok' if ok else 'BROKEN',near))
for a in A:
    if a.get_actor_label().startswith('Patrol_'):
        o=a.get_actor_location(); P=[o+v for v in a.get_editor_property('Points')]
        for i,p in enumerate(P): chk('%s %d'%(a.get_actor_label(),i),p,P[(i+1)%len(P)])
D=dict(throne=V(0,-880,10),kitchen=V(-880,0,10),chapel=V(880,0,10),cellar=V(0,1160,-290))
for a in D:
    for b in D:
        if a<b: chk(a+'>'+b,D[a],D[b])
