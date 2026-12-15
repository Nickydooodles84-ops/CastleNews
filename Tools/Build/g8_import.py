# Zombie character: import SK_Zombie and its six clips from E:/BLEM/CastleNews/EXPORT/Zombie (see README_import.md there). Re-runnable.
SRC='E:/BLEM/CastleNews/EXPORT/Zombie/'; ZD='/Game/Characters/Zombie'; MD=ZD+'/Meshes'; AD=ZD+'/Animations'
CLIPS=['A_Zombie_'+n for n in ('Idle1','Idle2','Walk1','Walk2','Run1','Run2')]
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
def task(f,dest,o):
    t=unreal.AssetImportTask()
    for k,v in dict(filename=f,destination_path=dest,destination_name=f.rsplit('/',1)[1][:-4],automated=True,replace_existing=True,replace_existing_settings=True,save=False,options=o).items(): t.set_editor_property(k,v)
    return t
def common(o):
    o.set_editor_property('automated_import_should_detect_type',False); o.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_SKELETAL_MESH)
hi=load('/Game/Characters/Hero/Meshes/SK_Hero').get_editor_property('asset_import_data'); HU=False
try: HU=hi.get_editor_property('convert_scene_unit'); log('hero import: unit %s scale %s convert %s frontx %s'%(HU,hi.get_editor_property('import_uniform_scale'),hi.get_editor_property('convert_scene'),hi.get_editor_property('force_front_x_axis')))
except Exception as e: log('hero import data %s: %s'%(type(hi).__name__,e))
if 'anims' not in ARGS:
    o=unreal.FbxImportUI(); common(o)
    for k,v in dict(import_mesh=True,import_as_skeletal=True,import_animations=False,import_materials=True,import_textures=True,create_physics_asset=True,skeleton=None).items(): o.set_editor_property(k,v)
    d=o.get_editor_property('skeletal_mesh_import_data')
    for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=HU,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items(): d.set_editor_property(k,v)
    t=task(SRC+'SK_Zombie.fbx',MD,o); AT.import_asset_tasks([t]); log('mesh -> %s'%list(t.get_editor_property('imported_object_paths')))
sk=load(MD+'/SK_Zombie'); sks=sk.get_editor_property('skeleton'); log('skeleton %s'%sks.get_path_name())
b=sk.get_bounds(); log('bounds origin %s extent %s'%([round(v,1) for v in b.origin.to_tuple()],[round(v,1) for v in b.box_extent.to_tuple()]))
log('materials %s'%[(str(m.material_slot_name),m.material_interface.get_path_name() if m.material_interface else None) for m in sk.materials])
ts=[]
for c in CLIPS:
    o=unreal.FbxImportUI(); common(o)
    for k,v in dict(import_mesh=False,import_as_skeletal=True,import_animations=True,import_materials=False,import_textures=False,skeleton=sks).items(): o.set_editor_property(k,v)
    d=o.get_editor_property('anim_sequence_import_data')
    for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=HU,animation_length=unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME).items(): d.set_editor_property(k,v)
    o.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_ANIMATION)
    ts.append(task(SRC+c+'.fbx',AD,o))
AT.import_asset_tasks(ts)
for c in CLIPS:
    a=load(AD+'/'+c); a.modify()
    for k,v in dict(enable_root_motion=False,force_root_lock=False).items(): a.set_editor_property(k,v)
    try: a.set_editor_property('loop',True)
    except Exception as e: log('loop prop: %s'%e)
    log('%s len %.2fs frames %d loop %s rootmotion %s saved %s'%(c,a.get_play_length(),a.get_editor_property('number_of_sampled_frames') if 0 else unreal.AnimationLibrary.get_num_frames(a),a.get_editor_property('loop'),a.get_editor_property('enable_root_motion'),EAL.save_loaded_asset(a,False)))
for p in EAL.list_assets(ZD,True,False): EAL.save_asset(p,False)
log('assets %s'%[p.split('.')[0].replace(ZD,'') for p in EAL.list_assets(ZD,True,False)])
