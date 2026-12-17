# Ground fog photos in PIE (g16_fog). ARGS: prefix. Hero in the courtyard with the torch (normal and raised), then a forced lightning flash,
# then a high view. Output Saved/Screenshots/WindowsEditor/<prefix>_*.png
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True)
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    w=T.all(G+'/Core/BP_Weather')[0]; w.set_editor_property('ThunderMin',300.0); w.set_editor_property('ThunderMax',400.0)
    p=ARGS[0] if ARGS else 'fg'
    lf=unreal.GameplayStatics.get_all_actors_of_class(T.world(),unreal.LocalFogVolume); T.log('local fog volumes %d'%len(lf))
    hf=unreal.GameplayStatics.get_all_actors_of_class(T.world(),unreal.ExponentialHeightFog)
    for a in ARGS[1:]:
        if a.startswith('h:'):   # h:SetFunction=value(s) on the ExponentialHeightFogComponent
            fnm,v=a[2:].split('='); v=[float(q) for q in v.split(',')]
            for x in hf:
                arg=unreal.LinearColor(*v,1.0) if len(v)==3 else v[0]
                try: x.component.call_method(fnm,(arg,)); T.log('fog %s %s ok'%(fnm,v))
                except Exception as e: T.log('fog %s failed %s'%(fnm,e))
    for a in ARGS[1:]:
        if a.startswith('f:'):   # f:SetFunction=value(s) on each LocalFogVolumeComponent
            fnm,v=a[2:].split('='); v=[float(q) for q in v.split(',')]
            for x in lf:
                c=x.get_component_by_class(unreal.LocalFogVolumeComponent)
                arg=unreal.LinearColor(*v,1.0) if len(v)==3 else v[0]
                try: c.call_method(fnm,(arg,)); T.log('%s %s ok'%(fnm,v))
                except Exception as e: T.log('%s failed %s'%(fnm,e))
    for a in ARGS[1:]:
        if a.startswith('c:'): T.cmd(a[2:].replace('=',' ')); T.log('cmd '+a[2:])
    def view(x,y,yaw,pitch=-8):
        tc.call_method('RelightAtFire',(1.0,)); T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw))
    view(-500,-300,30,-10); yield 4.0; T.shot(p+'_torch'); yield .6
    view(-600,600,-40,-4); yield 3.0; T.shot(p+'_across'); yield .6
    w.call_method('Lightning',(True,)); yield 0.08; T.shot(p+'_flash'); yield 2.0
    view(300,300,-135,-25); yield 3.0; T.shot(p+'_down'); yield .6
    view(0,-1450,90,-5); T.tp(0,-1450,90,900); yield 3.0; T.shot(p+'_throne'); yield .6
pt.start(scenario)
