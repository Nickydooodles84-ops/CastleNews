# Route test with real inputs: courtyard -> NE stair tower -> down the spiral -> tunnel -> dungeon (loop, cells) -> back up the spiral past the
# yard to the gallery landing -> gallery -> throne room door. Logs STUCK spots and the hero's height on the stairs; photos <prefix>_*.
# Zombies stay dormant during the walk (the walk is about the geometry); the dungeon zombies are counted and located first. ARGS: prefix [lamp]
import pt, importlib, math; importlib.reload(pt)
P_=ARGS[0] if ARGS else 'dg'; C=(1000.0,-1000.0)
def scenario(T):
    yield 1.5; g=lambda o,p:o.get_editor_property(p); now=lambda: unreal.GameplayStatics.get_time_seconds(T.world())
    h=T.hero(); pt.setp(T.comp(h,G+'/Player/BPC_HeroHealth'),'Invincible',True); doors={g(d,'DoorId'):d for d in T.all(G+'/Interact/BP_Door')}; stuck=[]; blocked=[]
    zs=T.all(G+'/AI/BP_Zombie_Shambler'); dz=[z for z in zs if z.get_actor_location().z<-500]
    T.log('zombies %d, in the dungeon %d at %s'%(len(zs),len(dz),[tuple(round(v) for v in z.get_actor_location().to_tuple()) for z in dz]))
    T.log('dungeon leash %s shuffle %s'%([round(g(z,'LeashRadius')) for z in dz],[round(g(z,'ShuffleRadius')) for z in dz]))
    for z in zs: z.call_method('SetDormant',(True,))
    P=lambda: tuple(round(v) for v in h.get_actor_location().to_tuple())
    def face(x,y,pitch=-8):
        p=h.get_actor_location(); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=math.degrees(math.atan2(y-p.y,x-p.x)))); return math.hypot(x-p.x,y-p.y)
    def go(x,y,run=False,near=30,pitch=-8,lim=12):
        last=h.get_actor_location(); lt=now(); t0=now(); T.hold('IA_Move',(0,1,0))
        if run: T.hold('IA_Run')
        while face(x,y,pitch)>near:
            yield .03
            if now()-lt>1.2:
                p=h.get_actor_location()
                if (p-last).length()<12: stuck.append(P()); T.log('  STUCK at %s heading (%d,%d)'%(P(),x,y)); break
                last=p; lt=now()
            if now()-t0>lim: T.log('  slow leg to (%d,%d) at %s'%(x,y,P())); break
        T.release('IA_Move'); T.release('IA_Run')
    def leg(n,pts,run=False):
        for x,y in pts: yield from go(x,y,run)
        T.log('%s at %s'%(n,P()))
    def spiral(a0,a1,r=150,step=10):
        """walk the stair at radius r from angle a0 to a1 (degrees, either direction), logging height every 90 degrees"""
        s=1 if a1>a0 else -1; zt=[]; run=0
        for a in range(a0,a1+s,s*step):
            n=len(stuck); yield from go(C[0]+r*math.cos(math.radians(a)),C[1]+r*math.sin(math.radians(a)),near=25)
            run=run+1 if len(stuck)>n else 0
            if (a-a0)%90==0: zt.append((a,P()[2]))
            if run>=3: T.log('  BLOCKED on the stair at %s, heading for angle %d'%(P(),a)); blocked.append(P()); break
        T.log('  spiral %d->%d heights %s'%(a0,a1,zt))
    def door(k,x,y):
        if g(doors[k],'IsOpen'): return
        face(x,y); yield .4; T.hold('IA_Interact'); yield .12; T.release('IA_Interact'); yield 1.0; T.log('door %s open=%s from %s'%(k,g(doors[k],'IsOpen'),P()))
    tc=T.comp(h,G+'/Player/Torch/BPC_TorchController')
    def snap(n,x,y,pitch=-5):
        T.log('  photo %s: torch fuel %.2f lights %s'%(n,g(tc,'Fuel'),[(c.get_name(),round(c.intensity),c.is_visible()) for c in h.get_components_by_class(unreal.PointLightComponent)])); pt.setp(tc,'Fuel',1.0)
        face(x,y,pitch); yield 1.8; T.shot('%s_%s'%(P_,n)); yield .6
    T.tp(400,-300,-45); yield 1; T.log('start %s'%(P(),))
    yield from leg('to the tower door',[(450,-450),(470,-760),(690,-830)]); yield from snap('tower_door',1000,-1000)
    yield from leg('into the tower',[(800,-880),(1000-130,-1000+60)])          # ground floor inside, a155
    yield from spiral(170,590)                                                  # lower flight: 0 at a190 down to -800 one turn later
    if P()[2]>-300:
        a=math.radians(310); T.log('teleport past the block to the a310 step (-250)'); T.tp(C[0]+150*math.cos(a),C[1]+150*math.sin(a),40,-150); yield .8
        yield from spiral(310,590)
    yield from snap('stair_bottom_up',1000,-1000,55); yield from snap('stair_bottom',700,-1200,-10)
    yield from leg('bottom door and tunnel',[(760,-1180),(620,-1200)]); yield from snap('tunnel',0,-1250,-5)
    yield from leg('dungeon',[(300,-1250),(0,-1400)]); yield from snap('dungeon',-500,-1700,-8); yield from snap('cells',0,-2200,-5)
    yield from leg('dungeon loop',[(-450,-1150),(-450,-1700),(0,-1720),(450,-1700),(450,-1300),(300,-1220)])
    yield from leg('back to the stair',[(620,-1200),(760,-1180),(1000+150*math.cos(math.radians(220)),-1000+150*math.sin(math.radians(220)))])
    yield from spiral(580,190)                                                  # up the lower flight to the ground floor
    if P()[2]<0:
        a=math.radians(150); T.log('teleport to the ground floor'); T.tp(C[0]+150*math.cos(a),C[1]+150*math.sin(a),-90,100); yield .8
    yield from leg('ground floor',[(1000+150*math.cos(math.radians(150)),-1000+150*math.sin(math.radians(150)))])
    yield from spiral(130,-180)                                                 # upper flight: 0 at a120 up to the 800 landing at a170 (= -190)
    yield from snap('landing',600,-800,-5)
    yield from leg('gallery',[(640,-800),(0,-800),(-380,-850)]); yield from door('Throne',-400,-1000); yield from leg('throne room',[(-400,-1150),(-300,-1300)])
    T.log('walk done, stuck %d times, blocked at %s'%(len(stuck),blocked))
pt.start(scenario)
