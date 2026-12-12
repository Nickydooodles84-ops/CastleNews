import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.2
    h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); ic=T.comp(h,G+'/Player/BPC_Interaction'); I=G+'/Interact/'; g=lambda o,p:o.get_editor_property(p)
    zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler')}; z=zs['Shambler_Courtyard']; ct=z.get_controller()
    for o in zs.values(): o.call_method('SetDormant',(o!=z,))
    pt.setp(z,'Patrol',None); nm={0:'unaware',1:'SUSPICIOUS',2:'HUNTING'}; st=lambda: nm[g(z,'AIState')]; dist=lambda:(h.get_actor_location()-z.get_actor_location()).length()
    doors={d.get_actor_label():d for d in T.all(I+'BP_Door')}; thr={d.get_actor_label():d for d in T.all(I+'BP_Throwable')}
    def tap(n,hold=.12): T.hold(n); yield hold; T.release(n); yield .2
    def zat(x,y,yaw,calm=True):
        ct.call_method('FaceMode',(False,))
        ct.stop_movement(); z.set_actor_location_and_rotation(unreal.Vector(x,y,92),unreal.Rotator(0,0,yaw),False,True); ct.set_control_rotation(unreal.Rotator(0,0,yaw))
        if calm:
            ct.call_method('ResetBrain'); ct.clear_focus() if hasattr(ct,'clear_focus') else ct.call_method('K2_ClearFocus')
            for i in range(40):
                yield .1
                if g(z,'AIState')==0: break
            ct.stop_movement(); z.set_actor_location_and_rotation(unreal.Vector(x,y,92),unreal.Rotator(0,0,yaw),False,True); ct.call_method('ResetBrain'); ct.clear_focus() if hasattr(ct,'clear_focus') else ct.call_method('K2_ClearFocus')
    tc.call_method('RefuelTorch',(1.0,))
    # shove a hunting zombie
    T.tp(0,-1500,0); yield from zat(-300,0,0); T.tp(100,0,180); T.hold('IA_TorchRaise')
    for i in range(60):
        yield .1
        if dist()<150: break
    T.log('shove: state=%s dist=%.0f'%(st(),dist())); d0=dist(); yield from tap('IA_Shove'); m=0; t0=unreal.GameplayStatics.get_time_seconds(T.world())
    T.shot('p4_shove')
    while g(z,'Stunned'): m=max(m,dist()); yield .05
    T.log('shoved=%d knock %.0f->%.0f stunned %.1fs then %s'%(g(ic,'ShovesLanded'),d0,m,unreal.GameplayStatics.get_time_seconds(T.world())-t0,st())); yield from tap('IA_Shove'); T.log('cooldown respected: %s'%(g(ic,'ShovesLanded')==1))
    T.held.clear()
    # break line of sight then hide: it must lose you
    T.tp(0,-1500,0); yield from zat(-300,0,180); T.tp(-780,-330,180); yield .4; yield from tap('IA_Interact'); T.log('hiding=%s'%g(ic,'Hiding')); yield from zat(-600,-330,180); mx=0
    for i in range(30): yield .1; mx=max(mx,g(z,'AIState'))
    T.log('zombie 3 m in front of cupboard for 3 s, hidden: worst=%s hiding=%s'%(nm[mx],g(ic,'Hiding')))
    yield from zat(-830,-330,180); t=0
    while g(ic,'Hiding') and t<9: yield .1; t+=.1
    T.log('zombie against the door: pulled out=%s after %.1fs state=%s'%(not g(ic,'Hiding'),t,st())); yield 1
    # throw a pot to distract
    T.held.clear(); T.tp(0,-1500,0); yield .5
    if tc.call_method('GetTorchVisibility')>.01: T.hold('IA_TorchSnuff'); yield 1.2; T.release('IA_TorchSnuff'); yield 1
    p=thr['Throw_Pot_00'].get_actor_location(); T.tp(p.x+90,p.y,180); yield .5; yield from tap('IA_Interact'); T.log('holding=%s'%g(ic,'HasHeld'))
    yield from zat(300,-100,0); T.tp(-100,-700,20); T.pc().set_control_rotation(unreal.Rotator(0,-2,20)); yield .3; T.hold('IA_Throw'); yield .8; T.shot('p4_aim'); yield .5; mk=[c for c in h.get_components_by_class(unreal.StaticMeshComponent) if c.get_name()=='AimMarker'][0].get_world_location(); T.release('IA_Throw'); yield 2.2
    lk=g(ct,'LastKnown'); T.log('thrown: marker(%.0f,%.0f) zombie hears it at (%.0f,%.0f) state=%s'%(mk.x,mk.y,lk.x,lk.y,st())); d0=(z.get_actor_location()-lk).length(); yield 5; T.log('investigating: distance to noise %.0f -> %.0f; hero spotted=%s'%(d0,(z.get_actor_location()-lk).length(),g(z,'AIState')==2))
    # closed door holds, then gives
    T.held.clear(); T.tp(0,-1500,0); yield from zat(-800,0,180); d=doors['Door_Kitchen']; d.call_method('Interact',(h,)) ; yield 1; T.hold('IA_TorchSnuff'); yield 1.2; T.release('IA_TorchSnuff'); T.tp(-1300,0,0); T.hold('IA_TorchRaise')
    for i in range(50):
        yield .1
        if g(z,'AIState')==2: break
    d.call_method('CloseDoor'); T.log('door shut on a %s zombie'%st()); t=0
    while not g(d,'IsOpen') and t<12: yield .1; t+=.1
    T.log('door forced=%s after %.1fs'%(g(d,'IsOpen'),t)); T.held.clear()
pt.start(scenario)
