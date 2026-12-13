# PIE test harness. Scenario files define `def scenario(T)` as a generator yielding seconds to wait.
import unreal, time, traceback, gc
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
    def png(px, w, h, path):
        import zlib, struct
        raw = bytearray(); i = 0
        for y in range(h):
            raw.append(0)
            for x in range(w): c = px[i]; i += 1; raw += bytes((c.r, c.g, c.b))
        ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
        open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(bytes(raw), 6)) + ch(b'IEND', b''))
    @staticmethod
    def uishot(w, n):
        """generator: photograph a live widget (it leaves the viewport). Saved/Screenshots/UI/<n>.png"""
        c = unreal.load_asset('/Game/CastleNews/Dev/BP_UIPreview').generated_class(); h = T.hero(); tr = unreal.Transform(location=h.get_actor_location() + unreal.Vector(0, 0, 600))
        gs = unreal.get_default_object(unreal.GameplayStatics); a = gs.call_method('BeginDeferredActorSpawnFromClass', (T.world(), c, tr, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None)); gs.call_method('FinishSpawningActor', (a, tr))
        w.remove_from_parent(); w.set_visibility(unreal.SlateVisibility.VISIBLE); k = a.get_component_by_class(unreal.WidgetComponent); k.set_widget(w); k.request_redraw(); yield .6
        rt = k.get_render_target(); T.log('ui rt %s' % rt)
        if rt: T.png(unreal.RenderingLibrary.read_render_target(T.world(), rt, True), rt.size_x, rt.size_y, 'D:/UnrealProjects/CastleNews/CastleNews/Saved/Screenshots/UI/' + n + '.png')
        a.destroy_actor(); yield .1
    @staticmethod
    def cmd(c): unreal.SystemLibrary.execute_console_command(T.world(), c)
def setp(o, k, v): o.set_editor_property(k, v, unreal.PropertyAccessChangeNotifyMode.NEVER)
def _thr(v): unreal.load_object(None, '/Script/UnrealEd.Default__EditorPerformanceSettings').set_editor_property('bThrottleCPUWhenNotForeground', v)
def _end(why):
    while _H: unreal.unregister_slate_post_tick_callback(_H.pop())
    _thr(True); T.gen = None; T.held = {}; gc.collect(); T.log('DONE ' + why)
def _tick(dt):
    if not T.gen: return   # already finished
    try:
        if not T.world(): return _end('no world') if time.time() > T.t0 + 5 else None
        s = T.sub() if T.held else None   # walks every UObject (~14 ms): only while an input is held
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
_H = globals().get('_H', [])   # survives reload: a new test retires any test still running
def start(scn):
    while _H: unreal.unregister_slate_post_tick_callback(_H.pop())
    T.held = {}; T.real = False; T.last = 0; T.t0 = time.time(); T.wake = 0; T.gen = scn(T); _thr(False); T.log('BEGIN'); T.h = unreal.register_slate_post_tick_callback(_tick); _H.append(T.h)
