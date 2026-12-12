# Task 1 end to end through the real inputs. Start from a new game (delete Saved/SaveGames/CastleSlot.sav).
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield .2
    g=lambda o,p:o.get_editor_property(p); GSt=unreal.GameplayStatics; U=G+'/Player/BPC_HeroUI'
    def ctx(): h=T.hero(); return h,T.comp(h,U),T.comp(h,G+'/Player/BPC_Interaction'),T.comp(h,G+'/Player/Torch/BPC_TorchController'),T.gm()
    h,ui,ic,tc,gm=ctx(); zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler')}; doors={d.get_actor_label():d for d in T.all(G+'/Interact/BP_Door')}; items={d.get_actor_label():d for d in T.all(G+'/Interact/BP_TaskItem')}
    def tap(n): T.hold(n); yield .12; T.release(n); yield .25
    st=lambda: 'task=%d stage=%d threat=%d items=%s burn=%.5f fuel=%.2f saves=%d locked=%s present=%s'%(g(gm,'TaskIndex'),g(gm,'TaskStage'),g(gm,'ThreatLevel'),g(ic,'CarriedItems'),g(tc,'BurnRate'),g(tc,'Fuel'),g(gm,'SavesMade'),[k for k,d in doors.items() if g(d,'Locked')],[k for k,d in items.items() if g(d,'Enabled')])
    T.log('start '+st()); yield from tap('IA_Scroll'); T.log('scroll before a task opens: %s'%g(ui,'ScrollOpen'))
    yield 2.2; T.log('king calls: "%s"'%g(ui,'LastLine')); yield 3
    T.tp(-70,-1690,-82); yield .6; T.log('focus=%s'%(g(ic,'HasFocus') and g(ic,'Focus').get_actor_label())); T.shot('p6_king'); yield .4; yield from tap('IA_Interact'); yield .8; T.log('king: "%s" talking=%s'%(g(ui,'LastLine'),g(ui,'Speaking'))); T.shot('p6_talk'); yield .5
    yield from tap('IA_Interact'); T.log('skip -> "%s"'%g(ui,'LastLine')); t=0
    while g(ui,'Speaking') and t<30: yield .25; t+=.25
    T.log('speech ended by itself after %.0fs; '%t+st())
    yield from tap('IA_Interact'); T.log('asked again: "%s"'%g(ui,'LastLine')); 
    while g(ui,'Speaking'): yield from tap('IA_Interact')
    yield from tap('IA_Scroll'); yield .4; T.log('scroll open=%s'%g(ui,'ScrollOpen')); T.shot('p6_scroll'); yield .5; yield from tap('IA_Scroll'); T.log('scroll open=%s'%g(ui,'ScrollOpen'))
    T.tp(-1600,-330,90); yield .6; T.log('kitchen focus=%s'%(g(ic,'HasFocus') and g(ic,'Focus').get_actor_label())); T.shot('p6_goose'); yield .4; yield from tap('IA_Interact'); yield .4; T.log('picked: '+st()+' kitchen zombie state=%d'%g(zs['Shambler_Kitchen'],'AIState'))
    T.tp(0,-1200,-90); yield 2.6; T.log('king notices: "%s"'%g(ui,'LastLine')); 
    while g(ui,'Speaking'): yield .2
    b=g(tc,'BurnRate'); T.tp(-70,-1690,-82); yield .6; yield from tap('IA_Interact'); yield .3; T.log('hand-in: "%s"'%g(ui,'LastLine')); T.log(st()); T.log('zombies awake: %s'%[k for k,z in zs.items() if not g(z,'Dormant')])
    while g(ui,'Speaking'): yield from tap('IA_Interact')
    yield from tap('IA_Interact'); yield .3; T.log('next: "%s" '%g(ui,'LastLine')+st())
    while g(ui,'Speaking'): yield from tap('IA_Interact')
    # save really holds it
    T.real=True; yield 0; T.comp(h,G+'/Player/BPC_HeroHealth').call_method('Respawn'); yield 5; h,ui,ic,tc,gm=ctx(); doors={d.get_actor_label():d for d in T.all(G+'/Interact/BP_Door')}; items={d.get_actor_label():d for d in T.all(G+'/Interact/BP_TaskItem')}; T.log('reloaded '+st())
pt.start(scenario)
