# Route test with real inputs, the other way from t_dungeon's climb: throne room -> gallery door -> gallery -> NE stair tower landing (z 800)
# -> down the upper spiral flight -> courtyard door (z 0) -> courtyard. Logs STUCK/BLOCKED spots and heights. Zombies dormant.
# Uses t_dungeon's walking helpers (copied). Touches checkpoints: back up and restore CastleSlot.sav.
import pt, importlib, math; importlib.reload(pt)
G = '/Game/CastleNews'; C = (1000.0, -1000.0)
def scenario(T):
    yield 1.5; g=lambda o,p:o.get_editor_property(p); now=lambda: unreal.GameplayStatics.get_time_seconds(T.world())
    h=T.hero(); pt.setp(T.comp(h,G+'/Player/BPC_HeroHealth'),'Invincible',True); doors={g(d,'DoorId'):d for d in T.all(G+'/Interact/BP_Door')}; stuck=[]; blocked=[]
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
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
    T.tp(-300, -1300, 90, 900); yield 1; T.log('start in the throne room %s' % (P(),))
    yield from leg('to the gallery door', [(-400, -1150)]); yield from door('Throne', -400, -1000)
    yield from leg('gallery', [(-380, -850), (0, -800), (640, -800)])
    yield from leg('tower landing', [(1000 + 150 * math.cos(math.radians(170)), -1000 + 150 * math.sin(math.radians(170)))])
    yield from spiral(-180, 130)                                                # upper flight down: 800 landing at a170 (= -190) to 0 at a120
    yield from leg('ground floor', [(1000 + 150 * math.cos(math.radians(150)), -1000 + 150 * math.sin(math.radians(150)))])
    yield from leg('out the courtyard door', [(800, -880), (690, -830)])
    yield from leg('courtyard', [(470, -760), (450, -450), (400, -300)])
    T.log('walk done at %s (z %d), stuck %d times, blocked at %s' % (P(), P()[2], len(stuck), blocked))
pt.start(scenario)
