# Query: BP_StylizedSky defaults for rain/fog/lightning and the thunderstorm/rain weather presets.
SS='/Game/SoStylized/'
cdo=unreal.get_default_object(unreal.load_object(None,SS+'Environment/Sky/BP_StylizedSky.BP_StylizedSky_C'))
for v in ('Rain Particle Rate Max','Fog Particle Rate Max','Rain Volume','Thunderstorm Volume','Lightning Light Intenisty','Rain Sound','Thunderstorm Sound','Gentle Rain Sound','Wind Direction','Strike Player Chance'):
    try: log('sky %s = %s'%(v,cdo.get_editor_property(v)))
    except Exception as e: log('sky %s ? %s'%(v,str(e)[:80]))
for n in ('DA_Weather_Thunderstorm','DA_Weather_Rain','DA_Weather_Rain_Light'):
    d=load(SS+'Environment/Sky/Weather/'+n); s=[]
    for v in ('Rain Strength','Fog Particle Strength','Fog Particle Color','Rain Color','Distant Lightning Strength','Nearby Lightning Strike Rate','Lightning Color Min','Lightning Color Max','Wind Minimum Strength','Wind Maximum Strength'):
        try: s.append('%s=%s'%(v,d.get_editor_property(v)))
        except Exception as e: s.append('%s?'%v)
    log(n+' '+' | '.join(s))
