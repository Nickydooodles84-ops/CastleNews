# Query: room floor bounds (Greybox folders) and positions of gameplay actors, for placing zombie spawners.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); acts=EA.get_all_level_actors(); B={}
for a in acts:
    f=str(a.get_folder_path())
    if not f.startswith('Greybox/'): continue
    o,e=a.get_actor_bounds(False); r=f.split('/')[1]; lo=o-e; hi=o+e
    if r not in B: B[r]=[lo,hi]
    else: B[r]=[V3(min(B[r][0].x,lo.x),min(B[r][0].y,lo.y),min(B[r][0].z,lo.z)),V3(max(B[r][1].x,hi.x),max(B[r][1].y,hi.y),max(B[r][1].z,hi.z))] if False else [unreal.Vector(min(B[r][0].x,lo.x),min(B[r][0].y,lo.y),min(B[r][0].z,lo.z)),unreal.Vector(max(B[r][1].x,hi.x),max(B[r][1].y,hi.y),max(B[r][1].z,hi.z))]
for r,(lo,hi) in sorted(B.items()): log('ROOM %s x %d..%d y %d..%d z %d..%d'%(r,lo.x,hi.x,lo.y,hi.y,lo.z,hi.z))
for a in acts:
    l=a.get_actor_label(); c=a.get_class().get_name()
    if any(l.startswith(p) for p in ('Door_','Checkpoint','Shambler_','Hide_','Patrol_','King','PlayerStart','Nav','Throw_','Item_','Fire','Sconce')) or 'NavMesh' in c:
        p=a.get_actor_location(); extra=''
        if 'Shambler' in c: extra=' threat %d patrol %s'%(a.get_editor_property('ThreatLevel'),a.get_editor_property('Patrol').get_actor_label() if a.get_editor_property('Patrol') else None)
        if 'NavMeshBounds' in c: o,e=a.get_actor_bounds(False); extra=' extent %s'%[round(v) for v in e.to_tuple()]
        log('ACT %s (%s) at %d %d %d%s'%(l,c,p.x,p.y,p.z,extra))
