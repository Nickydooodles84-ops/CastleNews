# Update 17 Dec (Nicholas's tweaks): re-imports every Kit/*.fbx in place with the g2_import / g15_import settings and keeps each mesh's
# own setup: its collision (trace flag, and simple boxes if it had any) and its slot materials are read before the import and put back.
# New kit meshes (no asset yet) get the g2_import rule. ARGS: names to limit it to (default all of Kit/*.fbx).
import os, glob
SRC='E:/BLEM/CastleNews/EXPORT/Greybox/Kit/'; GB=G+'/Greybox/Kit'; SMS=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
CX=('SM_Wall_Door_4m','SM_Wall_Window_4m','SM_Wall_Lancet_4m','SM_Wall_Crenel_4m','SM_Cellar_Stairs','SM_Cellar_Arch','SM_Roof_','SM_Tower_','SM_BellTower_Chapel','SM_Chimney_Kitchen','SM_Stairs_2m','SM_Spiral_Stairs','SM_Wall_Grate_4m'); NO=('SM_Banner','SM_Carpet_Runner','SM_Rood_Cross')
names=ARGS or [os.path.basename(f)[:-4] for f in sorted(glob.glob(SRC+'*.fbx'))]
before={}; tasks=[]
for n in names:
    q='%s/%s'%(GB,n)
    o=unreal.FbxImportUI()
    for k,v in dict(import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items(): o.set_editor_property(k,v)
    d=o.get_editor_property('static_mesh_import_data')
    for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=True,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False).items(): d.set_editor_property(k,v)
    if EAL.does_asset_exist(q):
        a=load(q); bs=a.get_editor_property('body_setup')
        before[n]=dict(flag=bs.get_editor_property('collision_trace_flag'),boxes=SMS.get_simple_collision_count(a),mats={str(s.material_slot_name):s.material_interface for s in a.static_materials},bb=a.get_bounding_box(),tri=a.get_num_triangles(0))
        i=a.get_editor_property('asset_import_data')
        for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,convert_scene_unit=True).items(): i.set_editor_property(k,v)
    t=unreal.AssetImportTask()
    for k,v in dict(filename=SRC+n+'.fbx',destination_path=GB,destination_name=n,automated=True,replace_existing=True,replace_existing_settings=True,save=False,options=o).items(): t.set_editor_property(k,v)
    tasks.append(t)
AT.import_asset_tasks(tasks)
r=lambda b:[round(v,1) for v in b.min.to_tuple()+b.max.to_tuple()]
for t in tasks:
    n=t.get_editor_property('destination_name'); a=load(GB+'/'+n); bs=a.get_editor_property('body_setup'); b=before.get(n)
    SMS.remove_collisions(a)
    if b: flag=b['flag']; box=b['boxes']>0
    else: flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE if n.startswith(CX) else unreal.CollisionTraceFlag.CTF_USE_DEFAULT; box=not n.startswith(CX+NO)
    bs.set_editor_property('collision_trace_flag',flag)
    if box: SMS.add_simple_collisions(a,unreal.ScriptCollisionShapeType.BOX)
    for i,s in enumerate(a.static_materials):
        m=(b or {}).get('mats',{}).get(str(s.material_slot_name))
        if m and s.material_interface!=m: a.set_material(i,m)
    nb=a.get_bounding_box(); ch=[]
    if b and r(b['bb'])!=r(nb): ch.append('bounds %s -> %s'%(r(b['bb']),r(nb)))
    if b and b['tri']!=a.get_num_triangles(0): ch.append('tris %d -> %d'%(b['tri'],a.get_num_triangles(0)))
    log('%-22s %s flag %s boxes %d %s saved %s'%(n,'new' if not b else 'ok',str(flag).split('.')[-1].split(':')[0],SMS.get_simple_collision_count(a),'; '.join(ch) or 'geometry unchanged',EAL.save_loaded_asset(a,False)))
