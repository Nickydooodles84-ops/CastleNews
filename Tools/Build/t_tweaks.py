# PIE walk after the 17 Dec layout tweaks: the courtyard under the gallery arcade (pillars Gallery_Arcade_*_0 at y -626, x -575/-200/200/600;
# gallery floor above at z 800, y -600..-1000), weaving between the pillars and along under the gallery; then the throne room along its south
# wall under the new window (Throne_Wall12_S_1.001, x -599..-199, z 1200..1600). Logs STUCK spots; photos <prefix>_*. ARGS: prefix
import pt, importlib, math; importlib.reload(pt)
P_=ARGS[0] if ARGS else 'tw'
def scenario(T):
    yield 1.5; g=lambda o,p:o.get_editor_property(p); now=lambda: unreal.GameplayStatics.get_time_seconds(T.world())
    h=T.hero(); pt.setp(T.comp(h,G+'/Player/BPC_HeroHealth'),'Invincible',True); stuck=[]
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    tc=T.comp(h,G+'/Player/Torch/BPC_TorchController')
    P=lambda: tuple(round(v) for v in h.get_actor_location().to_tuple())
    def face(x,y,pitch=-8):
        p=h.get_actor_location(); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=math.degrees(math.atan2(y-p.y,x-p.x)))); return math.hypot(x-p.x,y-p.y)
    def go(x,y,near=30,lim=10):
        last=h.get_actor_location(); lt=now(); t0=now(); T.hold('IA_Move',(0,1,0))
        while face(x,y)>near:
            yield .03
            if now()-lt>1.0:
                p=h.get_actor_location()
                if (p-last).length()<12: stuck.append(P()); T.log('  STUCK at %s heading (%d,%d)'%(P(),x,y)); break
                last=p; lt=now()
            if now()-t0>lim: T.log('  slow leg to (%d,%d) at %s'%(x,y,P())); break
        T.release('IA_Move')
    def leg(n,pts):
        for x,y in pts: yield from go(x,y)
        T.log('%s at %s'%(n,P()))
    def snap(n,x,y,pitch=-5,zz=None):
        pt.setp(tc,'Fuel',1.0); p=h.get_actor_location()
        if zz is not None: pitch=math.degrees(math.atan2(zz-p.z-60,math.hypot(x-p.x,y-p.y)))
        face(x,y,pitch); yield 1.8; T.shot('%s_%s'%(P_,n)); T.log('  photo %s from %s'%(n,P())); yield .6
    # ---- courtyard, under the gallery arcade
    T.tp(-400,-300,-90); yield 1; T.log('start %s'%(P(),))
    yield from snap('arcade_front',0,-800,8)
    yield from leg('weave through the arcade',[(-390,-500),(-390,-800),(0,-800),(0,-500),(400,-500),(400,-800),(-500,-800)])
    yield from leg('along the pillars inside',[(-500,-700),(700,-700)])
    yield from leg('along the pillars outside',[(700,-540),(-500,-540)])
    yield from leg('round the west pillar',[(-660,-540),(-660,-720),(-480,-720)])
    yield from snap('arcade_under',600,-700,-2)
    yield from snap('arcade_west',-575,-624,10)
    # ---- throne room, by the new window
    T.tp(-300,-1400,90,900); yield 1; T.log('throne room %s'%(P(),))
    yield from leg('along the south wall',[(-520,-1080),(-250,-1080),(-150,-1080),(-520,-1100),(-560,-1300)])
    yield from snap('throne_window',-400,-1000,zz=1400)
    T.tp(-300,-1700,90,900); yield .8
    yield from snap('throne_window_far',-400,-1000,zz=1400)
    T.log('walk done, stuck %d times at %s'%(len(stuck),stuck))
pt.start(scenario)
