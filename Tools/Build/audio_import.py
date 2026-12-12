# Imports SourceArt/Audio WAVs as looping/non-looping placeholders and makes the attenuation presets.
import os
S='D:/UnrealProjects/CastleNews/CastleNews/SourceArt/Audio'; D=G+'/Audio'
LOOPS=('Zombie_Unaware','Zombie_Suspicious','Zombie_Hunting','Breath_Heavy','Torch_Loop','Amb_')
ts=[]
for f in sorted(os.listdir(S)):
    t=unreal.AssetImportTask(); t.filename=S+'/'+f; t.destination_path=D; t.automated=True; t.replace_existing=True; t.save=False; ts.append(t)
AT.import_asset_tasks(ts); n=0
for t in ts:
    a=load(D+'/'+os.path.basename(t.filename)[:-4]); a.modify(); a.set_editor_property('looping',a.get_name()[7:].startswith(LOOPS)); EAL.save_loaded_asset(a,False); n+=1
def att(name,inner,fall):
    a=new_asset(D+'/'+name,unreal.SoundAttenuation,unreal.SoundAttenuationFactory()); s=a.get_editor_property('attenuation'); a.modify()
    s.set_editor_property('attenuation_shape_extents',unreal.Vector(inner,0,0)); s.set_editor_property('falloff_distance',fall); s.set_editor_property('distance_algorithm',unreal.AttenuationDistanceModel.NATURAL_SOUND)
    s.set_editor_property('enable_occlusion',True); s.set_editor_property('occlusion_low_pass_filter_frequency',900.0); s.set_editor_property('occlusion_volume_attenuation',.55)
    a.set_editor_property('attenuation',s); EAL.save_loaded_asset(a,False)
att('ATT_PH_Zombie',150,1500); att('ATT_PH_Prop',200,1800); att('ATT_PH_Small',100,700)
log('imported %d'%n)
