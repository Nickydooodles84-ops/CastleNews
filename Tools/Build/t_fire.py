# Torch life in PIE: drain per strength, warning, going out, and relighting at every fireplace with the real Interact input. ARGS: photo prefix.
import pt, importlib, math; importlib.reload(pt)
PRE=ARGS[0] if ARGS else ''
STAND={'Fire_Throne_00':(-330,-1250),'Fire_Throne_01':(-450,-1530),'Fire_Throne_10':(330,-1250),'Fire_Throne_11':(450,-1530),'Fire_Kitchen':(-1930,160),'Fire_Chapel':(1820,450),'Fire_Cellar':(-370,1840)}
def scenario(T):
    yield 2
    h=T.hero(); g=lambda o,p:o.get_editor_property(p); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); ic=T.comp(h,G+'/Player/BPC_Interaction'); ui=T.comp(h,G+'/Player/BPC_HeroUI'); L=g(tc,'Light'); now=lambda: unreal.GameplayStatics.get_time_seconds(T.world())
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    msg=lambda: str(g(g(ui,'PromptW'),'MsgText').get_text()); st=lambda: int(g(tc,'TorchState').value)
    def tap(n,s=.12): T.hold(n); yield s; T.release(n); yield .4
    def drain(n,sec=8):
        f=g(tc,'Fuel'); t=now(); yield sec; r=(f-g(tc,'Fuel'))/(now()-t); T.log('%-9s state=%d %.5f/s = %s from full; light %.0f lm radius %.0f'%(n,st(),r,'%.0f s'%(1/r) if r>1e-7 else 'never',L.intensity,L.attenuation_radius))
    T.log('start fuel %.3f rate %.5f'%(g(tc,'Fuel'),g(tc,'BurnRate')))
    yield from drain('normal'); T.hold('IA_TorchRaise'); yield .5; yield from drain('raised'); T.release('IA_TorchRaise'); yield .5
    yield from tap('IA_TorchLower'); yield from drain('lowered'); yield from tap('IA_TorchLower'); yield from tap('IA_TorchSnuff',1.2); yield from drain('snuffed',4); yield from tap('IA_TorchSnuff',1.2); T.log('relit by F: state=%d'%st())
    for f in (1.0,.75,.5,.25,.05): pt.setp(tc,'Fuel',f); yield 1.2; v=[L.intensity]; yield .1; v.append(L.intensity); T.log('life %3d%%: light %.0f lm radius %.0f msg "%s"'%(f*100,sum(v)/2,L.attenuation_radius,msg()))
    pt.setp(tc,'Fuel',.01); t=now()
    while st()!=3 and now()-t<15: yield .1
    yield .8; T.log('burnt out after %.1f s: state=%d fuel=%.3f visible=%s msg "%s"'%(now()-t,st(),g(tc,'Fuel'),L.is_visible(),msg()))
    yield 4.5; T.log('message cleared: "%s"'%msg()); yield from tap('IA_TorchSnuff',1.2); T.log('F when empty: state=%d msg "%s"'%(st(),msg())); T.hold('IA_TorchRaise'); yield .6; T.log('raise when empty: state=%d'%st()); T.release('IA_TorchRaise'); yield .3
    fires={a.get_actor_label():a for a in T.all(G+'/Interact/BP_Fireplace')}; T.log('fireplaces %s'%sorted(fires))
    for n,(x,y) in STAND.items():
        a=fires[n]; p=a.get_component_by_class(unreal.StaticMeshComponent).get_owner().get_actor_location(); yaw=math.degrees(math.atan2(p.y-y,p.x-x)); pt.setp(tc,'Fuel',0.0); yield .3
        T.tp(x,y,yaw,100-(300 if 'Cellar' in n else 0)); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=-8,yaw=yaw)); yield 1.5; foc=g(ic,'Focus').get_actor_label() if g(ic,'HasFocus') else None; s0=st()
        if PRE: T.shot('%s_%s_out'%(PRE,n)); yield .8
        yield from tap('IA_Interact'); yield .6; q=h.get_actor_location(); T.log('%-15s focus=%s state %d->%d fuel=%.3f msg "%s" hero %s'%(n,foc,s0,st(),g(tc,'Fuel'),msg(),tuple(round(v) for v in q.to_tuple()))); 
        if PRE: T.shot('%s_%s_lit'%(PRE,n)); yield .8
        yield .3; T.log('     focus when full: %s'%(g(ic,'Focus').get_actor_label() if g(ic,'HasFocus') else None))
pt.start(scenario)
