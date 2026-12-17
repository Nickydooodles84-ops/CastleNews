# Query: SoStylized weather pieces - BP_LightningStrike components and defaults, NS_RainAndFog user parameters, weather sounds, thunderstorm preset.
SS='/Game/SoStylized/'
c=unreal.load_object(None,SS+'Effects/BP_LightningStrike.BP_LightningStrike_C'); cdo=unreal.get_default_object(c)
for v in ('CastLight?','Light Intensity','PhysicsImpulse?','ImpulseStrength','Min Color','Max Color'):
    try: log('LS %s = %s'%(v,cdo.get_editor_property(v.replace('?','').replace(' ',''))))
    except Exception as e:
        try: log('LS %s = %s'%(v,cdo.get_editor_property(v)))
        except Exception as e2: log('LS %s ? %s'%(v,e2))
SDS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); b=load(SS+'Effects/BP_LightningStrike')
for h in SDS.k2_gather_subobject_data_for_blueprint(b):
    o=unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if not o: continue
    s='%s %s'%(o.get_name(),o.get_class().get_name())
    for p in ('asset','sound','intensity','attenuation_radius','intensity_units','relative_location','auto_activate','cast_shadows','attenuation_settings','b_override_attenuation'):
        try: s+=' | %s=%s'%(p,o.get_editor_property(p))
        except Exception: pass
    log('LS comp '+s)
ns=load(SS+'Effects/Systems/NS_RainAndFog')
try:
    for p in ns.get_editor_property('exposed_parameters').get_user_parameters() if hasattr(ns.get_editor_property('exposed_parameters'),'get_user_parameters') else []: log('NS user %s'%p)
except Exception as e: log('NS user ? %s'%e)
for n in ('MS_Rain','SA_LightningStrike','SC_LightningStrike','S_Ambience_Lightning_Distant','S_Lightning_Close01','S_Lightning_Close02','S_Lightning_Close03','S_Lightning_Far01','S_Lightning_Far02','S_Lightning_Far03','S_Rain_Gentle','S_Rain_Medium','S_Lightning_Charge','S_Ambience_Wind'):
    a=load(SS+'Sounds/Weather/'+n)
    try: d=a.get_editor_property('duration')
    except Exception: d='?'
    log('snd %s %s dur %s looping %s'%(n,a.get_class().get_name(),d,getattr(a,'looping',None) if not hasattr(a,'get_editor_property') else (a.get_editor_property('looping') if a.get_class().get_name()=='SoundWave' else '-')))
d=load(SS+'Environment/Sky/Weather/DA_Weather_Thunderstorm')
log('DA class %s'%d.get_class().get_name())
