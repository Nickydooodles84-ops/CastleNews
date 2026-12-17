# Low ground fog in the courtyard (user's request, 2026-12-17: no drifting fog patches, just low fog). ARGS: any of mat, ns, level
# (default all) and key=value tuning for the material defaults: dens (extinction at the flagstones), h (cm over which it thins by e),
# half (courtyard half-width it fills, cm), edge (soft edge width, cm).
# The patches were the rain fog sprites of NS_RainAndFog (rate 0 now, in g13_weather's StartRain).
# Why this way: the level's ExponentialHeightFog cannot make a low layer (its density grows below its height, so a ground layer at
# z 0 would fill the dungeon at z -800), and LocalFogVolume actors do not render here (tested 2026-12-17: nothing at any value).
# So: one immortal particle (NS_GroundFog, sprite 3000 cm) with a Volume-domain material (M_GroundFog). Volume materials write into
# the volumetric fog, and the material sets density from world position: dense at z 0, thinning upward (exp, scale h), none below
# z -80 (cellar, tunnel, dungeon) and none outside |x|,|y| < half (rooms). Pitch black stays: the fog only shows where light falls
# on it (torch, fires, lightning).
import importlib, json; import nslib as N; importlib.reload(N)
DO = set(a for a in ARGS if '=' not in a) or {'mat', 'ns', 'level'}
A = dict(a.split('=') for a in ARGS if '=' in a); f = lambda k, d: float(A.get(k, d))
V = unreal.Vector; MEL = unreal.MaterialEditingLibrary
D = G + '/Env/FX'; MP = D + '/M_GroundFog'; NP = D + '/NS_GroundFog'
if 'mat' in DO:
    m = load(MP) if EAL.does_asset_exist(MP) else AT.create_asset('M_GroundFog', D, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    setprops(m, material_domain=unreal.MaterialDomain.MD_VOLUME, blend_mode=unreal.BlendMode.BLEND_ADDITIVE, used_with_niagara_sprites=True)
    def sp(n, v, y):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, y); setprops(e, parameter_name=n, default_value=v); return e
    wp = MEL.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -500, -100)
    pr = {'Dens': sp('Density', f('dens', .6), 0), 'H': sp('Height', f('h', 60), 100), 'S': sp('HalfWidth', f('half', 930), 200), 'E': sp('Edge', f('edge', 150), 300)}
    c = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -200, 0)
    ins = []
    for n in ['P'] + list(pr):
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
    setprops(c, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1, inputs=ins, description='GroundFog',
             code='float z = P.z; float h = exp(-max(z, 0.0) / H) * saturate((z + 80.0) / 40.0);\n'
                  'float k = saturate((S - abs(P.x)) / E) * saturate((S - abs(P.y)) / E);\nreturn Dens * h * k;')
    MEL.connect_material_expressions(wp, '', c, 'P')
    for n, e in pr.items(): MEL.connect_material_expressions(e, '', c, n)
    al = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -200, -200); setprops(al, parameter_name='Albedo', default_value=unreal.LinearColor(.75, .8, .9, 1))
    MEL.connect_material_property(al, '', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_SUBSURFACE_COLOR)   # "Extinction" in the Volume domain
    MEL.recompile_material(m); log('M_GroundFog saved %s (dens %.2f h %.0f half %.0f edge %.0f)' % (EAL.save_asset(MP, False), f('dens', .6), f('h', 60), f('half', 930), f('edge', 150)))
if 'ns' in DO:
    if EAL.does_asset_exist(NP): EAL.delete_asset(NP)
    N.X('CreateNiagaraSystem', assetName='NS_GroundFog', assetPath=D, templateSystem=N.ref('/Niagara/DefaultAssets/DefaultSystem'))
    N.X('AddEmitter', system=N.ref(NP), templateEmitter=N.ref('/Niagara/DefaultAssets/Templates/Emitters/Minimal'), emitterName='Fog')
    R = lambda sc, mo, inp=None, ri=-1: dict(system=N.ref(NP), emitterName='Fog', scriptName=sc, moduleName=mo, rendererIndex=ri, inputNameStack=[inp] if inp else [])
    am = N.unwrap(N.X('AddModule', moduleLocationRef=R('EmitterUpdateScript', ''), moduleAsset=N.ref('/Niagara/Modules/Emitter/SpawnBurst_Instantaneous')))
    SB = am.get('moduleName', 'SpawnBurst_Instantaneous') if isinstance(am, dict) else 'SpawnBurst_Instantaneous'; log('burst module %s' % SB)
    def hl(sc, mo, inp, x): return N.X('SetStackInputData', stackInputRef=R(sc, mo, inp), inputData={'struct': {'refPath': '/Script/NiagaraEditor.NiagaraExt_StackInputData_HlslExpression'}, 'value': {'hlslExpression': x}})
    def en(sc, mo, inp, enum, name, disp): return N.X('SetStackInputData', stackInputRef=R(sc, mo, inp), inputData={'struct': {'refPath': '/Script/NiagaraEditor.NiagaraExt_StackInputData_Enum'},
        'value': {'enum': {'refPath': '/Niagara/Enums/%s.%s' % (enum, enum)}, 'enumName': name, 'displayName': disp}})
    hl('EmitterUpdateScript', SB, 'Spawn Count', '1')
    en('EmitterUpdateScript', 'EmitterState', 'Life Cycle Mode', 'ENiagaraEmitterLifeCycleMode', 'NewEnumerator1', 'Self')
    en('EmitterUpdateScript', 'EmitterState', 'Loop Behavior', 'ENiagara_EmitterStateOptions', 'NewEnumerator1', 'Once')
    hl('ParticleUpdateScript', 'ParticleState', 'Kill Particles When Lifetime Has Elapsed', 'false')
    en('ParticleSpawnScript', 'InitializeParticle', 'Sprite Size Mode', 'ENiagara_SizeScaleMode', 'NewEnumerator3', 'Uniform')
    hl('ParticleSpawnScript', 'InitializeParticle', 'Uniform Sprite Size', '3000.0')
    N.X('SetRendererData', renderer=R('', '', None, 0), rendererData={'propertyValues': json.dumps({'Material': MP + '.M_GroundFog'})})
    r = N.unwrap(N.X('GetRendererData', rendererRef=R('', '', None, 0))); log('renderer material: %s' % [x for x in str(r).split(',') if 'aterial' in x][:3])
    N.save_when_compiled(NP, log)
if 'level' in DO:
    EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice'
    for a in EA.get_all_level_actors():
        if a.get_actor_label() == 'Fog_Ground' and not isinstance(a, unreal.NiagaraActor): EA.destroy_actor(a); log('removed the LocalFogVolume')
    a = next((a for a in EA.get_all_level_actors() if a.get_actor_label() == 'Fog_Ground'), None)
    if not a:
        a = EA.spawn_actor_from_class(unreal.NiagaraActor, V(0, 0, 0), unreal.Rotator()); a.set_actor_label('Fog_Ground', False); a.set_folder_path('Atmosphere')
    a.set_actor_location(V(0, 0, 0), False, True); a.niagara_component.set_asset(load(NP))
    log('Fog_Ground = %s, level saved %s' % (a.niagara_component.get_asset().get_name(), LES.save_current_level())); a = None
