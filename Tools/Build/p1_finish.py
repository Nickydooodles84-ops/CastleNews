bs=load('/Game/Characters/Hero/Animations/BS_Hero_Locomotion'); ss=list(bs.get_editor_property('sample_data'))
if len(ss)==3:
    s=unreal.BlendSample(); s.set_editor_property('animation',ss[1].get_editor_property('animation')); s.set_editor_property('sample_value',unreal.Vector(45,0,0)); s.set_editor_property('rate_scale',0.6)
    bs.modify(); bs.set_editor_property('sample_data',[ss[0],s,ss[1],ss[2]])
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])
EAL.save_loaded_asset(bs,False)
for s in bs.get_editor_property('sample_data'): log('%s %s %s'%(s.get_editor_property('animation').get_name(),s.get_editor_property('sample_value').x,s.get_editor_property('rate_scale')))
c=load(G+'/Camera/BP_FixedCamera').generated_class()
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_class()==c: a.modify(); a.set_editor_property('FixedView',False)
log(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
