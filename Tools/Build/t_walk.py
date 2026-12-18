# Greybox walk-through with real inputs: throne room, courtyard, kitchen, chapel, cellar stairs, cellar and back. Then a zombie climbs out of the cellar.
import pt, importlib, math; importlib.reload(pt)
def scenario(T):
    yield 1; g=lambda o,p:o.get_editor_property(p); now=lambda: unreal.GameplayStatics.get_time_seconds(T.world())
    h=T.hero(); ic=T.comp(h,G+'/Player/BPC_Interaction'); pt.setp(T.comp(h,G+'/Player/BPC_HeroHealth'),'Invincible',True); zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler')}; doors={g(d,'DoorId'):d for d in T.all(G+'/Interact/BP_Door')}; stuck=[0]
    for z in zs.values(): z.call_method('SetDormant',(True,))
    for k in ('Chapel','Cellar'): T.gm().call_method('UnlockDoor',(k,))
    P=lambda: tuple(round(v) for v in h.get_actor_location().to_tuple())
    def face(x,y,pitch=-8):
        p=h.get_actor_location(); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=math.degrees(math.atan2(y-p.y,x-p.x)))); return math.hypot(x-p.x,y-p.y)
    def go(x,y,run=True,near=30,pitch=-8):
        last=h.get_actor_location(); lt=now(); T.hold('IA_Move',(0,1,0))
        if run: T.hold('IA_Run')
        while face(x,y,pitch)>near:
            yield .03
            if now()-lt>1.2:
                p=h.get_actor_location()
                if (p-last).length()<12: stuck[0]+=1; T.log('  STUCK at %s heading (%d,%d)'%(P(),x,y)); break
                last=p; lt=now()
        T.release('IA_Move'); T.release('IA_Run')
    def leg(n,pts,run=True):
        for x,y in pts: yield from go(x,y,run)
        T.log('%s at %s'%(n,P()))
    def door(k,x,y):
        if g(doors[k],'IsOpen'): return
        face(x,y); yield .4; T.hold('IA_Interact'); yield .12; T.release('IA_Interact'); yield 1.0; T.log('door %s open=%s from %s'%(k,g(doors[k],'IsOpen'),P()))
    def snap(n,x,y,pitch=-5): face(x,y,pitch); yield 1.6; T.shot('g2_'+n); yield .6
    T.log('start %s'%(P(),))
    yield from leg('throne aisle',[(-250,-1100),(0,-1130)]); yield from snap('throne',0,-2000,5); yield from leg('over table and step to dais',[(0,-1300),(0,-1600),(0,-1780)]); yield from leg('back by the side',[(-200,-1800),(-250,-1600),(-250,-1100),(0,-1080)])
    yield from door('Throne',0,-1000); yield from leg('courtyard N',[(0,-880),(0,-700)]); yield from snap('yard',0,900,8)
    yield from leg('kitchen door',[(-400,-100),(-860,0)]); yield from door('Kitchen',-1000,0); yield from leg('kitchen in',[(-1160,0)]); yield from snap('kitchen',-2100,0)
    yield from leg('kitchen loop',[(-1330,150),(-1330,440),(-1850,400),(-1850,-400),(-1330,-330),(-1160,0)]); yield from leg('out',[(-850,0)])
    yield from leg('chapel door',[(0,-100),(860,0)]); yield from door('Chapel',1000,0); yield from leg('chapel in',[(1110,0)]); yield from snap('chapel',2100,0,5)
    yield from leg('chapel aisle',[(1750,0),(1750,430),(1940,200),(1940,-200),(1750,-430),(1750,0),(1110,0),(850,0)])
    yield from leg('stair top',[(0,250),(0,480)]); yield from snap('stairs_top',0,900,-25)
    zt=[]; last=now()
    for y in range(560,921,30): yield from go(0,y,False,12); zt.append((y,P()[2]))
    T.log('going down (y, capsule z): %s'%zt); yield from door('Cellar',0,1000); yield from leg('cellar in',[(0,1170)]); yield from snap('cellar',0,2100)
    yield from leg('cellar loop',[(-270,1300),(-270,1780),(0,1900),(380,1850),(380,1400),(0,1170)]); yield from leg('through door',[(0,960)]); yield from snap('stairs_up',0,600,20)
    yield from leg('up the stairs',[(0,480)]); yield from leg('stairs left edge down',[(-165,560),(-165,900)]); yield from leg('right edge up',[(165,900),(165,480)])
    yield from leg('home',[(0,200),(0,-860),(0,-1080)]); T.log('walk done, stuck %d times'%stuck[0])
    T.tp(0,200,90); pt.setp(h,'InSafeZone',True); z=zs['Shambler_Cellar']; z.call_method('SetDormant',(False,)); yield 1; c=z.get_controller(); c.get_component_by_class(unreal.StateTreeAIComponent).stop_logic('test')
    for goal in ((0,300,0),(0,1700,-290)):
        r=c.move_to_location(unreal.Vector(*goal),40,True,True,False,True,None,True); T.log('zombie to %s: %s'%(goal,r)); tr=[]
        for i in range(60):
            yield 1; p=z.get_actor_location(); tr.append(tuple(round(v) for v in p.to_tuple()))
            if (p-unreal.Vector(*goal)).length()<140: break
        T.log('  path %s'%(tr[::4]+tr[-1:]))
pt.start(scenario)
