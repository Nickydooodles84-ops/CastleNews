# Watches the courtyard patrols for 130 s while the hero stands in the throne room: distance apart, stuck time, share of the yard that gets watched.
import pt, importlib, math; importlib.reload(pt)
def scenario(T):
    yield 1.5; T.tp(-250,-1500,0); zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler') if 'Courtyard' in z.get_actor_label() and not z.get_editor_property('Dormant')}; T.log('awake: %s'%sorted(zs))
    cells=[(x,y) for x in range(-900,901,100) for y in range(-900,901,100) if not (abs(x)<240 and y>595) and all(math.hypot(x-a*1000,y-b*1000)>300 for a in(-1,1) for b in(-1,1))]; seen={k:set() for k in zs}; sep=[]; tr={k:[] for k in zs}
    for i in range(260):
        yield .5
        for k,z in zs.items():
            p=z.get_actor_location(); yaw=math.radians(z.get_actor_rotation().yaw); tr[k].append((p.x,p.y))
            for x,y in cells:
                d=math.hypot(x-p.x,y-p.y)
                if d<600 and abs((math.atan2(y-p.y,x-p.x)-yaw+math.pi)%(2*math.pi)-math.pi)<math.radians(42): seen[k].add((x,y))
        q=[t[-1] for t in tr.values()]
        if len(q)>1: sep.append(math.dist(q[0],q[1]))
    for k,t in tr.items(): T.log('%s walked %d cm, watched %d%%, track %s'%(k,sum(math.dist(a,b) for a,b in zip(t,t[1:])),100*len(seen[k])/len(cells),[tuple(round(v) for v in p) for p in t[::20]]))
    T.log('together watched %d%%, apart mean %d min %d'%(100*len(set().union(*seen.values()))/len(cells),sum(sep)/max(1,len(sep)),min(sep or [0])))
pt.start(scenario)
