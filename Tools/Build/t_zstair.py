# PIE: can a zombie path down and up the NE tower's lower spiral flight? One zombie with its StateTree stopped is teleported to the tower ground
# floor and sent with plain AI moves: ground floor -> stair foot, stair foot -> tunnel, tunnel -> ground floor. The others are made dormant.
# Logs where it ends each leg and the navmesh path state.
import pt, importlib, math; importlib.reload(pt)
def scenario(T):
    yield 1.5; now=lambda: unreal.GameplayStatics.get_time_seconds(T.world()); NS=unreal.NavigationSystemV1; V=unreal.Vector
    zs=T.all(G+'/AI/BP_Zombie_Shambler'); z=zs[0]
    for o in zs[1:]: o.call_method('SetDormant',(True,))
    h=T.hero(); h.set_actor_location(V(-300,-1300,900),False,True)      # hero parked in the throne room, out of the way
    c=z.get_controller(); c.set_actor_tick_enabled(False)                  # switch the brain off, keep path following
    for k in c.get_components_by_class(unreal.ActorComponent):
        n=k.get_class().get_name()
        if 'StateTree' in n or 'Brain' in n:
            try: k.stop_logic('stair test')
            except Exception: pass
            k.set_component_tick_enabled(False)
        T.log('  controller comp %s %s tick %s'%(k.get_name(),n,k.is_component_tick_enabled()))
    unreal.SystemLibrary.execute_console_command(T.world(),'')
    z.call_method('SetDormant',(False,))
    P=lambda: tuple(round(v) for v in z.get_actor_location().to_tuple())
    z.set_actor_location(V(1000-130,-1000+60,100),False,True); yield 1.0; T.log('zombie %s at %s, max speed %s'%(z.get_name(),P(),round(z.character_movement.max_walk_speed)))
    for k,v in (('WalkSpeed',120.0),('RunSpeed',120.0),('LeashRadius',99999.0),('HomeLocation',V(870,-940,92))): pt.setp(z,k,v)
    pt.setp(z.character_movement,'max_walk_speed',120.0); yield .2; T.log('speed now %s'%round(z.character_movement.max_walk_speed))
    def leg(n,x,y,zz,lim=25):
        z.set_actor_location(V(870,-940,100),False,True); yield .6
        q=NS.find_path_to_location_synchronously(T.world(),z.get_actor_location(),V(x,y,zz))
        T.log('%s: path valid=%s partial=%s pts %s'%(n,q.is_valid() if q else None,q.is_partial() if q else None,[tuple(round(v) for v in p.to_tuple()) for p in q.path_points] if q else None))
        T.log('  move request %s'%c.move_to_location(V(x,y,zz),30.0,True,True,True,True,None,True)); t0=now(); lo=99999.0; tl=0
        while now()-t0<lim:
            yield .1; p=z.get_actor_location(); lo=min(lo,p.z); s=c.get_move_status()
            if now()-tl>1.0: tl=now(); T.log('    %s v=%d %s'%(P(),z.get_velocity().length(),s))
            if s==unreal.PathFollowingStatus.IDLE: break
        p=P(); T.log('  %s -> move ended at %s after %.1fs, lowest z %d, %d cm from goal'%(n,p,now()-t0,lo,math.hypot(p[0]-x,p[1]-y)))
    yield from leg('to the stair foot',850,-1100,-800)
    yield from leg('to the foot at r150 a230',904,-1115,-800)
    yield from leg('to the foot centre',1000,-1000,-800)
    yield from leg('to the tunnel',650,-1200,-800)
pt.start(scenario)
