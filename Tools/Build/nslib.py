# Niagara editing from build scripts: calls the NiagaraToolsets tools (the same ones the MCP server offers) through ToolsetRegistry.
# Never call GetSystemSummary: on a system with a broken user parameter it fails an engine check and closes the editor (2026-12-16).
import json, unreal
TS = 'NiagaraToolsets.NiagaraToolset_System'
def X(tool, **a):
    assert tool != 'GetSystemSummary', 'GetSystemSummary crashes the editor; use GetEmitterTopology'
    r = unreal.ToolsetRegistry.execute_tool(TS, tool, json.dumps(a))
    if r.error: raise RuntimeError('%s: %s' % (tool, r.error))
    if not r.is_complete: raise RuntimeError('%s did not complete synchronously' % tool)
    s = r.get_value_as_json_string()
    try: return json.loads(s)
    except Exception: return s
def ref(p): return {'refPath': p if '.' in p.rsplit('/', 1)[-1] else p + '.' + p.rsplit('/', 1)[-1]}
def unwrap(t):
    if isinstance(t, str): t = json.loads(t)
    return t.get('returnValue', t) if isinstance(t, dict) else t
def outline(topo):
    """One line per module: script / module: visible inputs (type)."""
    t = unwrap(topo); out = []
    for k, v in t.items():
        if isinstance(v, dict) and 'modules' in v:
            for m in v['modules']:
                ins = ['%s:%s' % (i['name'], i['type']['classStructOrEnum']['refPath'].rsplit('.', 1)[-1]) for i in m.get('inputs', []) if i.get('bIsVisible')]
                out.append('%s / %s%s: %s' % (v['scriptName'], m['moduleName'], '' if m.get('enabled', True) else ' (off)', ', '.join(ins)))
    return out
def save_when_compiled(path, log=print):
    """Systems built through the toolset do not run in game until the Niagara editor has opened them and finished its own compile
    (2026-12-16: NS_Rain stayed inactive even when saved after GetSystemCompileState). So: open the asset editor, wait some frames,
    wait for the compile, close the editor, save. The script returns first: look for 'compiled and saved' in the log."""
    a = unreal.load_asset(path); AES = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem); AES.open_editor_for_assets([a])
    st = {'r': None, 'h': None, 'n': 0}
    def tick(dt):
        try:
            st['n'] += 1
            if st['n'] < 30: return
            if st['r'] is None: st['r'] = unreal.ToolsetRegistry.execute_tool(TS, 'GetSystemCompileState', json.dumps({'system': ref(path)})); return
            if not st['r'].is_complete: return
            unreal.unregister_slate_post_tick_callback(st['h'])
            c = unwrap(json.loads(st['r'].get_value_as_json_string())) if not st['r'].error else {'aggregateStatus': 'ERR ' + st['r'].error}
            AES.close_all_editors_for_asset(a); ok = unreal.EditorAssetLibrary.save_asset(path, False)
            log('%s compiled (%s, errors %s) and saved %s' % (path.rsplit('/', 1)[-1], c.get('aggregateStatus'), c.get('bHasErrors'), ok))
        except Exception as e:
            unreal.unregister_slate_post_tick_callback(st['h']); log('save_when_compiled %s: %s' % (path, e))
    st['h'] = unreal.register_slate_post_tick_callback(tick)
