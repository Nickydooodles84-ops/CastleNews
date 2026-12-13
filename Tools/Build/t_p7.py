# Phase 7 audio/FX behaviour: one zone active per room, right footstep surface, torch loop follows the torch, one-shots fire.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2; g=lambda o,p:o.get_editor_property(p); h=T.hero(); ha=T.comp(h,G+'/Player/BPC_HeroAudio'); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True)
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    au={c.get_name():c for c in h.get_components_by_class(unreal.AudioComponent)}; zs={z.get_actor_label():z for z in T.all(G+'/Core/BP_AmbienceZone')}; tl=au['TorchLoop']
    for z in zs.values(): pt.setp(z,'ShotMin',1.0); pt.setp(z,'ShotMax',1.5)
    def on(): return ['%s(playing=%s)'%(k,z.get_component_by_class(unreal.AudioComponent).is_playing()) for k,z in zs.items() if g(z,'Inside')]
    for n,x,y,yaw in (('courtyard',-400,300,0),('throne',-300,-1200,180),('kitchen',-1300,-300,180),('chapel',1250,0,0),('cellar',-200,1300,0)):
        T.tp(x,y,yaw); yield 2.2; s0=g(ha,'StepsPlayed'); T.hold('IA_Move',(0,1,0)); T.hold('IA_Run'); yield 1.5; T.held.clear(); yield .3
        T.log('%-9s zones=%s surface=%d steps=%d last=%s'%(n,on(),g(ha,'Surface'),g(ha,'StepsPlayed')-s0,g(ha,'LastStep')))
    yield 2; T.log('still playing after leaving: %s'%[k for k,z in zs.items() if z.get_component_by_class(unreal.AudioComponent).is_playing()]); T.log('one-shots %s'%{k:g(z,'ShotsPlayed') for k,z in zs.items()})
    T.log('torch lit=%s loop=%s vol=%.2f'%(g(ha,'TorchLit'),tl.is_playing(),g(tl,'volume_multiplier'))); T.hold('IA_TorchRaise'); yield .8; T.log('raised vol=%.2f'%g(tl,'volume_multiplier')); T.held.clear(); yield .6
    pt.setp(tc,'Fuel',.05); yield .4; T.log('low fuel vol=%.2f'%g(tl,'volume_multiplier')); tc.call_method('ToggleSnuff'); yield .5; T.log('snuffed lit=%s loop=%s'%(g(ha,'TorchLit'),tl.is_playing())); tc.call_method('ToggleSnuff'); yield .5; T.log('relit lit=%s loop=%s'%(g(ha,'TorchLit'),tl.is_playing()))
    T.log('dust active=%s'%[c.is_active() for c in h.get_components_by_class(unreal.NiagaraComponent)])
pt.start(scenario)
