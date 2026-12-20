# Material for the voxel torch flame (user, 2026-12-20: "more voxel like"): M_VoxelFire, unlit and opaque, emissive = particle colour
# RGB x EMIT. Alpha is ignored: a fading opaque cube would just turn into a black box, so the cubes shrink and redden instead
# (NS_TorchFlameVoxel). Rebuilt in place on re-runs, so the Niagara renderers keep pointing at it. ARGS: [emissive multiplier] (default 1.0).
EMIT = float(ARGS[0]) if ARGS else 1.0
MEL = unreal.MaterialEditingLibrary; P = G + '/Player/Torch'; N = 'M_VoxelFire'
if EAL.does_asset_exist(P + '/' + N):
    m = load(P + '/' + N); MEL.delete_all_material_expressions(m)
else:
    m = AT.create_asset(N, P, unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_OPAQUE)
m.set_editor_property('used_with_niagara_mesh_particles', True); m.set_editor_property('used_with_niagara_sprites', True)
pc = MEL.create_material_expression(m, unreal.MaterialExpressionParticleColor, -700, 0)
k = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 200); k.set_editor_property('parameter_name', 'Emit'); k.set_editor_property('default_value', EMIT)
b = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 0)
MEL.connect_material_expressions(pc, 'RGB', b, 'A'); MEL.connect_material_expressions(k, '', b, 'B')
MEL.connect_material_property(b, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.recompile_material(m); log('%s emit %g saved %s' % (N, EMIT, EAL.save_loaded_asset(m, False)))
