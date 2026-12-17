# Authoring helpers for building CastleNews Blueprints from text. Run inside the editor.
import unreal, re, traceback
from editor_toolset.toolsets.blueprint import BlueprintTools as BT, ContainerType as CT
from editor_toolset.toolsets import blueprint_dsl as _dsl
EAL = unreal.EditorAssetLibrary; BEL = unreal.BlueprintEditorLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
G = '/Game/CastleNews'
def log(s):
    for l in str(s).split('\n'): print('CN| ' + l)
# Placeholder sounds replaced by real recordings (g12_audio consolidated each SFX_PH_ asset into its real one; the generated originals
# are kept in Audio/Generated). load() follows this map so older scripts that name a placeholder still find its sound.
AUDIO_REAL = {
    'Amb_Cellar': 'SFX_Amb_Dungeon', 'Amb_Chapel': 'SFX_Amb_CastleDrone', 'Amb_Throne': 'SFX_Amb_RoomTone', 'Amb_Kitchen': 'SFX_Amb_RoomTone',
    'Distant_Groan': 'SFX_Zombie_HordeMoan1', 'Torch_Loop': 'SFX_Torch_Loop',
    'Zombie_Unaware': 'SFX_Zombie_Unaware', 'Zombie_Suspicious': 'SFX_Zombie_Suspicious', 'Zombie_Hunting': 'SFX_Zombie_Hunting',
    'Zombie_Attack': 'SFX_Zombie_Attack', 'Zombie_Stunned': 'SFX_Zombie_Stunned'}
def load(p):
    k = p.rsplit('/', 1)[-1].split('.')[0]
    if k.startswith('SFX_PH_') and k[7:] in AUDIO_REAL and not unreal.EditorAssetLibrary.does_asset_exist(p.split('.')[0]):
        p = G + '/Audio/' + AUDIO_REAL[k[7:]]
    a = unreal.load_asset(p); assert a, 'missing ' + p; return a
def cls(p):
    if isinstance(p, str):
        return unreal.load_class(None, p) if p.startswith('/Script') else load(p).generated_class()
    return p.static_class() if isinstance(p, type) else p
def bp(path, parent=None):
    if EAL.does_asset_exist(path): return load(path)
    d, n = path.rsplit('/', 1); f = unreal.BlueprintFactory(); f.set_editor_property('parent_class', cls(parent))
    b = AT.create_asset(n, d, unreal.Blueprint, f); assert b, 'create failed ' + path; return b
PRIM = {'bool','int','float','byte','string','name','text','vector','rotator','transform','vector2d','linearcolor'}
def ptype(t):
    arr = t.endswith('[]'); t = t[:-2] if arr else t
    if t.lower() in PRIM: p = BT._make_variable_type(t)
    elif t.startswith('class:'): p = BEL.get_class_reference_type(cls(t[6:]))
    elif t.startswith('struct:'): p = BEL.get_struct_type(unreal.load_object(None, t[7:]))
    else: p = BEL.get_object_reference_type(cls(t))
    return BEL.get_array_type(p) if arr else p
def var(b, name, t, default=None, edit=True):
    have = [str(x) for x in BEL.list_member_variable_names(b, False)]
    if name not in have:
        assert BEL.add_member_variable(b, name, ptype(t)), 'var ' + name
        if edit: BEL.set_blueprint_variable_instance_editable(b, name, True)
        BT_inv(b)
    if default is not None: DEF.setdefault(b.get_path_name(), {})[name] = default
DEF = {}
def BT_inv(b):
    from editor_toolset.toolsets.blueprint import _BlueprintCache; _BlueprintCache.invalidate(b)
def vars(b, spec):
    for line in spec.strip().split('\n'):
        line = line.split('#')[0].strip()
        if not line: continue
        p = line.split(None, 2); d = p[2] if len(p) > 2 else None
        var(b, p[0], p[1], eval(d) if d is not None else None)
def defaults(b):
    BEL.compile_blueprint(b); d = unreal.get_default_object(b.generated_class())
    for k, v in DEF.pop(b.get_path_name(), {}).items(): d.set_editor_property(k, v)
