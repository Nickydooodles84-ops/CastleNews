# OUT OF DATE since g25_health (2026-12-18): health is 100 points, a bite 20, wound at 40, no 45 s self-heal. This test still expects
# death after two TakeHit calls and the RecoverSeconds self-heal; see t_health for the current checks.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2
    g=lambda o,p:o.get_editor_property(p); GSt=unreal.GameplayStatics
    def ctx():
        h=T.hero(); return h,T.comp(h,G+'/Player/BPC_HeroHealth'),T.comp(h,G+'/Player/BPC_Interaction'),T.comp(h,G+'/Player/BPC_HeroMovement'),T.comp(h,G+'/Player/Torch/BPC_TorchController'),T.gm()
    h,hp,ic,mv,tc,gm=ctx(); gi=GSt.get_game_instance(T.world()); T.log('gm=%s gi=%s saves=%d safe=%s hero=%s'%(gm.get_class().get_name(),gi.get_class().get_name(),g(gm,'SavesMade'),g(h,'InSafeZone'),h.get_actor_location().to_tuple()))
    zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler')}; T.log('dormant %s'%{k:g(z,'Dormant') for k,z in zs.items()})
    pp=h.get_component_by_class(unreal.PostProcessComponent); z=zs['Shambler_Courtyard']
    def speed(sec):
        T.hold('IA_Move',(0,1,0)); yield .6; p=h.get_actor_location(); t=GSt.get_time_seconds(T.world()); yield sec; d=(h.get_actor_location()-p).length(); T.sp=d/(GSt.get_time_seconds(T.world())-t); T.release('IA_Move'); yield .3
    # real zombie hit in the courtyard
    T.tp(0,-100,90); yield .3; T.log('out of safe zone: %s'%(not g(h,'InSafeZone'))); yield from speed(1.5); T.log('healthy walk %.0f'%T.sp)
    T.tp(0,0,0); z.set_actor_location_and_rotation(unreal.Vector(100,0,92),unreal.Rotator(0,0,180),False,True); t=0
    while g(hp,'Hits')==0 and t<15: yield .1; t+=.1
    T.log('zombie hit after %.1fs hits=%d'%(t,g(hp,'Hits')))
    for o in zs.values(): o.call_method('SetDormant',(True,))
    yield 1.5; T.tp(0,-100,90); yield from speed(3); T.log('limp %.0f edge=%.2f breath=%s'%(T.sp,g(pp,'blend_weight'),[c.is_playing() for c in h.get_components_by_class(unreal.AudioComponent) if c.get_name()=='HurtBreath'])); T.shot('p5_hurt'); yield .5
    pt.setp(hp,'RecoverSeconds',3.0); hp.call_method('Wound'); yield 5; T.log('recovered after quiet: hits=%d edge=%.2f mult=%.2f'%(g(hp,'Hits'),g(pp,'blend_weight'),g(mv,'SpeedMult')))
    # checkpoint heals and saves
    pt.setp(hp,'RecoverSeconds',45.0); yield 1; hp.call_method('TakeHit'); gm.call_method('UnlockDoor',('Chapel',)); ic.call_method('AddItem',('Goose',)); pt.setp(tc,'Fuel',.6); pt.setp(gm,'TaskIndex',1); pt.setp(gm,'ThreatLevel',1); s=g(gm,'SavesMade')
    T.tp(-1160,0,180); yield 1; T.log('kitchen checkpoint: hits=%d saves +%d'%(g(hp,'Hits'),g(gm,'SavesMade')-s)); T.shot('p5_checkpoint'); yield .5
    # change things after the checkpoint, then die
    ic.call_method('AddItem',('Candle',)); gm.call_method('UnlockDoor',('Cellar',)); T.tp(-1500,-400,0); yield 1.5; hp.call_method('TakeHit'); yield 1.5; hp.call_method('TakeHit'); yield .7; T.log('down=%s'%g(h,'IsDown')); T.shot('p5_down'); yield .5
    T.real=True; yield 0; yield 5
    def report(tag):
        h,hp,ic,mv,tc,gm=ctx(); d={x.get_actor_label():g(x,'Locked') for x in T.all(G+'/Interact/BP_Door')}; it={x.get_actor_label():g(x,'Enabled') for x in T.all(G+'/Interact/BP_TaskItem')}
        T.log('%s: hero=%s yaw=%.0f hits=%d down=%s items=%s fuel=%.2f task=%d threat=%d loaded=%s locked=%s present=%s'%(tag,tuple(round(v) for v in h.get_actor_location().to_tuple()),h.get_actor_rotation().yaw,g(hp,'Hits'),g(h,'IsDown'),g(ic,'CarriedItems'),g(tc,'Fuel'),g(gm,'TaskIndex'),g(gm,'ThreatLevel'),g(gm,'Loaded'),d,it))
        T.log('  zombies dormant %s'%{x.get_actor_label():g(x,'Dormant') for x in T.all(G+'/AI/BP_Zombie_Shambler')})
    report('respawned'); T.shot('p5_respawn'); h=T.hero(); p=h.get_actor_location(); T.hold('IA_Move',(0,1,0)); yield 1; T.held.clear(); T.log('can move after respawn: %.0f'%(h.get_actor_location()-p).length())
pt.start(scenario)
