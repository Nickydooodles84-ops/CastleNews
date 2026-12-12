# Authoring helpers for building CastleNews Blueprints from text. Run inside the editor.
import unreal, re, traceback
from editor_toolset.toolsets.blueprint import BlueprintTools as BT, ContainerType as CT
from editor_toolset.toolsets import blueprint_dsl as _dsl
EAL = unreal.EditorAssetLibrary; BEL = unreal.BlueprintEditorLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
G = '/Game/CastleNews'
def log(s):
    for l in str(s).split('\n'): print('CN| ' + l)
def load(p):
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
    c = re.sub(r'\$(\w+)', r'(Variables|Default|Get\1)', c)
    c = re.sub(r'\(set (\w+)', r'(Variables|Default|Set\1', c)
    return re.sub(r'\(call (\w+)', r'(CallFunction|\1', c)
def fn(b, name, ins='', outs='', pure=False):
    """Declare a function (no body). ins/outs: 'A:float B:/Script/Engine.Actor'."""
    g = BT.add_function_graph(b, name); e = unreal.BlueprintGraphEditor.get_graph_editor(g)
    for s, i in ((ins, True), (outs, False)):
        for x in s.split():
            n, t = x.split(':', 1)
            if BT._param_name_exists(g, n, i): continue
            (e.add_graph_input_parameter if i else e.add_graph_output_parameter)(n, ptype(t))
    BT_inv(b); return g
def write(b, graph, code):
    g = BT.get_graph(b, graph); code = expand(code)
    try:
        _dsl.Transpiler(g, BT.create_node, BT.connect_pins, BT._get_node_info, BT.set_pin_value, lambda x: BT.find_nodes(x),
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
            else: write(b, n, '(fn %s (%s)\n%s)' % (n, ' '.join(s.split(':')[0] for s in i.split()), body))
        except Exception as e: errs.append(str(e)); log('FAIL ' + str(e))
    return errs
def done(*bs):
    ok = True
    for b in bs:
        try: BT.compile_blueprint(b); s = 'OK'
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
