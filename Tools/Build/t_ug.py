# Photos of the dungeon update from a free camera in PIE. ARGS: prefix [lit] [names...]. Default: lit by a lamp on the camera (shapes read
# better than unlit greybox); 'lit' = only the level's own lights. Output Saved/Screenshots/WindowsEditor/<prefix>_<name>.png
import pt, importlib; importlib.reload(pt)
P=ARGS[0] if ARGS else 'ug'; LIT='lit' in ARGS
S=[(1000,-1000,-600,1300,-1000,-800,'towerbottom_e'),(1000,-1000,-600,700,-1200,-800,'towerbottom_w'),(1000,-1000,-450,1000,-1000,-800,'stairfoot_down'),
   (550,-1200,-650,-600,-1500,-750,'dungeon'),(0,-1100,-600,0,-2100,-780,'cells'),(-450,-1700,-650,450,-2100,-750,'cells_side'),(700,-1200,-650,1000,-1100,-700,'tunnel'),
   (300,200,250,1000,-1000,300,'tower_yard'),(1000,-1000,100,1000,-1000,-600,'stairwell'),(-500,-800,950,800,-800,850,'gallery'),(-200,-1300,950,-400,-1000,850,'throne_door'),
   (2600,-3200,-300,500,-1500,-500,'outside_under'),(-1500,-500,-500,600,-1600,-600,'outside_w'),(0,0,2500,1000,-1000,-800,'top'),
   (850,-850,950,1000,-1000,700,'tower_top_landing'),(820,-820,150,1000,-1000,0,'tower_ground')]
EXTRA=[]
for x in ARGS[1:]:
    if x.startswith('@'):   # @name:x,y,z,tx,ty,tz
        n,c=x[1:].split(':'); v=[float(q) for q in c.split(',')]; EXTRA.append((*v,n))
def scenario(T):
    yield 1.5; w=T.world(); V=unreal.Vector
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    gs=unreal.get_default_object(unreal.GameplayStatics); tr=unreal.Transform(location=V(0,0,300)); a=gs.call_method('BeginDeferredActorSpawnFromClass',(w,unreal.CameraActor.static_class(),tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None)); gs.call_method('FinishSpawningActor',(a,tr))
    a.camera_component.set_editor_property('constrain_aspect_ratio',False); a.camera_component.set_editor_property('field_of_view',95.0); T.pc().set_view_target_with_blend(a,0.0)
    lamp=None
    if not LIT:
        lamp=gs.call_method('BeginDeferredActorSpawnFromClass',(w,unreal.PointLight.static_class(),tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None)); gs.call_method('FinishSpawningActor',(lamp,tr))
        c=lamp.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity_units(unreal.LightUnits.LUMENS); c.set_intensity(3000.0); c.set_attenuation_radius(4000.0); c.set_cast_shadows(True)
        T.cmd('showflag.fog 0'); T.cmd('showflag.volumetricfog 0')
    only=[x for x in ARGS[1:] if x!='lit' and not x.startswith('@')]
    for s in S+EXTRA:
        if (only or EXTRA) and s[6] not in only and s not in EXTRA: continue
        L=V(*s[:3]); a.set_actor_location_and_rotation(L,unreal.MathLibrary.find_look_at_rotation(L,V(*s[3:6])),False,True)
        if lamp: lamp.set_actor_location(L+V(0,0,40),False,True)
        yield 1.2; T.shot('%s_%s'%(P,s[6])); yield .6
    T.cmd('showflag.fog 1'); T.cmd('showflag.volumetricfog 1'); yield .3
pt.start(scenario)
