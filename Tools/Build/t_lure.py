# Lure test in PIE: hero stays in the throne room (safe zone); a pot is dropped ~DIST cm from one courtyard zombie and the zombie's
# state, lure flag and distance to the pot are logged for 25 s. Then a non-breaking throw (bone) further away. ARGS: [dist] [prefix]
import pt, importlib, math; importlib.reload(pt)
DIST=float(ARGS[0]) if ARGS else 1000.0; PRE=ARGS[1] if len(ARGS)>1 else ''
def scenario(T):
    yield 3
    g=lambda o,p:o.get_editor_property(p); zs=T.all(G+'/AI/BP_Zombie_Shambler'); ths=T.all(G+'/Interact/BP_Throwable')
    allz=list(zs); zs=sorted([z for z in zs if abs(z.get_actor_location().z-90)<150 and abs(z.get_actor_location().y-100)<750 and abs(z.get_actor_location().x)<800],key=lambda z:z.get_actor_location().length())   # courtyard ground, nearest the centre first
    T.log('courtyard zombies %d, throwables %s'%(len(zs),[t.get_actor_label() for t in ths]))
    z=zs[0]; ctl=z.get_controller(); p0=z.get_actor_location(); T.log('zombie %s at %s home %s'%(z.get_name(),[round(v) for v in p0.to_tuple()],[round(v) for v in g(z,'HomeLocation').to_tuple()]))
    def drop(name,d):
        t=[t for t in ths if name in t.get_actor_label()][0]; m=t.get_component_by_class(unreal.StaticMeshComponent)
        # a point d cm from the zombie towards the courtyard centre, dropped from 250 cm up
        to=unreal.Vector(-1.0,0.0,0) if p0.x>0 else unreal.Vector(1.0,0.0,0); n=max(1.0,math.hypot(to.x,to.y)); tgt=unreal.Vector(p0.x+to.x/n*d,p0.y+to.y/n*d,p0.z+250)
        t.call_method('Launch',(tgt,unreal.Vector(0,0,-50)))
        T.log('dropped %s (breaks %s) at %s'%(t.get_actor_label(),g(t,'Breaks'),[round(v) for v in tgt.to_tuple()])); return t,tgt
    others=[o for o in zs[1:]]; o0={o.get_name():o.get_actor_location() for o in others}
    pt_a,tgt=drop('Pot',DIST)
    for i in range(26):
        yield 1.0; q=z.get_actor_location()
        if i==0: tgt=pt_a.get_component_by_class(unreal.StaticMeshComponent).get_world_location()
        if i==1: T.log('pot thrown=%s visible=%s at %s; lured zombies anywhere %d of %d'%(g(pt_a,'Thrown'),pt_a.get_component_by_class(unreal.StaticMeshComponent).is_visible(),[round(v) for v in pt_a.get_component_by_class(unreal.StaticMeshComponent).get_world_location().to_tuple()],sum(1 for a in allz if a.get_controller() and g(a.get_controller(),'Lured')),len(allz)))
        if i==1:
            dl=sorted(round((a.get_actor_location()-tgt).length()) for a in allz if a.get_controller() and g(a.get_controller(),'Lured')); du=sorted(round((a.get_actor_location()-tgt).length()) for a in allz if a.get_controller() and not g(a.get_controller(),'Lured'))
            T.log('lured at %s ; not lured at %s'%(dl,du))
        T.log('t=%2d state=%d lured=%s arrived=%.1f face=%.1f now=%.1f alert=%.2f speed=%3.0f to pot %4.0f from home %4.0f'%(i,g(ctl,'CurState'),g(ctl,'Lured'),g(ctl,'LureArrivedAt'),g(ctl,'FaceUntil'),unreal.GameplayStatics.get_time_seconds(T.world()),g(ctl,'Alert'),z.get_velocity().length(),math.hypot(q.x-tgt.x,q.y-tgt.y),math.hypot(q.x-g(z,'HomeLocation').x,q.y-g(z,'HomeLocation').y)))
        if i==6 and PRE: T.shot(PRE+'_lured')
    drawn=[o.get_name() for o in others if g(o.get_controller(),'Lured') or (o.get_actor_location()-o0[o.get_name()]).length()>150]
    T.log('other courtyard zombies drawn: %d of %d'%(len(drawn),len(others)))
    yield 6; pt_a,tgt=drop('Bone',DIST*0.7)
    for i in range(6): yield 1.0; T.log('bone t=%d state=%d lured=%s'%(i,g(ctl,'CurState'),g(ctl,'Lured')))
pt.start(scenario)
