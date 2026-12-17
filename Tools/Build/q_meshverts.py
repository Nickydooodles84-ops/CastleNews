# Read-only: a kit mesh's triangles grouped into connected parts, each with its bounds (ARGS: mesh name, default SM_Wall_4m).
n=ARGS[0] if ARGS else 'SM_Wall_4m'; a=load(G+'/Greybox/Kit/'+n); log('%s sections %d'%(n,a.get_num_sections(0)))
for s in range(a.get_num_sections(0)):
    r=unreal.ProceduralMeshLibrary.get_section_from_static_mesh(a,0,s); vs=[v.to_tuple() for v in r[0]]; tr=list(r[1])
    key=lambda v: tuple(round(x,1) for x in v); par={}
    def f(k):
        while par.setdefault(k,k)!=k: k=par[k]
        return k
    for i in range(0,len(tr),3):
        ks=[key(vs[tr[i+j]]) for j in range(3)]
        for k in ks[1:]: par[f(k)]=f(ks[0])
    groups={}
    for i in range(0,len(tr),3): groups.setdefault(f(key(vs[tr[i]])),[]).append(i)
    for g,ts in groups.items():
        pts=[vs[tr[i+j]] for i in ts for j in range(3)]
        log('  section %d part: %d tris, min %s max %s'%(s,len(ts),[round(min(p[k] for p in pts),1) for k in range(3)],[round(max(p[k] for p in pts),1) for k in range(3)]))
    log('  unique verts: '+' '.join(str(v) for v in sorted({key(v) for v in vs})))
