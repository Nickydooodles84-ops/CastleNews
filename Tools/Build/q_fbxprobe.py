# Read-only probe: imports the given kit FBX files fresh into /Game/_FbxProbe (g2_import settings: convert scene + scene unit, no materials,
# combine meshes), logs bounds / material slots / sections, then deletes the probe folder. ARGS: mesh names.
SRC = 'E:/BLEM/CastleNews/EXPORT/Greybox/Kit/'; DST = '/Game/_FbxProbe'
unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
tasks = []
for n in ARGS:
    o = unreal.FbxImportUI(); o.set_editor_property('import_mesh', True); o.set_editor_property('import_as_skeletal', False); o.set_editor_property('import_materials', False); o.set_editor_property('import_textures', False); o.set_editor_property('automated_import_should_detect_type', False)
    d = o.get_editor_property('static_mesh_import_data')
    for k, v in dict(import_uniform_scale=1.0, convert_scene=True, force_front_x_axis=False, convert_scene_unit=True, combine_meshes=True, auto_generate_collision=False).items(): d.set_editor_property(k, v)
    t = unreal.AssetImportTask()
    for k, v in dict(filename=SRC + n + '.fbx', destination_path=DST, destination_name=n, automated=True, replace_existing=True, save=False, options=o).items(): t.set_editor_property(k, v)
    tasks.append(t)
AT.import_asset_tasks(tasks)
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for n in ARGS:
    m = load(DST + '/' + n); b = m.get_bounding_box()
    log('%-22s tris %5d bounds (%.0f %.0f %.0f)-(%.0f %.0f %.0f) slots %s sections %s' % (n, m.get_num_triangles(0), b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z,
        [str(s.material_slot_name) for s in m.get_editor_property('static_materials')], [SMS.get_lod_material_slot(m, 0, i) for i in range(m.get_num_sections(0))]))
m = None; b = None
log('deleted probe: %s' % EAL.delete_directory(DST))
