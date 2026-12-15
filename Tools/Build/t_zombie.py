# Zombie look and locomotion: all zombies awake, logs variant / speed / anim state, forces two into chase speed, photos. ARGS: photo prefix.
import pt, importlib; importlib.reload(pt)
PRE=ARGS[0] if ARGS else 'zb'
def state(z):
    an=z.get_component_by_class(unreal.SkeletalMeshComponent).get_anim_instance()
    try: s=str(an.get_current_state_name(0))
    except Exception as e: s='?'
    return '%s v%s speed %.0f max %.0f state %s'%(z.get_actor_label() if 0 else z.get_name()[-6:],an.get_editor_property('Variant') if an and an.get_class().get_name().startswith('ABP_Zombie') else '-',
        z.get_velocity().length(),z.get_component_by_class(unreal.CharacterMovementComponent).get_editor_property('max_walk_speed'),s)
def scenario(T):
    yield 1.5; h=T.hero(); pt.setp(h,'InSafeZone',True); zs=T.all(G+'/AI/BP_Zombie_Shambler')
    for z in zs: z.call_method('SetDormant',(False,))
    T.log('zombies %d, anim %s, variants %s'%(len(zs),[z.get_component_by_class(unreal.SkeletalMeshComponent).get_anim_instance().get_class().get_name() for z in zs][:1],[z.get_editor_property('ZombieVariant') for z in zs]))
    for i in range(6):
        yield 1.0
        for z in zs: T.log('wander '+state(z))
    fast=zs[:2]
    for z in fast: z.call_method('ShowState',(2,))
    for i in range(6):
        yield 1.0
        for z in fast: T.log('chase '+state(z))
    h.set_actor_hidden_in_game(True)
    for k,z in enumerate(zs[:4]):
        l=z.get_actor_location(); f=z.get_actor_forward_vector(); T.tp(l.x+f.x*330,l.y+f.y*330,unreal.MathLibrary.find_look_at_rotation(unreal.Vector(l.x+f.x*330,l.y+f.y*330,0),unreal.Vector(l.x,l.y,0)).yaw,l.z+10)
        T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=-8,yaw=unreal.MathLibrary.find_look_at_rotation(unreal.Vector(l.x+f.x*330,l.y+f.y*330,0),unreal.Vector(l.x,l.y,0)).yaw))
        yield .6; T.cmd('viewmode unlit'); yield .4; T.shot('%s_%d_unlit'%(PRE,k)); yield .6; T.cmd('viewmode lit'); yield .3; T.shot('%s_%d_lit'%(PRE,k)); yield .6
        T.log('photo %d of %s'%(k,state(z)))
pt.start(scenario)
