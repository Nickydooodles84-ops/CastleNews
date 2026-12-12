import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield .8
    h=T.hero(); mv=T.comp(h,G+'/Player/BPC_HeroMovement'); g=lambda o,p:o.get_editor_property(p); T.tp(0,-1500,0)
    zs=T.all(G+'/AI/BP_Zombie_Shambler'); z=[z for z in zs if z.get_actor_label()=='Shambler_Courtyard'][0]; ct=z.get_controller(); pt.setp(z,'Patrol',None)
    for o in zs: o.call_method('SetDormant',(o!=z,))
    for name,l in (('walk',.25),('landing',.5),('run',1.0)):
        out=[]
        for d in (100,200,280,400,560,700,1000,1300):
            z.set_actor_location_and_rotation(unreal.Vector(-600,0,92),unreal.Rotator(0,0,180),False,True); ct.stop_movement(); ct.call_method('ResetBrain'); T.tp(-600+d,-60,0); yield .45; pt.setp(ct,'Alert',0.0); mv.call_method('EmitNoise',(l,)); yield .25; out.append('%d:%s'%(d,'Y' if g(ct,'Alert')>.1 else '-'))
        T.log('%s %s'%(name,' '.join(out)))
pt.start(scenario)
