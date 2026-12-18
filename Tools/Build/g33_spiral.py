# Spiral tower 18 Dec 2026 (e): project copy of E:/BLEM/CastleNews/EXPORT/Greybox/castlenews_reimport_spiral_20261218e.py with the same
# changes as g32_bricks (match g15_import): Interchange FBX off, convert_scene_unit on, front X off, old simple collision removed before
# Use Complex Collision As Simple. ARGS: [mesh names] (default SM_Tower_Spiral).
unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
import unreal

SRC  = "E:/BLEM/CastleNews/EXPORT/Greybox/Kit"
ROOT = "/Game/CastleNews/Greybox"
DEST = ROOT + "/Kit"
MESHES = ARGS or ["SM_Tower_Spiral"]
reg = unreal.AssetRegistryHelpers.get_asset_registry()
eal = unreal.EditorAssetLibrary

def find_asset(name, cls):
    for a in reg.get_assets_by_path("/Game/CastleNews", recursive=True):
        if str(a.asset_name) == name and str(a.asset_class_path.asset_name) == cls:
            return a
    return None

def find_material(slot):
    for cand in (slot, "M_" + slot, "MI_" + slot):
        for cls in ("Material", "MaterialInstanceConstant"):
            a = find_asset(cand, cls)
            if a: return eal.load_asset(str(a.package_name))
    return None

# --- GB_Wood (new) ---
if not find_material("GB_Wood"):
    wall = find_asset("GB_Wall", "Material") or find_asset("M_GB_Wall", "Material")
    folder = str(wall.package_path) if wall else ROOT + "/Materials"
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("GB_Wood", folder, unreal.Material, unreal.MaterialFactoryNew())
    col = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
    col.set_editor_property("constant", unreal.LinearColor(0.30, 0.19, 0.10, 1.0))
    unreal.MaterialEditingLibrary.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 200)
    rough.set_editor_property("r", 0.85)
    unreal.MaterialEditingLibrary.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    eal.save_asset(mat.get_path_name())
    unreal.log(f"[CastleNews] created {folder}/GB_Wood")

# --- import ---
tasks = []
for name in MESHES:
    ui = unreal.FbxImportUI()
    ui.import_mesh = True; ui.import_as_skeletal = False
    ui.import_materials = False; ui.import_textures = False; ui.import_animations = False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    sm = ui.static_mesh_import_data
    sm.combine_meshes = True
    sm.auto_generate_collision = False
    sm.generate_lightmap_u_vs = True
    sm.import_uniform_scale = 1.0
    sm.convert_scene = True; sm.convert_scene_unit = True; sm.force_front_x_axis = False
    ui.automated_import_should_detect_type = False
    sm.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    existing = find_asset(name, "StaticMesh")
    t = unreal.AssetImportTask()
    t.filename = f"{SRC}/{name}.fbx"
    t.destination_path = str(existing.package_path) if existing else DEST
    t.destination_name = name
    t.replace_existing = True; t.replace_existing_settings = True
    t.automated = True; t.save = True; t.options = ui
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

# --- materials by slot name + collision ---
for t in tasks:
    path = f"{t.destination_path}/{t.destination_name}.{t.destination_name}"
    mesh = eal.load_asset(path)
    if not mesh:
        unreal.log_error(f"[CastleNews] missing after import: {path}"); continue
    mats = mesh.get_editor_property("static_materials")
    for i, sm in enumerate(mats):
        slot = str(sm.get_editor_property("material_slot_name") or sm.get_editor_property("imported_material_slot_name"))
        m = find_material(slot)
        if m: mesh.set_material(i, m)
        else: unreal.log_warning(f"[CastleNews] {t.destination_name}: no material for slot '{slot}'")
    body = mesh.get_editor_property("body_setup")
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(mesh)
    if body: body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    eal.save_asset(path)
    b = mesh.get_bounding_box(); log(f"{path} tris={mesh.get_num_triangles(0)} bounds {[round(v) for v in b.min.to_tuple()]}..{[round(v) for v in b.max.to_tuple()]} flag {body.get_editor_property('collision_trace_flag')} slots={[(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in mesh.get_editor_property('static_materials')]}")
