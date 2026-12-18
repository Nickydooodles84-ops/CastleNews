# Zombie in torchlight: one dormant zombie 220 cm in front of the hero (normal torch), free camera over the hero's shoulder; also with the
# torch snuffed, plus a helmet close-up. Logs any Eye* parts left on the zombie. ARGS: prefix [x y yaw [fov head_z]] (hero spot, default -450 -450 45; close-up fov 16, aimed 55 cm above the zombie's centre, camera 80 cm to the hero's right) [side]. Photos land in Saved/Screenshots/WindowsEditor.
import pt, importlib; importlib.reload(pt)
V=unreal.Vector; ML=unreal.MathLibrary
def scenario(T):
    yield 1.5; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True); pt.setp(tc,'Fuel',1.0)
    zs=T.all(G+'/AI/BP_Zombie_Shambler')
    for z in zs: z.call_method('SetDormant',(True,))
    z=zs[0]; z.set_actor_hidden_in_game(False)   # dormant hides a zombie: keep its brain off but show it
    T.log('eye parts on zombie: %s'%[c.get_name() for c in z.get_components_by_class(unreal.SceneComponent) if c.get_name().startswith('Eye')])
    NUM=[a for a in ARGS[1:] if a!='nohero']
    X,Y,YAW=(float(v) for v in NUM[0:3]) if len(NUM)>2 else (-450,-450,45); ZOOM=float(NUM[3]) if len(NUM)>3 else 16.0; FACE=float(NUM[4]) if len(NUM)>4 else 55.0; SIDE=float(NUM[5]) if len(NUM)>5 else 80.0; T.tp(X,Y,YAW); yield 0.5
    hp=h.get_actor_location(); f=h.get_actor_forward_vector(); r=h.get_actor_right_vector()
    z.set_actor_location(V(hp.x+f.x*220,hp.y+f.y*220,hp.z),False,True); z.set_actor_rotation(unreal.Rotator(roll=0,pitch=0,yaw=YAW+180),True)
    w=T.world(); gs=unreal.get_default_object(unreal.GameplayStatics); tr=unreal.Transform(location=hp)
    cam=gs.call_method('BeginDeferredActorSpawnFromClass',(w,unreal.CameraActor.static_class(),tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None)); gs.call_method('FinishSpawningActor',(cam,tr))
    cam.camera_component.set_editor_property('constrain_aspect_ratio',False); cam.camera_component.set_editor_property('field_of_view',40.0); T.pc().set_view_target_with_blend(cam,0.0)
    head=z.get_actor_location()+V(0,0,60); p=hp-f*180+r*60+V(0,0,90); cam.set_actor_location_and_rotation(p,ML.find_look_at_rotation(p,head-V(0,0,30)),False,True)
    if 'nohero' in ARGS: h.set_actor_hidden_in_game(True)
    yield 2.5; T.log('zombie hidden=%s; ' % z.get_editor_property('hidden') + 'hero %s zombie %s cam %s'%tuple([round(v) for v in a.to_tuple()] for a in (h.get_actor_location(),z.get_actor_location(),cam.get_actor_location()))); T.shot(ARGS[0]+'_lit'); yield 1.0
    # helmet close-up from the hero's side, a little above eye level, still lit by the hero's torch
    hh=z.get_actor_location()+V(0,0,FACE); q=hp+r*SIDE+V(0,0,85); cam.camera_component.set_editor_property('field_of_view',ZOOM)
    cam.set_actor_location_and_rotation(q,ML.find_look_at_rotation(q,hh),False,True); yield 2.0; T.shot(ARGS[0]+'_helmet'); yield 1.0
    cam.camera_component.set_editor_property('field_of_view',40.0); cam.set_actor_location_and_rotation(p,ML.find_look_at_rotation(p,head-V(0,0,30)),False,True); yield 0.5
    tc.call_method('ToggleSnuff'); yield 2.5; T.shot(ARGS[0]+'_dark'); yield 1.0; tc.call_method('ToggleSnuff')
pt.start(scenario)
