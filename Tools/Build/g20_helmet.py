# Updated zombie helmet (user's request 2026-12-18): re-import SK_Zombie.fbx over the existing mesh and refresh the helmet textures.
#  - mesh: g8_import's settings, but onto the existing SK_Zombie_Skeleton and SK_Zombie_PhysicsAsset, with import materials/textures OFF.
#    The FBX only embeds Normal + Emissive for the helmet, so importing materials would replace the Helmet material (Substance BaseColor
#    and ORM, g11_dark's matte setup) with a two-texture one. The slots keep their current materials.
#  - textures: Helmet_Helmet_{BaseColor,OcclusionRoughnessMetallic,Normal,Emissive} from E:/BLEM/CastleNews/SUBSTANCE TEXTURES/HELMET into
#    Characters/Zombie/Materials. ORM is linear with Masks compression (it was Normal-map compression, which drops the B = metallic channel).
#  - material Helmet: ORM sampler set to Masks, Emissive texture wired to Emissive Color (the map is black). The matte setup is kept.
# Logs the mesh before/after (verts, bones, bounds, slots) and compiles BP_Zombie_Shambler and ABP_Zombie. ARGS: 'nomesh' = textures only.
SRC='E:/BLEM/CastleNews/EXPORT/Zombie/SK_Zombie.fbx'; TS='E:/BLEM/CastleNews/SUBSTANCE TEXTURES/HELMET/'
ZD='/Game/Characters/Zombie'; MD=ZD+'/Meshes'; TD=ZD+'/Materials'; ok=True
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
sk=load(MD+'/SK_Zombie'); sks=load(MD+'/SK_Zombie_Skeleton'); pa=load(MD+'/SK_Zombie_PhysicsAsset')
def state(tag):
    m=load(MD+'/SK_Zombie'); b=m.get_bounds(); sm=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    try: nv=sm.get_num_verts(m,0)
    except Exception: nv='?'
    log('%s: verts %s skeleton %s physics %s bounds o=%s e=%s'%(tag,nv,m.get_editor_property('skeleton').get_path_name(),m.get_editor_property('physics_asset').get_name() if m.get_editor_property('physics_asset') else None,[round(v,1) for v in b.origin.to_tuple()],[round(v,1) for v in b.box_extent.to_tuple()]))
    for i,s in enumerate(m.materials): log('   slot %d %s -> %s'%(i,s.material_slot_name,s.material_interface.get_name() if s.material_interface else None))
    return [str(s.material_interface.get_path_name()) if s.material_interface else None for s in m.materials]
if 'nomesh' not in ARGS:
    before=state('before')
    hi=load('/Game/Characters/Hero/Meshes/SK_Hero').get_editor_property('asset_import_data'); HU=hi.get_editor_property('convert_scene_unit')
    o=unreal.FbxImportUI(); o.set_editor_property('automated_import_should_detect_type',False); o.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    for k,v in dict(import_mesh=True,import_as_skeletal=True,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,physics_asset=pa,skeleton=sks).items(): o.set_editor_property(k,v)
    d=o.get_editor_property('skeletal_mesh_import_data')
    for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=HU,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items(): d.set_editor_property(k,v)
    t=unreal.AssetImportTask()
    for k,v in dict(filename=SRC,destination_path=MD,destination_name='SK_Zombie',automated=True,replace_existing=True,replace_existing_settings=True,save=False,options=o).items(): t.set_editor_property(k,v)
    AT.import_asset_tasks([t]); log('mesh -> %s'%list(t.get_editor_property('imported_object_paths')))
    after=state('after')
    m=load(MD+'/SK_Zombie')
    if m.get_editor_property('skeleton')!=sks: log('ERR skeleton changed'); ok=False
    if after!=before:   # put the old material per slot back if the importer reshuffled them
        log('slots changed: restoring by slot name'); old={str(s.material_slot_name):s for s in sk.materials}
        mats=list(m.materials)
        for i,s in enumerate(mats):
            if before[i] and (not s.material_interface or s.material_interface.get_path_name()!=before[i]): s.material_interface=load(before[i]); mats[i]=s
        m.set_editor_property('materials',mats); state('restored')
    log('mesh saved %s'%EAL.save_loaded_asset(m,False))
# ---- textures --------------------------------------------------------------------------------------
TC=unreal.TextureCompressionSettings
SPEC={'BaseColor':(True,TC.TC_DEFAULT),'OcclusionRoughnessMetallic':(False,TC.TC_MASKS),'Normal':(False,TC.TC_NORMALMAP),'Emissive':(True,TC.TC_DEFAULT)}
tasks=[]
for n in SPEC:
    t=unreal.AssetImportTask()
    for k,v in dict(filename=TS+'Helmet_Helmet_%s.png'%n,destination_path=TD,destination_name='Helmet_Helmet_'+n,automated=True,replace_existing=True,replace_existing_settings=False,save=False).items(): t.set_editor_property(k,v)
    tasks.append(t)
AT.import_asset_tasks(tasks)
for n,(srgb,comp) in SPEC.items():
    tx=load('%s/Helmet_Helmet_%s'%(TD,n)); tx.modify(); tx.set_editor_property('srgb',srgb); tx.set_editor_property('compression_settings',comp)
    log('%-27s %dx%d srgb=%s %s saved %s'%(n,tx.blueprint_get_size_x(),tx.blueprint_get_size_y(),tx.srgb,tx.compression_settings,EAL.save_loaded_asset(tx,False)))
# ---- material --------------------------------------------------------------------------------------
MEL=unreal.MaterialEditingLibrary; P=unreal.MaterialProperty; mat=load(MD+'/Helmet')
orm=MEL.get_material_property_input_node(mat,P.MP_AMBIENT_OCCLUSION)
assert isinstance(orm,unreal.MaterialExpressionTextureSample) and 'OcclusionRoughnessMetallic' in orm.get_editor_property('texture').get_name(),'AO is not the ORM sample'
orm.set_editor_property('texture',load(TD+'/Helmet_Helmet_OcclusionRoughnessMetallic')); orm.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
em=MEL.get_material_property_input_node(mat,P.MP_EMISSIVE_COLOR)
if not em:
    em=MEL.create_material_expression(mat,unreal.MaterialExpressionTextureSample,-600,500); MEL.connect_material_property(em,'RGB',P.MP_EMISSIVE_COLOR)
em.set_editor_property('texture',load(TD+'/Helmet_Helmet_Emissive'))
for prop,name in ((P.MP_BASE_COLOR,'BaseColor'),(P.MP_NORMAL,'Normal')):
    n=MEL.get_material_property_input_node(mat,prop); n.set_editor_property('texture',load('%s/Helmet_Helmet_%s'%(TD,name)))
MEL.recompile_material(mat)
rough=MEL.get_material_property_input_node(mat,P.MP_ROUGHNESS); matte=isinstance(rough,unreal.MaterialExpressionLinearInterpolate)
params={p:MEL.get_material_default_scalar_parameter_value(mat,p) for p in ('HelmetMetal','HelmetRoughMin','HelmetSpecular')}
log('Helmet material: matte %s %s textures %s saved %s'%(matte,params,[t.get_name() for t in MEL.get_used_textures(mat)],EAL.save_loaded_asset(mat,False)))
ok=ok and matte
# ---- dependants ------------------------------------------------------------------------------------
ok=done(load(G+'/AI/BP_Zombie_Shambler'),load(ZD+'/ABP_Zombie')) and ok
log('helmet update %s'%('OK' if ok else 'FAILED'))
