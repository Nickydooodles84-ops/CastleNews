# Courtyard sky photos from the player camera, zombies asleep. ARGS: prefix. Moon side, far side (moonlit walls), and the yard floor.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True)
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    for n,x,y,yaw,pitch,s in (('moon',400,300,160,28,'out'),('far',-300,-200,-20,22,'out'),('yard',-600,-700,45,-4,'out'),('yardlit',-600,-700,45,-4,'lit')):
        pt.setp(tc,'Fuel',1.0); T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw))
        if s=='out': tc.call_method('ToggleSnuff')
        yield 3.0; T.shot('%s_%s'%(ARGS[0],n)); yield .8
        if s=='out': tc.call_method('ToggleSnuff')
pt.start(scenario)
