# Widget Blueprint authoring on top of the engine's UMG toolset (reached by reflection).
import unreal, cnlib
EAL = unreal.EditorAssetLibrary
def _ts(): return unreal.get_default_object(unreal.load_object(None, '/Script/UMGToolSet.UMGToolSet'))
def wbp(path):
    if EAL.does_asset_exist(path): return unreal.load_asset(path)
    d, n = path.rsplit('/', 1); f = unreal.WidgetBlueprintFactory(); f.set_editor_property('parent_class', unreal.UserWidget)
    w = unreal.AssetToolsHelpers.get_asset_tools().create_asset(n, d, unreal.WidgetBlueprint, f); assert w; EAL.save_loaded_asset(w, False); return w
def get(w, name): return unreal.find_object(None, '%s:WidgetTree.%s' % (w.get_path_name(), name))
def add(w, cl, name, parent=None, slot=None, var=False, index=-1, **props):
    """Add (or update) a widget. slot: properties of its panel slot."""
    x = get(w, name)
    if not x:
        try: _ts().call_method('AddWidget', (w, unreal.load_class(None, '/Script/UMG.' + cl) if isinstance(cl, str) else cl, name, get(w, parent) if parent else None, index))
        except Exception as e:
            if not get(w, name): raise
        x = get(w, name); assert x, 'no widget ' + name
    if var: _ts().call_method('ToggleWidgetAsVariable', (w, x, True))
    for k, v in props.items(): x.set_editor_property(k, v)
    for k, v in (slot or {}).items(): x.get_editor_property('slot').set_editor_property(k, v)
    return x
