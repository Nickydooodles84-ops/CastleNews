# A bot plays Task 1 on foot with real inputs. ARGS: 'sneak' = torch lowered, walk; default = walk out, run home.
import pt, importlib, math; importlib.reload(pt)
def scenario(T):
    yield 1; GSt=unreal.GameplayStatics; g=lambda o,p:o.get_editor_property(p); now=lambda: GSt.get_time_seconds(T.world()); t0=now()
    h=T.hero(); ui=T.comp(h,G+'/Player/BPC_HeroUI'); ic=T.comp(h,G+'/Player/BPC_Interaction'); hp=T.comp(h,G+'/Player/BPC_HeroHealth'); gm=T.gm(); zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler')}; seen=[]
    def tap(n): T.hold(n); yield .12; T.release(n); yield .3
    def face(x,y):
        p=h.get_actor_location(); yaw=math.degrees(math.atan2(y-p.y,x-p.x)); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=-5,yaw=yaw)); return math.hypot(x-p.x,y-p.y)
    def go(x,y,run=False,lim=40,near=35):
        s=now(); last=h.get_actor_location(); lt=now(); T.hold('IA_Move',(0,1,0))
        if run: T.hold('IA_Run')
        while face(x,y)>near:
            yield .05
            for k,z in zs.items():
                if g(z,'AIState')==2 and k not in seen: seen.append(k); T.log('  %.0fs spotted by %s at %s'%(now()-t0,k,tuple(round(v) for v in h.get_actor_location().to_tuple())))
            if now()-lt>2:
                p=h.get_actor_location()
                if (p-last).length()<12: T.log('  STUCK at %s heading (%d,%d)'%(tuple(round(v) for v in p.to_tuple()),x,y)); break
                last=p; lt=now()
            if now()-s>lim: T.log('  slow leg to (%d,%d)'%(x,y)); break
        T.release('IA_Move'); T.release('IA_Run')
    def use(x,y,what):
        face(x,y); yield .35; T.log('  %.0fs focus=%s'%(now()-t0,g(ic,'Focus').get_actor_label() if g(ic,'HasFocus') else None)); yield from tap('IA_Interact')
    yield from go(-200,-1700); yield from go(-235,-1800); yield from use(0,-1913,'king'); 
    while g(gm,'TaskStage')==0: yield from tap('IA_Interact')
    while g(ui,'Speaking'): yield from tap('IA_Interact')
    T.log('%.0fs task taken'%(now()-t0)); yield from go(-200,-1700); yield from go(-200,-1080); yield from go(-30,-1060); yield from use(0,-1000,'door'); yield .8
    yield from go(0,-880); yield from go(-350,-450); yield from go(-820,-10); yield from go(-880,0,near=15); yield from use(-1000,0,'door'); yield .8; yield from go(-1160,0); T.log('%.0fs in kitchen hits=%d'%(now()-t0,g(hp,'Hits')))
    yield from go(-1350,-250); yield from go(-1530,-300,near=20); yield from use(-1600,-190,'goose'); T.log('%.0fs goose=%s hits=%d'%(now()-t0,g(ic,'CarriedItems'),g(hp,'Hits')))
    yield from go(-1350,-250,True); yield from go(-1160,0,True); yield from go(-850,0,True); yield from go(-350,-450,True); yield from go(0,-860,True); yield from go(0,-1070,True)
    T.log('%.0fs back in throne room safe=%s hits=%d down=%s'%(now()-t0,g(h,'InSafeZone'),g(hp,'Hits'),g(h,'IsDown'))); yield from go(-200,-1080); yield from go(-200,-1700); yield from go(-235,-1800)
    while g(ui,'Speaking'): yield .2
    yield from use(0,-1913,'king'); yield .5; T.log('%.0fs "%s" task=%d threat=%d'%(now()-t0,g(ui,'LastLine'),g(gm,'TaskIndex'),g(gm,'ThreatLevel')))
    T.log('spotted by %s; zombies at %s'%(seen,{k:tuple(round(v) for v in z.get_actor_location().to_tuple()[:2]) for k,z in zs.items() if not g(z,'Dormant')}))
pt.start(scenario)
