# Throne room throwables table (g14_throwtable). ARGS: prefix. Photos in Saved/Screenshots/WindowsEditor:
#   <prefix>_table  the table from the player start          <prefix>_held   holding lit rags
#   <prefix>_rags   lit rags burning on the floor             <prefix>_oil    oil pot thrown and burning where it broke
#   <prefix>_brazier rags lit at a brazier with the torch out
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); ic=T.comp(h,G+'/Player/BPC_Interaction'); pt.setp(h,'InSafeZone',True)
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    items={a.get_actor_label() if hasattr(a,'get_actor_label') else a.get_name():a for a in T.all(G+'/Interact/BP_Throwable')}
    tb={a.get_name():a for a in T.all(G+'/Interact/BP_Throwable') if a.get_editor_property('Prompt') in ('Pick up oily rags','Pick up oil pot','Pick up goblet') or a.get_editor_property('Lightable')}
    lit=[a for a in T.all(G+'/Interact/BP_Throwable') if a.get_editor_property('Lightable')]
    T.log('throwables %d, lightable %d: %s'%(len(items),len(lit),[a.get_editor_property('Prompt') for a in lit]))
    p=ARGS[0] if ARGS else 'tt'
    def look(x,y,yaw,pitch=-12): T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw))
    def state(a,n):
        f=[c for c in a.get_components_by_class(unreal.PointLightComponent)][0]; fx=a.get_components_by_class(unreal.NiagaraComponent)[0]
        T.log('%s: %s lit %s spent %s burnleft %.1f light %.0f lm visible %s flame active %s at %s'%(n,a.get_editor_property('Prompt'),a.get_editor_property('Lit'),a.get_editor_property('Spent'),a.get_editor_property('BurnLeft'),f.intensity,f.is_visible(),fx.is_active(),[round(v) for v in fx.get_world_location().to_tuple()]))
    def take(a):
        ok=a.call_method('Interact',(h,)); T.log('take %s -> %s, held %s, can ignite %s'%(a.get_editor_property('Prompt'),ok,ic.get_editor_property('HasHeld'),ic.call_method('CanIgniteHeld')))
    def throw(yaw,pitch):
        T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw)); ic.call_method('AimStart'); yield 0.4; ic.call_method('AimRelease')
    tc.call_method('RelightAtFire',(1.0,))
    look(-300,-1200,0,-15); yield 1.5; T.shot(p+'_table'); yield 0.5
    rags=[a for a in lit if a.get_editor_property('Prompt')=='Pick up oily rags']; oil=[a for a in lit if a.get_editor_property('Prompt')=='Pick up oil pot'][0]
    # 1. rags from the torch, held, then thrown onto the floor towards the dais
    look(60,-1260,0); yield 0.3; take(rags[0]); ic.call_method('TryInteract'); yield 1.0; state(rags[0],'rags lit by torch')
    look(60,-1260,-120,-5); yield 1.0; T.shot(p+'_held'); yield 0.3
    yield from throw(-120,-8); yield 2.5; state(rags[0],'rags thrown')
    look(-250,-1350,-110,-20); yield 1.0; T.shot(p+'_rags'); yield 0.3
    # 2. oil pot from the torch, thrown at the floor further off
    look(60,-1260,0); yield 0.3; take(oil); ic.call_method('TryInteract'); yield 0.5; state(oil,'oil pot lit')
    yield from throw(-160,-15); yield 2.0; state(oil,'oil pot thrown')
    look(-250,-1250,-150,-25); yield 1.0; T.shot(p+'_oil'); yield 0.3
    # 3. torch out: cannot light away from fire, can at a brazier (Fire_Throne_10 at 450,-1250)
    tc.call_method('ToggleSnuff'); look(60,-1150,0); yield 0.3; take(rags[1]); T.log('torch out, away from fire: can ignite %s'%ic.call_method('CanIgniteHeld'))
    look(300,-1250,0); yield 0.5; T.log('at brazier: can ignite %s near fire %s'%(ic.call_method('CanIgniteHeld'),ic.call_method('NearFire'))); ic.call_method('TryInteract'); yield 1.0; state(rags[1],'rags lit at brazier')
    look(300,-1250,180,-10); yield 0.8; T.shot(p+'_brazier'); yield 0.3
    tc.call_method('ToggleSnuff')
    # 4. burn out (BurnTime 25 s from lighting)
    yield 20.0; state(rags[0],'rags A after ~27 s'); state(oil,'oil pot after ~25 s')
pt.start(scenario)
