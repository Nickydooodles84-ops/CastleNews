import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1
    h=T.hero(); cm=T.pc().player_camera_manager; mv=T.comp(h,G+'/Player/BPC_HeroMovement'); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController')
    for yaw in (0,90,180,270):
        T.tp(-940,940,yaw); yield .6
        d=(cm.get_camera_location()-h.get_actor_location()).length(); T.log('corner yaw%d dist=%.0f hidden=%s'%(yaw,d,mv.get_editor_property('BodyHidden')))
    T.tp(0,500,-90); yield .8; T.log('open hidden=%s'%mv.get_editor_property('BodyHidden'))
    L=tc.get_editor_property('Light'); F=tc.get_editor_property('Flame')
    def st(n): T.log('%-12s state=%s int=%.0f rad=%.0f flameZ=%.2f vis=%.2f fuel=%.2f'%(n,str(tc.get_editor_property('TorchState')).split('.')[-1].split(':')[0],L.intensity,L.attenuation_radius,F.get_world_scale().z,tc.call_method('GetTorchVisibility'),tc.get_editor_property('Fuel')))
    def samp(n):
        v=[]
        for i in range(12): v.append(L.intensity); yield .05
        T.log('   blend %s: %s'%(n,' '.join('%.0f'%x for x in v)))
    tc.call_method('RefuelTorch',(1.0,)); yield 1; st('normal')
    T.hold('IA_TorchRaise'); yield from samp('raise'); yield 1; st('raised'); T.shot('p2_raised'); yield .5; T.release('IA_TorchRaise'); yield 1.2; st('released')
    T.hold('IA_TorchLower'); yield .1; T.release('IA_TorchLower'); yield from samp('lower'); yield 1; st('lowered'); T.shot('p2_lowered'); yield .5
    T.hold('IA_TorchLower'); yield .1; T.release('IA_TorchLower'); yield 1.2; st('unlowered')
    T.hold('IA_TorchSnuff'); yield .5; T.release('IA_TorchSnuff'); yield .6; st('short F')
    T.hold('IA_TorchSnuff'); yield 1.2; T.release('IA_TorchSnuff'); yield 1.2; st('snuffed'); T.shot('p2_snuffed'); yield .5
    T.hold('IA_TorchSnuff'); yield 1.2; T.release('IA_TorchSnuff'); yield 1.2; st('relit')
    for f in (1.0,.5,.15,.02):
        pt.setp(tc,'Fuel',f); yield 1.5; st('fuel %.2f'%f); T.shot('p2_fuel%d'%(f*100)); yield .4
    pt.setp(tc,'Fuel',0.0); yield 1.5; st('empty'); T.hold('IA_TorchSnuff'); yield 1.2; T.release('IA_TorchSnuff'); yield .8; st('relight dry')
    tc.call_method('RefuelTorch',(.5,)); T.hold('IA_TorchSnuff'); yield 1.2; T.release('IA_TorchSnuff'); yield 1.2; st('refuel .5')
pt.start(scenario)
