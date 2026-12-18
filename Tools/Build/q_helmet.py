# Read-only: SK_Zombie (skeleton, sections, materials, bounds) and every material/texture the helmet uses, with each texture's source file.
MD='/Game/Characters/Zombie/Meshes'; sk=load(MD+'/SK_Zombie')
log('skeleton %s  bounds %s'%(sk.get_editor_property('skeleton').get_path_name(),[round(v,1) for v in sk.get_bounds().box_extent.to_tuple()]))
log('lod0 verts %s'%unreal.SkeletalMeshEditorSubsystem.get_num_verts(unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem) if False else None,sk,0) if False else '')
for i,m in enumerate(sk.materials): log('slot %d %s -> %s'%(i,m.material_slot_name,m.material_interface.get_path_name() if m.material_interface else None))
ai=sk.get_editor_property('asset_import_data'); log('mesh source %s'%[ai.get_first_filename()])
for p in ('import_materials','import_textures'):
    pass
def textures(m):
    out=[]
    for t in unreal.MaterialEditingLibrary.get_used_textures(m):
        src=t.get_editor_property('asset_import_data').get_first_filename() if t.get_editor_property('asset_import_data') else None
        out.append('%s srgb=%s comp=%s src=%s'%(t.get_path_name(),t.srgb,t.compression_settings,src))
    return out
for m in sk.materials:
    mi=m.material_interface
    if mi and 'elmet' in str(m.material_slot_name)+mi.get_name():
        log('helmet material %s (%s)'%(mi.get_path_name(),type(mi).__name__))
        for s in textures(mi): log('  tex '+s)
        if isinstance(mi,unreal.Material):
            for prop in ('MP_BASE_COLOR','MP_ROUGHNESS','MP_METALLIC','MP_NORMAL','MP_EMISSIVE_COLOR','MP_AMBIENT_OCCLUSION','MP_SPECULAR'):
                n=unreal.MaterialEditingLibrary.get_material_property_input_node(mi,getattr(unreal.MaterialProperty,prop))
                log('  %s <- %s %s'%(prop,type(n).__name__ if n else None,(n.get_editor_property('texture').get_name() if isinstance(n,unreal.MaterialExpressionTextureSample) and n.get_editor_property('texture') else '')))
log('all mesh-folder textures: %s'%[p.split('.')[-1] for p in EAL.list_assets(MD,False,False) if load(p) and isinstance(load(p),unreal.Texture2D)])
for n in ('BaseColor','OcclusionRoughnessMetallic','Normal','Emissive'):
    t=load('/Game/Characters/Zombie/Materials/Helmet_Helmet_'+n); s=t.get_editor_property('source') if 0 else None
    log('%s %dx%d %s'%(n,t.blueprint_get_size_x(),t.blueprint_get_size_y(),t.compression_settings))
m=load(MD+'/Helmet'); em=unreal.MaterialEditingLibrary.get_material_property_input_node(m,unreal.MaterialProperty.MP_EMISSIVE_COLOR)
log('emissive node %s tex %s'%(type(em).__name__ if em else None,em.get_editor_property('texture').get_name() if em else None))
