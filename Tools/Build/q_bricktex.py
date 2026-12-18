# Read-only: the brick textures' settings, M_CN_Brick's inputs, and the 8 kit meshes' bounds and UV channel counts.
for k in ('BaseColor', 'Normal', 'ORM', 'Emissive'):
    t = load(G + '/Greybox/Textures/Bricks/T_CN_Brick_' + k)
    log('T_CN_Brick_%s %dx%d srgb %s comp %s flipgreen %s' % (k, t.blueprint_get_size_x(), t.blueprint_get_size_y(), t.get_editor_property('srgb'),
        t.get_editor_property('compression_settings'), t.get_editor_property('flip_green_channel')))
m = load(G + '/Greybox/Materials/M_CN_Brick'); MEL = unreal.MaterialEditingLibrary
log('M_CN_Brick textures %s' % [x.get_name() for x in MEL.get_used_textures(m)])
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for n in ('SM_Wall_4m', 'SM_Wall_Door_4m', 'SM_Wall_Window_4m', 'SM_Wall_Lancet_4m', 'SM_Tower_Round_Crenel', 'SM_Tower_Round_Cone', 'SM_Tower_Spiral', 'SM_BellTower_Chapel'):
    a = load(G + '/Greybox/Kit/' + n); b = a.get_bounding_box()
    log('%s %s..%s uv channels %d lightmap idx %d' % (n, [round(v) for v in b.min.to_tuple()], [round(v) for v in b.max.to_tuple()], SMS.get_num_uv_channels(a, 0), a.get_editor_property('light_map_coordinate_index')))
