# Zombie in torchlight: one dormant zombie 220 cm in front of the hero (normal torch), free camera over the hero's shoulder; also with the
# torch snuffed. Logs any Eye* parts left on the zombie. ARGS: prefix. Photos land in Saved/Screenshots/WindowsEditor.
import pt, importlib; importlib.reload(pt)
V=unreal.Vector; ML=unreal.MathLibrary
def scenario(T):
    yield 1.5; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True); pt.setp(tc,'Fuel',1.0)
    zs=T.all(G+'/AI/BP_Zombie_Shambler')
    for z in zs: z.call_method('SetDormant',(True,))
    z=zs[0]; T.log('eye parts on zombie: %s'%[c.get_name() for c in z.get_components_by_class(unreal.SceneComponent) if c.get_name().startswith('Eye')])
    T.tp(-450,-450,45); yield 0.5
    hp=h.get_actor_location(); f=h.get_actor_forward_vector(); r=h.get_actor_right_vector()
    z.set_actor_location(V(hp.x+f.x*220,hp.y+f.y*220,hp.z),False,True); z.set_actor_rotation(unreal.Rotator(roll=0,pitch=0,yaw=225),True)
    w=T.world(); gs=unreal.get_default_object(unreal.GameplayStatics); tr=unreal.Transform(location=hp)
    cam=gs.call_method('BeginDeferredActorSpawnFromClass',(w,unreal.CameraActor.static_class(),tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None)); gs.call_method('FinishSpawningActor',(cam,tr))
    cam.camera_component.set_editor_property('constrain_aspect_ratio',False); cam.camera_component.set_editor_property('field_of_view',40.0); T.pc().set_view_target_with_blend(cam,0.0)
    head=z.get_actor_location()+V(0,0,60); p=hp-f*180+r*60+V(0,0,90); cam.set_actor_location_and_rotation(p,ML.find_look_at_rotation(p,head-V(0,0,30)),False,True)
    yield 2.5; T.shot(ARGS[0]+'_lit'); yield 1.0
    tc.call_method('ToggleSnuff'); yield 2.5; T.shot(ARGS[0]+'_dark'); yield 1.0; tc.call_method('ToggleSnuff')
pt.start(scenario)
