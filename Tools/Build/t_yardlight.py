# Courtyard photos with the zombies asleep. ARGS: prefix. Same spots every time, for before and after.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True)
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    for n,x,y,yaw in (('door',0,-850,90),('west',-800,-500,20),('south',-600,300,-40),('east',750,-100,200)):
        for s in ('lit','out'):
            pt.setp(tc,'Fuel',1.0); T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=-6,yaw=yaw))
            if s=='out': tc.call_method('ToggleSnuff')
            yield 2.5; T.shot('%s_%s_%s'%(ARGS[0],n,s)); yield .8
            if s=='out': tc.call_method('ToggleSnuff')
pt.start(scenario)
