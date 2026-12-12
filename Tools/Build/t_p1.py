import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 0.5
    h=T.hero(); mv=T.comp(h,G+'/Player/BPC_HeroMovement'); cam=h.get_component_by_class(unreal.CameraComponent); arm=h.get_component_by_class(unreal.SpringArmComponent)
    pt.setp(mv,'DebugNoise',True); cm=T.pc().player_camera_manager
    T.log('arm %.0f fov %.0f view=%s'%(arm.target_arm_length,cam.field_of_view,T.pc().get_view_target().get_name()))
    def vel(): v=h.get_velocity(); return (v.x**2+v.y**2)**.5
    for name,act in (('walk',None),('run','IA_Run'),('sneak','IA_Sneak')):
        T.tp(-300,-900 if 0 else 800,-90); yield .4
        if act: T.hold(act)
        T.hold('IA_Move',(0,1,0)); seen=set()
        for i in range(20):
            yield .1
            if i>4: seen.add(round(mv.get_editor_property('LastNoise'),2))
            if i==14: T.shot('p1_'+name)
        T.log('%s speed=%.0f noise=%s'%(name,vel(),sorted(seen))); T.held.clear(); yield .5
        T.log('  stopped speed=%.0f max=%.0f'%(vel(),h.character_movement.max_walk_speed))
    T.hold('IA_Run'); T.hold('IA_Sneak'); yield .3; T.log('run+sneak max=%.0f'%h.character_movement.max_walk_speed); T.held.clear(); yield .3
    pt.setp(mv,'LastNoise',0.0); h.jump(); yield 2; h.stop_jumping(); T.log('land noise=%.2f'%mv.get_editor_property('LastNoise'))
    # camera clipping: spin in doorways/corners, check the line hero->camera and a small sphere at the camera
    bad=0;n=0;mn=999
    for x,y in ((0,-1000),(-1000,0),(1000,0),(0,1000),(-940,940),(940,-940),(-2130,530),(-100,2080),(520,-2100)):
        for yaw in range(0,360,30):
            T.tp(x,y,yaw); yield .12
            c=cm.get_camera_location(); n+=1; a=h.get_actor_location()
            hit=unreal.SystemLibrary.sphere_trace_single(T.world(),c,c+unreal.Vector(0,0,.5),9,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[h],unreal.DrawDebugTrace.NONE,True)
            d=((c.x-a.x)**2+(c.y-a.y)**2)**.5; mn=min(mn,d)
            if hit is not None: bad+=1; T.log('CLIP at %d,%d yaw%d %s'%(x,y,yaw,hit.to_tuple()[9].get_actor_label() if hit.to_tuple()[9] else ''))
    T.log('camera checks=%d clips=%d nearest=%.0f'%(n,bad,mn))
    T.tp(0,-1000,90); yield .6; T.shot('p1_door'); yield .5
    T.tp(0,1500,90); yield .6; T.shot('p1_cellar'); yield .6
pt.start(scenario)
