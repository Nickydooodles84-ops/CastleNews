# Greybox update 16 Dec (1+2): imports / re-imports the stair tower, spiral stairs and cell-bar grate with the g2_import settings.
# The tower and stairs use complex collision as simple (walkable inside); so does the grate (you see through the bars, cannot pass).
import os
SRC='E:/BLEM/CastleNews/EXPORT/Greybox/Kit/'; GB=G+'/Greybox/Kit'; SMS=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
NAMES=ARGS or ['SM_Tower_Spiral','SM_Spiral_Stairs','SM_Wall_Grate_4m']; tasks=[]
for n in NAMES:
    o=unreal.FbxImportUI()
    for k,v in dict(import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items(): o.set_editor_property(k,v)
    d=o.get_editor_property('static_mesh_import_data')
    for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=True,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False).items(): d.set_editor_property(k,v)
    q='%s/%s'%(GB,n)
    if EAL.does_asset_exist(q):
        i=load(q).get_editor_property('asset_import_data')
        for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=True).items(): i.set_editor_property(k,v)
    t=unreal.AssetImportTask()
    for k,v in dict(filename=SRC+n+'.fbx',destination_path=GB,destination_name=n,automated=True,replace_existing=True,replace_existing_settings=True,save=False,options=o).items(): t.set_editor_property(k,v)
    tasks.append(t)
AT.import_asset_tasks(tasks)
banner=load(G+'/Greybox/Materials/GB_Banner'); roof=load(G+'/Greybox/Materials/GB_Roof')
for t in tasks:
    n=t.get_editor_property('destination_name'); a=load(GB+'/'+n); bs=a.get_editor_property('body_setup')
    SMS.remove_collisions(a); bs.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    for i,s in enumerate(a.static_materials):
        k=str(s.material_slot_name)
        if k=='GB_Banner': a.set_material(i,banner)
        elif k=='GB_Roof': a.set_material(i,roof)
    b=a.get_bounding_box(); log('%s %s %s..%s tri%d flag %s paths%d saved %s'%(n,[(str(s.material_slot_name),s.material_interface.get_name() if s.material_interface else None) for s in a.static_materials],[round(v,1) for v in b.min.to_tuple()],[round(v,1) for v in b.max.to_tuple()],a.get_num_triangles(0),bs.get_editor_property('collision_trace_flag'),len(t.get_editor_property('imported_object_paths')),EAL.save_loaded_asset(a,False)))
for n in ('SM_Floor_4x4','SM_Wall_4m','SM_Ceiling_4x4','SM_Wall_Door_4m','SM_Pillar','SM_Beam_12m'):
    b=load(GB+'/'+n).get_bounding_box(); log('ref %s %s..%s'%(n,[round(v,1) for v in b.min.to_tuple()],[round(v,1) for v in b.max.to_tuple()]))
