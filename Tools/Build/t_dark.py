# Darkness check after g11_dark: courtyard photos from the player camera with a dormant zombie 300 cm ahead, torch lit and snuffed,
# plus the live torch reach. ARGS: prefix. Photos land in Saved/Screenshots/WindowsEditor.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True)
    zs=T.all(G+'/AI/BP_Zombie_Shambler')
    for z in zs: z.call_method('SetDormant',(True,))
    tl=next(c for c in h.get_components_by_class(unreal.PointLightComponent) if c.get_name()=='TorchLight')
    for n,x,y,yaw,pitch,s in (('yard',-600,-700,45,-6,'lit'),('yarddark',-600,-700,45,-6,'out'),('sky',-600,-700,45,30,'out')):
        pt.setp(tc,'Fuel',1.0); T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw))
        f=h.get_actor_forward_vector(); zs[0].set_actor_location(unreal.Vector(x+f.x*300,y+f.y*300,100),False,True); zs[0].set_actor_rotation(unreal.Rotator(roll=0,pitch=0,yaw=yaw+180),True)
        if s=='out': tc.call_method('ToggleSnuff')
        yield 3.0; T.log('%s torch r=%d intensity=%.1f visible=%s'%(n,tl.attenuation_radius,tl.intensity,tl.is_visible())); T.shot('%s_%s'%(ARGS[0],n)); yield .8
        if s=='out': tc.call_method('ToggleSnuff')
pt.start(scenario)
