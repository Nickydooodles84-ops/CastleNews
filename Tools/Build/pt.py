# PIE test harness. Scenario files define `def scenario(T)` as a generator yielding seconds to wait.
import unreal, time, traceback
class T:
    held = {}; real = False; last = 0; h = None; gen = None; wake = 0; t0 = 0
    @staticmethod
    def log(s): print('PT| %6.2f %s' % (time.time() - T.t0, s))
    @staticmethod
    def world(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    @staticmethod
    def hero(): return unreal.GameplayStatics.get_player_character(T.world(), 0)
    @staticmethod
    def pc(): return unreal.GameplayStatics.get_player_controller(T.world(), 0)
    @staticmethod
    def gm(): return unreal.GameplayStatics.get_game_mode(T.world())
    @staticmethod
    def comp(a, path): return a.get_component_by_class(unreal.load_asset(path).generated_class())
    @staticmethod
    def all(path): return list(unreal.GameplayStatics.get_all_actors_of_class(T.world(), unreal.load_asset(path).generated_class()))
    @staticmethod
    def tp(x, y, yaw=0, z=100):
        h = T.hero(); h.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw), False, True)
        T.pc().set_control_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    @staticmethod
    def hold(name, v=(1, 0, 0)): T.held[name] = unreal.Vector(*v)
    @staticmethod
    def release(name): T.held.pop(name, None)
    @staticmethod
    def sub():
        s = [o for o in unreal.ObjectIterator(unreal.EnhancedInputLocalPlayerSubsystem) if not o.get_name().startswith('Default__')]; return s[-1] if s else None
    @staticmethod
    def shot(n): unreal.SystemLibrary.execute_console_command(T.world(), 'HighResShot 1280x720 filename=' + n)
    @staticmethod
    def cmd(c): unreal.SystemLibrary.execute_console_command(T.world(), c)
def setp(o, k, v): o.set_editor_property(k, v, unreal.PropertyAccessChangeNotifyMode.NEVER)
def _thr(v): unreal.load_object(None, '/Script/UnrealEd.Default__EditorPerformanceSettings').set_editor_property('bThrottleCPUWhenNotForeground', v)
def _end(why):
    unreal.unregister_slate_post_tick_callback(T.h); _thr(True); T.log('DONE ' + why)
def _tick(dt):
    try:
        if not T.world(): return _end('no world') if time.time() > T.t0 + 5 else None
        s = T.sub()
        for n, v in list(T.held.items()):
            if s: s.inject_input_vector_for_action(unreal.load_asset('/Game/Input/Actions/' + n), v, [], [])
        now = time.time() if T.real else unreal.GameplayStatics.get_time_seconds(T.world())
        if now < T.last: T.wake = now   # level reloaded, clock reset
        T.last = now
        if now >= T.wake: T.wake = now + (next(T.gen) or 0)
    except StopIteration: _end('ok')
    except Exception:
        for l in traceback.format_exc().split('\n')[-8:]: T.log('ERR ' + l)
        _end('error')
def start(scn):
    T.held = {}; T.real = False; T.last = 0; T.t0 = time.time(); T.wake = 0; T.gen = scn(T); _thr(False); T.log('BEGIN'); T.h = unreal.register_slate_post_tick_callback(_tick)
