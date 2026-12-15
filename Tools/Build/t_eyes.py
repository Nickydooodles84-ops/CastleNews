# Zombie eye glow close-ups: free camera in front of and beside three awake zombies, lit photos. ARGS: photo prefix [front distance] [side distance].
import pt, importlib; importlib.reload(pt)
PRE=ARGS[0] if ARGS else 'eye'; FD=float(ARGS[1]) if len(ARGS)>1 else 90.0; SD=float(ARGS[2]) if len(ARGS)>2 else 130.0
V=unreal.Vector; ML=unreal.MathLibrary
def scenario(T):
    yield 1.5; h=T.hero(); pt.setp(h,'InSafeZone',True); h.set_actor_hidden_in_game(True); zs=T.all(G+'/AI/BP_Zombie_Shambler')
    for z in zs: z.call_method('SetDormant',(False,))
    w=T.world(); gs=unreal.get_default_object(unreal.GameplayStatics); tr=unreal.Transform(location=V(0,0,300))
    cam=gs.call_method('BeginDeferredActorSpawnFromClass',(w,unreal.CameraActor.static_class(),tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None)); gs.call_method('FinishSpawningActor',(cam,tr))
    cam.camera_component.set_editor_property('constrain_aspect_ratio',False); cam.camera_component.set_editor_property('field_of_view',50.0); T.pc().set_view_target_with_blend(cam,0.0)
    yield 2.0
    if 'scan' in ARGS:   # one zombie held still: move glow + wisps 0..9 cm forward along the eye bone (+Y) and photograph each step
        z=zs[0]; z.get_component_by_class(unreal.CharacterMovementComponent).set_editor_property('max_walk_speed',0.0); cs=[c for c in z.get_components_by_class(unreal.SceneComponent) if c.get_name()[:7] in ('EyeGlow','EyeWisp')]
        for d,u,s in [tuple(map(int,(a[1:]+"_0").split("_")[:3])) for a in ARGS if a[:1]=="p"] or ((0,0,0),(3,0,0),(6,0,0),(9,0,0)):
            for c in cs: c.set_relative_location(V(s if c.get_name().endswith("L") else -s,d,u),False,True)
            yield 1.0
            for view,ang in (('front',0),('three',40)):
                e=(cs[0].get_world_location()+cs[-1].get_world_location())*0.5; f=z.get_actor_forward_vector().rotate_angle_axis(ang,V(0,0,1))
                p=e+f*60+V(0,0,4); cam.set_actor_location_and_rotation(p,ML.find_look_at_rotation(p,e),False,True); yield 0.2; T.shot("%s_d%d_u%d_s%d_%s"%(PRE,d,u,s,view)); yield 0.6
        return
    for k,z in enumerate(zs[:3]):
        fx=[c for c in z.get_components_by_class(unreal.NiagaraComponent) if c.get_name().startswith('EyeWisp')]
        lt=next(c for c in z.get_components_by_class(unreal.PointLightComponent) if c.get_name()=='EyeLight')
        T.log('zombie %d: fx %s active %s, light %.1f lm'%(k,[c.get_name() for c in fx],[c.is_active() for c in fx],lt.intensity))
        for view,d,side in (('front',FD,0),('side',SD,1)):
            for i in range(3):
                e=(fx[0].get_world_location()+fx[1].get_world_location())*0.5; f=z.get_actor_forward_vector(); r=z.get_actor_right_vector()
                p=e+(r*d if side else f*d)+V(0,0,6); cam.set_actor_location_and_rotation(p,ML.find_look_at_rotation(p,e),False,True); yield 0.03
            T.shot('%s_%d_%s'%(PRE,k,view)); yield 0.8
    T.pc().set_view_target_with_blend(h,0.0); h.set_actor_hidden_in_game(False); cam.destroy_actor()
pt.start(scenario)
