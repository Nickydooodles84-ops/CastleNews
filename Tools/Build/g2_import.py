# Greybox v2: (re)import kit and props in place, GB_ materials, collision.
import os,glob
SRC='E:/BLEM/CastleNews/EXPORT/Greybox/'; GB=G+'/Greybox'; SMS=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
tasks=[]
for sub in ('Kit','Props'):
    for f in sorted(glob.glob(SRC+sub+'/*.fbx')):
        o=unreal.FbxImportUI(); o.set_editor_property('import_mesh',True); o.set_editor_property('import_as_skeletal',False); o.set_editor_property('import_materials',False); o.set_editor_property('import_textures',False); o.set_editor_property('automated_import_should_detect_type',False); o.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
        d=o.get_editor_property('static_mesh_import_data')
        for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=True,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False).items(): d.set_editor_property(k,v)
        # an asset that already exists is re-imported with its own stored options, so set those too
        q='%s/%s/%s'%(GB,sub,os.path.basename(f)[:-4])
        if EAL.does_asset_exist(q):
            i=load(q).get_editor_property('asset_import_data')
            for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=True).items(): i.set_editor_property(k,v)
        t=unreal.AssetImportTask()
        for k,v in dict(filename=f,destination_path='%s/%s'%(GB,sub),destination_name=os.path.basename(f)[:-4],automated=True,replace_existing=True,replace_existing_settings=True,save=False,options=o).items(): t.set_editor_property(k,v)
        tasks.append(t)
AT.import_asset_tasks(tasks)
pm=GB+'/Materials/'; 
for n,c,r in (('GB_Banner',(.22,.012,.015,1),.95),('GB_Roof',(.035,.042,.055,1),.8)):
    if not EAL.does_asset_exist(pm+n): ph_mat(n,c,r)
for n in ('GB_Banner','GB_Roof'):
    if not EAL.does_asset_exist(pm+n): EAL.rename_asset(G+'/Placeholder/'+n,pm+n)
banner=load(pm+'GB_Banner'); roof=load(pm+'GB_Roof')
CX=('SM_Wall_Door_4m','SM_Wall_Window_4m','SM_Wall_Lancet_4m','SM_Wall_Crenel_4m','SM_Cellar_Stairs','SM_Cellar_Arch','SM_Roof_','SM_Tower_','SM_BellTower_Chapel','SM_Chimney_Kitchen','SM_Stairs_2m'); NO=('SM_Banner','SM_Carpet_Runner','SM_Rood_Cross')
for t in tasks:
    n=t.get_editor_property('destination_name'); p=t.get_editor_property('destination_path')+'/'+n; a=load(p); bs=a.get_editor_property('body_setup')
    SMS.remove_collisions(a)
    if n.startswith(CX): bs.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    else:
        bs.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_DEFAULT)
        if not n.startswith(NO): SMS.add_simple_collisions(a,unreal.ScriptCollisionShapeType.BOX)
    for i,s in enumerate(a.static_materials):
        k=str(s.material_slot_name)
        if k=='GB_Banner': a.set_material(i,banner)
        elif k=='GB_Roof': a.set_material(i,roof)
    b=a.get_bounding_box(); log('%s %s %s..%s tri%d box%d paths%d'%(n,[(str(s.material_slot_name),s.material_interface.get_name() if s.material_interface else None) for s in a.static_materials],[round(v,1) for v in b.min.to_tuple()],[round(v,1) for v in b.max.to_tuple()],a.get_num_triangles(0),SMS.get_simple_collision_count(a),len(t.get_editor_property('imported_object_paths')))); EAL.save_loaded_asset(a,False)