def expand(c):
    c = re.sub(r';[^\n"]*$', '', c, flags=re.M)
    c = re.sub(r'\(== (\w+) ("[^"]*")\)', r'(Utilities|String|EqualExactly(String) :A \1 :B \2)', c)   # == with a text literal
    c = re.sub(r'\$(\w+)', r'(Variables|Default|Get\1)', c)
    c = re.sub(r'\(set (\w+)', r'(Variables|Default|Set\1', c)
    return safe_returns(re.sub(r"\(call (\w+)", r"(CallFunction|\1", c))
def fn(b, name, ins='', outs='', pure=False):
    """Declare a function (no body). ins/outs: 'A:float B:/Script/Engine.Actor'."""
    g = BT.add_function_graph(b, name); e = unreal.BlueprintGraphEditor.get_graph_editor(g)
    for s, i in ((ins, True), (outs, False)):
        for x in s.split():
            n, t = x.split(':', 1)
            if BT._param_name_exists(g, n, i): continue
            (e.add_graph_input_parameter if i else e.add_graph_output_parameter)(n, ptype(t))
    BT_inv(b); return g
AUDIO_FN = {'Audio|Components|Audio|' + n for n in ('FadeIn', 'FadeOut', 'AdjustVolume', 'SetVolumeMultiplier', 'SetLowPassFilterFrequency', 'SetLowPassFilterEnabled')}
def make_node(graph, type_id, pos, *a, **k):
    """create_node, but names that SynthComponent also owns resolve to AudioComponent."""
    if type_id in AUDIO_FN: return BT.create_node(graph, type_id, pos, unreal.AudioComponent.static_class())
    return BT.create_node(graph, type_id, pos, *a, **k)
def write(b, graph, code):
    g = BT.get_graph(b, graph); code = expand(code)
    try:
        _dsl.Transpiler(g, make_node, BT.connect_pins, BT._get_node_info, BT.set_pin_value, lambda x: BT.find_nodes(x),
            delete_node_fn=BT.delete_node, find_node_types_fn=lambda f: BT.find_node_types(g, f)).transpile(code)
    except Exception as e: raise RuntimeError('%s.%s: %s' % (b.get_name(), graph, e))
def funcs(b, text):
    """text: blocks '=== Name | ins | outs' followed by body statements. '=== EventGraph' takes (event ...) forms."""
    blocks = [x for x in re.split(r'^=== ', text, flags=re.M) if x.strip()]; parsed = []
    for x in blocks:
        head, body = x.split('\n', 1); p = [s.strip() for s in head.split('|')] + ['', '']
        parsed.append((p[0], p[1], p[2], body))
    for n, i, o, _ in parsed:
        if n != 'EventGraph': fn(b, n, i, o)
    BEL.compile_blueprint(b); BT_inv(b); errs = []
    for n, i, o, body in parsed:
        try:
            if n == 'EventGraph': write(b, n, body)
            else: write(b, n, '(fn %s (%s)\n%s)' % (n, ' '.join(s.split(':')[0] for s in i.split()), balance(body)))
        except Exception as e: errs.append(str(e)); log('FAIL ' + str(e))
    return errs
def bad_status(b): return b.get_editor_property('status') == unreal.BlueprintStatus.BS_ERROR   # compile_blueprint does not raise
def done(*bs):
    ok = True
    for b in bs:
        try:
            BT.compile_blueprint(b); s = 'OK'
            if bad_status(b): s = 'ERR (see compiler errors above)'; ok = False
        except Exception as e: s = 'ERR ' + str(e)[:1500]; ok = False
        log('%s compile %s saved=%s' % (b.get_name(), s, EAL.save_loaded_asset(b, False)))
    return ok
SDS = None
def comp(b, cl, name, parent=None):
    """Add component to a Blueprint (idempotent) and return its template."""
    s = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L = unreal.SubobjectDataBlueprintFunctionLibrary
    hs = s.k2_gather_subobject_data_for_blueprint(b); byname = {}
    for h in hs:
        d = s.k2_find_subobject_data_from_handle(h); byname[str(L.get_variable_name(d))] = h
    if name not in byname:
        ph = byname[parent] if parent else hs[0]
        h, why = s.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=ph, new_class=cls(cl), blueprint_context=b))
        assert L.is_valid(L.get_data(h)), 'comp %s: %s' % (name, why)
        s.rename_subobject(h, unreal.Text(name)); byname[name] = h; BT_inv(b)
    return L.get_object_for_blueprint(L.get_data(byname[name]), b)
