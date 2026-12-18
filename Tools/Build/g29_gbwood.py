# g29_gbwood [planks]: GB_Wood material; planks = fix the 1/100-scale SM_Roof_Planks_4x4 import.
# GB_Wood for the slatted gallery roof (greybox update 18 Dec b), made like GB_Roof/GB_Banner (g2_import): a flat placeholder
# material instance moved into /Greybox/Materials. Colour and roughness from the export's import script (0.30, 0.19, 0.10 / 0.85).
pm = G + '/Greybox/Materials/'
if not EAL.does_asset_exist(pm + 'GB_Wood'):
    ph_mat('GB_Wood', (.30, .19, .10, 1), .85)
    EAL.rename_asset(G + '/Placeholder/GB_Wood', pm + 'GB_Wood')
m = load(pm + 'GB_Wood'); EAL.save_asset(pm + 'GB_Wood'); log('GB_Wood: %s (%s)' % (m.get_path_name(), m.get_class().get_name()))
# SM_Roof_Planks_4x4: castlenews_import_20261218b.py does not set convert_scene_unit, so this NEW asset came in at 1/100 scale (4 cm). The
# other eight keep the option stored on their assets (g2_import set it). Reimport it with the export script's settings plus convert_scene_unit,
# then GB_Wood on its slot and complex-as-simple collision, as the script does.
if 'planks' in ARGS:
    unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
    n = 'SM_Roof_Planks_4x4'; P = G + '/Greybox/Kit/' + n
    ui = unreal.FbxImportUI(); ui.import_mesh = True; ui.import_as_skeletal = False; ui.import_materials = False; ui.import_textures = False; ui.import_animations = False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    sm = ui.static_mesh_import_data
    for k, v in dict(combine_meshes=True, auto_generate_collision=False, generate_lightmap_u_vs=True, import_uniform_scale=1.0, convert_scene=True, convert_scene_unit=True,
                     normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items(): sm.set_editor_property(k, v)
    if EAL.does_asset_exist(P): load(P).get_editor_property('asset_import_data').set_editor_property('convert_scene_unit', True)
    t = unreal.AssetImportTask()
    for k, v in dict(filename='E:/BLEM/CastleNews/EXPORT/Greybox/Kit/%s.fbx' % n, destination_path=G + '/Greybox/Kit', destination_name=n, replace_existing=True,
                     replace_existing_settings=True, automated=True, save=True, options=ui).items(): t.set_editor_property(k, v)
    AT.import_asset_tasks([t])
    m = load(P); m.set_material(0, load(pm + 'GB_Wood'))
    m.get_editor_property('body_setup').set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    EAL.save_asset(P); b = m.get_bounding_box()
    log('%s tris %d bounds (%.0f %.0f %.0f)-(%.0f %.0f %.0f) slots %s' % (n, m.get_num_triangles(0), b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z,
        [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in m.get_editor_property('static_materials')]))
