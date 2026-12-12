# Pose check: freeze a zombie's brain, set state, photograph from front-right and side.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.2
    zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler')}; z=zs['Shambler_Courtyard']; ct=z.get_controller(); ct.get_component_by_class(unreal.StateTreeAIComponent).stop_logic('look')
    for n,o in zs.items():
        if o!=z: o.call_method('SetDormant',(True,))
    unreal.SystemLibrary.clear_timer(ct,'Think') if hasattr(unreal.SystemLibrary,'clear_timer') else None
    pt.setp(T.hero(),'InSafeZone',True); T.cmd('viewmode unlit'); pt.setp(z,'Patrol',None)
    for nm,st in (('unaware',0),('hunting',2)):
        z.call_method('ShowState',(st,))
        for view,(hx,hy,yaw) in {'front':(0,40,180),'side':(-300,-260,90)}.items():
            ct.stop_movement(); z.set_actor_location_and_rotation(unreal.Vector(-300,0,92),unreal.Rotator(0,0,0),False,True); T.tp(hx,hy,yaw); T.pc().set_control_rotation(unreal.Rotator(0,-5,yaw-(22 if view=='front' else 28))); yield 1.6; T.shot('look_%s_%s'%(nm,view)); yield .7
    T.cmd('viewmode lit')
pt.start(scenario)
