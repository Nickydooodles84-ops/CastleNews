# Photos of the window shafts and the three torch levels, with light values. ARGS: prefix
import pt, importlib, time; importlib.reload(pt); PRE=ARGS[0] if ARGS else 's'
def scenario(T):
    yield 1.5; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); g=lambda o,p:o.get_editor_property(p); pt.setp(h,'InSafeZone',True); tc.call_method('RefuelTorch',(1.0,))
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    def st(n): T.log('%-9s light=%.0f radius=%.0f zombie visibility=%.2f'%(n,g(tc,'Light').intensity,g(tc,'Light').attenuation_radius,tc.call_method('GetTorchVisibility')))
    def look(n,x,y,yaw,pitch): T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw)); yield 2.5; T.shot('%s_%s'%(PRE,n)); yield .7
    L=(('1king',-250,-1250,-88,12),('2door',-250,-1800,56,10),('3altar',1300,0,-14,8),('4hide',1230,30,-64,8))
    for q in L: yield from look(*q)
    if 'quick' in ARGS:
        tc.call_method('ToggleSnuff'); yield 1
        for q in L[:1]+L[2:]+(('5yard',-700,-700,45,0),('6kitchen',-1200,-300,150,0)): yield from look(q[0]+'_snuffed',*q[1:])
        return
    st('default'); yield from look('5default',1120,0,0,-5); yield from look('6yard',-700,-700,45,-5)
    T.hold('IA_TorchRaise'); yield 1; st('raised'); yield from look('7raised',1120,0,0,-5); T.release('IA_TorchRaise'); yield 1
    tc.call_method('ToggleLowered'); yield 1; st('lowered'); yield from look('8lowered',1120,0,0,-5); yield from look('9lowered_kitchen',-1200,-300,150,-8)
    tc.call_method('ToggleLowered'); yield 1; st('default')
    f=unreal.SystemLibrary.get_frame_count(); t=time.time(); yield 3; T.log('fps about %.0f'%((unreal.SystemLibrary.get_frame_count()-f)/(time.time()-t)))
pt.start(scenario)
