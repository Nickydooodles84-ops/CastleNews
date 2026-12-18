# New zombie walks (README_import "Update 2026-12-18"): reimport A_Zombie_Walk1/Walk2 over the existing assets (same settings as g8_import:
# skeleton SK_Zombie_Skeleton, no mesh, exported time, scale 1.0; loop on, root motion off) and move the walk speeds tied to them:
#  - BP_Zombie_Shambler WalkSpeedA (clip set 0, Walk1) / WalkSpeedB (set 1, Walk2): ApplyVariant copies them to MaxWalkSpeed, Patrol and Search
#  - ABP_Zombie play rate = ground speed / the clip's authored speed (literals in its EventGraph), clamped 0.75-1.5
# README guessed ~20 / ~40 cm/s; measured in PIE (t_footslide: planted foot speed along the walk) Walk1 needs 27 (at 20 its feet slipped
# back 7 cm/s), Walk2 40. Offline per-clip measure: q_footspeed. ARGS: [walk1 speed] [walk2 speed] ['noimport']  (defaults 27 40; were 12 15)
A = [x for x in ARGS if x != 'noimport']; W1 = float(A[0]) if A else 27.0; W2 = float(A[1]) if len(A) > 1 else 40.0
SRC = 'E:/BLEM/CastleNews/EXPORT/Zombie/'; ZD = '/Game/Characters/Zombie'; AD = ZD + '/Animations'; CLIPS = ['A_Zombie_Walk1', 'A_Zombie_Walk2']
frames = lambda a: unreal.AnimationLibrary.get_num_frames(a)
for c in CLIPS:
    a = load(AD + '/' + c); log('before %s: %d frames %.2f s skeleton %s' % (c, frames(a), a.get_play_length(), a.get_editor_property('skeleton').get_name()))
if 'noimport' not in ARGS:
    unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
    HU = load('/Game/Characters/Hero/Meshes/SK_Hero').get_editor_property('asset_import_data').get_editor_property('convert_scene_unit')
    sks = load(ZD + '/Meshes/SK_Zombie').get_editor_property('skeleton'); ts = []
    for c in CLIPS:
        o = unreal.FbxImportUI()
        for k, v in dict(automated_import_should_detect_type=False, import_mesh=False, import_as_skeletal=True, import_animations=True,
                         import_materials=False, import_textures=False, skeleton=sks).items(): o.set_editor_property(k, v)
        d = o.get_editor_property('anim_sequence_import_data')
        for k, v in dict(import_uniform_scale=1.0, convert_scene=True, force_front_x_axis=False, convert_scene_unit=HU,
                         animation_length=unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME).items(): d.set_editor_property(k, v)
        o.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION)
        t = unreal.AssetImportTask()
        for k, v in dict(filename=SRC + c + '.fbx', destination_path=AD, destination_name=c, automated=True, replace_existing=True,
                         replace_existing_settings=True, save=False, options=o).items(): t.set_editor_property(k, v)
        ts.append(t)
    AT.import_asset_tasks(ts)
    for t in ts: log('imported %s' % list(t.get_editor_property('imported_object_paths')))
for c in CLIPS:
    a = load(AD + '/' + c); a.modify()
    for k, v in dict(enable_root_motion=False, force_root_lock=False, loop=True).items(): a.set_editor_property(k, v)
    log('after %s: %d frames %.2f s loop %s rootmotion %s skeleton %s saved %s' % (c, frames(a), a.get_play_length(), a.get_editor_property('loop'),
        a.get_editor_property('enable_root_motion'), a.get_editor_property('skeleton').get_name(), EAL.save_loaded_asset(a, False)))
# ---- ABP_Zombie play rate (same graph as g8_zombie, new walk speeds) ----
P = ZD + '/ABP_Zombie'; ab = load(P); g = BT.get_graph(ab, 'EventGraph')
for n in BT.find_nodes(g): BT.delete_node(n)
BT_inv(ab)
write(ab, 'EventGraph', '''(event EventBlueprintUpdateAnimation (DeltaTimeX)
  (bind o (Animation|TryGetPawnOwner))
  (Utilities|IsValid o
    (:"Is Valid"
      (set Speed (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self o)))
      (set WalkRate (Math|Float|Clamp(Float) :Value (/ $Speed (select (== $Variant 0) %.1f %.1f)) :Min 0.75 :Max 1.5))
      (set RunRate (Math|Float|Clamp(Float) :Value (/ $Speed (select (== $Variant 0) 170.0 115.0)) :Min 0.75 :Max 1.5))
      (Class|SkeletalMeshComponent|SetGlobalAnimRateScale :self (Animation|GetOwningComponent) :GlobalAnimRateScale (select (< $Speed 3.0) 1.0 (select (> $Speed 55.0) $RunRate $WalkRate))))))''' % (W1, W2))
done(ab)
# ---- zombie walk speeds ----
z = load(G + '/AI/BP_Zombie_Shambler'); BEL.compile_blueprint(z); zd = unreal.get_default_object(z.generated_class())
old = [zd.get_editor_property(k) for k in ('WalkSpeedA', 'WalkSpeedB', 'WalkSpeed', 'PatrolSpeed', 'SearchSpeed')]
for k, v in dict(WalkSpeedA=W1, WalkSpeedB=W2, WalkSpeed=W1, PatrolSpeed=W1, SearchSpeed=W1).items(): zd.set_editor_property(k, v)
zd.character_movement.set_editor_property('max_walk_speed', W1)
log('zombie WalkSpeedA/B, WalkSpeed, Patrol, Search %s -> %s' % (old, [W1, W2, W1, W1, W1]))
done(z)
