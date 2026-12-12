import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.2
    h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); ZC=G+'/AI/BP_Zombie_Shambler'
    zs={z.get_actor_label():z for z in T.all(ZC)}; z=zs['Shambler_Courtyard']; ct=z.get_controller()
    for n,o in zs.items():
        if o!=z: o.call_method('SetDormant',(True,))
    pt.setp(z,'Patrol',None)
    nm={0:'unaware',1:'SUSPICIOUS',2:'HUNTING'}
    def dist(): return (h.get_actor_location()-z.get_actor_location()).length()
    def reset(hx,hy,yaw):
        T.held.clear(); T.tp(1500,0,0); ct.stop_movement(); z.set_actor_location_and_rotation(unreal.Vector(-300,0,92),unreal.Rotator(0,0,0),False,True); ct.set_control_rotation(unreal.Rotator(0,0,0))
        ct.call_method('ResetBrain')
        for i in range(60):
            yield .25
            if z.get_editor_property('AIState')==0: break
        ct.stop_movement(); z.set_actor_location_and_rotation(unreal.Vector(-300,0,92),unreal.Rotator(0,0,0),False,True); ct.call_method('ResetBrain'); yield .3; T.tp(hx,hy,yaw); pt.setp(z,'HitsLanded',0)
    def watch(name,secs,stop=2):
        s=-1; t=0; mn=9999; pk=0
        while t<secs:
            a=z.get_editor_property('AIState'); mn=min(mn,dist()); pk=max(pk,ct.get_editor_property('Alert'))
            if a!=s: T.log('   %s t=%.1f %s dist=%.0f alert=%.2f zyaw=%.0f'%(name,t,nm[a],dist(),ct.get_editor_property('Alert'),z.get_actor_rotation().yaw)); s=a
            if a==stop: break
            yield .1; t+=.1
        T.log('%-26s end=%s closest=%.0f peakAlert=%.2f hits=%d vis=%.2f'%(name,nm[z.get_editor_property('AIState')],mn,pk,z.get_editor_property('HitsLanded'),tc.call_method('GetTorchVisibility')))
    tc.call_method('RefuelTorch',(1.0,))
    # look
    yield from reset(60,0,180); yield 1.5; T.shot('p3_unaware'); yield .6
    # 1 sneak across its front, 3 m away, torch out
    T.hold('IA_TorchSnuff'); yield 1.2; T.release('IA_TorchSnuff'); yield 1
    yield from reset(0,-350,90); T.hold('IA_Sneak'); T.hold('IA_Move',(0,1,0)); yield from watch('sneak front dark 3m',15)
    yield from reset(-600,-350,90); T.hold('IA_Sneak'); T.hold('IA_Move',(0,1,0)); yield from watch('sneak behind dark 3m',15)
    yield from reset(-180,-200,90); T.hold('IA_Sneak'); T.hold('IA_Move',(0,1,0)); yield from watch('sneak front dark 1.2m',9)
    # 2 run behind, dark
    yield from reset(-800,-400,90); T.hold('IA_Run'); T.hold('IA_Move',(0,1,0)); yield from watch('run behind dark 5m',5,1)
    # 3 torch relit: normal sneaking across, then raised far away
    T.held.clear(); T.hold('IA_TorchSnuff'); yield 1.2; T.release('IA_TorchSnuff'); yield 1
    yield from reset(250,-250,90); T.hold('IA_Sneak'); T.hold('IA_Move',(0,1,0)); yield from watch('sneak front lit 5.5m',11)
    yield from reset(550,0,180); yield from watch('stand lit 8.5m',6)
    yield from reset(550,0,180); T.hold('IA_TorchRaise'); yield from watch('stand RAISED 8.5m',8)
    T.held.clear()
    # 4 get hit
    yield from watch('wait to be caught',14,9); T.shot('p3_hunting'); yield .6
    # 5 escape: run out of the courtyard to the kitchen and round the wall
    n=z.get_editor_property('HitsLanded'); T.tp(-700,0,180); T.hold('IA_Run'); T.hold('IA_Move',(0,1,0)); yield 3; T.pc().set_control_rotation(unreal.Rotator(0,0,-90)); yield 2; T.held.clear(); T.log('hero hides at %s'%(h.get_actor_location().to_tuple(),))
    t=0; s=-1
    while t<30:
        a=z.get_editor_property('AIState')
        if a!=s: T.log('   escape t=%.1f %s dist=%.0f'%(t,nm[a],dist())); s=a
        if a==0: break
        yield .2; t+=.2
    T.log('ESCAPE result=%s new hits=%d'%(nm[z.get_editor_property('AIState')],z.get_editor_property('HitsLanded')-n))
pt.start(scenario)
