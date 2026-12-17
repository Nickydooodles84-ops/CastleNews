# Storm check after g13_weather (SoStylized pack rain and lightning). ARGS: prefix. Photos land in Saved/Screenshots/WindowsEditor:
#   <prefix>_rain      courtyard, torch lit, no flash
#   <prefix>_flash     same view 0.08 s into a forced near lightning (first flicker)
#   <prefix>_room      inside the throne room looking at the far wall (no rain should fall indoors)
#   <prefix>_roomflash inside the throne room during a near flash (only window and door light)
# Then the rain level and muffling per room and the thunder counts.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2; h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True)
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    w=T.all(G+'/Core/BP_Weather'); T.log('weather actors %d'%len(w)); w=w[0]
    au={c.get_name():c for c in w.get_components_by_class(unreal.AudioComponent)}
    rf=w.get_components_by_class(unreal.NiagaraComponent)[0]; fl=w.get_components_by_class(unreal.DirectionalLightComponent)[0]
    w.set_editor_property('ThunderMin',300.0); w.set_editor_property('ThunderMax',400.0)   # no random strikes during the photos
    T.log('near %s far %s | rain %s playing %s | storm %s playing %s | RainFX %s active %s at %s'%([s.get_name() for s in w.get_editor_property('ThunderNear')],[s.get_name() for s in w.get_editor_property('ThunderFar')],
        au['Rain'].sound and au['Rain'].sound.get_name(),au['Rain'].is_playing(),au['Storm'].sound and au['Storm'].sound.get_name(),au['Storm'].is_playing(),rf.get_asset() and rf.get_asset().get_name(),rf.is_active(),[round(v) for v in rf.get_world_location().to_tuple()]))
    p=ARGS[0] if ARGS else 'st'
    def view(x,y,yaw,pitch=-8):
        tc.call_method('RelightAtFire',(1.0,)); T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw))
    def flash(name):
        w.call_method('Lightning',(True,)); yield 0.08; T.shot(name); T.log('%s: flash intensity %.1f lux visible %s'%(name,fl.intensity,fl.is_visible())); yield 1.6
        T.log('after flash: intensity %.1f visible %s, thunder playing %s'%(fl.intensity,fl.is_visible(),au['Thunder'].is_playing()))
    view(-450,-450,45); yield 4.0; T.shot(p+'_rain'); yield 0.8
    yield from flash(p+'_flash')
    view(0,-1250,-90,-5); yield 3.0; T.shot(p+'_room'); yield 0.8
    view(0,-1950,90,0); yield 1.5
    yield from flash(p+'_roomflash')
    zl=T.all(G+'/Core/BP_AmbienceZone')
    def state(n):
        T.log('%s: level %.2f cutoff %d thunders %d flashes %d | rain fx at %s | inside %s'%(n,w.get_editor_property('Level'),w.get_editor_property('Cutoff'),w.get_editor_property('ThundersPlayed'),w.get_editor_property('FlashesPlayed'),
            [round(v) for v in rf.get_world_location().to_tuple()],[z.get_name() for z in zl if z.get_editor_property('Inside')]))
    for n,x,y,z in (('courtyard',-300,-300,100),('throne',-300,-1150,100),('kitchen',-1200,-300,100),('chapel',1500,0,100),('cellar',0,1650,-200),('courtyard2',-300,-300,100)):
        T.tp(x,y,0,z); yield 3.0; state(n)
    w.call_method('PlayThunder'); yield 3.0; state('random strike')
pt.start(scenario)
