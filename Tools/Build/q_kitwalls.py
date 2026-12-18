# Read-only: kit meshes (ARGS: names; default the four brick kit walls) - material slots, collision flag, simple shapes, bounds, triangles; and the level's dirty state.
for n in (ARGS or ('SM_Wall_4m', 'SM_Wall_Door_4m', 'SM_Wall_Window_4m', 'SM_Wall_Lancet_4m')):
    if not EAL.does_asset_exist(G + '/Greybox/Kit/' + n): log('%-22s (no asset)' % n); continue
    m = unreal.EditorAssetLibrary.load_asset(G + '/Greybox/Kit/' + n)
    b = m.get_bounding_box(); bs = m.get_editor_property('body_setup')
    mats = [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in m.get_editor_property('static_materials')]
    log('%-22s tris %5d bounds (%.0f %.0f %.0f)-(%.0f %.0f %.0f) coll %s simple %d mats %s' % (n, m.get_num_triangles(0), b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z,
        str(bs.get_editor_property('collision_trace_flag')).split('.')[-1] if bs else None, unreal.EditorStaticMeshLibrary.get_simple_collision_count(m), mats))
    secs = m.get_num_sections(0)
    log('   sections %d -> slot index %s' % (secs, [unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_lod_material_slot(m, 0, i) for i in range(secs)]))
log('dirty maps: %s' % [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