def find(b, graph, *filters):
    g = BT.get_graph(b, graph)
    for f in filters: log('[%s] %s' % (f, '  ;  '.join([x for x in BT.find_node_types(g, f) if not (x.startswith('Utilities|Casting') and not f.startswith('Cast'))][:14])))
def pins(b, graph, *ids):
    g = BT.get_graph(b, graph)
    for t in ids:
        try:
            n = BT.get_node_type_pins(g, t)
            log('%s IN %s OUT %s' % (t, ['%s:%s' % (p.name, p.type_id) for p in n.input_pins], ['%s:%s' % (p.name, p.type_id) for p in n.output_pins]))
        except Exception as e: log('%s ERR %s' % (t, str(e)[:200]))
def new_asset(path, cl, fac):
    if EAL.does_asset_exist(path): return load(path)
    d, n = path.rsplit('/', 1); a = AT.create_asset(n, d, cl, fac); assert a, 'create ' + path; return a
def ia(name, trig=None):
    a = new_asset('/Game/Input/Actions/' + name, unreal.InputAction, unreal.InputAction_Factory() if hasattr(unreal, 'InputAction_Factory') else None)
    a.modify(); a.set_editor_property('value_type', unreal.InputActionValueType.BOOLEAN)
    a.set_editor_property('triggers', [unreal.new_object(unreal.InputTriggerPressed, outer=a)] if trig == 'press' else [])
    EAL.save_loaded_asset(a, False); return a
def mapkeys(add=(), remove=()):
    """add/remove: (action name, key name). Saves IMC_Default explicitly (in-place edits don't dirty it)."""
    imc = load('/Game/Input/IMC_Default'); imc.modify()
    def cur(): return [(m.action.get_name() if m.action else None, str(m.key.get_editor_property('key_name'))) for m in imc.get_editor_property('default_key_mappings').get_editor_property('mappings')]
    def key(k): x = unreal.Key(); x.set_editor_property('key_name', k); return x
    for a, k in remove:
        if (a, k) in cur(): imc.unmap_key(load('/Game/Input/Actions/' + a), key(k))
    for a, k in add:
        if (a, k) not in cur(): imc.map_key(load('/Game/Input/Actions/' + a), key(k))
    imc.set_editor_property('default_key_mappings', imc.get_editor_property('default_key_mappings'))
    log('IMC %s saved=%s' % (cur(), EAL.save_loaded_asset(imc, False)))
