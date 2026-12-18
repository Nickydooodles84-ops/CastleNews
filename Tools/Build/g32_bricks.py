# Brick textures 18 Dec 2026 (d): project copy of E:/BLEM/CastleNews/EXPORT/Greybox/castlenews_bricks_material_20261218d.py, changed to match
# the kit's earlier imports (g15_import): Interchange FBX off (else the FbxImportUI options are ignored), convert_scene_unit on, front X off,
# old simple collision removed before Use Complex Collision As Simple. GB_Wall has no material asset (its slots keep WorldGridMaterial).
unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
import unreal
SRC_TEX = "E:/BLEM/CastleNews/EXPORT/Greybox/Textures/Bricks"
SRC_KIT = "E:/BLEM/CastleNews/EXPORT/Greybox/Kit"
ROOT    = "/Game/CastleNews/Greybox"
TEX_DIR = ROOT + "/Textures/Bricks"
MAT_DIR = ROOT + "/Materials"
MESHES  = ["SM_Wall_4m","SM_Wall_Door_4m","SM_Wall_Window_4m","SM_Wall_Lancet_4m",
           "SM_Tower_Round_Crenel","SM_Tower_Round_Cone","SM_Tower_Spiral","SM_BellTower_Chapel"]
at  = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
reg = unreal.AssetRegistryHelpers.get_asset_registry()
mel = unreal.MaterialEditingLibrary

def find_asset(name, cls):
    for a in reg.get_assets_by_path("/Game/CastleNews", recursive=True):
        if str(a.asset_name) == name and str(a.asset_class_path.asset_name) == cls: return a
    return None
def find_material(slot):
    for cand in (slot, "M_" + slot, "MI_" + slot):
        for cls in ("Material", "MaterialInstanceConstant"):
            a = find_asset(cand, cls)
            if a: return eal.load_asset(str(a.package_name))
    return None

# ---------- 1. textures ----------
TEX = {"BaseColor": (True,  unreal.TextureCompressionSettings.TC_DEFAULT),
       "Normal":    (False, unreal.TextureCompressionSettings.TC_NORMALMAP),
       "ORM":       (False, unreal.TextureCompressionSettings.TC_MASKS),
       "Emissive":  (True,  unreal.TextureCompressionSettings.TC_DEFAULT)}
tasks = []
for k in TEX:
    t = unreal.AssetImportTask()
    t.filename = f"{SRC_TEX}/T_CN_Brick_{k}.png"; t.destination_path = TEX_DIR
    t.replace_existing = True; t.automated = True; t.save = True
    tasks.append(t)
at.import_asset_tasks(tasks)
tex = {}
for k, (srgb, comp) in TEX.items():
    path = f"{TEX_DIR}/T_CN_Brick_{k}.T_CN_Brick_{k}"
    t = eal.load_asset(path)
    t.set_editor_property("srgb", srgb)
    t.set_editor_property("compression_settings", comp)
    if k == "Normal": t.set_editor_property("flip_green_channel", False)   # Substance UE preset = DirectX already
    eal.save_asset(path); tex[k] = t

# ---------- 2. material ----------
mpath = f"{MAT_DIR}/M_CN_Brick"
if eal.does_asset_exist(mpath): eal.delete_asset(mpath)
mat = at.create_asset("M_CN_Brick", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
def sample(k, y, stype):
    n = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, y)
    n.set_editor_property("texture", tex[k]); n.set_editor_property("sampler_type", stype); return n
bc  = sample("BaseColor", -300, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
orm = sample("ORM",          0, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
nrm = sample("Normal",     300, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
emi = sample("Emissive",   600, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
mel.connect_material_property(bc,  "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(orm, "R",   unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
mel.connect_material_property(orm, "G",   unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(orm, "B",   unreal.MaterialProperty.MP_METALLIC)
mel.connect_material_property(nrm, "RGB", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(emi, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(mat); eal.save_asset(mpath)

# ---------- 3. meshes ----------
mtasks = []
for name in MESHES:
    ui = unreal.FbxImportUI()
    ui.import_mesh = True; ui.import_as_skeletal = False
    ui.import_materials = False; ui.import_textures = False; ui.import_animations = False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    sm = ui.static_mesh_import_data
    sm.combine_meshes = True; sm.auto_generate_collision = False; sm.generate_lightmap_u_vs = True
    sm.import_uniform_scale = 1.0; sm.convert_scene = True; sm.convert_scene_unit = True; sm.force_front_x_axis = False
    ui.automated_import_should_detect_type = False
    sm.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS   # UE computes MikkTSpace tangents
    ex = find_asset(name, "StaticMesh")
    t = unreal.AssetImportTask()
    t.filename = f"{SRC_KIT}/{name}.fbx"; t.destination_path = str(ex.package_path) if ex else ROOT + "/Kit"
    t.destination_name = name; t.replace_existing = True; t.replace_existing_settings = True
    t.automated = True; t.save = True; t.options = ui
    mtasks.append(t)
at.import_asset_tasks(mtasks)
for t in mtasks:
    path = f"{t.destination_path}/{t.destination_name}.{t.destination_name}"
    mesh = eal.load_asset(path)
    if not mesh: unreal.log_error(f"[CastleNews] missing {path}"); continue
    slots = mesh.get_editor_property("static_materials")
    for i, s in enumerate(slots):
        slot = str(s.get_editor_property("material_slot_name") or s.get_editor_property("imported_material_slot_name"))
        m = mat if slot == "M_CN_Brick" else find_material(slot)
        if m: mesh.set_material(i, m)
        else: unreal.log_warning(f"[CastleNews] {t.destination_name}: no material for slot '{slot}'")
    body = mesh.get_editor_property("body_setup")
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(mesh)
    if body: body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    eal.save_asset(path)
    log(f"{t.destination_name}: tri {mesh.get_num_triangles(0)} slots {[(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in mesh.get_editor_property('static_materials')]}")
