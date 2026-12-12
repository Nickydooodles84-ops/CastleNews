# Which physical keys the running game has bound to each action.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1
    for n in ('Move','Look','Jump','Run','Sneak','SneakToggle','Interact','Shove','Throw','TorchRaise','TorchLower','TorchSnuff','Scroll','DebugNewGame'):
        a=unreal.load_asset('/Game/Input/Actions/IA_'+n); T.log('%s: %s'%(n,[str(k.get_editor_property('key_name')) for k in T.sub().query_keys_mapped_to_action(a)]))
pt.start(scenario)