def bind_input(b, action, comp_var, cls_tag, pinfuncs):
    """Wire an Enhanced Input event's exec pins to functions on a component variable (or self if comp_var is '')."""
    g = BT.get_graph(b, 'EventGraph'); tid = 'Input|EnhancedActionEvents|EnhancedInputAction' + action
    node = next((n for n in BT.find_nodes(g) if BT._get_node_info(n).type_id == tid), None)
    if not node: BT_inv(b); node = BT.create_node(g, 'Input|EnhancedActionEvents|' + action, unreal.IntPoint(-1600, 400 * len(BT.find_nodes(g)) // 4))
    ni = BT._get_node_info(node); old = []
    for p in ni.output_pins:
        if p.type_id == 'Exec' or p.name in ('Triggered','Started','Ongoing','Canceled','Completed'):
            for c in p.connected_pins: old.append(c.node)
    for o in old:
        try: BT.delete_node(o)
        except Exception: pass
    x = ni.position.x + 400; y = ni.position.y
    for pin, func in pinfuncs.items():
        call = BT.create_node(g, ('Class|%s|%s' % (cls_tag, func)) if comp_var else 'CallFunction|' + func, unreal.IntPoint(x, y)); ci = BT._get_node_info(call)
        if comp_var:
            gv = BT.create_node(g, 'Variables|Default|Get' + comp_var, unreal.IntPoint(x - 200, y + 90)); gi = BT._get_node_info(gv)
            BT.connect_pins(gi.output_pins[0].pin_id, next(p for p in ci.input_pins if p.name == 'self').pin_id)
        BT.connect_pins(next(p for p in BT._get_node_info(node).output_pins if p.name == pin).pin_id, ci.input_pins[0].pin_id); y += 180
MEL = unreal.MaterialEditingLibrary
def ph_mesh(name, src):
    p = G + '/Placeholder/' + name
    if not EAL.does_asset_exist(p): EAL.duplicate_asset(src, p); EAL.save_asset(p, False)
    return load(p)
def ph_mat(name, color, rough=.85, emissive=0.0, metal=0.0):
    m = G + '/Placeholder/M_PH_Flat'
    if not EAL.does_asset_exist(m):
        a = new_asset(m, unreal.Material, unreal.MaterialFactoryNew()); P = unreal.MaterialProperty
        c = MEL.create_material_expression(a, unreal.MaterialExpressionVectorParameter, -500, 0); c.set_editor_property('parameter_name', 'Color')
        MEL.connect_material_property(c, '', P.MP_BASE_COLOR)
        def sc(n, d, y): e = MEL.create_material_expression(a, unreal.MaterialExpressionScalarParameter, -500, y); e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', d); return e
        MEL.connect_material_property(sc('Roughness', .85, 200), '', P.MP_ROUGHNESS); MEL.connect_material_property(sc('Metallic', 0., 300), '', P.MP_METALLIC)
        mu = MEL.create_material_expression(a, unreal.MaterialExpressionMultiply, -250, 400); MEL.connect_material_expressions(c, '', mu, 'A'); MEL.connect_material_expressions(sc('Emissive', 0., 450), '', mu, 'B')
        MEL.connect_material_property(mu, '', P.MP_EMISSIVE_COLOR)
        for u in ('used_with_skeletal_mesh', 'used_with_niagara_sprites'): a.set_editor_property(u, True)
        MEL.recompile_material(a); EAL.save_loaded_asset(a, False)
    i = new_asset(G + '/Placeholder/' + name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, load(m)); MEL.set_material_instance_vector_parameter_value(i, 'Color', unreal.LinearColor(*color))
    for k, v in (('Roughness', rough), ('Metallic', metal), ('Emissive', emissive)): MEL.set_material_instance_scalar_parameter_value(i, k, v)
    EAL.save_loaded_asset(i, False); return i
def bind_comp_event(b, compname, template, event, func, pinmap):
    """Component event -> own function; pinmap {event output pin: function input pin}."""
    g = BT.get_graph(b, 'EventGraph')
    for n in BT.find_nodes(g):
        if event.lower() in BT._get_node_info(n).type_id.lower() and compname.lower() in str(n.get_node_title()).lower():
            for p in BT._get_node_info(n).output_pins:
                for c in p.connected_pins:
                    try: BT.delete_node(c.node)
                    except Exception: pass
            BT.delete_node(n)
    n = BT.add_component_bound_event(template, event, g); ni = BT._get_node_info(n)
    c = BT.create_node(g, 'CallFunction|' + func, unreal.IntPoint(ni.position.x + 400, ni.position.y)); ci = BT._get_node_info(c)
    BT.connect_pins(next(p for p in ni.output_pins if p.name == 'then').pin_id, ci.input_pins[0].pin_id)
    for o, i in pinmap.items(): BT.connect_pins(next(p for p in ni.output_pins if p.name == o).pin_id, next(p for p in ci.input_pins if p.name == i).pin_id)
def setprops(o, **k):
    for a, v in k.items(): o.set_editor_property(a, v)
def balance(s):
    """Trim surplus / append missing closing parens at the very end of a body."""
    d = 0; q = False
    for ch in s:
        if ch == '"': q = not q
        elif not q: d += (ch == '(') - (ch == ')')
    s = s.rstrip()
    while d < 0 and s.endswith(')'): s = s[:-1].rstrip(); d += 1
    return s + ')' * max(0, d)
_RN = [0]
def safe_returns(s):
    """(return (expr)) -> (bind _rN (expr)) (return _rN), so impure calls inside get exec-wired."""
    out = ''; i = 0
    while True:
        j = s.find('(return (', i)
        if j < 0: return out + s[i:]
        k = j + 8; args = []
        while s[k] != ')':
            if s[k].isspace(): k += 1; continue
            a = k
            if s[k] == '(':
                d = 0
                while True:
                    d += (s[k] == '(') - (s[k] == ')'); k += 1
                    if d == 0: break
            elif s[k] == '"': k = s.index('"', k + 1) + 1
            else:
                while not s[k].isspace() and s[k] != ')': k += 1
            args.append(s[a:k])
        pre = ''; names = []
        for a in args:
            if a.startswith('('): _RN[0] += 1; n = 'retv%d' % _RN[0]; pre += '(bind %s %s)\n' % (n, a); names.append(n)
            else: names.append(a)
        out += s[i:j] + pre + '(return ' + ' '.join(names) + ')'; i = k + 1
