# Unlit photos from a free camera in PIE, to look for gaps that the dark hides. Output v_*.png
import pt, importlib; importlib.reload(pt)
S=[(-300,-1100,170,0,-2050,120,'v_throne'),(-900,-800,300,500,800,0,'v_yard'),(-350,350,260,60,950,-150,'v_stairs'),(-1100,-450,250,-2000,300,60,'v_kitchen'),(1100,450,300,2100,-200,150,'v_chapel'),(-450,1100,0,300,2050,-250,'v_cellar'),(2600,3200,2600,0,0,300,'v_out'),(-200,1250,-120,30,950,-200,'v_cellardoor'),(120,-1500,160,0,-1800,10,'v_table')]
def scenario(T):
    yield 1.5; w=T.world(); V=unreal.Vector
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    c=unreal.load_asset('/Game/CastleNews/Camera/BP_FixedCamera') and None
    gs=unreal.get_default_object(unreal.GameplayStatics); tr=unreal.Transform(location=V(0,0,300)); a=gs.call_method('BeginDeferredActorSpawnFromClass',(w,unreal.CameraActor.static_class(),tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None)); gs.call_method('FinishSpawningActor',(a,tr))
    a.camera_component.set_editor_property('constrain_aspect_ratio',False); T.pc().set_view_target_with_blend(a,0.0); T.cmd('viewmode unlit')
    for s in S:
        L=V(*s[:3]); a.set_actor_location_and_rotation(L,unreal.MathLibrary.find_look_at_rotation(L,V(*s[3:6])),False,True); yield 1.2; T.shot(s[6]); yield .6
    T.cmd('viewmode lit'); yield .3
pt.start(scenario)
