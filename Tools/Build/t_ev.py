# Exposure comparison: one torchlit courtyard view (zombie 220 cm ahead) and one into a dark corner, photographed with the night
# post-process volume on auto and locked at several EV100 values. ARGS: prefix [EV values...]. Photos <prefix>_<view>_<ev>.
import pt, importlib; importlib.reload(pt)
V=unreal.Vector
EVS=[a for a in ARGS[1:]] or ['auto','1.0','1.5','2.0','2.5']
def scenario(T):
    yield 1.5; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True); pt.setp(tc,'Fuel',1.0)
    zs=T.all(G+'/AI/BP_Zombie_Shambler')
    for z in zs: z.call_method('SetDormant',(True,))
    pp=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(T.world(),unreal.PostProcessVolume) if a.get_actor_label()=='PPV_NightExposure')
    for view,x,y,yaw,pitch in (('yard',-450,-450,45,-8),('corner',-450,-450,225,-8)):
        T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw)); yield 0.3
        hp=h.get_actor_location(); f=h.get_actor_forward_vector()
        zs[0].set_actor_location(V(hp.x+f.x*220,hp.y+f.y*220,hp.z),False,True); zs[0].set_actor_rotation(unreal.Rotator(roll=0,pitch=0,yaw=yaw+180),True)
        for ev in EVS:
            s=pp.settings
            if ev=='auto': lo,hi=1.0,3.0
            else: lo=hi=float(ev)
            s.set_editor_property('auto_exposure_min_brightness',lo); s.set_editor_property('auto_exposure_max_brightness',hi); pp.settings=s
            yield 4.0; T.shot('%s_%s_%s'%(ARGS[0],view,ev.replace('.','p'))); yield 0.8
pt.start(scenario)
