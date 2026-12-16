# Probe: zombie perception. Sight vs torch (normal and raised) at 400/800 cm, then noise heard from behind at given distances.
import pt, importlib, math; importlib.reload(pt)
V=unreal.Vector; ML=unreal.MathLibrary
def scenario(T):
    yield 2.0; h=T.hero(); zs=T.all(G+'/AI/BP_Zombie_Shambler'); pt.setp(h,'InSafeZone',False)
    mv=T.comp(h,G+'/Player/BPC_HeroMovement'); torch=T.comp(h,G+'/Player/Torch/BPC_TorchController')
    torch.call_method('RelightAtFire',(1.0,)); yield 0.5; T.log('torch relit: visibility %.2f'%torch.call_method('GetTorchVisibility'))
    T.log('hero noise walk %.2f run %.2f range %.0f'%tuple(mv.get_editor_property(k) for k in ('NoiseWalk','NoiseRun','NoiseRange')))
    awake=[q for q in zs if not q.get_editor_property('Dormant')]
    for q in awake: q.get_component_by_class(unreal.CharacterMovementComponent).set_editor_property('max_walk_speed',0.0)
    def fresh(q): c=q.get_controller(); c.call_method('ResetBrain'); return c
    # noise from behind (zombie cannot see): walk at 200/280/400, run at 900/1300
    for k,(kind,d) in enumerate((('NoiseWalk',200),('NoiseWalk',280),('NoiseWalk',400),('NoiseRun',900),('NoiseRun',1300))):
        q=awake[k]; c=fresh(q); l=q.get_actor_location(); f=q.get_actor_forward_vector(); p=l-f*d
        h.set_actor_location(V(p.x,p.y,l.z+5),False,True); yield 0.3; a0=c.get_editor_property('Alert')
        mv.call_method('EmitNoise',(mv.get_editor_property(kind),)); yield 0.6
        T.log('%s from %d cm behind: alert %.2f -> %.2f state %d'%(kind,d,a0,c.get_editor_property('Alert'),c.get_editor_property('CurState')))
    T.tp(0,-1600,90); yield 1.0
    for raise_ in (False,True):
        if raise_: T.hold('IA_TorchRaise')
        for j,d in enumerate((800,450)):
            q=awake[5+j+2*raise_]; c=fresh(q); l=q.get_actor_location(); f=q.get_actor_forward_vector(); p=l+f*d; T.tp(p.x,p.y,ML.find_look_at_rotation(p,l).yaw,l.z+5)
            for i in range(6):
                yield 0.4
            T.log('torch %s, %d cm in front: torch vis %.2f sight %.0f seeing %s alert %.2f state %d'%('raised' if raise_ else 'normal',d,torch.call_method('GetTorchVisibility'),c.call_method('SightRange'),c.get_editor_property('Seeing'),c.get_editor_property('Alert'),c.get_editor_property('CurState')))
            T.tp(0,-1600,90); yield 0.5
    T.held.clear()
pt.start(scenario)
